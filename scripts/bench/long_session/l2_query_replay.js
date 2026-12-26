// Usage: node l2_query_replay.js <vendor dir> <run dirs root> [new build dir name]
// Replays every jdogo_ctx query from the long-session run dirs through the old and new pinned builds.
const fs = require("fs"), path = require("path");
const V = process.argv[2], ROOT = process.argv[3];
const oldQ = require(path.join(V, "jdogo-v431fix-078baab/mcp-proxy/dist/context.js")).queryRows;
const newQ = require(path.join(V, (process.argv[4] || "jdogo-v431fix-query-1fe4ffb") + "/mcp-proxy/dist/context.js")).queryRows;
const strip = (t) => t; // compare whole answers
let same = 0, diff = 0, nowOk = 0, stillErr = 0, noVersion = 0; const ex = { diff: [], nowOk: [], stillErr: [] };
for (const d of fs.readdirSync(ROOT)) {
  const log = path.join(ROOT, d, "tool_log.jsonl"), store = path.join(ROOT, d, "jdogo-context");
  if (!fs.existsSync(log) || !fs.existsSync(store)) continue;
  const handles = {};
  for (const f of fs.readdirSync(store)) { try { const x = JSON.parse(fs.readFileSync(path.join(store, f))); if (x.handle) handles[x.handle] = x; } catch {} }
  for (const line of fs.readFileSync(log, "utf8").split("\n")) {
    if (!line) continue; let r; try { r = JSON.parse(line); } catch { continue; }
    if (r.tool !== "jdogo_ctx" || !r.args || r.args.op !== "query" || typeof r.args.expr !== "string") continue;
    const h = handles[r.args.handle]; if (!h) { noVersion++; continue; }
    let ver = null; const m = /"version":(\d+)/.exec(r.text || "") || /\(v(\d+)\)/.exec(r.text || "");
    if (m) ver = Number(m[1]);
    const entry = (h.versions || []).find(([v]) => v === ver);
    if (!entry) { noVersion++; continue; }
    const rows = entry[1].rows;
    const ctx = { handle: h.handle, version: ver, tool: h.tool };
    const a = oldQ(ctx, rows, r.args), b = newQ(ctx, rows, r.args);
    if (!a.isError) {
      if (a.text === b.text) same++; else { diff++; if (ex.diff.length < 5) ex.diff.push([r.args.expr, a.text.slice(0, 200), b.text.slice(0, 200)]); }
    } else if (!b.isError) { nowOk++; if (ex.nowOk.length < 20) { const p = JSON.parse(b.text); ex.nowOk.push([r.args.expr, p.listing ? { matched: p.matched_rows, verified: p.verified } : p.value]); } }
    else { stillErr++; if (ex.stillErr.length < 12) ex.stillErr.push([r.args.expr, b.text.slice(0, 140)]); }
  }
}
console.log(JSON.stringify({ same, diff, nowOk, stillErr, noVersion }, null, 0));
for (const k of Object.keys(ex)) for (const e of ex[k]) console.log(k, JSON.stringify(e));
