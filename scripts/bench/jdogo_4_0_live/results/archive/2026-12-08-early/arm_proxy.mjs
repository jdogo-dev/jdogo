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
// The thresholds are the JDogo proxy's own defaults (--min-chars 2000, --adaptive: 4000 tokens, 20 rows), so the
// arms differ only in what they send. Handles persist in <state-dir> across CLI restarts, like --context-dir.
import { spawn } from "node:child_process";
import { appendFileSync, existsSync, mkdirSync, readFileSync, writeFileSync } from "node:fs";
import { createRequire } from "node:module";
import { join } from "node:path";
import { createInterface } from "node:readline";

const [mode, logPath, stateDir, sep, ...cmd] = process.argv.slice(2);
if (!["log", "toon", "fair_json"].includes(mode) || sep !== "--" || cmd.length === 0) {
  process.stderr.write("usage: arm_proxy.mjs log|toon|fair_json <log> <state-dir> -- <command...>\n");
  process.exit(2);
}
const MIN_CHARS = 2000, LAZY_TOKENS = 4000, LAZY_MIN_ROWS = 20;
const require = createRequire(import.meta.url);
const { countTokens } = require(join(process.env.PROXY_DIST, "tokens.js"));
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
const FAIR_NAMES = new Set(FAIR_TOOLS.map((t) => t.name));
const indexPath = join(stateDir, "index.json");
const index = existsSync(indexPath) ? JSON.parse(readFileSync(indexPath, "utf8")) : { next: 1, byCall: {} };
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
  const nums = vals.map(Number).filter((x) => Number.isFinite(x));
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

// ------------------------------------------------------------------ result rewriting
function rewrite(text, tool, args) {
  let data;
  try { data = JSON.parse(text); } catch { return { text, route: "text" }; }
  if (mode === "toon") {
    if (text.length < MIN_CHARS) return { text, route: "json" };
    return { text: toon.encode(data), route: "toon" };
  }
  if (mode === "fair_json") {
    const rows = Array.isArray(data) && data.length && data.every((r) => r && typeof r === "object" && !Array.isArray(r)) ? data : null;
    if (!rows || rows.length < LAZY_MIN_ROWS || (tok(text) ?? 0) < LAZY_TOKENS) return { text, route: "json" };
    const h = store(`${tool}\u0000${JSON.stringify(args ?? {})}`, rows);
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
    if (mode === "fair_json" && FAIR_NAMES.has(name)) {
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
    if (mode === "fair_json") m.result.tools.push(...FAIR_TOOLS);
    log({ list: m.result.tools.map((t) => t.name), tools_tokens: tok(JSON.stringify(m.result.tools)) });
    if (mode === "fair_json") send(m); else process.stdout.write(line + "\n");
    return;
  }
  const call = key ? pending.get(key) : null;
  if (call && m.result) {
    pending.delete(key);
    const blocks = Array.isArray(m.result.content) ? m.result.content : [];
    for (const b of blocks) {
      if (b?.type !== "text" || typeof b.text !== "string") continue;
      const before = b.text;
      const r = rewrite(before, call.tool, call.args);
      b.text = r.text;
      if (r.text !== before && m.result.structuredContent !== undefined) delete m.result.structuredContent;
      const virtual = /^jdogo_/.test(call.tool || "");
      log({ tool: call.tool, args: call.args, virtual, route: r.route, chars: r.text.length, tokens: tok(r.text),
            in_chars: before.length, isError: !!m.result.isError, ms: Date.now() - call.t, text: r.text });
    }
    if (mode === "log") process.stdout.write(line + "\n"); // the bytes as the layer below wrote them
    else send(m);
    return;
  }
  process.stdout.write(line + "\n");
});
