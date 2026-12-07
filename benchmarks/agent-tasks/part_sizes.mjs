// Parts of an array (spec 2.4 rule 3.10), no model involved: the o200k tokens of what a client receives when a server
// cuts a JSON file by lines (the filesystem server's head and tail) or by characters (the fetch server's 5,000-character
// pages), as the server sends it and after each format's rewrite. Before rule 3.10 no format rewrote these.
//
//   node part_sizes.mjs <proxy dist> <toon module> <tokenizer dir> <data dir> <out.json>
import { spawnSync } from "node:child_process"; import { createRequire } from "node:module"; import fs from "node:fs"; import path from "node:path";
const require = createRequire(import.meta.url);
const [D, toonPath, vend, data, outFile] = process.argv.slice(2);
const P = require(D + "/proxy.js"); const { countTokens } = require(D + "/tokens.js");
const here = path.dirname(new URL(import.meta.url).pathname);

function jdogo(text) {
  const st = new P.ProxyState(P.defaultConfig());
  P.trackClientLine(st, JSON.stringify({ jsonrpc: "2.0", id: 1, method: "tools/call", params: { name: "x" } }));
  return JSON.parse(P.rewriteServerLine(st, JSON.stringify({ jsonrpc: "2.0", id: 1, result: { content: [{ type: "text", text }] } }))).result.content[0].text;
}
function others(texts) { // minified JSON and TOON through the harness's own helper
  const input = texts.flatMap((text) => ["minjson", "toon"].map((arm) => JSON.stringify({ arm, text }))).join("\n") + "\n";
  const r = spawnSync("node", [path.join(here, "format_helper.mjs"), D, toonPath, vend], { input, encoding: "utf8", maxBuffer: 1 << 30 });
  const lines = r.stdout.trim().split("\n").map((l) => JSON.parse(l).text);
  return texts.map((_, i) => ({ minjson: lines[2 * i], toon: lines[2 * i + 1] }));
}

const cases = [];
const file = (f) => fs.readFileSync(path.join(data, f), "utf8");
for (const [f, n] of [["scn/shipments_1500.json", 2000], ["scn/shipments_600.json", 2000], ["scn/tickets_300.json", 2000], ["scn/tickets_150.json", 2000]]) {
  const lines = file(f).split("\n");
  cases.push({ name: `${f}: tail ${n} lines`, how: "lines", texts: [lines.slice(-n).join("\n")] });
  cases.push({ name: `${f}: head ${n} lines`, how: "lines", texts: [lines.slice(0, n).join("\n")] });
}
for (const f of ["orders.json", "events.json", "audit.json", "profiles.json", "sensor.json"]) {
  const t = file(f), pages = [];
  for (let i = 0; i < t.length; i += 5000) {
    const more = i + 5000 < t.length;
    pages.push((i === 0 ? "Content type application/json cannot be simplified to markdown, but here is the raw content:\n" : "")
      + `Contents of http://127.0.0.1/${f}:\n` + t.slice(i, i + 5000)
      + (more ? `\n\n<error>Content truncated. Call the fetch tool with a start_index of ${i + 5000} to get more content.</error>` : ""));
  }
  cases.push({ name: `${f}: all ${pages.length} pages of 5,000 characters`, how: "characters", texts: pages });
}
const out = [];
for (const c of cases) {
  const o = others(c.texts);
  const sum = (xs) => xs.reduce((a, x) => a + countTokens(x), 0);
  const j = c.texts.map(jdogo);
  const row = { case: c.name, cut_by: c.how, pieces: c.texts.length, tokens: { json: sum(c.texts), minjson: sum(o.map((x) => x.minjson)), toon: sum(o.map((x) => x.toon)), jdogo: sum(j) },
    rewritten: { minjson: o.filter((x, i) => x.minjson !== c.texts[i]).length, toon: o.filter((x, i) => x.toon !== c.texts[i]).length, jdogo: j.filter((x, i) => x !== c.texts[i]).length } };
  out.push(row);
  console.log(`${row.case.padEnd(52)} json ${row.tokens.json}  min ${row.tokens.minjson}  toon ${row.tokens.toon}  jdogo ${row.tokens.jdogo}  rewritten ${JSON.stringify(row.rewritten)}`);
}
fs.writeFileSync(outFile, JSON.stringify(out, null, 1) + "\n");
