// The "minjson" and "toon" arms of the agent tasks: the same treatment the JDogo proxy gives a tool result,
// with another format. One JSON line in ({arm, text}), one out ({text, rewritten}).
//
// Same as the proxy, for fairness: blocks of at least the proxy's minimum (DEFAULT_MIN_CHARS); the same detection of what a block holds
// (JSON, a Python literal, or up to three lines then JSON: the proxy's own candidate()); the kept lines stay in
// front; a block is rewritten only when the result has fewer o200k tokens than the original; and a TOON rewrite
// must decode back to the same value, or the block passes unchanged.
//
//   node format_helper.mjs <proxy dist dir> <@toon-format/toon module path> <tokenizer vendor dir>
import { createRequire } from "node:module";
import readline from "node:readline";
import { pathToFileURL } from "node:url";

const require = createRequire(import.meta.url);
const [proxyDist, toonPath, vend] = process.argv.slice(2);
const { candidate, candidateOrPart, DEFAULT_MIN_CHARS } = require(proxyDist + "/proxy.js");
const MIN_CHARS = DEFAULT_MIN_CHARS ?? 400; // the proxy build's own default
const { portable, sameValue } = require(proxyDist + "/json.js");
const toon = await import(pathToFileURL(toonPath).href);
const { Tiktoken } = require(vend + "/lite.cjs");
const enc = new Tiktoken(require(vend + "/o200k_base.cjs"));
const tokens = (s) => enc.encode(s, "all").length;

// The note the December benchmark gave TOON data, as TOON's own docs suggest
const TOON_NOTE = "The following data is formatted in TOON format.";

/** The proxy's exact JSON tree as compact JSON: numbers keep their spelling, keys their order. */
function minify(j) {
  if (j === null) return "null";
  if (typeof j === "boolean") return String(j);
  if (typeof j === "string") return JSON.stringify(j);
  if (Array.isArray(j)) return "[" + j.map(minify).join(",") + "]";
  if (j.kind === "number") return j.text;
  return "{" + j.members.map(([k, v]) => JSON.stringify(k) + ":" + minify(v)).join(",") + "}";
}

class NoPlain extends Error {}
/** Plain JavaScript values for TOON; an integer beyond 2^53 has no exact JavaScript number, so the block stays. */
function plain(v) {
  if (typeof v === "bigint") throw new NoPlain();
  if (Array.isArray(v)) return v.map(plain);
  if (v && typeof v === "object") {
    const o = {};
    for (const [k, x] of Object.entries(v)) o[k] = plain(x);
    return o;
  }
  return v;
}

readline.createInterface({ input: process.stdin }).on("line", (line) => {
  const { arm, text } = JSON.parse(line);
  let out = text;
  let rewritten = false;
  try {
    const c = text.length >= MIN_CHARS ? (candidateOrPart ?? candidate)(text) : undefined;
    if (c) {
      let body;
      if (arm === "minjson") {
        body = minify(c.json);
      } else if (arm === "toon") {
        const v = portable(c.json);
        if (v !== undefined) {
          const pv = plain(v);
          const t = toon.encode(pv);
          if (sameValue(pv, toon.decode(t))) body = TOON_NOTE + "\n" + t;
        }
      }
      if (body !== undefined) {
        const next = c.kept + body + (c.tail ? "\n" + c.tail : "");
        if (tokens(next) < tokens(text)) {
          out = next;
          rewritten = true;
        }
      }
    }
  } catch {
    // anything the conversion cannot hold exactly passes unchanged, as in the proxy
  }
  process.stdout.write(JSON.stringify({ text: out, rewritten }) + "\n");
});
