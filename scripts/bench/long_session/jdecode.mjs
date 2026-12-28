// Decodes JDogo text with the jdogo package the pinned proxy build uses. One JSON string per stdin line in,
// one JSON line out: {"ok":value} or {"err":message}.
import { createInterface } from "node:readline";
const dir = process.env.JDOGO_PKG;
const { decode } = await import(dir + "/dist/index.js");
const rl = createInterface({ input: process.stdin });
for await (const line of rl) {
  try { process.stdout.write(JSON.stringify({ ok: decode(JSON.parse(line)) }) + "\n"); }
  catch (e) { process.stdout.write(JSON.stringify({ err: String(e.message || e) }) + "\n"); }
}
