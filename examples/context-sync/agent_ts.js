#!/usr/bin/env node
/**
 * TypeScript agent in the context sync demo.
 *
 *   agent_ts.js <dir>   verify and apply the Python agent's snapshot and delta, show that a
 *                       tampered copy is rejected, then write this agent's own signed delta
 *
 * Envelopes are signed with HMAC-SHA256 using the key in JDOGO_SYNC_KEY, shared out of band.
 */
const fs = require("fs");
const path = require("path");

let context;
let pkgSource;
try {
  ({ context } = require("jdogo/experimental"));
  pkgSource = "installed package";
} catch (e) {
  ({ context } = require(path.resolve(__dirname, "../../sdk/typescript/dist/api/experimental.js")));
  pkgSource = "repository";
}
// Say exactly which SDK ran, so an old installed version is never mistaken for this checkout.
const pkgDir = pkgSource === "installed package"
  ? path.dirname(require.resolve("jdogo/package.json"))
  : path.resolve(__dirname, "../../sdk/typescript");
pkgSource += ` jdogo ${require(path.join(pkgDir, "package.json")).version} (${pkgDir})`;
console.log(`[ts] source: ${pkgSource}`);

const key = process.env.JDOGO_SYNC_KEY;
if (!key) {
  console.error("set JDOGO_SYNC_KEY to the key both agents share (run.sh does this)");
  process.exit(1);
}
const dir = process.argv[2];

function readVerified(name) {
  const env = context.decodeEnvelope(fs.readFileSync(path.join(dir, name), "utf8"));
  if (!context.verifySignature(env, key)) {
    console.error(`${name}: signature check failed, refusing it`);
    process.exit(1);
  }
  return env;
}

let snap = context.snapshotFromWire(readVerified("1_snapshot.env").payload);
console.log(`[ts] verified snapshot v${snap.version} from python-agent`);

const deltaText = fs.readFileSync(path.join(dir, "2_delta.env"), "utf8");
const delta = context.deltaFromWire(readVerified("2_delta.env").payload);
snap = context.apply(snap, delta);
console.log(`[ts] verified and applied delta to v${snap.version}`);

// Someone edits the delta in transit: the signature no longer matches, so it is refused.
const tampered = context.decodeEnvelope(deltaText.replace("lint passed", "lint skipped"));
if (tampered.payload === context.decodeEnvelope(deltaText).payload) throw new Error("tamper step changed nothing");
if (context.verifySignature(tampered, key)) throw new Error("a tampered delta passed the signature check");
console.log("[ts] a tampered copy of the delta is rejected (signature mismatch)");

// This agent's own change, signed and sent back.
const next = { ...snap.state, step: 3, agent: "test-runner", completed: ["lint", "unit_test"], summary: "tests passed" };
const mine = context.diff(snap, next);
fs.writeFileSync(path.join(dir, "3_delta.env"), context.encodeEnvelope(mine, "ts-agent", key));
snap = context.apply(snap, mine);
fs.writeFileSync(path.join(dir, "ts_state.json"),
  JSON.stringify({ version: snap.version, stateHash: snap.stateHash, state: snap.state }));
console.log(`[ts] wrote delta v${mine.baseVersion} -> v${mine.targetVersion}: `
  + mine.mutations.map((m) => `${m.op} ${m.path}`).join(", "));
