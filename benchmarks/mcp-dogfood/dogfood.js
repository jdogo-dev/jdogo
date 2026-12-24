// MCP dogfood: replays the same tool calls against a real MCP server twice, directly and through
// @jdogo/mcp-proxy, and reports tokens on ALL tool output, rewritten blocks, and an exact-decode check.
// Usage: node dogfood.js <proxy-bin> <node_modules dir with jdogo + vendored tokenizer> <server> <out.json>
// PROXY_ARGS="--adaptive" measures the proxy with those flags (adaptive: lazy handles + delta sync).
"use strict";
const { spawn } = require("child_process");
const fs = require("fs");
const path = require("path");

const [proxyBin, mods, only, outFile] = process.argv.slice(2);
const PROXY_ARGS = (process.env.PROXY_ARGS || "").split(" ").filter(Boolean);
const jdogo = require(path.join(mods, "jdogo"));
const vend = path.join(mods, "@jdogo/mcp-proxy/dist/vendor/js-tiktoken");
const { Tiktoken } = require(path.join(vend, "lite.cjs"));
const enc = new Tiktoken(require(path.join(vend, "o200k_base.cjs")));
const tok = (s) => (s ? enc.encode(s, "all").length : 0);
const { pythonToJson } = require(path.join(path.dirname(proxyBin), "python.js"));

const D = __dirname;
const DATA = path.join(D, "data");
const REPO = path.join(DATA, "repo");

function memorySeed() {
  const teams = ["payments", "search", "checkout", "identity", "notifications", "billing", "inventory", "shipping"];
  const ents = [];
  teams.forEach((t, i) => {
    ents.push({ name: `svc-${t}`, entityType: "service", observations: [`owned by team ${t}`, `runs on cluster eu-${i % 3}`, `p99 latency ${120 + i * 17} ms`, `on-call rotation weekly`] });
    for (let k = 0; k < 4; k++) ents.push({ name: `eng-${t}-${k}`, entityType: "person", observations: [`works on svc-${t}`, `joined 202${k % 5}`, `timezone UTC+${(i + k) % 4}`] });
  });
  const rels = [];
  teams.forEach((t, i) => {
    for (let k = 0; k < 4; k++) rels.push({ from: `eng-${t}-${k}`, to: `svc-${t}`, relationType: "maintains" });
    rels.push({ from: `svc-${t}`, to: `svc-${teams[(i + 1) % teams.length]}`, relationType: "calls" });
    rels.push({ from: `svc-${t}`, to: `svc-${teams[(i + 3) % teams.length]}`, relationType: "depends_on" });
  });
  return { ents, rels };
}

const SERVERS = {
  filesystem: {
    // 2.4.2 needs Node 22 (util.getSystemErrorMessage); run it in the node:22 image, data mounted at the same path
    // 2.4.2 needs Node 22 (util.getSystemErrorMessage): run the script on Node 22
    cmd: ["npx", "-y", "@modelcontextprotocol/server-filesystem@2.4.2", DATA],
    calls: [
      ["list_allowed_directories", {}],
      ["directory_tree", { path: path.join(REPO, "jdogo") }],
      ["directory_tree", { path: path.join(REPO, "tests") }],
      ["list_directory_with_sizes", { path: REPO }],
      ["search_files", { path: REPO, pattern: "**/*.py" }],
      ["get_file_info", { path: path.join(REPO, "pyproject.toml") }],
      ["read_text_file", { path: path.join(DATA, "orders.json") }],
      ["read_text_file", { path: path.join(DATA, "events.json") }],
      ["read_text_file", { path: path.join(REPO, "jdogo", "prompt.py"), head: 60 }],
      // an agent reading the same file again later in the session
      ["read_text_file", { path: path.join(DATA, "orders.json") }],
    ],
  },
  memory: {
    cmd: ["npx", "-y", "@modelcontextprotocol/server-memory@2.2.3"],
    env: (mode) => ({ MEMORY_FILE_PATH: path.join(D, "run", `memory-${mode}.jsonl`) }),
    calls: (() => {
      const { ents, rels } = memorySeed();
      return [
        ["create_entities", { entities: ents }],
        ["create_relations", { relations: rels }],
        ["add_observations", { observations: [{ entityName: "svc-payments", contents: ["incident 2026-11-30: timeout to svc-billing", "error budget 82% used"] }] }],
        ["read_graph", {}],
        ["search_nodes", { query: "payments" }],
        ["search_nodes", { query: "eu-1" }],
        ["open_nodes", { names: ["svc-payments", "svc-billing", "eng-payments-0", "eng-billing-2", "svc-search"] }],
        ["read_graph", {}],
      ];
    })(),
  },
  git: {
    cmd: ["uvx", "mcp-server-git", "--repository", REPO],
    calls: [
      ["git_status", { repo_path: REPO }],
      ["git_log", { repo_path: REPO, max_count: 30 }],
      ["git_branch", { repo_path: REPO, branch_type: "all" }],
      ["git_show", { repo_path: REPO, revision: "HEAD~3" }],
      ["git_diff", { repo_path: REPO, target: "HEAD~5" }],
    ],
  },
  sqlite: {
    // the 2025.4.25 release breaks with mcp 2.x (Server.list_resources); pin the library it was built for
    cmd: ["uvx", "--with", "mcp<2", "mcp-server-sqlite", "--db-path", path.join(DATA, "shop.db")],
    calls: [
      ["list_tables", {}],
      ["describe_table", { table_name: "orders" }],
      ["read_query", { query: "select * from orders limit 50" }],
      ["read_query", { query: "select * from events where error is not null" }],
      ["read_query", { query: "select customer, count(*) as n, round(sum(total), 2) as total from orders group by customer order by n desc" }],
      ["read_query", { query: "select event, count(*) as n, avg(latency_ms) as avg_ms from events group by event" }],
      // whole tables, as agents often ask for them, and one repeated (polling) query
      ["read_query", { query: "select * from orders" }],
      ["read_query", { query: "select * from events" }],
      ["read_query", { query: "select * from orders" }],
    ],
  },
  fetch: {
    cmd: ["uvx", "mcp-server-fetch"],
    calls: [
      ["fetch", { url: "https://api.github.com/repos/modelcontextprotocol/servers/issues?per_page=20&state=closed", raw: true, max_length: 200000 }],
      ["fetch", { url: "https://pypi.org/pypi/requests/json", raw: true, max_length: 200000 }],
      ["fetch", { url: "https://api.github.com/repos/modelcontextprotocol/servers/releases?per_page=5", raw: true, max_length: 200000 }],
    ],
  },
};

function session(cmd, env, calls) {
  return new Promise((resolve, reject) => {
    const p = spawn(cmd[0], cmd.slice(1), { env: { ...process.env, ...env }, stdio: ["pipe", "pipe", "pipe"] });
    let buf = "", err = "", id = 0;
    const waiting = new Map(), results = [];
    p.stdout.on("data", (d) => {
      buf += d;
      let i;
      while ((i = buf.indexOf("\n")) >= 0) {
        const line = buf.slice(0, i).trim(); buf = buf.slice(i + 1);
        if (!line) continue;
        let m; try { m = JSON.parse(line); } catch { continue; }
        if (m.id !== undefined && waiting.has(m.id)) { waiting.get(m.id)(m); waiting.delete(m.id); }
      }
    });
    p.stderr.on("data", (d) => (err += d));
    p.on("error", reject);
    const send = (method, params) => new Promise((res, rej) => {
      const myId = ++id;
      const t = setTimeout(() => rej(new Error(`timeout on ${method}`)), 180000);
      waiting.set(myId, (m) => { clearTimeout(t); res(m); });
      p.stdin.write(JSON.stringify({ jsonrpc: "2.0", id: myId, method, params }) + "\n");
    });
    (async () => {
      await send("initialize", { protocolVersion: "2025-06-18", capabilities: {}, clientInfo: { name: "jdogo-dogfood", version: "1" } });
      p.stdin.write(JSON.stringify({ jsonrpc: "2.0", method: "notifications/initialized" }) + "\n");
      const tools = (await send("tools/list", {})).result?.tools?.map((t) => t.name) || [];
      for (const [name, args] of calls) {
        if (!tools.includes(name)) { results.push({ name, missing: true }); continue; }
        results.push({ name, msg: await send("tools/call", { name, arguments: args }) });
      }
      p.stdin.end();
      p.on("close", () => resolve({ results, stderr: err, tools }));
      setTimeout(() => p.kill(), 15000);
    })().catch((e) => { p.kill(); reject(e); });
  });
}

const norm = (v) => JSON.stringify(v, (k, x) => (typeof x === "bigint" ? x.toString() : x));
function textBlocks(msg) { return (msg?.result?.content || []).filter((b) => b.type === "text"); }
function isJson(s) { try { const v = JSON.parse(s); return v !== null && typeof v === "object"; } catch { return false; } }

async function measure(name) {
  const s = SERVERS[name];
  fs.mkdirSync(path.join(D, "run"), { recursive: true });
  for (const f of ["direct", "proxied"]) fs.rmSync(path.join(D, "run", `memory-${f}.jsonl`), { force: true });
  const direct = await session(s.cmd, s.env ? s.env("direct") : {}, s.calls);
  const proxied = await session([proxyBin, "--report", ...PROXY_ARGS, "--", ...s.cmd], s.env ? s.env("proxied") : {}, s.calls);
  const per = {};
  const routes = {};
  let tot = { calls: 0, errors: 0, blocks: 0, jsonBlocks: 0, rewritten: 0, origTokens: 0, sentTokens: 0, rwOrig: 0, rwSent: 0, decodeOk: 0, decodeFail: 0 };
  direct.results.forEach((r, i) => {
    const t = (per[r.name] ??= { calls: 0, errors: 0, blocks: 0, jsonBlocks: 0, rewritten: 0, origTokens: 0, sentTokens: 0 });
    if (r.missing) { t.missing = true; return; }
    const pr = proxied.results[i];
    t.calls++; tot.calls++;
    if (r.msg.error || r.msg.result?.isError) { t.errors++; tot.errors++; }
    const ob = textBlocks(r.msg), pb = textBlocks(pr.msg);
    ob.forEach((b, j) => {
      const o = tok(b.text), p = tok(pb[j]?.text ?? b.text);
      t.blocks++; tot.blocks++; t.origTokens += o; t.sentTokens += p; tot.origTokens += o; tot.sentTokens += p;
      if (isJson(b.text)) { t.jsonBlocks++; tot.jsonBlocks++; }
      const route = pb[j]?._meta?.jdogo ? pb[j]._meta.jdogo.route || "jdogo" : "passthrough";
      (routes[route] ??= { blocks: 0, origTokens: 0, sentTokens: 0 });
      routes[route].blocks++; routes[route].origTokens += o; routes[route].sentTokens += p;
      if (pb[j]?._meta?.jdogo) {
        t.rewritten++; tot.rewritten++; tot.rwOrig += o; tot.rwSent += p;
      }
      if (route === "jdogo") {
        // text lines kept before the JSON (fetch), then the instruction line, then the JDogo body
        const at = b.text.search(/^[[{]/m), kept = at > 0 ? b.text.slice(0, at).split("\n").length - 1 : 0;
        const body = pb[j].text.split("\n").slice(kept + 1).join("\n");
        let ok = false;
        // the original may be JSON, a Python literal (sqlite), or text lines then JSON (fetch)
        const original = (t) => { try { return JSON.parse(t); } catch {} const py = pythonToJson(t); if (py) return JSON.parse(py);
          const i = t.search(/^[[{]/m); return JSON.parse(t.slice(i)); };
        try { ok = norm(jdogo.decode(body)) === norm(original(b.text)); } catch { ok = false; }
        ok ? tot.decodeOk++ : tot.decodeFail++;
      }
    });
  });
  const pct = (a, b) => (b ? +(100 * (1 - a / b)).toFixed(1) : 0);
  return {
    server: name, command: s.cmd.slice(0, 3).join(" "), tools: direct.tools.length, proxyArgs: PROXY_ARGS.join(" "), routes,
    total: { ...tot, savedPctAllOutput: pct(tot.sentTokens, tot.origTokens), savedPctRewritten: pct(tot.rwSent, tot.rwOrig) },
    perTool: per, proxyReport: proxied.stderr.split("\n").filter((l) => /\||Total|===/.test(l)).join("\n"),
  };
}

(async () => {
  const names = only === "all" ? Object.keys(SERVERS) : only.split(",");
  const out = fs.existsSync(outFile) ? JSON.parse(fs.readFileSync(outFile, "utf8")) : {};
  for (const n of names) {
    try { out[n] = await measure(n); } catch (e) { out[n] = { server: n, failed: String(e) }; }
    const t = out[n].total;
    console.log(t ? `${n}: ${t.calls} calls, ${t.blocks} blocks (${t.jsonBlocks} JSON), rewritten ${t.rewritten}, all output ${t.origTokens} -> ${t.sentTokens} tokens (${t.savedPctAllOutput}%), rewritten blocks ${t.savedPctRewritten}%, decode ${t.decodeOk} ok / ${t.decodeFail} failed, errors ${t.errors}` : `${n}: FAILED ${out[n].failed}`);
    fs.writeFileSync(outFile, JSON.stringify(out, null, 2));
  }
})();
