// The four forms of one JSON file as a chat message would carry them (chat_bench.py): prints {json, minjson, toon, jdogo}.
//
//   node chat_formats.mjs <proxy dist dir> <@toon-format/toon module path> <file.json>
//
// json: the file as it is (indented). minjson: no spaces. toon: TOON with its one-line note. jdogo: exactly what
// @jdogo/mcp-proxy sends for this text, the instruction sentence and readable JDogo.
import { createRequire } from "node:module";
import fs from "node:fs";
import { pathToFileURL } from "node:url";

const require = createRequire(import.meta.url);
const [dist, toonPath, file] = process.argv.slice(2);
const P = require(dist + "/proxy.js");
const toon = await import(pathToFileURL(toonPath).href);
const text = fs.readFileSync(file, "utf8");
const value = JSON.parse(text);

const st = new P.ProxyState(P.defaultConfig({ minChars: 0 }), () => 0);
P.trackClientMessage(st, Buffer.from(JSON.stringify({ jsonrpc: "2.0", id: 1, method: "tools/call", params: { name: "read", arguments: {} } }) + "\n"));
const sent = JSON.parse(Buffer.from(P.rewriteServerMessage(st, Buffer.from(JSON.stringify({ jsonrpc: "2.0", id: 1, result: { content: [{ type: "text", text }] } }) + "\n"))).toString());
const block = sent.result.content[0];
if (!block._meta?.jdogo) throw new Error("the proxy did not convert " + file);

process.stdout.write(JSON.stringify({ json: text.trimEnd(), minjson: JSON.stringify(value),
  toon: "The following data is formatted in TOON format.\n" + toon.encode(value), jdogo: block.text }));
