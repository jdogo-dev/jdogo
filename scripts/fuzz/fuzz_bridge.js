// TypeScript-SDK side of scripts/fuzz_codecs.py (uses the built sdk/typescript/dist).
//   node fuzz_bridge.js encode in.json out.json   in: JSON array of JSON texts; out: [{ok, text | error}]
//   (timeencode: the same, with spec 2.2 time columns turned on)
//   node fuzz_bridge.js decode in.json out.json   in: JSON array of encodings (or null); out: [{ok, json | error}]
//   streamwrite (in: {columns, rows} texts) and streamread (in: tables) are used by scripts/fuzz_streams.py
// BigInt values from the decoder are written back as plain JSON numbers.
const fs = require("fs");
const path = require("path");
// The fuzzers test the codec byte for byte, so they reach its internal modules directly.
const dist = path.join(__dirname, "..", "..", "sdk", "typescript", "dist");
const { encode: docEncode, decode: docDecode, DocStreamReader, DocStreamWriter } = require(path.join(dist, "doc.js"));
const { typedEncode, typedDecode } = require(path.join(dist, "typed.js"));
const { encode: stringify, decode: parse } = require(path.join(dist, "index.js")); // the public encode / decode
const { context: cx } = require(path.join(dist, "api", "experimental.js"));

const [mode, inFile, outFile] = process.argv.slice(2);
const input = JSON.parse(fs.readFileSync(inFile, "utf8"));
const MARK = "__jdogo_bigint__:";

function toJson(v) {
  const s = JSON.stringify(v, (k, x) => (typeof x === "bigint" ? MARK + x.toString() : x));
  return s.replace(new RegExp(`"${MARK}(-?\\d+)"`, "g"), "$1");
}

const out = input.map((item) => {
  const t0 = process.hrtime.bigint();
  let r;
  try {
    if (mode === "encode") r = { ok: true, text: docEncode(JSON.parse(item)) };
    else if (mode === "timeencode") r = { ok: true, text: docEncode(JSON.parse(item), { timeDeltas: true }) };
    else if (mode === "reencode") {
      // decode this SDK's own document, then encode the decoded value again: must give the same bytes
      if (item === null) throw new Error("no input");
      r = { ok: true, text: docEncode(docDecode(item)) };
    }
    else if (mode === "typedencode") r = { ok: true, text: typedEncode(JSON.parse(item)) };
    else if (mode === "typeddecode") {
      if (item === null) throw new Error("no input");
      r = { ok: true, json: toJson(typedDecode(item)) };
    } else if (mode === "legacyencode") r = { ok: true, text: stringify(JSON.parse(item)) };
    else if (mode === "legacydecode") {
      if (item === null) throw new Error("no input");
      r = { ok: true, json: toJson(parse(item)) };
    } else if (mode === "streamwrite") {
      const spec = JSON.parse(item);
      const w = new DocStreamWriter();
      let text = w.header(spec.columns);
      for (const row of spec.rows) text += w.row(row);
      r = { ok: true, text };
    } else if (mode === "streamread") {
      if (item === null) throw new Error("no input");
      // Fed in pieces of 1-40 characters, cut anywhere (inside quotes, between \r and \n).
      const reader = new DocStreamReader();
      const rows = [];
      let seed = item.length;
      for (let i = 0; i < item.length; ) {
        seed = (seed * 1103515245 + 12345) % 2147483648;
        const n = 1 + (seed % 40);
        rows.push(...reader.feed(item.slice(i, i + n)));
        i += n;
      }
      rows.push(...reader.end());
      r = { ok: true, json: toJson(rows) };
    } else if (mode === "context") {
      const spec = JSON.parse(item);
      const tenant = spec.tenant || "t1";
      const ctxId = spec.contextId || "c1";
      const version = spec.version || 1;
      const time = spec.timestamp || 1000;

      const snap = cx.snapshot(ctxId, tenant, version, time, spec.state);
      const snapWire = cx.snapshotToWire(snap);
      const parsedSnap = cx.snapshotFromWire(snapWire);

      const delta = cx.diff(snap, spec.next);
      const deltaWire = cx.deltaToWire(delta);
      const parsedDelta = cx.deltaFromWire(deltaWire);
      const applied = cx.apply(snap, parsedDelta);

      r = {
        ok: true,
        snapWire,
        deltaWire,
        parsedState: toJson(parsedSnap.state),
        appliedState: toJson(applied.state)
      };
    } else if (mode === "context_decode") {
      if (item === null) throw new Error("no input");
      const snap = cx.snapshotFromWire(item);
      r = { ok: true, json: toJson(snap.state) };
    } else {
      if (item === null) throw new Error("no input");
      r = { ok: true, json: toJson(docDecode(item)) };
    }
  } catch (e) {
    r = { ok: false, error: `${e.name}: ${String(e.message).split("\n")[0]}`, errorType: e.name };
  }
  r.ms = Number(process.hrtime.bigint() - t0) / 1e6;
  return r;
});
fs.writeFileSync(outFile, JSON.stringify(out));
