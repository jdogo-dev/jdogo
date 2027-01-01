#!/usr/bin/env node
// The outermost MCP layer of every arm: it logs each tool result exactly as the agent CLI receives it, and in two
// arms it also changes the results.
//
//   node arm_proxy.mjs <mode> <log.jsonl> <state-dir> -- <server command...>
//
// mode:
//   log         results pass unchanged (raw_json, jdogo_3_0, jdogo_4_0_rc: the JDogo proxy sits below this layer)
//   toon        a JSON result of at least MIN_CHARS characters is re-encoded with TOON (@toon-format/toon, TOON_MODULE)
//   fair_json   the fair baseline: a tabular result of at least LAZY_TOKENS o200k tokens and LAZY_MIN_ROWS rows is
//               kept here and replaced by a JSON handle (schema, row count, two sample rows); json_describe,
//               json_query, json_slice and json_lookup answer from it. JSON only: no JDogo, no deltas.
//   fair_json_delta     fair_json plus cross-turn deltas (ablation): a repeated call (same tool and arguments) whose rows
//               have a key field (id, sku, name, key) gets a new versioned handle and a diff against the previous one
//               (added, removed, changed rows with old and new values), or an "unchanged" note. Earlier versions stay readable.
//   fair_unified        fair_json with the four tools folded into one json_ctx tool with an op argument (ablation of
//               JDogo's single jdogo_ctx tool); no deltas.
//   fair_unified_delta  fair_unified plus deltas: the JDogo 4.0 RC runtime design with plain JSON in place of JDogo
//               encoding (the RC has no JSON-output switch, so this arm stands in for "RC runtime, JSON encoding").
// The thresholds are the JDogo proxy's own defaults (--min-chars 2000, --adaptive: 4000 tokens, 20 rows), so the
// arms differ only in what they send. Handles persist in <state-dir> across CLI restarts, like --context-dir.
import { spawn } from "node:child_process";
import { appendFileSync, existsSync, mkdirSync, readFileSync, writeFileSync } from "node:fs";
import { createRequire } from "node:module";
import { join } from "node:path";
import { createInterface } from "node:readline";

const [mode, logPath, stateDir, sep, ...cmd] = process.argv.slice(2);
const MODES = ["log", "toon", "fair_json", "fair_json_delta", "fair_unified", "fair_unified_delta"];
if (!MODES.includes(mode) || sep !== "--" || cmd.length === 0) {
  process.stderr.write(`usage: arm_proxy.mjs ${MODES.join("|")} <log> <state-dir> -- <command...>\n`);
  process.exit(2);
}
const MIN_CHARS = 2000, LAZY_TOKENS = 4000, LAZY_MIN_ROWS = 20;
const require = createRequire(import.meta.url);
const { countTokens } = require(join(process.env.PROXY_DIST, "tokens.js"));
const FAIR = mode.startsWith("fair_"), UNIFIED = mode.includes("unified"), DELTA = mode.endsWith("_delta");
const toon = mode === "toon" ? await import(process.env.TOON_MODULE) : null;
mkdirSync(stateDir, { recursive: true });

const child = spawn(cmd[0], cmd.slice(1), { stdio: ["pipe", "pipe", "inherit"], env: process.env });
child.on("exit", (code) => process.exit(code ?? 0));
const pending = new Map(); // id -> {tool, args}
const listIds = new Set();
const send = (o) => process.stdout.write(JSON.stringify(o) + "\n");
const log = (rec) => appendFileSync(logPath, JSON.stringify({ t: Date.now(), mode, ...rec }) + "\n");
const tok = (s) => { try { return countTokens(s); } catch { return null; } };

// ------------------------------------------------------------------ fair JSON baseline: handles and query tools
const FAIR_TOOLS = [
  { name: "json_describe", description: "Describe a stored dataset handle (h_*): row count, fields with types, two sample rows.",
    inputSchema: { type: "object", properties: { handle: { type: "string" } }, required: ["handle"] } },
  { name: "json_query", description: "Exact computation over a stored dataset handle (h_*). Optional filters (all must match), then either an aggregate over all matching rows or, with group_by, one aggregate per group sorted by value.",
    inputSchema: { type: "object", required: ["handle", "aggregate"], properties: {
      handle: { type: "string" },
      filters: { type: "array", items: { type: "object", required: ["field", "op", "value"], properties: {
        field: { type: "string" }, op: { type: "string", enum: ["=", "!=", ">", ">=", "<", "<=", "contains"] }, value: {} } } },
      aggregate: { type: "object", required: ["op"], properties: { op: { type: "string", enum: ["count", "sum", "avg", "min", "max", "count_distinct"] }, field: { type: "string" } } },
      group_by: { type: "string" }, order: { type: "string", enum: ["desc", "asc"] }, limit: { type: "integer", minimum: 1 } } } },
  { name: "json_slice", description: "Read a page of rows from a stored dataset handle (h_*) as JSON, optionally only some fields.",
    inputSchema: { type: "object", required: ["handle"], properties: { handle: { type: "string" }, offset: { type: "integer", minimum: 0 },
      limit: { type: "integer", minimum: 1, maximum: 200 }, fields: { type: "array", items: { type: "string" } } } } },
  { name: "json_lookup", description: "Rows of a stored dataset handle (h_*) whose field equals a value, as JSON.",
    inputSchema: { type: "object", required: ["handle", "field", "value"], properties: { handle: { type: "string" }, field: { type: "string" },
      value: {}, limit: { type: "integer", minimum: 1, maximum: 100 } } } },
];
// the unified variant: one tool, the union of the four tools' arguments, op picks the operation
const UNIFIED_TOOL = { name: "json_ctx", description: "Work with a stored dataset handle (h_*). op=describe: row count, fields, two sample rows. "
  + "op=query: exact computation; optional filters (all must match), then an aggregate over all matching rows or, with group_by, one per group. "
  + "op=slice: a page of rows (offset, limit, fields). op=lookup: rows whose field equals value.",
  inputSchema: { type: "object", required: ["op", "handle"], properties: {
    op: { type: "string", enum: ["describe", "query", "slice", "lookup"] }, handle: { type: "string" },
    filters: FAIR_TOOLS[1].inputSchema.properties.filters, aggregate: FAIR_TOOLS[1].inputSchema.properties.aggregate,
    group_by: { type: "string" }, order: { type: "string", enum: ["desc", "asc"] }, limit: { type: "integer", minimum: 1 },
    offset: { type: "integer", minimum: 0 }, fields: { type: "array", items: { type: "string" } }, field: { type: "string" }, value: {} } } };
const ARM_TOOLS = UNIFIED ? [UNIFIED_TOOL] : FAIR_TOOLS;
const FAIR_NAMES = new Set(ARM_TOOLS.map((t) => t.name));
const indexPath = join(stateDir, "index.json");
const index = existsSync(indexPath) ? JSON.parse(readFileSync(indexPath, "utf8")) : { next: 1, byCall: {} };
const newHandle = (rows) => {
  const h = `h_${index.next++}`;
  writeFileSync(join(stateDir, `${h}.json`), JSON.stringify(rows));
  writeFileSync(indexPath, JSON.stringify(index));
  return h;
};
const store = (key, rows) => {
  let h = index.byCall[key];
  if (!h) { h = `h_${index.next++}`; index.byCall[key] = h; }
  writeFileSync(join(stateDir, `${h}.json`), JSON.stringify(rows));
  writeFileSync(indexPath, JSON.stringify(index));
  return h;
};
const load = (h) => (/^h_\d+$/.test(h || "") && existsSync(join(stateDir, `${h}.json`)) ? JSON.parse(readFileSync(join(stateDir, `${h}.json`), "utf8")) : null);
const typeOf = (v) => (v === null ? "null" : Array.isArray(v) ? "array" : typeof v);
const card = (h, rows) => ({
  handle: h, rows: rows.length,
  fields: Object.fromEntries(Object.keys(rows[0]).map((k) => [k, [...new Set(rows.map((r) => typeOf(r[k])))].join("|")])),
  sample: rows.slice(0, 2),
  note: `The full result (${rows.length} rows) is stored. Use json_query for exact counts, sums, averages and group-bys, json_lookup for rows by value, json_slice to read rows.`,
});
const match = (r, f) => {
  const v = r[f.field];
  switch (f.op) {
    case "=": return v === f.value || String(v) === String(f.value);
    case "!=": return !(v === f.value || String(v) === String(f.value));
    case ">": return Number(v) > Number(f.value);
    case ">=": return Number(v) >= Number(f.value);
    case "<": return Number(v) < Number(f.value);
    case "<=": return Number(v) <= Number(f.value);
    case "contains": return String(v ?? "").includes(String(f.value));
    default: throw new Error(`unknown op ${f.op}`);
  }
};
const agg = (rows, a) => {
  const vals = a.field ? rows.map((r) => r[a.field]) : [];
  // numbers only: null, booleans, "", "N/A", "12,5" are skipped (Number(null) would be 0); numeric strings count
  const nums = vals.filter((v) => (typeof v === "number" && Number.isFinite(v)) || (typeof v === "string" && /^\s*-?\d+(\.\d+)?\s*$/.test(v))).map(Number);
  switch (a.op) {
    case "count": return rows.length;
    case "count_distinct": return new Set(vals.map((v) => JSON.stringify(v))).size;
    case "sum": return Math.round(nums.reduce((s, x) => s + x, 0) * 1e6) / 1e6;
    case "avg": return nums.length ? Math.round((nums.reduce((s, x) => s + x, 0) / nums.length) * 1e6) / 1e6 : null;
    case "min": return nums.length ? Math.min(...nums) : null;
    case "max": return nums.length ? Math.max(...nums) : null;
    default: throw new Error(`unknown aggregate ${a.op}`);
  }
};
function fairCall(name, a) {
  if (name === "json_ctx") {
    const op = { describe: "json_describe", query: "json_query", slice: "json_slice", lookup: "json_lookup" }[a.op];
    if (!op) return { text: `Unknown op ${a.op}. Use describe, query, slice or lookup.`, isError: true };
    if (op === "json_query" && !a.aggregate) return { text: "op=query needs aggregate, e.g. {\"op\":\"count\"}.", isError: true };
    if (op === "json_lookup" && (a.field === undefined || a.value === undefined)) return { text: "op=lookup needs field and value.", isError: true };
    name = op;
  }
  const rows = load(a.handle);
  if (!rows) return { text: `Handle ${a.handle} not found. Call the original tool again.`, isError: true };
  if (name === "json_describe") return { text: JSON.stringify(card(a.handle, rows)) };
  if (name === "json_slice") {
    const off = a.offset ?? 0, lim = Math.min(a.limit ?? 20, 200);
    let page = rows.slice(off, off + lim);
    if (a.fields?.length) page = page.map((r) => Object.fromEntries(a.fields.filter((f) => f in r).map((f) => [f, r[f]])));
    return { text: JSON.stringify({ handle: a.handle, offset: off, total_rows: rows.length, rows: page }) };
  }
  if (name === "json_lookup") {
    const hits = rows.filter((r) => match(r, { field: a.field, op: "=", value: a.value }));
    return { text: JSON.stringify({ handle: a.handle, matches: hits.length, rows: hits.slice(0, Math.min(a.limit ?? 20, 100)) }) };
  }
  const filtered = rows.filter((r) => (a.filters || []).every((f) => match(r, f)));
  if (!a.group_by) return { text: JSON.stringify({ handle: a.handle, matched_rows: filtered.length, value: agg(filtered, a.aggregate) }) };
  const groups = new Map();
  for (const r of filtered) { const k = JSON.stringify(r[a.group_by]); if (!groups.has(k)) groups.set(k, []); groups.get(k).push(r); }
  let out = [...groups].map(([k, rs]) => ({ [a.group_by]: JSON.parse(k), value: agg(rs, a.aggregate), rows: rs.length }));
  out.sort((x, y) => (a.order === "asc" ? 1 : -1) * ((x.value ?? 0) - (y.value ?? 0)));
  if (a.limit) out = out.slice(0, a.limit);
  return { text: JSON.stringify({ handle: a.handle, matched_rows: filtered.length, groups: out }) };
}

// ------------------------------------------------------------------ deltas (the *_delta modes)
const KEYS = ["id", "sku", "name", "key"];
const keyOf = (rows) => KEYS.find((k) => rows.every((r) => r[k] !== undefined && r[k] !== null) && new Set(rows.map((r) => JSON.stringify(r[k]))).size === rows.length);
function delta(callKey, rows, big) {
  // returns the text to send, or null for the arm's normal behaviour (first call, or rows without a key field)
  const k = keyOf(rows);
  const prev = index.byCall[callKey];
  const prevRows = prev ? load(prev) : null;
  if (!k || !prevRows || keyOf(prevRows) !== k) {
    index.byCall[callKey] = newHandle(rows);
    writeFileSync(indexPath, JSON.stringify(index));
    return null;
  }
  const same = JSON.stringify(prevRows) === JSON.stringify(rows);
  if (same) return JSON.stringify({ handle: prev, rows: rows.length, unchanged: true,
    note: `Unchanged since the previous call of this tool with these arguments (${prev}); the rows are the same.` });
  const before = new Map(prevRows.map((r) => [JSON.stringify(r[k]), r])), after = new Map(rows.map((r) => [JSON.stringify(r[k]), r]));
  const added = [...after.keys()].filter((x) => !before.has(x)).map((x) => after.get(x));
  const removed = [...before.keys()].filter((x) => !after.has(x)).map((x) => JSON.parse(x));
  const changed = [];
  for (const [x, r] of after) {
    const o = before.get(x);
    if (!o || JSON.stringify(o) === JSON.stringify(r)) continue;
    const fields = {};
    for (const f of new Set([...Object.keys(o), ...Object.keys(r)])) if (JSON.stringify(o[f]) !== JSON.stringify(r[f])) fields[f] = [o[f] ?? null, r[f] ?? null];
    changed.push({ [k]: r[k], fields });
  }
  const h = newHandle(rows);
  index.byCall[callKey] = h;
  writeFileSync(indexPath, JSON.stringify(index));
  return JSON.stringify({ handle: h, rows: rows.length, previous_handle: prev, key: k,
    changes: { added: big ? added.map((r) => r[k]) : added, removed, changed: changed.map((c) => ({ ...c, fields: Object.fromEntries(Object.entries(c.fields).map(([f, [a, b]]) => [f, { old: a, new: b }])) })) },
    note: `Changes since the previous call (${prev}). Both versions stay readable by handle.` });
}

// ------------------------------------------------------------------ result rewriting
function rewrite(text, tool, args) {
  let data;
  try { data = JSON.parse(text); } catch { return { text, route: "text" }; }
  if (mode === "toon") {
    if (text.length < MIN_CHARS) return { text, route: "json" };
    return { text: toon.encode(data), route: "toon" };
  }
  if (FAIR) {
    const rows = Array.isArray(data) && data.length && data.every((r) => r && typeof r === "object" && !Array.isArray(r)) ? data : null;
    const big = rows && rows.length >= LAZY_MIN_ROWS && (tok(text) ?? 0) >= LAZY_TOKENS;
    const callKey = `${tool}\u0000${JSON.stringify(args ?? {})}`;
    if (rows && DELTA) {
      const d = delta(callKey, rows, big);
      if (d) return { text: d, route: JSON.parse(d).unchanged ? "json_unchanged" : "json_delta" };
      if (!big) return { text, route: "json" };
      return { text: JSON.stringify(card(index.byCall[callKey], rows)), route: "json_handle" };
    }
    if (!big) return { text, route: "json" };
    const h = store(callKey, rows);
    return { text: JSON.stringify(card(h, rows)), route: "json_handle" };
  }
  return { text, route: "pass" };
}

// client -> server
createInterface({ input: process.stdin, crlfDelay: Infinity }).on("line", (line) => {
  let m = null;
  try { m = JSON.parse(line); } catch { /* forward as is */ }
  if (m && m.method === "tools/list" && m.id !== undefined) listIds.add(JSON.stringify(m.id));
  if (m && m.method === "tools/call" && m.id !== undefined) {
    const name = m.params?.name, args = m.params?.arguments ?? {};
    if (FAIR && FAIR_NAMES.has(name)) {
      let r;
      try { r = fairCall(name, args); } catch (e) { r = { text: `Error: ${e.message}`, isError: true }; }
      log({ tool: name, args, virtual: true, route: "fair_tool", chars: r.text.length, tokens: tok(r.text), isError: !!r.isError, text: r.text });
      send({ jsonrpc: "2.0", id: m.id, result: { content: [{ type: "text", text: r.text }], ...(r.isError ? { isError: true } : {}) } });
      return;
    }
    pending.set(JSON.stringify(m.id), { tool: name, args, t: Date.now() });
  }
  child.stdin.write(line + "\n");
});
process.stdin.on("end", () => child.stdin.end());

// server -> client
createInterface({ input: child.stdout, crlfDelay: Infinity }).on("line", (line) => {
  let m;
  try { m = JSON.parse(line); } catch { process.stdout.write(line + "\n"); return; }
  const key = m.id !== undefined ? JSON.stringify(m.id) : null;
  if (key && listIds.delete(key) && m.result?.tools) {
    if (FAIR) m.result.tools.push(...ARM_TOOLS);
    log({ list: m.result.tools.map((t) => t.name), tools_tokens: tok(JSON.stringify(m.result.tools)) });
    if (FAIR) send(m); else process.stdout.write(line + "\n");
    return;
  }
  const call = key ? pending.get(key) : null;
  if (call && m.result) {
    pending.delete(key);
    const blocks = Array.isArray(m.result.content) ? m.result.content : [];
    // one entry per call (2026-12-31: entries were per text block, and a lens answer has two, so calls counted twice)
    const parts = [];
    for (const b of blocks) {
      if (b?.type !== "text" || typeof b.text !== "string") continue;
      const before = b.text;
      const r = rewrite(before, call.tool, call.args);
      b.text = r.text;
      if (r.text !== before && m.result.structuredContent !== undefined) delete m.result.structuredContent;
      parts.push({ before, r });
    }
    if (parts.length) {
      const virtual = /^jdogo_/.test(call.tool || "");
      const text = parts.map((p) => p.r.text).join("\n");
      log({ tool: call.tool, args: call.args, virtual, route: parts.map((p) => p.r.route).join("+"), blocks: parts.length,
            chars: text.length, tokens: parts.reduce((n, p) => n + tok(p.r.text), 0),
            in_chars: parts.reduce((n, p) => n + p.before.length, 0), isError: !!m.result.isError, ms: Date.now() - call.t, text });
    }
    if (mode === "log") process.stdout.write(line + "\n"); // the bytes as the layer below wrote them
    else send(m);
    return;
  }
  process.stdout.write(line + "\n");
});
