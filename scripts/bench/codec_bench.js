// TypeScript side of scripts/bench_codecs.py (uses the built sdk/typescript/dist). Every SDK's bench program
// does the same: read the 206 shared values, check its compact output against the shared bytes, then time one
// pass over all values per operation (compact encode, decode, readable encode, and JSON.stringify / JSON.parse
// as the baseline): the median of 11 batches of at least 200 ms after 1 s of warm-up, in nanoseconds per pass.
//   node codec_bench.js <conformance_encode_vectors.json> <out.json>
// JSON.parse rounds integers past 2^53, so the values that need them (js_exact false) are not compared.
const fs = require("fs");
const path = require("path");
const sdk = require(path.join(__dirname, "..", "..", "sdk", "typescript", "dist", "index.js"));
const doc = sdk.docEncode ? { encode: sdk.docEncode, decode: sdk.docDecode } : require(path.join(__dirname, "..", "..", "sdk", "typescript", "dist", "doc.js"));
const readable = (v) => sdk.encode(v, { mode: "readable" });

const [inFile, outFile] = process.argv.slice(2);
const vectors = JSON.parse(fs.readFileSync(inFile, "utf8"));
const values = vectors.map((v) => v.data);
const compact = vectors.map((v) => v.compact);
const json = values.map((v) => JSON.stringify(v));
let sink;
const now = () => Number(process.hrtime.bigint());

function median(op) {
  for (const end = now() + 1e9; now() < end; ) op();
  const one = now();
  op();
  const per = Math.max(1, Math.floor(2e8 / Math.max(1, now() - one)));
  const b = [];
  for (let k = 0; k < 11; k++) {
    const s = now();
    for (let i = 0; i < per; i++) op();
    b.push((now() - s) / per);
  }
  return b.sort((x, y) => x - y)[5];
}

const mismatches = vectors.filter((v) => v.js_exact && doc.encode(v.data) !== v.compact).length;
const ns = {
  encode: median(() => { for (const v of values) sink = doc.encode(v); }),
  decode: median(() => { for (const c of compact) sink = doc.decode(c); }),
  readable: median(() => { for (const v of values) sink = readable(v); }),
  json_encode: median(() => { for (const v of values) sink = JSON.stringify(v); }),
  json_decode: median(() => { for (const t of json) sink = JSON.parse(t); }),
};
fs.writeFileSync(outFile, JSON.stringify({ sdk: "ts", values: values.length, mismatches, ns }));
