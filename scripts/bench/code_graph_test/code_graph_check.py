"""Does a code graph help a coding agent, and does the JDogo proxy help on top of one?

20 code questions (tasks.py) on two pinned repo snapshots, answered by a local agent CLI in four arms. Every arm
keeps the agent's own read-only file and shell tools; the graph arms add one MCP server.

  native           Codex: its shell (read-only sandbox). Claude Code: Read, Grep, Glob, Bash limited to read commands
  graphify         + Graphify 0.9.133 MCP server (graphify.serve over a code-only graph.json, no LLM used to build it)
  codegraph        + @lzehrung/codegraph 3.11.0 MCP server (codegraph mcp serve, in-memory index)
  codegraph_jdogo  + the same codegraph server behind @jdogo/mcp-proxy 4.3.1 --adaptive
  jdogo_code       + JDogo Code MVP (jdogo_code/server.mjs): the same Graphify graph.json as `graphify`, served by one
                   tool with complete JDogo tables (jdogo 3.0.3 encodeVerbatim), exact site counts and transitive impact

Graph arms add one line to the prompt (tasks.GRAPH_HINT), the nudge the tools' own installers write for agents.

Not run: Graphify behind the JDogo proxy. Graphify's tools answer in plain text, and the proxy rewrites only JSON,
so that arm is byte-identical to `graphify` (checked with mcp_probe.py on 2026-12-25).

  python3 code_graph_check.py run --model codex --arms native,graphify,codegraph,codegraph_jdogo --repeats 1 \
      --round <name> --budget-usd 5 [--only task,task]
  python3 code_graph_check.py report --round <name>

Main metric: cost per correct answer (cost of all runs in the arm / correct runs). A run in which the agent made no
tool call is run again, up to 3 attempts; earlier attempts go to no_tool_attempts.jsonl. Arm order rotates per task
and repeat. Setup (snapshots, installs, graphs): setup.sh. Work folders: ~/.cache/jdogo-code-graph-bench/runs/.
"""
import json
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
LIVE = HERE.parent / "jdogo_4_0_live"
PROXY_BUILD = os.environ.get("PROXY_BUILD", "v431-119288f")  # @jdogo/mcp-proxy 4.3.1
os.environ.setdefault("PROXY_DIST", str(LIVE / "vendor" / f"jdogo-{PROXY_BUILD}" / "mcp-proxy" / "dist"))
sys.path.insert(0, str(LIVE))
import run_live_benchmark as rb  # noqa: E402  (CLI env without API keys, sh(), list prices, jsonl())
import tasks as T  # noqa: E402

BENCH = Path(os.environ.get("CODE_GRAPH_BENCH", Path.home() / ".cache" / "jdogo-code-graph-bench"))
REPOS, GRAPHS, CG = BENCH / "repos", BENCH / "graphs", BENCH / "cg"
NODE20 = Path.home() / ".nvm" / "versions" / "node" / "v20.20.2" / "bin" / "node"
NODE22 = Path.home() / ".nvm" / "versions" / "node" / "v22.24.0" / "bin" / "node"
GRAPHIFY_PY = BENCH / "graphify" / ".venv" / "bin" / "python"
CODEGRAPH_CLI = BENCH / "codegraph" / "node_modules" / "@lzehrung" / "codegraph" / "dist" / "bin" / "cli.js"
PROXY_CLI = Path(os.environ["PROXY_DIST"]) / "cli.js"
ARMS = ["native", "graphify", "codegraph", "codegraph_jdogo", "jdogo_code", "abl_json_raw", "abl_jdogo_raw", "abl_json_agg"]
# Phase B ablation: the jdogo_code server with (JDOGO_CODE_FORMAT, JDOGO_CODE_COMPUTE); jdogo_code itself is (jdogo, aggregated)
ABLATION = {"abl_json_raw": ("json", "raw"), "abl_jdogo_raw": ("jdogo", "raw"), "abl_json_agg": ("json", "aggregated")}
# Phase B2: today's answers (jdogo table, aggregated) with (JDOGO_CODE_TOOLS, JDOGO_CODE_DESC)
IFACE = {"t1_short": ("1", "short"), "t1_long": ("1", "long"), "t5_short": ("5", "short"), "t5_long": ("5", "long")}
ARMS += list(IFACE)
BUILDS = {"native": "agent tools only", "graphify": "graphifyy 0.9.133", "codegraph": "@lzehrung/codegraph 3.11.0",
          "codegraph_jdogo": f"@lzehrung/codegraph 3.11.0 + @jdogo/mcp-proxy {PROXY_BUILD} --adaptive",
          "jdogo_code": "jdogo_code MVP 0.0.1 over graphifyy 0.9.133 graph.json, jdogo 3.0.3",
          **{a: f"jdogo_code MVP 0.0.1 format={f} compute={c}" for a, (f, c) in ABLATION.items()},
          **{a: f"jdogo_code MVP 0.0.1 tools={t} desc={d}" for a, (t, d) in IFACE.items()}}
JDOGO_PROMPT = BENCH / "jdogo" / "node_modules" / "jdogo" / "dist" / "api" / "prompt.js"  # jdogo 3.0.3, copied by setup.sh
HIDE = {"graphify": "list_prs,get_pr_impact,triage_prs",  # GitHub calls
        "codegraph": "artifact_build,refresh_index"}       # writes artifacts / rebuilds

READ_CMDS = ("head", "tail", "wc", "cat", "ls", "find", "grep", "rg", "sed", "awk", "cut", "sort", "uniq", "tr", "xargs")
CLAUDE_NATIVE = ["Read", "Grep", "Glob"] + [f"Bash({c}:*)" for c in READ_CMDS]
CLAUDE_OFF = "Write,Edit,MultiEdit,NotebookEdit,WebFetch,WebSearch,Task,Agent,TodoWrite"
CODEX_OFF = [f for f in rb.CODEX_OFF if f not in ("shell_tool", "unified_exec")]  # every arm keeps Codex's shell


# ------------------------------------------------------------------ MCP stack per arm

def stack(arm, repo, run_dir):
    """(command, env) of the arm's MCP server, wrapped by arm_proxy.mjs in log mode (logs every tool result), or None."""
    if arm == "native":
        return None
    if arm == "jdogo_code" or arm in ABLATION or arm in IFACE:
        server = [str(NODE20), str(HERE / "jdogo_code" / "server.mjs"), str(GRAPHS / repo / "graph.json")]
    elif arm == "graphify":
        server = [sys.executable, str(HERE / "tool_filter.py"), HIDE["graphify"], "--",
                  str(GRAPHIFY_PY), "-m", "graphify.serve", str(GRAPHS / repo / "graph.json")]
    else:
        server = [sys.executable, str(HERE / "tool_filter.py"), HIDE["codegraph"], "--",
                  str(NODE22), str(CODEGRAPH_CLI), "mcp", "serve", "--root", str(CG / repo), "--stdio", "--no-watch",
                  "--cache", "memory", "--index-wait-ms", "60000"]
        if arm == "codegraph_jdogo":
            server = [str(NODE20), str(PROXY_CLI), "--adaptive", "--context-dir", str(run_dir / "jdogo-context"),
                      "--insights-json", str(run_dir / "insights.json"), "--"] + server
    cmd = [str(NODE20), str(LIVE / "arm_proxy.mjs"), "log", str(run_dir / "tool_log.jsonl"), str(run_dir / "state"), "--"] + server
    env = {"PATH": f"{NODE22.parent}:{rb.ENV['PATH']}", "HOME": str(Path.home()), "PROXY_DIST": os.environ["PROXY_DIST"],
           "JDOGO_PROMPT_MODULE": str(JDOGO_PROMPT)}
    if arm in ABLATION:
        env["JDOGO_CODE_FORMAT"], env["JDOGO_CODE_COMPUTE"] = ABLATION[arm]
    if arm in IFACE:
        env["JDOGO_CODE_TOOLS"], env["JDOGO_CODE_DESC"] = IFACE[arm]
    return cmd, env


def count_tokens(texts):
    """o200k token counts of a list of texts (one node process), with the proxy's own tokenizer."""
    if not texts:
        return 0
    js = (f"const {{countTokens}}=require({json.dumps(os.environ['PROXY_DIST'] + '/tokens.js')});"
          "const a=JSON.parse(require('fs').readFileSync(0,'utf8'));let n=0;"
          "for(const t of a){try{n+=countTokens(t)}catch{n+=Math.ceil(t.length/4)}}process.stdout.write(String(n))")
    p = subprocess.run([str(NODE20), "-e", js], input=json.dumps(texts), capture_output=True, text=True)
    return int(p.stdout or 0)


# ------------------------------------------------------------------ the two CLIs

def run_claude(cfg, run_dir, prompt, srv):
    mcp = {"mcpServers": {}} if srv is None else {"mcpServers": {"data": {"command": srv[0][0], "args": srv[0][1:], "env": srv[1]}}}
    (run_dir / "mcp.json").write_text(json.dumps(mcp))
    allowed = CLAUDE_NATIVE + ([] if srv is None else ["mcp__data"])
    cmd = ["claude", "-p", prompt, "--output-format", "stream-json", "--verbose", "--model", cfg["model"], "--strict-mcp-config",
           "--mcp-config", str(run_dir / "mcp.json"), "--allowedTools", ",".join(allowed), "--disallowedTools", CLAUDE_OFF]
    # Claude Code 2.1 starts the model without waiting for slow MCP servers ("pending" at init: Graphify's Python import
    # takes ~2 s), so the tools are missing from the run. Make it wait for the connection.
    env = {**rb.ENV, "MCP_CONNECTION_NONBLOCKING": "false", "MCP_TIMEOUT": "120000"}
    out, err, rc, ms = rb.sh(cmd, run_dir, "turn1", None, env)
    r = {"answer": "", "latency_ms": ms, "native_calls": 0, "mcp_calls": 0, "native_texts": [], "tools": {}}
    for ev in rb.jsonl(out):
        if ev.get("subtype") == "init":
            r["mcp_status"] = [s.get("status") for s in ev.get("mcp_servers") or []]
        msg = ev.get("message") or {}
        for c in msg.get("content") if isinstance(msg.get("content"), list) else []:
            if not isinstance(c, dict):
                continue
            if c.get("type") == "tool_use":
                name = c.get("name") or ""
                r["mcp_calls" if name.startswith("mcp__") else "native_calls"] += 1
                r["tools"][name] = r["tools"].get(name, 0) + 1
                r.setdefault("ids", {})[c.get("id")] = name
            if c.get("type") == "tool_result" and not (r.get("ids") or {}).get(c.get("tool_use_id"), "").startswith("mcp__"):
                body = c.get("content")
                r["native_texts"].append(body if isinstance(body, str) else
                                         "".join(x.get("text", "") for x in body or [] if isinstance(x, dict)))
        if ev.get("type") == "result":
            u = ev.get("usage") or {}
            r.update(answer=ev.get("result") or "", cost=ev.get("total_cost_usd") or 0.0, cost_source="provider_reported",
                     prompt_tokens=u.get("input_tokens", 0) + u.get("cache_read_input_tokens", 0) + u.get("cache_creation_input_tokens", 0),
                     cached_tokens=u.get("cache_read_input_tokens", 0), completion_tokens=u.get("output_tokens", 0),
                     agent_turns=ev.get("num_turns"), error=ev.get("result") if ev.get("is_error") else None)
    if "cost" not in r:
        r.update(error=(err or out)[-300:], cost=0.0, cost_source="none")
    r.pop("ids", None)
    return r


def run_codex(cfg, run_dir, prompt, srv):
    f = ["-c", 'approval_policy="never"', "-c", 'web_search="disabled"']
    if srv is not None:
        cmd_, env_ = srv
        f += ["-c", f"mcp_servers.data.command={json.dumps(cmd_[0])}",
              "-c", "mcp_servers.data.args=[" + ",".join(json.dumps(a) for a in cmd_[1:]) + "]",
              "-c", "mcp_servers.data.env={" + ",".join(f"{k}={json.dumps(v)}" for k, v in env_.items()) + "}",
              "-c", 'mcp_servers.data.default_tools_approval_mode="approve"', "-c", "mcp_servers.data.tool_timeout_sec=300",
              "-c", "mcp_servers.data.startup_timeout_sec=180",
              "-c", "mcp_servers.data.required=true"]  # Codex 0.160 lists tools before slow servers start without this
    for feat in CODEX_OFF:
        f += ["-c", f"features.{feat}=false"]
    conf = Path.home() / ".codex" / "config.toml"
    for other in sorted(set(re.findall(r"^\[mcp_servers\.([A-Za-z0-9_-]+)\]", conf.read_text(), re.M))) if conf.exists() else []:
        if other != "data":
            f += ["-c", f"mcp_servers.{other}.enabled=false"]  # the user's own servers are off for these runs
    cmd = ["codex", "exec", "--skip-git-repo-check", "--json", "-s", "read-only"] + f + ["-m", cfg["model"], prompt]
    out, err, rc, ms = rb.sh(cmd, run_dir, "turn1")
    r = {"answer": "", "latency_ms": ms, "agent_turns": 0, "prompt_tokens": 0, "cached_tokens": 0, "completion_tokens": 0,
         "native_calls": 0, "mcp_calls": 0, "native_texts": [], "tools": {}}
    ev = rb.jsonl(out)
    for e in ev:
        item = e.get("item") or {}
        if e.get("type") == "item.completed" and item.get("type") == "agent_message":
            r["answer"] = item.get("text") or ""
        if e.get("type") == "item.completed" and item.get("type") == "command_execution":
            r["native_calls"] += 1
            r["tools"]["shell"] = r["tools"].get("shell", 0) + 1
            r["native_texts"].append(item.get("aggregated_output") or "")
        if e.get("type") == "turn.completed":
            u = e.get("usage") or {}
            r["prompt_tokens"] += u.get("input_tokens", 0)
            r["cached_tokens"] += u.get("cached_input_tokens", 0)
            r["completion_tokens"] += u.get("output_tokens", 0)
            r["agent_turns"] += 1
        if e.get("type") in ("error", "turn.failed"):
            r["error"] = json.dumps(e)[:300]
    if not ev:
        r["error"] = (err or out)[-300:]
    r.update(cost=rb.list_price(cfg, r), cost_source="list_price")
    return r


AGY_BLOCKED = ("touch rm rmdir mv cp tee chmod chown ln mkdir dd truncate install curl wget nc ssh scp rsync git npm npx pnpm "
               "yarn node python python3 pip pip3 uv bash sh zsh sudo su kill pkill killall docker systemctl crontab perl ruby").split()
AGY_DENY = [f"command({c} *)" for c in AGY_BLOCKED] + [f"command({c})" for c in AGY_BLOCKED] + ["read_url(*)", "write_file(*)"]


def run_agy(cfg, run_dir, prompt, srv):
    """Antigravity (Gemini). It reads MCP servers only from one global file: set for the call, emptied after (it must
    stay empty between runs; one agy call at a time). Its own file and shell tools stay on, like the other CLIs' read-only
    shells. agy cannot allowlist commands (a deny always wins, and unlisted commands run), so AGY_DENY blocks writes,
    deletes, installs, interpreters and network; the run folder is a throwaway copy. Checked 2026-12-25: rg and grep run,
    touch and python3 are refused. (The first Gemini round denied command(*), which left agy with no search or listing at
    all: results/r3-x3-gemini-NOSEARCH-invalid.)"""
    names = ["query_graph", "affected", "get_node", "get_section", "get_neighbors", "get_community", "god_nodes", "graph_stats",
             "shortest_path", "import_cycles", "jdogo_code", "jdogo_ctx", "code_find", "code_refs", "code_impact", "code_path", "code_outline"]
    rb.AGY_MCP.write_text(json.dumps({"mcpServers": {} if srv is None else {"data": {"command": srv[0][0], "args": srv[0][1:], "env": srv[1]}}}))
    try:
        cmd = ["agy", "-p", prompt, "--output-format", "stream-json", "--print-timeout", f"{rb.TIMEOUT - 30}s", "--model", cfg["model"],
               "--settings", json.dumps({"permissions": {"allow": [f"mcp(data/{n})" for n in names], "deny": AGY_DENY}})]
        out, err, rc, ms = rb.sh(cmd, run_dir, "turn1")
    finally:
        rb.AGY_MCP.write_text("")
    r = {"answer": "", "latency_ms": ms, "agent_turns": 0, "prompt_tokens": 0, "cached_tokens": 0, "completion_tokens": 0,
         "native_calls": 0, "mcp_calls": 0, "native_texts": [], "tools": {}}
    seen = set()
    for e in rb.jsonl(out):
        su = e.get("step_update") or {}
        # one tool step is sent several times (ACTIVE, then DONE or an error state); count it once, when DONE.
        # MCP calls go through agy's call_mcp_tool and are counted from arm_proxy's log instead.
        if su.get("step_type") == "tool" and su.get("state") == "DONE" and su.get("step_index") not in seen:
            seen.add(su.get("step_index"))
            name = su.get("tool_name") or "tool"
            r["agent_turns"] += 1
            if name != "call_mcp_tool":
                r["native_calls"] += 1
                r["tools"][name] = r["tools"].get(name, 0) + 1
                o = (su.get("tool_info") or {}).get("output")
                if name == "run_command" and isinstance(o, str):
                    r["native_texts"].append(o)
                else:  # read_file etc.: agy reports only a summary ("41 lines, 1371 bytes"), not the text
                    r["native_output_reported"] = False
        res = e.get("result")
        if res:
            r["answer"] = res.get("response") or ""
            u = res.get("usage") or {}
            r["prompt_tokens"] = u.get("input_tokens", 0) + u.get("cache_read_tokens", 0)
            r["cached_tokens"] = u.get("cache_read_tokens", 0)
            r["completion_tokens"] = u.get("output_tokens", 0) + u.get("thinking_tokens", 0)
            if res.get("status") != "SUCCESS":
                r["error"] = res.get("status")
    if not r["answer"]:
        r["error"] = r.get("error") or (err or out)[-300:]
    r.update(cost=rb.list_price(cfg, r), cost_source="list_price")
    return r


# ------------------------------------------------------------------ one run

def run_one(arm, task, rep, work, round_, model, attempt=1, hint=True):
    cfg = rb.MODELS[model]
    run_dir = work / (f"{arm}-{task['id']}-{rep}" + ("" if attempt == 1 else f"-a{attempt}"))
    shutil.rmtree(run_dir, ignore_errors=True)
    shutil.copytree(REPOS / task["repo"], run_dir / "cwd")  # the agent's working folder: a clean copy of the snapshot
    srv = stack(arm, task["repo"], run_dir)
    run = {"codex": run_codex, "claude": run_claude, "agy": run_agy}[cfg["cli"]]
    r = run(cfg, run_dir, T.prompt(task, graph=hint and arm != "native"), srv)  # hint=False: the agent decides alone
    logged = [e for e in rb.read_log(run_dir) if e.get("tool")]
    mcp_tools = {}
    for e in logged:
        mcp_tools[e["tool"]] = mcp_tools.get(e["tool"], 0) + 1
    native_out = count_tokens(r.pop("native_texts"))  # 0 for agy: not reported (native_output_reported=False)
    mcp_out = sum(e.get("tokens") or 0 for e in logged)
    tools = {k: v for k, v in r.pop("tools").items() if not k.startswith("mcp__")}
    return {"round": round_, "model": model, "cli_model": cfg["model"], "arm": arm, "build": BUILDS[arm], "attempt": attempt, "hint": hint,
            "task_id": task["id"], "repo": task["repo"], "kind": task["kind"], "repeat": rep,
            "started": time.strftime("%Y-%m-%dT%H:%M:%S"), "answer": (r.get("answer") or "")[-1500:],
            "correct": T.score(task, r.get("answer") or ""), "cost": r.get("cost") or 0.0, "cost_source": r.get("cost_source"),
            "prompt_tokens": r.get("prompt_tokens"), "cached_tokens": r.get("cached_tokens"),
            "completion_tokens": r.get("completion_tokens"), "agent_turns": r.get("agent_turns"),
            "tool_calls": r["native_calls"] + len(logged), "native_calls": r["native_calls"], "mcp_calls": len(logged),
            "tools_called": {**tools, **mcp_tools}, "tool_output_tokens": native_out + mcp_out,
            "native_output_tokens": native_out, "mcp_output_tokens": mcp_out,
            "native_output_reported": r.get("native_output_reported", True),
            "mcp_log": [{"tool": e["tool"], "args": e.get("args"), "tokens": e.get("tokens")} for e in logged][:30],
            "mcp_status": r.get("mcp_status"), "error": r.get("error"), "latency_ms": r.get("latency_ms")}


def main():
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["run", "report"])
    ap.add_argument("--arms", default=",".join(ARMS))
    ap.add_argument("--only", default="")
    ap.add_argument("--taskset", default="r20", choices=["r20", "c-dev", "c-locked"], help="r20 = the 20 development tasks; c-* = Phase C")
    ap.add_argument("--repeats", type=int, default=1)
    ap.add_argument("--round", required=True)
    ap.add_argument("--budget-usd", type=float, default=0)
    ap.add_argument("--no-hint", action="store_true", help="leave GRAPH_HINT out: the agent picks its tools alone")
    ap.add_argument("--compare-with", default="", help="report: ROUND:ARM[,…] rows to add from another round (e.g. its native arm)")
    ap.add_argument("--model", default="codex", choices=["codex", "claude-haiku", "claude-sonnet", "gemini-hydrogen", "gemini-neon"])
    a = ap.parse_args()
    out = HERE / "results" / a.round
    raw = out / "raw_runs.jsonl"
    if a.cmd == "report":
        return report(raw, a.compare_with)
    assert a.budget_usd > 0, "--budget-usd is required"
    arms = a.arms.split(",")
    assert all(x in ARMS for x in arms), arms
    pool = T.TASKS if a.taskset == "r20" else [t for t in T.TASKS_C if t["split"] == a.taskset[2:]]
    tasks = [t for t in pool if not a.only or t["id"] in a.only.split(",")]
    out.mkdir(parents=True, exist_ok=True)
    work = BENCH / "runs" / a.round
    prior = [json.loads(x) for x in raw.read_text().splitlines()] if raw.exists() else []
    done = {(r["arm"], r["task_id"], r["repeat"]) for r in prior}
    spent = sum(r["cost"] for r in prior)
    for rep in range(1, a.repeats + 1):
        for i, t in enumerate(tasks):
            k = (i + rep) % len(arms)
            for arm in arms[k:] + arms[:k]:
                if (arm, t["id"], rep) in done:
                    continue
                if spent >= a.budget_usd:
                    print(f"budget reached: ${spent:.4f}")
                    return report(raw)
                rec = run_one(arm, t, rep, work, a.round, a.model, hint=not a.no_hint)
                if "usage limit" in str(rec.get("error") or ""):  # the CLI's plan is used up: stop, keep nothing from this run
                    print(f"usage limit reached; stopping. Rerun the same command later to continue. {str(rec['error'])[:200]}")
                    return report(raw)
                spent += rec["cost"]
                for attempt in (2, 3):  # no tool call: run again, keep the earlier attempt on record
                    if rec["tool_calls"] or spent >= a.budget_usd:
                        break
                    with (out / "no_tool_attempts.jsonl").open("a") as f:
                        f.write(json.dumps({**rec, "no_tool_call": True}) + "\n")
                    rec = run_one(arm, t, rep, work, a.round, a.model, attempt, hint=not a.no_hint)
                    spent += rec["cost"]
                with raw.open("a") as f:
                    f.write(json.dumps(rec) + "\n")
                print(f"{arm:16} {t['id']:26} r{rep} ok={rec['correct']!s:5} ${rec['cost']:.4f} calls={rec['native_calls']}+{rec['mcp_calls']} "
                      f"out={rec['tool_output_tokens']} err={bool(rec['error'])} total=${spent:.4f}", flush=True)
    report(raw)


def load_rows(raw, compare_with=""):
    rows = [json.loads(x) for x in raw.read_text().splitlines() if x.strip()]
    for spec in filter(None, compare_with.split(",")):  # ROUND:ARM, e.g. r3-x3-codex:native
        rnd, arm = spec.split(":")
        other = HERE / "results" / rnd / "raw_runs.jsonl"
        rows += [{**r, "from_round": rnd} for r in map(json.loads, other.read_text().splitlines()) if r["arm"] == arm]
    by = {t["id"]: t for t in T.ALL_TASKS}
    for r in rows:  # score again with the current scorer, so scorer fixes apply to every round the same way
        if r["task_id"] in by:
            r["correct"] = T.score(by[r["task_id"]], r["answer"])
    return rows


def pct(xs, q):
    xs = sorted(xs)
    return xs[min(len(xs) - 1, int(round(q * (len(xs) - 1))))] if xs else 0


def bootstrap(rows, a, b, n=10000, seed=7):
    """Paired task-level bootstrap. Resamples whole questions (all repeats of both arms move together) and recomputes
    each arm's total cost / total correct in the sample. Returns (point, lo, hi) of cost-per-correct(a)/(b) - 1, and of
    the accuracy difference a - b in points."""
    import random
    tasks = sorted({r["task_id"] for r in rows if r["arm"] in (a, b)})
    agg = {}
    for r in rows:
        if r["arm"] in (a, b):
            c = agg.setdefault((r["task_id"], r["arm"]), [0.0, 0, 0])
            c[0] += r["cost"]; c[1] += r["correct"]; c[2] += 1

    def stat(sample):
        s = {x: [0.0, 0, 0] for x in (a, b)}
        for t in sample:
            for x in (a, b):
                c = agg.get((t, x), [0.0, 0, 0])
                s[x] = [s[x][0] + c[0], s[x][1] + c[1], s[x][2] + c[2]]
        cpc = {x: s[x][0] / max(s[x][1], 0.5) for x in (a, b)}  # 0 correct in a resample: count it as half a correct answer
        return cpc[a] / cpc[b] - 1, 100 * (s[a][1] / max(s[a][2], 1) - s[b][1] / max(s[b][2], 1))

    rng = random.Random(seed)
    point = stat(tasks)
    draws = [stat([rng.choice(tasks) for _ in tasks]) for _ in range(n)]
    out = []
    for i in (0, 1):
        v = sorted(d[i] for d in draws)
        out.append((point[i], v[int(0.025 * n)], v[int(0.975 * n) - 1]))
    return out


def report(raw, compare_with=""):
    rows = load_rows(raw, compare_with)
    arms = [a for a in ARMS if any(r["arm"] == a for r in rows)]
    tasks = [t["id"] for t in T.ALL_TASKS if any(r["task_id"] == t["id"] for r in rows)]
    task_total = {t: sum(r["cost"] for r in rows if r["task_id"] == t) for t in tasks}
    top = max(task_total, key=task_total.get)
    print(f"{'arm':16} {'correct':>8} {'cost':>9} {'$/correct':>10} {'tool out/run':>13} {'calls/run (native+mcp)':>24}")
    for arm in arms:
        rs = [r for r in rows if r["arm"] == arm]
        c = sum(r["correct"] for r in rs)
        cost = sum(r["cost"] for r in rs)
        n = len(rs)
        print(f"{arm:16} {c:>3}/{n:<4} ${cost:>8.4f} {('$%.4f' % (cost / c)) if c else '-':>10} "
              f"{sum(r['tool_output_tokens'] for r in rs) / n:>13,.0f} "
              f"{sum(r['native_calls'] for r in rs) / n:>13.1f} + {sum(r['mcp_calls'] for r in rs) / n:.1f}")
    print(f"\n{'arm':16} {'model req/run':>13} {'graph used':>10} {'p95 task $':>10} {'$/correct w/o top task':>22} "
          f"{'p50 s':>6} {'p95 s':>6}   (top task by total cost: {top})")
    for arm in arms:
        rs = [r for r in rows if r["arm"] == arm]
        per_task = [sum(r["cost"] for r in rs if r["task_id"] == t) / max(1, sum(r["task_id"] == t for r in rs)) for t in tasks]
        rest = [r for r in rs if r["task_id"] != top]
        c_rest = sum(r["correct"] for r in rest)
        lat = [(r.get("latency_ms") or 0) / 1000 for r in rs]
        used = f"{100 * sum(r['mcp_calls'] > 0 for r in rs) / len(rs):.0f}%" if arm != "native" else "-"
        print(f"{arm:16} {sum(r.get('agent_turns') or 0 for r in rs) / len(rs):>13.1f} {used:>10} ${pct(per_task, 0.95):>9.4f} "
              f"{('$%.4f' % (sum(r['cost'] for r in rest) / c_rest)) if c_rest else '-':>22} {pct(lat, 0.5):>6.0f} {pct(lat, 0.95):>6.0f}")
    retries = HERE / "results" / raw.parent.name / "no_tool_attempts.jsonl"
    if retries.exists():
        rr = [json.loads(x) for x in retries.read_text().splitlines() if x.strip()]
        print(f"\nruns retried for making no tool call: {len(rr)} (${sum(r['cost'] for r in rr):.4f}, not in the totals above)")
    pairs = [("jdogo_code", x) for x in arms if x != "jdogo_code"] if "jdogo_code" in arms else []
    if any(x in ABLATION for x in arms):  # Phase B readout
        pairs = [(b, a) for b, a in [("abl_jdogo_raw", "abl_json_raw"), ("abl_json_agg", "abl_json_raw"), ("jdogo_code", "abl_json_agg"),
                                     ("jdogo_code", "abl_jdogo_raw"), ("jdogo_code", "abl_json_raw")] if a in arms and b in arms]
    if any(x in IFACE for x in arms):  # Phase B2 readout
        pairs = [(b, a) for b, a in [("t5_short", "t1_short"), ("t5_long", "t1_long"), ("t1_long", "t1_short"), ("t5_long", "t5_short"),
                                     ("jdogo_code", "t1_short"), ("jdogo_code", "t1_long")] if a in arms and b in arms]
    if pairs:
        print("\npaired task-level bootstrap, 10,000 resamples of the questions (95% interval):")
        for one, other in pairs:
            (c, clo, chi), (d, dlo, dhi) = bootstrap(rows, one, other)
            print(f"  {one:13} vs {other:15} $/correct {c:+.1%} [{clo:+.1%}, {chi:+.1%}]   accuracy {d:+.1f} pt [{dlo:+.1f}, {dhi:+.1f}]")
    print()
    for t in T.ALL_TASKS:
        cells = []
        for arm in arms:
            rs = [r for r in rows if r["arm"] == arm and r["task_id"] == t["id"]]
            if rs:
                cells.append(f"{arm}: {sum(r['correct'] for r in rs)}/{len(rs)} ${sum(r['cost'] for r in rs) / len(rs):.4f}")
        if cells:
            print(f"{t['id']:26} " + "  ".join(cells))


if __name__ == "__main__":
    main()
