// An MCP stdio proxy for the CLI runs: it starts the real server (or the JDogo proxy in front of it), passes every
// message through, and for the "minjson" and "toon" arms rewrites tool results the same way the JDogo proxy does
// (format_helper.mjs: same detection, same minimum size, a rewrite only when it has fewer o200k tokens, TOON decoded
// back to the same value). In every arm it logs each tool result exactly as the client receives it, so the CLIs are
// measured alike.
//
//   node format_proxy.mjs --arm direct|minjson|toon --log <file.jsonl> -- <server command...>
//   env: PROXY_DIST, TOON_MODULE, TOKENIZER_DIR (as for agent.py)
import { spawn } from "node:child_process";
import fs from "node:fs";
import { createRequire } from "node:module";
import readline from "node:readline";
import { pathToFileURL } from "node:url";

const require = createRequire(import.meta.url);
const argv = process.argv.slice(2);
const sep = argv.indexOf("--");
const opt = {};
for (let i = 0; i < sep; i += 2) opt[argv[i].replace(/^--/, "")] = argv[i + 1];
const arm = opt.arm || "direct";
const log = opt.log;
const [cmd, ...args] = argv.slice(sep + 1);

const D = process.env.PROXY_DIST;
const { candidate, candidateOrPart, lineNote, DEFAULT_MIN_CHARS } = require(D + "/proxy.js");
const { portable, sameValue } = require(D + "/json.js");
const { Tiktoken } = require(process.env.TOKENIZER_DIR + "/lite.cjs");
const enc = new Tiktoken(require(process.env.TOKENIZER_DIR + "/o200k_base.cjs"));
const tokens = (s) => enc.encode(s, "all").length;
const toon = arm === "toon" ? await import(pathToFileURL(process.env.TOON_MODULE).href) : null;
const TOON_NOTE = "The following data is formatted in TOON format.";
const MIN_CHARS = DEFAULT_MIN_CHARS ?? 400;

function minify(j) {
  if (j === null) return "null";
  if (typeof j === "boolean") return String(j);
  if (typeof j === "string") return JSON.stringify(j);
  if (Array.isArray(j)) return "[" + j.map(minify).join(",") + "]";
  if (j.kind === "number") return j.text;
  return "{" + j.members.map(([k, v]) => JSON.stringify(k) + ":" + minify(v)).join(",") + "}";
}
function plain(v) {
  if (typeof v === "bigint") throw new Error("bigint");
  if (Array.isArray(v)) return v.map(plain);
  if (v && typeof v === "object") return Object.fromEntries(Object.entries(v).map(([k, x]) => [k, plain(x)]));
  return v;
}
function convert(text) {
  try {
    const c = text.length >= MIN_CHARS ? (candidateOrPart ?? candidate)(text) : undefined;
    if (!c) return [text, false];
    let body;
    if (arm === "minjson") body = minify(c.json);
    else if (arm === "toon") {
      const v = portable(c.json);
      if (v === undefined) return [text, false];
      const pv = plain(v);
      const t = toon.encode(pv);
      if (sameValue(pv, toon.decode(t))) body = TOON_NOTE + "\n" + t;
    }
    if (body === undefined) return [text, false];
    const next = c.kept + body + (c.tail ? "\n" + c.tail : "");
    return tokens(next) < tokens(text) ? [next, true] : [text, false];
  } catch {
    return [text, false];
  }
}

// The proxy's size limit (spec 2.4 rule 3.12) for the other formats, so every arm is cut the same way: with
// MAX_RESULT_CHARS set, a result that is longer is cut to its first rows, under the proxy's own sentence.
const LIMIT = Number(process.env.MAX_RESULT_CHARS || 0);
function cut(original, sent) {
  try {
    if (!LIMIT || sent.length <= LIMIT) return undefined;
    const c = (candidateOrPart ?? candidate)(original);
    if (!c || !Array.isArray(c.json)) return undefined;
    const n = c.json.length;
    const pv = arm === "minjson" ? null : plain(portable(c.json));
    const build = (k) => {
      const said = c.source === "part"
        ? `The first ${k} of ${n} rows of one part of a larger result (cut to fit a size limit; the other rows of this part, and the rows before or after it, are not in this table)`
        : `The first ${k} of ${n} rows (the result was cut to fit a size limit; rows ${k + 1} to ${n} are not in this table: ask the tool for a smaller part to read them${c.source === undefined && lineNote ? lineNote(original, k) : ""})`;
      const body = arm === "minjson" ? "[" + c.json.slice(0, k).map(minify).join(",") + "]"
        : arm === "toon" ? TOON_NOTE + "\n" + toon.encode(pv.slice(0, k))
        : JSON.stringify(pv.slice(0, k), null, 2);
      return c.kept + said + ":\n" + body;
    };
    let lo = 2, hi = n - 1, best;
    while (lo <= hi) {
      const mid = (lo + hi) >> 1;
      const t = build(mid);
      if (t.length <= LIMIT) { best = t; lo = mid + 1; } else hi = mid - 1;
    }
    return best;
  } catch {
    return undefined;
  }
}

// The same advice the JDogo proxy's session note gives (spec 2.4 rule 5.1), for the other converted formats, so no
// arm is told more about sizes than another.
const initIds = new Set();
const SIZE_NOTE = "Results of this server's tools may arrive as " + (arm === "toon" ? "TOON" : "minified JSON")
  + ": the same data as the JSON, written shorter. A result is several times shorter than the same data as JSON, so a file that "
  + "looks large by its size or its first lines often fits in one result: ask for the whole result first, and for parts only when "
  + "the whole is refused.";

const pending = new Map(); // id -> {tool, args}
const child = spawn(cmd, args, { stdio: ["pipe", "pipe", "inherit"], env: process.env });
child.on("exit", (code) => process.exit(code ?? 0));
process.stdin.on("end", () => child.stdin.end());

readline.createInterface({ input: process.stdin }).on("line", (line) => {
  try {
    const m = JSON.parse(line);
    if (m.method === "initialize" && m.id !== undefined) initIds.add(JSON.stringify(m.id));
    if (m.method === "tools/call" && m.id !== undefined) pending.set(JSON.stringify(m.id), { tool: m.params?.name, args: m.params?.arguments });
  } catch { /* passed on as it is */ }
  child.stdin.write(line + "\n");
});

readline.createInterface({ input: child.stdout }).on("line", (line) => {
  let out = line;
  try {
    const m = JSON.parse(line);
    const key = m.id !== undefined && !m.method ? JSON.stringify(m.id) : null;
    if (key && initIds.delete(key) && (arm === "minjson" || arm === "toon") && m.result && typeof m.result === "object") {
      const had = typeof m.result.instructions === "string" && m.result.instructions ? m.result.instructions + "\n\n" : "";
      m.result.instructions = had + SIZE_NOTE;
      out = JSON.stringify(m);
    }
    const call = key && pending.get(key);
    if (call) {
      pending.delete(key);
      const content = m.result?.content;
      let rewritten = false;
      const copies = new Map(); // original text -> rewritten text
      let changed = false;
      if (Array.isArray(content)) {
        for (const b of content) {
          if (b?.type !== "text" || typeof b.text !== "string") continue;
          if (arm === "minjson" || arm === "toon") {
            const [t, rw] = convert(b.text);
            if (rw) { copies.set(b.text, t); b.text = t; rewritten = true; }
          }
          if (!b._meta?.jdogo) { // the JDogo proxy cuts its own results
            const original = [...copies].find(([, v]) => v === b.text)?.[0] ?? b.text;
            const t = cut(original, b.text);
            if (t !== undefined) { copies.set(original, t); b.text = t; rewritten = true; changed = true; }
          }
          if (b._meta?.jdogo) rewritten = true;
        }
        // A server may send a block's text again as a string member of structuredContent (the filesystem server:
        // {"content": text}), and Claude Code shows the model that copy only. The copy gets the new text too, as the
        // JDogo proxy does (spec 2.4 rule 3.9), so every format reaches the model.
        const sc = m.result.structuredContent;
        if (copies.size && sc && typeof sc === "object" && !Array.isArray(sc)) {
          for (const k of Object.keys(sc)) if (typeof sc[k] === "string" && copies.has(sc[k])) sc[k] = copies.get(sc[k]);
        }
        if (arm === "minjson" || arm === "toon" || changed) out = JSON.stringify(m);
        const text = content.filter((b) => b?.type === "text").map((b) => b.text).join("\n");
        // seen: what a client that prefers structuredContent shows the model
        const seen = sc && typeof sc === "object" ? JSON.stringify(sc) : text;
        if (log) fs.appendFileSync(log, JSON.stringify({ tool: call.tool, args: call.args, isError: !!m.result?.isError,
          rewritten, tokens: tokens(text), seenTokens: tokens(seen), text }) + "\n");
      } else if (log) {
        fs.appendFileSync(log, JSON.stringify({ tool: call.tool, args: call.args, error: m.error?.message ?? "no content" }) + "\n");
      }
    }
  } catch { /* passed on as it is */ }
  process.stdout.write(out + "\n");
});
