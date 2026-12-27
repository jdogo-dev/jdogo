// L2d differential check, no model: the D3 build with only the D2 flags (--refresh-tools, no --refresh-policy) must
// answer byte for byte like the frozen D2 build. Random sessions drive both builds' ProxyState with the same client
// and server lines (source calls with changing rows, jdogo_ctx ops with and without freshness "latest", versions,
// refresh replies and failures) and compare every line the client would get. Handle names and refresh ids are random
// per process, so both are normalised, with the _meta token counts that depend on them.
//   node l2d_parity.js <d2 dist dir> <d3 dist dir> [runs] [steps] [policy]
// With "policy" as the fifth argument both builds run with the D3 policy (list_pods=max_age:30); L2e uses this to
// check that the D4 build without --temporal answers like the frozen D3 build.
const assert = require("assert");
const path = require("path");
const [d2dir, d3dir, runsArg, stepsArg, modeArg] = process.argv.slice(2);
const SHARED = modeArg === "policy" ? { refreshPolicy: new Map([["list_pods", 30_000]]) } : {};
const RUNS = Number(runsArg || 60), STEPS = Number(stepsArg || 40);
const load = (d) => require(path.resolve(d, "proxy.js"));
const P2 = load(d2dir), P3 = load(d3dir);

function rng(seed) { let s = seed >>> 0; return () => ((s = (s * 1664525 + 1013904223) >>> 0) / 2 ** 32); }

function driver(P, cfgOver) {
  let now = 1_700_000_000_000;
  const st = new P.ProxyState(P.defaultConfig({ lazyThresholdTokens: 10, lazyMinRows: 1, deltaSync: true, minChars: 10, freshnessInfo: true, refreshTools: new Set(["list_pods"]), ...cfgOver }), () => now);
  return {
    st, advance(s) { now += s * 1000; },
    client(line) { const r = P.routeClientLine(st, line); if (r === null) { P.trackClientLine(st, line); return null; } return r; },
    server(line) { return P.routeServerLine(st, line); },
  };
}

// _meta token counts depend on the random handle's tokenization (jdogoTokens, savedTokens): left out, as in L2c.
const norm = (s) => s == null ? s : String(s).replace(/ctx_[A-Za-z0-9_-]+/g, "ctx_H").replace(/jdogo-refresh-[a-z0-9]+-(\d+)/g, "jdogo-refresh-N-$1")
  .replace(/\\?"(jdogoTokens|savedTokens)\\?":\d+/g, "$1:N");

let lines = 0;
for (let run = 0; run < RUNS; run++) {
  const r = rng(1000 + run);
  const a = driver(P2, SHARED), b = driver(P3, SHARED);
  let id = 1, rows = 20 + Math.floor(r() * 20), handleA = null, handleB = null, pendingUp = [];
  const table = () => Array.from({ length: rows }, (_, i) => ({ name: `p${i}`, status: (i + run + id) % 4 ? "Running" : "Pending", restarts: (i * id) % 7, cpu: 1.5 }));
  for (let step = 0; step < STEPS; step++) {
    const k = r();
    const adv = Math.floor(r() * 50);
    a.advance(adv); b.advance(adv);
    if (k < 0.25 || !handleA) { // the client calls the source
      if (r() < 0.3) rows += 1;
      const myId = id++;
      const call = `{"jsonrpc":"2.0","id":${myId},"method":"tools/call","params":{"name":"list_pods","arguments":{"ns":"prod","cpu_min":0.10}}}`;
      assert.strictEqual(a.client(call), null); assert.strictEqual(b.client(call), null);
      const reply = JSON.stringify({ jsonrpc: "2.0", id: myId, result: { content: [{ type: "text", text: JSON.stringify(table()) }] } });
      const oa = a.server(reply), ob = b.server(reply);
      assert.strictEqual(norm(ob), norm(oa), `run ${run} step ${step} source reply`); lines++;
      handleA = /ctx_[A-Za-z0-9_-]+/.exec(oa)?.[0] || handleA; handleB = /ctx_[A-Za-z0-9_-]+/.exec(ob)?.[0] || handleB;
    } else if (k < 0.85) { // jdogo_ctx
      const ops = [{ op: "query", expr: "count where status == \"Pending\"" }, { op: "slice", offset: 0, limit: 3 }, { op: "describe" }, { op: "diff", fromVersion: 1 }, { op: "query", expr: "sum restarts", version: 1 }];
      const op = ops[Math.floor(r() * ops.length)];
      const fresh = r() < 0.4 ? { freshness: "latest" } : r() < 0.1 ? { freshness: "max_age", max_age_seconds: 20 } : {};
      const mk = (h) => JSON.stringify({ jsonrpc: "2.0", id: 9000 + id, method: "tools/call", params: { name: "jdogo_ctx", arguments: { handle: h, ...op, ...fresh } } });
      id++;
      const ra = a.client(mk(handleA)), rb = b.client(mk(handleB));
      assert.strictEqual(norm(JSON.stringify(rb)), norm(JSON.stringify(ra)), `run ${run} step ${step} ctx`); lines++;
      if (ra && ra.upstream) pendingUp.push([JSON.parse(ra.upstream).id, JSON.parse(rb.upstream).id]);
    } else if (pendingUp.length) { // the server answers a refresh, sometimes with an error
      const [ia, ib] = pendingUp.shift();
      if (r() < 0.3) rows += 1;
      const body = r() < 0.15 ? { error: { code: -32000, message: "down" } } : { result: { content: [{ type: "text", text: JSON.stringify(table()) }] } };
      const oa = a.server(JSON.stringify({ jsonrpc: "2.0", id: ia, ...body })), ob = b.server(JSON.stringify({ jsonrpc: "2.0", id: ib, ...body }));
      assert.strictEqual(norm(ob), norm(oa), `run ${run} step ${step} refresh reply`); lines++;
    }
  }
  assert.deepStrictEqual(b.st.refreshStats, a.st.refreshStats, `run ${run} counters`);
}
console.log(`parity: ${RUNS} random sessions, ${lines} client-visible lines identical (${path.basename(path.dirname(path.resolve(d3dir, "..")))} vs ${path.basename(path.dirname(path.resolve(d2dir, "..")))}${modeArg === "policy" ? ", both with the D3 policy" : ", D2 flags"})`);
