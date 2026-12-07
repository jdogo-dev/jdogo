// Model-free measurements for the scenarios: for each dataset, the o200k tokens of the same rows as pretty JSON (what
// most MCP servers send), minified JSON, TOON 4.4.0 with its note, and JDogo as @jdogo/mcp-proxy sends it (instruction
// line included); and how many rows of it fit in a token budget in each format.
//
//   node scenario_sizes.mjs <proxy dist> <toon module> <out.json> <dir> [<dir>...]
import { createRequire } from "node:module"; import fs from "node:fs"; import path from "node:path"; import { pathToFileURL } from "node:url";
const require = createRequire(import.meta.url);
const [D, toonPath, outFile, ...dirs] = process.argv.slice(2);
const P = require(D + "/proxy.js"); const { countTokens } = require(D + "/tokens.js");
const toon = await import(pathToFileURL(toonPath).href);
const BUDGETS = [2000, 4000, 8000, 16000, 25000, 32000, 64000, 128000]; // 25,000 is Claude Code's limit for one MCP result

function texts(v) {
  const json = JSON.stringify(v, null, 2);
  const st = new P.ProxyState(P.defaultConfig({ minChars: 0 }));
  P.trackClientLine(st, JSON.stringify({ jsonrpc: "2.0", id: 1, method: "tools/call", params: { name: "x" } }));
  const out = JSON.parse(P.rewriteServerLine(st, JSON.stringify({ jsonrpc: "2.0", id: 1, result: { content: [{ type: "text", text: json }] } })));
  return { json, minjson: JSON.stringify(v), toon: "The following data is formatted in TOON format.\n" + toon.encode(v), jdogo: out.result.content[0].text };
}
const count = (v) => Object.fromEntries(Object.entries(texts(v)).map(([k, t]) => [k, countTokens(t)]));

/** The most leading rows whose text in that format stays within the budget. */
function fit(rows, format, budget) {
  let lo = 0, hi = rows.length;
  while (lo < hi) {
    const mid = (lo + hi + 1) >> 1;
    if (countTokens(texts(rows.slice(0, mid))[format]) <= budget) lo = mid; else hi = mid - 1;
  }
  return lo;
}

const datasets = [];
for (const dir of dirs) {
  for (const f of fs.readdirSync(dir).filter((x) => x.endsWith(".json")).sort()) {
    const v = JSON.parse(fs.readFileSync(path.join(dir, f), "utf8"));
    if (!Array.isArray(v)) continue;
    const d = { name: f.replace(/\.json$/, ""), source: path.basename(dir), rows: v.length, tokens: count(v) };
    datasets.push(d);
    process.stderr.write(`${d.name} ${JSON.stringify(d.tokens)}\n`);
  }
}
// budgets on the largest file of each shape, so every budget can be filled
const budget = [];
for (const name of (process.env.BUDGET_FILES || "").split(",").filter(Boolean)) {
  const dir = dirs.find((x) => fs.existsSync(path.join(x, name + ".json")));
  const rows = JSON.parse(fs.readFileSync(path.join(dir, name + ".json"), "utf8"));
  for (const b of BUDGETS) {
    const r = { dataset: name, available: rows.length, budget: b, rows: {} };
    for (const fmt of ["json", "minjson", "toon", "jdogo"]) r.rows[fmt] = fit(rows, fmt, b);
    budget.push(r);
    process.stderr.write(`${name} ${b} ${JSON.stringify(r.rows)}\n`);
  }
}
fs.writeFileSync(outFile, JSON.stringify({ tokenizer: "o200k_base", toon: "4.4.0", note: "JDogo as @jdogo/mcp-proxy sends it, instruction line included; TOON with its one-line note", datasets, budget }, null, 1) + "\n");
