#!/usr/bin/env node
// JDogo Code (MVP prototype): an MCP stdio server that answers code questions from an extracted code graph.
//
//   node server.mjs <graph.json>
//
// Extractor: Graphify's code-only graph.json (tree-sitter AST, no LLM; `graphify extract . --code-only`). The facts are
// the same as the graphify arm's; what this server changes is how they reach the agent:
//   - one tool (`jdogo_code`, op = find | refs | impact | path | outline) instead of ten, so fewer tool tokens per request
//   - every answer is a complete table in JDogo encoding (encodeVerbatim), with the exact row count and "complete" note,
//     so the agent can count and list without re-reading files
//   - call sites are expanded (one row per site, from the extractor's also_seen) and callers are named Class.method
//   - impact is the full transitive closure, folded to files, with the depth of each file
// No handles or deltas yet: graph answers here are small (see README.md).
// Phase B ablation switches (defaults = the frozen MVP):
//   JDOGO_CODE_FORMAT=jdogo|json       table rows as a jdogo table, or as a JSON array of objects
//   JDOGO_CODE_COMPUTE=aggregated|raw  raw: extractor sites as recorded (duplicates kept), no import grouping, no
//                                      per-relation counts, impact as the edge list of the same closure (not folded)
import { readFileSync } from "node:fs";
import { createRequire } from "node:module";
import { createInterface } from "node:readline";

const require = createRequire(import.meta.url);
const { encodeVerbatim } = require(process.env.JDOGO_PROMPT_MODULE || "jdogo/prompt");
const graphPath = process.argv[2];
if (!graphPath) { process.stderr.write("usage: server.mjs <graph.json>\n"); process.exit(2); }
const G = JSON.parse(readFileSync(graphPath, "utf8"));
const FORMAT = process.env.JDOGO_CODE_FORMAT === "json" ? "json" : "jdogo";
const RAW = process.env.JDOGO_CODE_COMPUTE === "raw";

// ------------------------------------------------------------------ index
const nodes = new Map(G.nodes.map((n) => [n.id, n]));
const edges = G.edges || G.links;
const out = new Map(), inc = new Map();
for (const e of edges) {
  if (!nodes.has(e.source) || !nodes.has(e.target)) continue;
  (out.get(e.source) ?? out.set(e.source, []).get(e.source)).push(e);
  (inc.get(e.target) ?? inc.set(e.target, []).get(e.target)).push(e);
}
const bare = (label) => String(label ?? "").replace(/^\./, "").replace(/\(\)$/, "");
const base = (p) => String(p ?? "").split("/").pop();
// a file node's label is its base name, or (when base names repeat in a repo) a longer path suffix such as core/util.ts.
// Phase C fix (found on the outside repos before any locked run): the MVP only accepted the base name.
const isFile = (n) => !!n && !!n.source_file && /\.[A-Za-z0-9]+$/.test(String(n.label)) &&
  (n.label === base(n.source_file) || n.source_file === n.label || n.source_file.endsWith("/" + n.label));
const line = (loc) => { const m = /^L(\d+)/.exec(loc ?? ""); return m ? Number(m[1]) : null; };
const parentOf = new Map(); // method -> class (method edge), symbol -> file (contains edge)
for (const e of edges) {
  if (e.relation === "method" && nodes.has(e.target)) parentOf.set(e.target, e.source);
}
function qual(id) { // Class.method for methods, bare name otherwise; files by path
  const n = nodes.get(id);
  if (!n) return id;
  if (isFile(n)) return n.source_file;
  const p = parentOf.get(id);
  return p && nodes.get(p) && !isFile(nodes.get(p)) ? `${bare(nodes.get(p).label)}.${bare(n.label)}` : bare(n.label);
}
const fileNodeOf = new Map();
for (const n of G.nodes) if (isFile(n)) fileNodeOf.set(n.source_file, n.id);

function resolve(name) { // a path, a file name, Class.method, file:name or a bare name -> node ids
  const s = String(name ?? "").trim().replace(/\(\)$/, "");
  if (!s) return [];
  if (fileNodeOf.has(s)) return [fileNodeOf.get(s)];
  const files = [...fileNodeOf.keys()].filter((f) => f.endsWith("/" + s) || base(f) === s);
  if (files.length) return files.map((f) => fileNodeOf.get(f));
  let m = /^(.+?):([^/:]+)$/.exec(s); // file:name
  if (m) return resolve(m[2]).filter((id) => (nodes.get(id).source_file ?? "").endsWith(m[1]));
  m = /^(.+)\.([^.]+)$/.exec(s); // Class.method
  if (m) {
    const hit = G.nodes.filter((n) => bare(n.label) === m[2] && parentOf.get(n.id) && bare(nodes.get(parentOf.get(n.id)).label) === m[1]);
    if (hit.length) return hit.map((n) => n.id);
  }
  return G.nodes.filter((n) => bare(n.label) === s && !isFile(n)).map((n) => n.id);
}

// ------------------------------------------------------------------ answers
const STRUCT = new Set(["contains", "method"]);
// the extractor can record one site twice (primary location repeated in also_seen): one row per file:line
const sites = (e) => {
  const all = [e.source_location, ...(e.also_seen ?? []).map((a) => a.source_location)]
    .map((loc, i) => ({ file: i === 0 ? e.source_file : (e.also_seen[i - 1].source_file ?? e.source_file), line: line(loc) }));
  if (RAW) return all;
  const seen = new Set();
  return all.filter((x) => { const k = x.file + ":" + x.line; return seen.has(k) ? false : seen.add(k); });
};

function table(title, rows, note = "") {
  if (!rows.length) return `${title}: no rows. ${note}`.trim();
  return `${title}: all ${rows.length} rows (the complete result; nothing was left out).${note ? " " + note : ""}\n` + (FORMAT === "json" ? JSON.stringify(rows) : encodeVerbatim(rows));
}

function opFind(a) {
  const ids = resolve(a.name);
  const rows = ids.map((id) => { const n = nodes.get(id); return { name: qual(id), kind: kind(id), file: n.source_file, line: line(n.source_location) }; });
  return table(`definitions of ${a.name}`, rows, ids.length > 1 ? "Pass Class.method or file:name to pick one." : "");
}
function kind(id) {
  const n = nodes.get(id);
  if (isFile(n)) return "file";
  if (parentOf.has(id)) return "method";
  if (String(n.label).endsWith("()")) return "function";
  return (out.get(id) ?? []).some((e) => e.relation === "method") ? "class" : "symbol";
}

function opRefs(a) {
  const ids = new Set(resolve(a.name));
  if (!ids.size) return `No symbol or file named ${a.name}. Try op=find.`;
  const dir = a.direction === "out" ? "out" : "in";
  const want = a.relation && a.relation !== "all" ? new Set(String(a.relation).split(",")) : null;
  const rows = [];
  for (const id of ids) {
    for (const e of (dir === "in" ? inc : out).get(id) ?? []) {
      if (STRUCT.has(e.relation) || (want && !want.has(e.relation) && !(want.has("imports") && e.relation === "imports_from"))) continue;
      const other = dir === "in" ? e.source : e.target;
      for (const s of sites(e)) rows.push({ relation: e.relation, [dir === "in" ? "from" : "to"]: qual(other), file: s.file, line: s.line,
        confidence: e.confidence, _of: fileOf(other), _sym: isFile(nodes.get(other)) ? null : bare(nodes.get(other).label) });
    }
  }
  rows.sort((x, y) => (x.file + x.line).localeCompare(y.file + y.line));
  // imports of a file: one row per importing file (a file can import the same module on several lines), so the row
  // count is the number of importing files. Round 2 miss: proxy.ts imports context.ts on 3 lines and was counted 3 times.
  const IMPORTS = new Set(["imports", "imports_from", "re_exports"]);
  if (!RAW && [...ids].every((id) => isFile(nodes.get(id))) && rows.length && rows.every((r) => IMPORTS.has(r.relation))) {
    // in: the importing file; out: the file the imported module or symbol lives in (named imports listed in names)
    const byFile = new Map();
    for (const r of rows) {
      const f = dir === "in" ? r.from : r._of;
      if (!f) continue;
      const g = byFile.get(f) ?? byFile.set(f, { file: f, lines: new Set(), names: new Set() }).get(f);
      g.lines.add(r.line);
      if (r._sym) g.names.add(r._sym);
    }
    const grouped = [...byFile.values()].map((g) => ({ file: g.file, lines: [...g.lines].join(";"),
      ...(dir === "out" ? { names: [...g.names].join(";") } : {}) }));
    return table(`files ${dir === "in" ? "importing" : "imported by"} ${a.name}`, grouped,
      `One row per file (${grouped.length} files); lines = the import lines in that file.`);
  }
  for (const r of rows) { delete r._of; delete r._sym; }
  if (RAW) return table(`${dir === "in" ? "references to" : "references from"} ${a.name}`, rows, "One row per recorded site.");
  const per = {};
  for (const r of rows) per[r.relation] = (per[r.relation] ?? 0) + 1;
  return table(`${dir === "in" ? "references to" : "references from"} ${a.name}`, rows,
    `Sites per relation: ${Object.entries(per).map(([k, v]) => `${k}=${v}`).join(", ")}. One row per source line.`);
}

const IMPACT = new Set(["imports", "imports_from", "re_exports", "calls", "indirect_call", "references", "implements", "inherits", "dispatches_to", "invokes", "depends_on"]);
function fileOf(id) { return nodes.get(id)?.source_file; }
function opImpact(a) {
  const start = resolve(a.name);
  if (!start.length) return `No symbol or file named ${a.name}. Try op=find.`;
  const fileStart = start.every((id) => isFile(nodes.get(id)));
  // a file stands for itself and every symbol it contains
  const seeds = new Set(start);
  if (fileStart) for (const n of G.nodes) if (start.some((id) => nodes.get(id).source_file === n.source_file)) seeds.add(n.id);
  const rels = fileStart ? new Set(["imports", "imports_from", "re_exports"]) : IMPACT;
  const depth = new Map([...seeds].map((s) => [s, 0]));
  const walked = []; // raw: every edge followed, as recorded
  const q = [...seeds];
  const maxDepth = Math.min(Number(a.depth) || 20, 20);
  while (q.length) {
    const cur = q.shift();
    if (depth.get(cur) >= maxDepth) continue;
    const inEdges = (inc.get(cur) ?? []).filter((e) => rels.has(e.relation));
    for (const e of inEdges) walked.push({ from: qual(e.source), relation: e.relation, to: qual(e.target), file: e.source_file, line: line(e.source_location) });
    const next = inEdges.map((e) => e.source);
    if (fileStart && isFile(nodes.get(cur))) { /* importers of the file */ }
    for (const n of next) if (!depth.has(n)) { depth.set(n, depth.get(cur) + 1); q.push(n); }
    // reaching a symbol of a file means its file is affected too: continue from the file in file mode
    if (fileStart) for (const n of next) { const f = fileNodeOf.get(fileOf(n)); if (f && !depth.has(f)) { depth.set(f, depth.get(cur) + 1); q.push(f); } }
  }
  if (RAW) return table(`dependency edges reaching ${a.name}, transitively${fileStart ? " (through imports)" : " (calls, imports, implements, references)"}`,
    walked, "One row per edge followed (from depends on to).");
  const startFiles = new Set(start.map(fileOf));
  const byFile = new Map();
  for (const [id, d] of depth) {
    const f = fileOf(id);
    if (!f || (fileStart && startFiles.has(f)) || d === 0) continue;
    if (!byFile.has(f) || byFile.get(f) > d) byFile.set(f, d);
  }
  const rows = [...byFile].map(([file, d]) => ({ file, depth: d })).sort((x, y) => x.depth - y.depth || x.file.localeCompare(y.file));
  return table(`files affected by a change to ${a.name}${fileStart ? " (through imports)" : " (callers, importers, implementers, references)"}`,
    rows, "depth 1 = direct.");
}

function opPath(a) {
  const from = resolve(a.from), to = new Set(resolve(a.to));
  if (!from.length || !to.size) return `Unknown ${!from.length ? a.from : a.to}. Try op=find.`;
  const fileMode = from.every((id) => isFile(nodes.get(id)));
  const rels = fileMode ? new Set(["imports", "imports_from", "re_exports"]) : IMPACT;
  const prev = new Map(from.map((f) => [f, null]));
  const q = [...from];
  while (q.length) {
    const cur = q.shift();
    if (to.has(cur)) {
      const chain = [];
      for (let c = cur; c !== null; c = prev.get(c)) chain.unshift(qual(c));
      return `shortest path (${chain.length - 1} hops): ${chain.join(" > ")}`;
    }
    for (const e of out.get(cur) ?? []) if (rels.has(e.relation) && !prev.has(e.target)) { prev.set(e.target, cur); q.push(e.target); }
  }
  return `No path from ${a.from} to ${a.to}.`;
}

function opOutline(a) {
  const f = resolve(a.file).find((id) => isFile(nodes.get(id)));
  if (!f) return `No file named ${a.file}.`;
  const file = nodes.get(f).source_file;
  const rows = G.nodes.filter((n) => n.source_file === file && !isFile(n) && n.file_type === "code")
    .map((n) => ({ name: qual(n.id), kind: kind(n.id), line: line(n.source_location) }))
    .sort((x, y) => (x.line ?? 0) - (y.line ?? 0));
  return table(`symbols in ${file}`, rows, "Exported or not is not recorded; read the line to check.");
}

const TOOL = {
  name: "jdogo_code",
  description: `Code graph of this repository (definitions, calls, imports, implements, references). Answers are complete ${FORMAT === "json" ? "JSON arrays" : "tables"}. ` +
    "op=find {name}: where a symbol or file is defined. op=refs {name, direction: in|out, relation?: calls|imports|implements|references|all}: " +
    "every reference site, one row per site. " + (RAW ? "op=impact {name}: every dependency edge reaching a file or symbol, transitively. " : "op=impact {name}: every file affected by changing a file or symbol, transitively, with depth. ") +
    "op=path {from, to}: shortest chain of imports (files) or calls. op=outline {file}: symbols of a file with lines. " +
    "Names: file path or name, Class.method, file:name, or a bare name.",
  inputSchema: { type: "object", required: ["op"], properties: {
    op: { type: "string", enum: ["find", "refs", "impact", "path", "outline"] },
    name: { type: "string" }, file: { type: "string" }, from: { type: "string" }, to: { type: "string" },
    direction: { type: "string", enum: ["in", "out"] }, relation: { type: "string" }, depth: { type: "integer" } } },
};
const OPS = { find: opFind, refs: opRefs, impact: opImpact, path: opPath, outline: opOutline };

// Phase B2 switches (defaults = the frozen MVP: one tool, the description above):
//   JDOGO_CODE_TOOLS=1|5        one tool with op=…, or five tools (code_find, code_refs, code_impact, code_path, code_outline)
//   JDOGO_CODE_DESC=short|long  minimal one-line descriptions, or long ones with usage guidance and examples
const NTOOLS = process.env.JDOGO_CODE_TOOLS === "5" ? 5 : 1;
const DESC = process.env.JDOGO_CODE_DESC; // undefined = frozen description
const P = { name: { type: "string" }, file: { type: "string" }, from: { type: "string" }, to: { type: "string" },
  direction: { type: "string", enum: ["in", "out"] }, relation: { type: "string" }, depth: { type: "integer" } };
const NAMES = "Names: a file path or file name, Class.method, file:name, or a bare symbol name.";
const OPDOC = {
  find: { args: ["name"], short: "Where a symbol or file is defined.",
    long: "Find where a symbol or file is defined: one row per definition with kind, file and line. Use it first when you only " +
      "know a name; if several match, pass Class.method or file:name. Example: {name: \"FormatCodecRegistry.get\"}." },
  refs: { args: ["name", "direction", "relation"], short: "Every reference site of a symbol or file.",
    long: "Every reference to (direction=in, default) or from (direction=out) a symbol or file: calls, imports, implements, " +
      "references, one row per source line, with exact counts per relation. For a file, imports come grouped one row per " +
      "importing file. Use it instead of grep for callers, call sites, importers and implementers: the list is complete. " +
      "relation filters: calls | imports | implements | references | all. Example: {name: \"countTokens\", relation: \"calls\"}." },
  impact: { args: ["name", "depth"], short: "Files affected by changing a symbol or file.",
    long: "Every file affected by changing a file or symbol, through the full transitive closure of importers, callers, " +
      "implementers and references, folded to files with the depth of each (1 = direct). Use it for blast radius and " +
      "\"what breaks if\" questions. depth limits the walk (default 20). Example: {name: \"src/tokens.ts\"}." },
  path: { args: ["from", "to"], short: "Shortest dependency chain between two files or symbols.",
    long: "The shortest chain of imports (between files) or calls (between symbols) from one to the other, as A > B > C. " +
      "Use it for \"how does X reach Y\" questions. Example: {from: \"src/cli.ts\", to: \"src/aggregate.ts\"}." },
  outline: { args: ["file"], short: "Symbols defined in a file, with lines.",
    long: "Every class, function and method defined in a file, with kind and line, in source order. Use it to see what a " +
      "file declares without reading it. Export status is not recorded. Example: {file: \"src/table.ts\"}." },
};
const LEAD_LONG = "Code graph of this repository, built from the source by a static extractor. Answers are complete tables " +
  "with an exact row count, so you can count and list without reading files; read a file only to confirm a detail. ";
function tools() {
  if (NTOOLS === 1 && !DESC) return [TOOL];
  if (NTOOLS === 1) {
    const description = DESC === "short"
      ? "Code graph queries. op: find | refs | impact | path | outline."
      : LEAD_LONG + Object.entries(OPDOC).map(([k, d]) => `op=${k} {${d.args.join(", ")}}: ${d.long}`).join(" ") + " " + NAMES;
    return [{ name: "jdogo_code", description, inputSchema: TOOL.inputSchema }];
  }
  return Object.entries(OPDOC).map(([k, d]) => ({ name: `code_${k}`,
    description: DESC === "short" ? d.short : (DESC === "long" ? LEAD_LONG + d.long + " " + NAMES : d.short),
    inputSchema: { type: "object", required: [d.args[0]], properties: Object.fromEntries(d.args.map((x) => [x, P[x]])) } }));
}
function dispatch(name, args) {
  if (name.startsWith("code_")) return { fn: OPS[name.slice(5)], args: { ...args, op: name.slice(5) } };
  return { fn: OPS[args.op], args };
}

// ------------------------------------------------------------------ MCP stdio
const send = (o) => process.stdout.write(JSON.stringify(o) + "\n");
createInterface({ input: process.stdin }).on("line", (l) => {
  if (!l.trim()) return;
  let m;
  try { m = JSON.parse(l); } catch { return; }
  if (m.id === undefined) return;
  if (m.method === "initialize") return send({ jsonrpc: "2.0", id: m.id, result: { protocolVersion: m.params?.protocolVersion ?? "2025-06-18",
    capabilities: { tools: {} }, serverInfo: { name: "jdogo-code", version: "0.0.2-mvp" } } });
  if (m.method === "tools/list") return send({ jsonrpc: "2.0", id: m.id, result: { tools: tools() } });
  if (m.method === "tools/call") {
    const { fn, args } = dispatch(m.params?.name ?? "", m.params?.arguments ?? {});
    let text, isError = false;
    try { text = fn ? fn(args) : `Unknown op ${args.op}. Use one of ${Object.keys(OPS).join(", ")}.`; isError = !fn; }
    catch (e) { text = `Error: ${e.message}`; isError = true; }
    return send({ jsonrpc: "2.0", id: m.id, result: { content: [{ type: "text", text }], isError } });
  }
  send({ jsonrpc: "2.0", id: m.id, result: {} });
});
