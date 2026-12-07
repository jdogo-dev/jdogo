// Tokens (o200k) of each dataset as pretty JSON, minified JSON, TOON 4.4.0 (with its note) and JDogo through the proxy.
import { createRequire } from "node:module"; import fs from "node:fs"; import path from "node:path"; import { pathToFileURL } from "node:url";
const require = createRequire(import.meta.url);
const [D, toonPath, dir] = process.argv.slice(2);
const P = require(D + "/proxy.js"); const { countTokens } = require(D + "/tokens.js");
const toon = await import(pathToFileURL(toonPath).href);
const rows = [];
for (const f of fs.readdirSync(dir).sort()) {
  const v = JSON.parse(fs.readFileSync(path.join(dir, f), "utf8"));
  const pretty = JSON.stringify(v, null, 2), mini = JSON.stringify(v);
  let t = null; try { const e = toon.encode(v); t = "The following data is formatted in TOON format.\n" + e; } catch {}
  const st = new P.ProxyState(P.defaultConfig());
  P.trackClientLine(st, JSON.stringify({ jsonrpc: "2.0", id: 1, method: "tools/call", params: { name: "x" } }));
  const out = JSON.parse(P.rewriteServerLine(st, JSON.stringify({ jsonrpc: "2.0", id: 1, result: { content: [{ type: "text", text: pretty }] } })));
  const j = out.result.content[0].text;
  rows.push({ f, n: Array.isArray(v) ? v.length : null, pretty: countTokens(pretty), mini: countTokens(mini), toon: t ? countTokens(t) : null, jdogo: countTokens(j), rewritten: j !== pretty });
}
console.log(JSON.stringify(rows));
