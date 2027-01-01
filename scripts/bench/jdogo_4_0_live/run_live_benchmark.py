#!/usr/bin/env python3
"""Live multi-turn agent benchmark of the JDogo adaptive MCP proxy, through the local agent CLIs (Claude Code, Codex,
Antigravity for Gemini; Gemini CLI no longer serves personal accounts) on the user's own accounts. No OpenRouter, no API keys.

Each task runs as a real agent loop: the CLI calls MCP tools until it answers. Multi-turn tasks continue the same
CLI session (resume), so the earlier turns are re-sent and billed like in real use. The "recover" task drops the
session after turn 5 and starts a new one with a compaction summary (the last tool result as the model saw it).

Arms (identical tasks, prompts and data server; only the MCP layers differ):
    raw_json         the data server as is (compact JSON)
    fair_json_query  JSON handle + json_describe/json_query/json_slice/json_lookup over the stored rows (no JDogo, no deltas)
    toon             results re-encoded with TOON 4.4.0 (@toon-format/toon)
    jdogo_3_0        the JDogo MCP proxy with default settings (spec 2.4, lossless)
    jdogo_4_0_rc     the JDogo MCP proxy with --adaptive (lazy handles, jdogo_* tools, delta sync), --context-dir per run
    gcf              the GCF MCP proxy (@blackwell-systems/gcf-proxy 0.11.5), --session --delta (its stateful mode; --cache is off because it could replay a stale result)

Ablation arms (round 2; see arm_proxy.mjs for the fair_* modes):
    json_query_delta    fair_json_query + cross-turn deltas with versioned handles
    json_unified        fair_json_query with one json_ctx tool (op argument) in place of four tools
    json_unified_delta  json_unified + deltas: the RC's runtime design with plain JSON (the RC has no JSON-output switch)
    jdogo_no_delta      the pinned RC with lazy handles only (--lazy-threshold 4000 --lazy-min-rows 20), no delta sync
    jdogo_no_lazy       the pinned RC with delta sync only (--delta-sync), no lazy handles

Task sets: --set dev (workloads.py, the 11 tasks the proxies were developed against) or --set heldout (heldout.py, 20
new task instances on new data). --round NAME keeps a round's records in results/rounds/NAME/ apart from earlier rounds.

    python3 run_live_benchmark.py mock                               # free: drives every arm's MCP stack with a script
    python3 run_live_benchmark.py run --smoke --models claude-haiku --budget-usd 2
    python3 run_live_benchmark.py run --models claude-haiku,codex,gemini-flash --budget-usd 20 --repeats 1
    python3 run_live_benchmark.py report                             # results/REPORT.md from results/raw_runs.jsonl

Cost: Claude Code reports total_cost_usd itself. Codex and Antigravity report tokens only; their cost is computed from
those tokens at the list prices in results/prices.json (OpenRouter's public prices for the same models, 2026-12-08)
and is marked cost_source="list_price". --budget-usd stops before a run when the total so far reaches it.

env: PROXY_DIST (jdogo-js/mcp-proxy/dist of the branch under test), TOON_MODULE (TOON 4.4.0 dist/index.mjs).
Needs Node 20 on PATH for the CLIs.
"""
import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
import time
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import workloads  # noqa: E402
import heldout  # noqa: E402

RESULTS = HERE / "results"
RAW = RESULTS / "raw_runs.jsonl"
PRICES = json.loads((RESULTS / "prices.json").read_text())
WORK = Path(os.environ.get("WORK_DIR", Path.home() / ".cache" / "jdogo-live-bench"))
# The RC under test is pinned: a snapshot of the uncommitted branch build (vendor/jdogo-<RC_BUILD>/BUILD.txt), so edits on
# the branch cannot change the arm mid-run. The jdogo_3_0 arm runs the same build with default settings.
RC_BUILD = os.environ.get("RC_BUILD", "rc-63fc80503845")
PROXY_DIST = os.environ.get("PROXY_DIST", str(HERE / "vendor" / f"jdogo-{RC_BUILD}" / "mcp-proxy" / "dist"))
TOON_MODULE = os.environ.get("TOON_MODULE", str(HERE / "vendor" / "node_modules" / "@toon-format" / "toon" / "dist" / "index.mjs"))
NODE20 = os.path.expanduser("~/.nvm/versions/node/v20.20.2/bin")
ENV = {**os.environ, "PATH": f"{os.path.expanduser('~/.local/bin')}:{NODE20}:{os.environ.get('PATH', '')}",
       "PROXY_DIST": PROXY_DIST, "TOON_MODULE": TOON_MODULE, "ENABLE_TOOL_SEARCH": "false",
       # claude -p starts its first turn before MCP servers connect (init: status "pending"), so an MCP arm's tools
       # arrive late and the cache is written again; wait for them (found in round 21, 2026-12-28)
       "MCP_CONNECTION_NONBLOCKING": "false",
       # Claude Code saves an MCP result over 25,000 tokens to a file, and the built-in file tools are off here, so the model
       # would get a path instead of the data. Raised so full-table arms get the whole result inline (the h_fin table is 46k).
       "MAX_MCP_OUTPUT_TOKENS": os.environ.get("MAX_MCP_OUTPUT_TOKENS", "400000")}
for k in ("OPENROUTER_API_KEY", "OPENAI_API_KEY", "ANTHROPIC_API_KEY", "GEMINI_API_KEY", "GOOGLE_API_KEY"):
    ENV.pop(k, None)  # the CLIs use the user's own logins, never an API key
TIMEOUT = 600
ARMS = ["raw_json", "fair_json_query", "toon", "jdogo_3_0", "jdogo_4_0_rc", "gcf",
        "json_query_delta", "json_unified", "json_unified_delta", "jdogo_no_delta", "jdogo_no_lazy", "headroom"]
# headroom: the raw_json MCP stack, with the CLI's model traffic sent through a local Headroom proxy (headroom-ai 0.45.0,
# HEADROOM_DESIGN.md), which compresses the request before each model call. Started separately on HEADROOM_URL; Claude Code via
# ANTHROPIC_BASE_URL, Codex via one-off -c provider overrides (~/.codex/config.toml is never written). No route for agy.
MODEL_LAYER_ARMS = {"headroom"}
HEADROOM_URL = os.environ.get("HEADROOM_URL", "http://127.0.0.1:8787")
JDOGO_ARMS = {"jdogo_3_0": [], "jdogo_4_0_rc": ["--adaptive"], "jdogo_no_delta": ["--lazy-threshold", "4000", "--lazy-min-rows", "20"],
              "jdogo_no_lazy": ["--delta-sync"]}
FAIR_MODES = {"fair_json_query": "fair_json", "json_query_delta": "fair_json_delta", "json_unified": "fair_unified",
              "json_unified_delta": "fair_unified_delta"}
# gcf: the official GCF MCP proxy, @blackwell-systems/gcf-proxy 0.11.5 (vendor/package.json), --session --delta (its stateful mode; --cache is off because it could replay a stale result)
GCF_BIN = os.environ.get("GCF_BIN", str(HERE / "vendor" / "node_modules" / "@blackwell-systems" / "gcf-proxy-linux-x64" / "bin" / "gcf-proxy"))
MODELS = {
    "claude-haiku": {"cli": "claude", "model": "haiku"},     # Claude Code reports its own cost
    "claude-sonnet": {"cli": "claude", "model": "sonnet"},
    "codex": {"cli": "codex", "model": "gpt-6.1-terra", "price": "openai/gpt-6.1-terra"},
    "gemini-neon": {"cli": "agy", "model": "gemini-4-neon-medium", "price": "google/gemini-4-neon"},
    "gemini-hydrogen": {"cli": "agy", "model": "gemini-4-hydrogen-medium", "price": "google/gemini-4-hydrogen"},
}
NODE = shutil.which("node", path=ENV["PATH"]) or "node"


# ------------------------------------------------------------------ the MCP stack per arm

def stack_cmd(arm, workload, run_dir):
    """The arm's MCP stack: arm_proxy (logs; converts in the toon and fair arms) over [JDogo proxy over] the data server."""
    data = [sys.executable, str(HERE / "data_server.py"), workload]
    below = data
    if arm in JDOGO_ARMS:
        below = [NODE, str(Path(PROXY_DIST) / "cli.js")] + JDOGO_ARMS[arm]
        if arm != "jdogo_3_0":
            below += ["--context-dir", str(run_dir / "jdogo-context"), "--insights-json", str(run_dir / "insights-1.json")]
        below += ["--"] + data
    if arm == "gcf":
        below = [GCF_BIN, "--session", "--delta"] + data  # its stateful mode, the counterpart of --adaptive
    mode = FAIR_MODES.get(arm) or {"toon": "toon"}.get(arm, "log")
    return [NODE, str(HERE / "arm_proxy.mjs"), mode, str(run_dir / "tool_log.jsonl"), str(run_dir / "fair-state"), "--"] + below


class Daemon:
    """One run's MCP stack, alive across the CLI's invocations (stack_daemon.mjs)."""

    def __init__(self, arm, workload, run_dir):
        self.sock = str(run_dir / "mcp.sock")
        env = {**ENV, "STEP_FILE": str(run_dir / "step")}
        self.p = subprocess.Popen([NODE, str(HERE / "stack_daemon.mjs"), "serve", self.sock, "--"] + stack_cmd(arm, workload, run_dir),
                                  env=env, stdin=subprocess.DEVNULL, stderr=open(run_dir / "stack.err", "w"))
        for _ in range(100):
            if os.path.exists(self.sock):
                break
            time.sleep(0.05)

    def server(self):
        """The MCP server command and env the CLI starts: a bridge to this daemon."""
        return [NODE, str(HERE / "stack_daemon.mjs"), "bridge", self.sock], {"PATH": ENV["PATH"]}

    def stop(self):
        self.p.terminate()
        try:
            self.p.wait(timeout=15)
        except subprocess.TimeoutExpired:
            self.p.kill()


# ------------------------------------------------------------------ CLI adapters

LONG_PROMPT = 100_000  # Linux caps one argv string at 128 KiB: longer prompts (the raw hand-off) go on stdin
AGY_STDIN_MAX = 185_000  # bytes; agy truncates one stdin message at about 191 KB


def sh(cmd, run_dir, name, stdin_text=None, env=None):
    t = time.time()
    io = {"input": stdin_text} if stdin_text is not None else {"stdin": subprocess.DEVNULL}
    try:
        p = subprocess.run(cmd, cwd=run_dir / "cwd", env=env or ENV, capture_output=True, text=True, timeout=TIMEOUT, **io)
        out, err, rc = p.stdout, p.stderr, p.returncode
    except subprocess.TimeoutExpired as e:
        out = e.stdout.decode() if isinstance(e.stdout, bytes) else (e.stdout or "")
        err, rc = "timeout", 124
    (run_dir / f"{name}.out").write_text(out + "\n--- stderr ---\n" + (err or "")[-5000:])
    return out, err, rc, round((time.time() - t) * 1000)


def jsonl(text):
    out = []
    for line in text.splitlines():
        line = line.strip()
        if line.startswith("{"):
            try:
                out.append(json.loads(line))
            except json.JSONDecodeError:
                pass
    return out


CLAUDE_BUILTINS = "Bash,Read,Write,Edit,MultiEdit,Glob,Grep,LS,WebFetch,WebSearch,Task,Agent,NotebookEdit,NotebookRead,TodoWrite"


def claude(cfg, run_dir, prompt, srv, resume, name):
    cmd_, env_ = srv
    (run_dir / "mcp.json").write_text(json.dumps({"mcpServers": {"data": {"command": cmd_[0], "args": cmd_[1:], "env": env_}}}))
    long_ = len(prompt) > LONG_PROMPT
    cmd = ["claude", "-p"] + ([] if long_ else [prompt]) + ["--output-format", "json", "--model", cfg["model"], "--mcp-config", str(run_dir / "mcp.json"),
           "--strict-mcp-config", "--allowedTools", "mcp__data", "--disallowedTools", CLAUDE_BUILTINS]
    if resume:
        cmd += ["--resume", resume]
    env = {**ENV, "ANTHROPIC_BASE_URL": HEADROOM_URL} if cfg.get("arm") == "headroom" else None
    out, err, rc, ms = sh(cmd, run_dir, name, prompt if long_ else None, env)
    try:
        d = json.loads(out)
    except json.JSONDecodeError:
        return {"error": (err or out)[-300:], "latency_ms": ms}
    u = d.get("usage") or {}
    return {"answer": d.get("result") or "", "session": d.get("session_id"), "latency_ms": ms, "agent_turns": d.get("num_turns") or 0,
            "prompt_tokens": u.get("input_tokens", 0) + u.get("cache_read_input_tokens", 0) + u.get("cache_creation_input_tokens", 0),
            "cached_tokens": u.get("cache_read_input_tokens", 0), "completion_tokens": u.get("output_tokens", 0),
            "cost": d.get("total_cost_usd"), "cost_source": "provider_reported", "models": list(d.get("modelUsage") or {}),
            "error": d.get("result") if d.get("is_error") else None}


CODEX_OFF = ["shell_tool", "unified_exec", "browser_use", "browser_use_external", "computer_use", "in_app_browser", "apps", "plugins", "view_image"]


def codex(cfg, run_dir, prompt, srv, resume, name):
    import re
    cmd_, env_ = srv
    f = ["-c", 'approval_policy="never"', "-c", f"mcp_servers.data.command={json.dumps(cmd_[0])}",
         "-c", "mcp_servers.data.args=[" + ",".join(json.dumps(a) for a in cmd_[1:]) + "]",
         "-c", "mcp_servers.data.env={" + ",".join(f"{k}={json.dumps(v)}" for k, v in env_.items()) + "}",
         "-c", 'mcp_servers.data.default_tools_approval_mode="approve"', "-c", "mcp_servers.data.tool_timeout_sec=300",
         "-c", "mcp_servers.data.startup_timeout_sec=180", "-c", 'web_search="disabled"']
    # CODEX_MCP_REQUIRED=1 (round 21 on): Codex waits for the server before building its tool list, so it never hides
    # the tools (discovery_check.py: 14/100 runs saw them without it, 100/100 with it)
    if os.environ.get("CODEX_MCP_REQUIRED") == "1":
        f += ["-c", "mcp_servers.data.required=true"]
    for feat in CODEX_OFF:
        f += ["-c", f"features.{feat}=false"]
    if cfg.get("arm") == "headroom":  # the provider block `headroom wrap codex` would write, passed for this call only
        f += ["-c", "model_providers.headroom={name=\"headroom\",base_url=" + json.dumps(HEADROOM_URL + "/v1") +
              ",wire_api=\"responses\",requires_openai_auth=true,supports_websockets=true}", "-c", "model_provider=headroom"]
    conf = Path.home() / ".codex" / "config.toml"
    for other in sorted(set(re.findall(r"^\[mcp_servers\.([A-Za-z0-9_-]+)\]", conf.read_text(), re.M))) if conf.exists() else []:
        if other != "data":
            f += ["-c", f"mcp_servers.{other}.enabled=false"]  # the user's own servers are off for these runs
    cmd = ["codex", "exec"] + (["resume", resume] if resume else []) + ["--skip-git-repo-check", "--json"]
    long_ = len(prompt) > LONG_PROMPT
    cmd += ([] if resume else ["-s", "read-only"]) + f + ["-m", cfg["model"], "-" if long_ else prompt]
    out, err, rc, ms = sh(cmd, run_dir, name, prompt if long_ else None)
    r = {"answer": "", "session": None, "latency_ms": ms, "agent_turns": 0, "prompt_tokens": 0, "cached_tokens": 0, "completion_tokens": 0}
    ev = jsonl(out)
    for e in ev:
        item = e.get("item") or {}
        if e.get("type") == "thread.started":
            r["session"] = e.get("thread_id")
        if e.get("type") == "item.completed" and item.get("type") == "agent_message":
            r["answer"] = item.get("text") or ""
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
    return r


GEMINI_BUILTINS = ["run_shell_command", "read_file", "write_file", "list_directory", "glob", "search_file_content", "grep_search",
                   "replace", "web_fetch", "google_web_search", "save_memory", "read_many_files", "write_todos"]


def gemini(cfg, run_dir, prompt, srv, resume, name):
    cmd_, env_ = srv
    gdir = run_dir / "cwd" / ".gemini"
    gdir.mkdir(parents=True, exist_ok=True)
    (gdir / "settings.json").write_text(json.dumps({
        "mcpServers": {"data": {"command": cmd_[0], "args": cmd_[1:], "env": env_, "trust": True, "timeout": 300000}},
        "tools": {"exclude": GEMINI_BUILTINS}}))
    cmd = ["gemini", "-p", prompt, "-o", "json", "-m", cfg["model"], "--approval-mode", "yolo", "--skip-trust",
           "--allowed-mcp-server-names", "data"]
    if resume:
        cmd += ["--resume", "latest"]
    out, err, rc, ms = sh(cmd, run_dir, name)
    try:
        d = json.loads(out[out.index("{"):])
    except ValueError:
        return {"error": (err or out)[-300:], "latency_ms": ms}
    r = {"answer": d.get("response") or "", "session": d.get("session_id") or "latest", "latency_ms": ms, "agent_turns": 0,
         "prompt_tokens": 0, "cached_tokens": 0, "completion_tokens": 0, "models": []}
    for mname, m in ((d.get("stats") or {}).get("models") or {}).items():
        t = m.get("tokens") or {}
        r["models"].append(mname)
        r["prompt_tokens"] += t.get("prompt", 0)
        r["cached_tokens"] += t.get("cached", 0)
        r["completion_tokens"] += t.get("candidates", 0) + t.get("thoughts", 0)
        r["agent_turns"] += (m.get("api") or {}).get("totalRequests", 0)
    if d.get("error"):
        r["error"] = json.dumps(d["error"])[:300]
    return r


AGY_MCP = Path.home() / ".gemini" / "config" / "mcp_config.json"
FAIR_TOOLS = ["json_describe", "json_query", "json_slice", "json_lookup", "json_ctx"]
JDOGO_TOOLS = ["jdogo_ctx", "jdogo_describe", "jdogo_query", "jdogo_slice", "jdogo_lookup", "jdogo_snapshot", "jdogo_diff", "jdogo_release"]


def agy(cfg, run_dir, prompt, srv, resume, name):
    """Antigravity reads MCP servers only from its one global file: it is set for the call and emptied again after
    (it must stay empty between runs). One agy call at a time."""
    cmd_, env_ = srv
    if cfg.get("arm") in MODEL_LAYER_ARMS:
        raise RuntimeError("agy: no way to route Antigravity's model traffic through a local proxy")
    # Long prompts go on stdin as one stream-json message (checked 2026-12-08). agy cuts a single stdin message at about
    # 191 KB and tells the model so; refuse anything near that rather than benchmark a truncated prompt.
    long_ = len(prompt) > LONG_PROMPT
    if len(prompt.encode()) > AGY_STDIN_MAX:
        raise RuntimeError(f"agy: prompt of {len(prompt.encode())} bytes exceeds the {AGY_STDIN_MAX}-byte stdin message limit")
    names = sorted({t["name"] for mod in (workloads, heldout) for ts in mod.TOOLS.values() for t in ts}) + FAIR_TOOLS + JDOGO_TOOLS
    AGY_MCP.write_text(json.dumps({"mcpServers": {"data": {"command": cmd_[0], "args": cmd_[1:], "env": env_}}}))
    try:
        cmd = ["agy"] + (["--input-format", "stream-json", "-p="] if long_ else ["-p", prompt]) + ["--output-format", "stream-json", "--print-timeout", f"{TIMEOUT - 30}s", "--model", cfg["model"],
               "--settings", json.dumps({"permissions": {"allow": [f"mcp(data/{n})" for n in names],
                                                         "deny": ["command(*)", "read_url(*)", "write_file(*)"]}})]
        if resume:
            cmd += ["--conversation", resume]
        stdin_ = json.dumps({"event": "user", "message": {"role": "user", "content": prompt}}) + "\n" if long_ else None
        out, err, rc, ms = sh(cmd, run_dir, name, stdin_)
    finally:
        AGY_MCP.write_text("")
    r = {"answer": "", "session": None, "latency_ms": ms, "agent_turns": 0, "prompt_tokens": 0, "cached_tokens": 0, "completion_tokens": 0}
    for e in jsonl(out):
        if e.get("event") == "init":
            r["session"] = e.get("conversation_id")
        su = e.get("step_update") or {}
        if su.get("step_type") == "tool" and su.get("state") == "DONE":
            r["agent_turns"] += 1
        res = e.get("result")
        if res:
            r["answer"] = res.get("response") or ""
            u = res.get("usage") or {}
            r["prompt_tokens"] = u.get("input_tokens", 0) + u.get("cache_read_tokens", 0)
            r["cached_tokens"] = u.get("cache_read_tokens", 0)
            r["completion_tokens"] = u.get("output_tokens", 0)  # agy's output_tokens already includes thinking_tokens (checked 2027-01-01)
            if res.get("status") != "SUCCESS":
                r["error"] = res.get("status")
    if not r["session"] and not r["answer"]:
        r["error"] = (err or out)[-300:]
    return r


ADAPTERS = {"claude": claude, "codex": codex, "gemini": gemini, "agy": agy}


def list_price(cfg, r):
    p = PRICES[cfg["price"]]
    unc = max(r.get("prompt_tokens", 0) - r.get("cached_tokens", 0), 0)
    return round(unc * p["input"] / 1e6 + r.get("cached_tokens", 0) * p["cached_input"] / 1e6 + r.get("completion_tokens", 0) * p["output"] / 1e6, 6)


# ------------------------------------------------------------------ one task

def read_log(run_dir):
    p = run_dir / "tool_log.jsonl"
    return [json.loads(x) for x in p.read_text().splitlines() if x.strip()] if p.exists() else []


def run_turns(cfg, task, run_dir, daemon, rec, n):
    session = None
    for k, text in enumerate(task["turns"], 1):
        (run_dir / "step").write_text(str(k))  # the data servers clamp it to the workload's last state
        prompt = text + "\n" + workloads.ANSWER_RULE
        if k == 1:
            prompt = "You answer questions about live data by calling the tools you are given.\n\n" + prompt
        if k == 1 and task.get("handoff_tool"):
            # agent hand-off: another agent (here: the runner, no model) called the tool through the same MCP stack and passes
            # on the result exactly as it received it; handles in it stay valid because the stack (and its store) is shared
            st = Stack(daemon)
            got = st.tool(task["handoff_tool"])
            st.close()
            rec["handoff_tokens"] = read_log(run_dir)[-1].get("tokens")
            rec["log_offset"] = len(read_log(run_dir))
            prompt = (f"Another agent already called {task['handoff_tool']} for this question and handed you its result, exactly as it "
                      f"received it:\n<<<\n{got}\n>>>\nYou can also call the tools yourself.\n\n" + prompt)
        if task.get("compact_after") and k == task["compact_after"] + 1:
            ca, tool = task["compact_after"], task.get("compact_tool", "poll_orders")
            last = [e for e in read_log(run_dir) if e.get("tool") and not e.get("virtual") and e.get("route") != "fair_tool"]
            seen = last[-1]["text"] if last else "(no tool result)"
            prompt = (f"The earlier conversation was compacted to save context. Summary: you called {tool} once in each of "
                      f"turns 1 to {ca}. Its latest result, exactly as you received it, was:\n<<<\n{seen}\n>>>\n\n"
                      "You answer questions about live data by calling the tools you are given.\n\n" + prompt)
            session = None  # a new session: the earlier turns are gone
        r = ADAPTERS[cfg["cli"]](cfg, run_dir, prompt, daemon.server(), session, f"turn{k}")
        if r.get("cost") is None:
            r["cost"], r["cost_source"] = list_price(cfg, r), "list_price"
        session = r.get("session") or session
        turn = {"turn": k, **{x: r.get(x) for x in ("prompt_tokens", "cached_tokens", "completion_tokens", "cost", "cost_source",
                                                       "agent_turns", "latency_ms", "error", "models")}, "answer": (r.get("answer") or "")[-2000:]}
        if task.get("turn_expect") and k <= len(task["turn_expect"]):
            turn["correct"] = workloads.score_turn(task["turn_expect"][k - 1], r.get("answer"))
        rec["turns"].append(turn)
        for x in ("prompt_tokens", "cached_tokens", "completion_tokens", "agent_turns"):
            rec[x] += r.get(x) or 0
        rec["cost"] = round(rec["cost"] + (r.get("cost") or 0), 6)
        rec["cost_source"] = r.get("cost_source")
        rec["end_to_end_latency_ms"] += r.get("latency_ms") or 0
        if r.get("error"):
            rec["retries_or_errors"] += 1
            if not r.get("answer"):
                break


# Runs in which the agent called no tool at all are re-run (found 2026-12-09: Claude Haiku sometimes answered the
# first turn saying it had only coding tools, on every arm and build). Hand-off tasks are exempt: their data is in the
# prompt. After NO_TOOL_ATTEMPTS the run is kept, scored as a miss and flagged no_tool_call.
NO_TOOL_ATTEMPTS = int(os.environ.get("NO_TOOL_ATTEMPTS", "3"))


def skipped_tools(task, rec):
    return not task.get("handoff_tool") and rec.get("tool_calls", 0) == 0


def run_task(model_id, task, arm, rep, out_dir, attempt=1):
    cfg = {**MODELS[model_id], "arm": arm}
    if arm == "headroom":
        import urllib.request
        with urllib.request.urlopen(HEADROOM_URL + "/health", timeout=5) as h:  # fails loudly if the proxy is not running
            assert json.loads(h.read()).get("ready"), "Headroom proxy not ready"
    # The round is part of the key: without it a later round reused, and wiped, an earlier round's run folder (found 2026-12-09).
    key = f"{RAW.parent.name}|{model_id}|{arm}|{task['id']}|{rep}" + (f"|a{attempt}" if attempt > 1 else "")
    run_dir = out_dir / hashlib.sha1(key.encode()).hexdigest()[:12]
    shutil.rmtree(run_dir, ignore_errors=True)
    (run_dir / "cwd").mkdir(parents=True)
    rec = {"model": model_id, "cli": cfg["cli"], "cli_model": cfg["model"], "arm": arm, "workload": task["workload"], "task_id": task["id"],
           "task_set": task.get("set", "dev"), "scenario": task.get("scenario"),
           "repeat": rep, "run_dir": str(run_dir), "started": time.strftime("%Y-%m-%dT%H:%M:%S"), "turns": [],
           "prompt_tokens": 0, "cached_tokens": 0, "completion_tokens": 0, "cost": 0.0, "agent_turns": 0, "retries_or_errors": 0,
           "end_to_end_latency_ms": 0}
    if arm in JDOGO_ARMS:
        rec["proxy_build"] = RC_BUILD
    session, n = None, len(task["turns"])
    (run_dir / "step").write_text("1")
    daemon = Daemon(arm, task["workload"], run_dir)
    try:
        run_turns(cfg, task, run_dir, daemon, rec, n)
    finally:
        daemon.stop()
    final = rec["turns"][-1]["answer"] if rec["turns"] and len(rec["turns"]) == n else ""
    rec["final_answer"] = final
    rec["exact_correct"], rec["semantic_correct"] = workloads.score(task, final) if final else (False, False)
    log = read_log(run_dir)
    calls = [e for e in log[rec.get("log_offset", 0):] if e.get("tool")]  # the agent's own calls (not the hand-off)
    rec["tool_calls"] = len(calls)
    rec["tool_errors"] = sum(1 for e in calls if e.get("isError"))
    rec["retries_or_errors"] += rec["tool_errors"]
    rec["tool_output_tokens"] = sum(e.get("tokens") or 0 for e in calls)
    rec["tool_list_tokens"] = next((e.get("tools_tokens") for e in log if "list" in e), None)
    rec["tools_called"] = dict(sorted(defaultdict(int, {}).items()))
    for e in calls:
        rec["tools_called"][e["tool"]] = rec["tools_called"].get(e["tool"], 0) + 1
    if arm in JDOGO_ARMS and arm != "jdogo_3_0":
        routes = defaultdict(int)
        verified = total_q = 0
        for p in sorted(run_dir.glob("insights-*.json")):
            ins = json.loads(p.read_text())
            for kk, v in (ins.get("routes") or {}).items():
                if isinstance(v, (int, float)):
                    routes[kk] += v
        for e in calls:
            if e["tool"] == "jdogo_query" or (e["tool"] == "jdogo_ctx" and (e.get("args") or {}).get("op") == "query"):
                total_q += 1
                try:
                    verified += json.loads(e["text"]).get("verified") == "passed"
                except (ValueError, AttributeError):
                    pass
        rec["proxy_routes"] = dict(routes)
        rec["jdogo_query_verified"] = f"{verified}/{total_q}"
    if arm in FAIR_MODES:
        rec["fair_routes"] = {r_: sum(1 for e in calls if e.get("route") == r_)
                              for r_ in ("json", "json_handle", "json_delta", "json_unchanged", "fair_tool")}
    return rec


# ------------------------------------------------------------------ mock: the MCP stacks without a model

class Stack:
    def __init__(self, daemon):
        cmd, env = daemon.server()
        self.p = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True, env={**ENV, **env})
        self.n = 0
        self.call("initialize", {"protocolVersion": "2025-06-18", "capabilities": {}, "clientInfo": {"name": "mock", "version": "1"}})
        self.p.stdin.write(json.dumps({"jsonrpc": "2.0", "method": "notifications/initialized"}) + "\n")
        self.tools = [t["name"] for t in self.call("tools/list", {})["tools"]]

    def call(self, method, params):
        self.n += 1
        self.p.stdin.write(json.dumps({"jsonrpc": "2.0", "id": self.n, "method": method, "params": params}) + "\n")
        self.p.stdin.flush()
        while True:
            m = json.loads(self.p.stdout.readline())
            if m.get("id") == self.n:
                return m.get("result") or m

    def tool(self, name, args=None):
        return self.call("tools/call", {"name": name, "arguments": args or {}})["content"][0]["text"]

    def close(self):
        self.p.stdin.close()
        self.p.wait(timeout=30)


def mock(out_dir):
    """Every arm, every workload: the tool output the model would get, in o200k tokens; plus the virtual tools."""
    rows = []
    for arm in ARMS:
        for wl, tool in (("config", "get_service_configs"), ("medium", "list_recent_orders"), ("large", "list_orders"), ("pods", "list_pods")):
            d = out_dir / f"mock-{arm}-{wl}"
            shutil.rmtree(d, ignore_errors=True)
            d.mkdir(parents=True)
            dm = Daemon(arm, wl, d)
            s = Stack(dm)
            text = s.tool(tool)
            extra = ""
            if wl == "large" and arm == "jdogo_4_0_rc":
                h = next(w for w in text.replace('"', " ").replace("`", " ").replace(",", " ").split() if w.startswith("ctx_"))
                extra = s.tool("jdogo_query", {"handle": h, "expr": 'sum(total) where tier = "enterprise" and status = "paid"'})
            if wl == "large" and arm == "fair_json_query":
                extra = s.tool("json_query", {"handle": json.loads(text)["handle"], "filters": [{"field": "tier", "op": "=", "value": "enterprise"},
                                              {"field": "status", "op": "=", "value": "paid"}], "aggregate": {"op": "sum", "field": "total"}})
            s.close()
            dm.stop()
            log = read_log(d)
            rows.append({"arm": arm, "workload": wl, "tools": s.tools, "tool_list_tokens": next(e["tools_tokens"] for e in log if "list" in e),
                         "result_tokens": next((e["tokens"] for e in log if e.get("tool")), None), "head": text[:90].replace("\n", " "), "query": extra[:160]})
        # polling, one proxy process per turn (as the CLIs restart servers on resume)
        d = out_dir / f"mock-{arm}-poll"
        shutil.rmtree(d, ignore_errors=True)
        d.mkdir(parents=True)
        toks = []
        (d / "step").write_text("1")
        dm = Daemon(arm, "poll", d)
        for k in range(1, 6):  # a new bridge per turn, as the CLIs start the MCP server again on every call
            (d / "step").write_text(str(k))
            s = Stack(dm)
            t = s.tool("poll_orders")
            s.close()
            toks.append((read_log(d)[-1]["tokens"], t[:60].replace("\n", " ")))
        dm.stop()
        rows.append({"arm": arm, "workload": "poll", "turn_tokens": [x[0] for x in toks], "heads": [x[1] for x in toks]})
    return rows


def mock_heldout(out_dir):
    """Every arm on every held-out workload: the first result as the model would get it, one exact query through the arm's
    own tools where it returns a handle, and the per-turn results of the two changing workloads (a new bridge per turn)."""
    import re
    rows = []
    for arm in ARMS:
        for wl, tools in heldout.TOOLS.items():
            tool = tools[0]["name"]
            d = out_dir / f"{arm}-{wl}"
            shutil.rmtree(d, ignore_errors=True)
            d.mkdir(parents=True)
            (d / "step").write_text("1")
            dm = Daemon(arm, wl, d)
            try:
                turns = []
                for k in range(1, (len(heldout.datasets()[wl]) if wl in heldout.STEPPED else 1) + 1):
                    (d / "step").write_text(str(k))
                    st = Stack(dm)
                    text = st.tool(tool)
                    if k == 1:
                        listed = st.tools
                        query = ""
                        h = re.search(r"\b(ctx_[A-Za-z0-9_-]+|h_\d+)\b", text)
                        if h and wl == "h_fin":
                            q = {"filters": [{"field": "status", "op": "=", "value": "disputed"}], "aggregate": {"op": "count_distinct", "field": "account"}}
                            if "json_query" in listed:
                                query = st.tool("json_query", {"handle": h.group(1), **q})
                            elif "json_ctx" in listed:
                                query = st.tool("json_ctx", {"op": "query", "handle": h.group(1), **q})
                            elif "jdogo_ctx" in listed:
                                query = st.tool("jdogo_ctx", {"op": "query", "handle": h.group(1), "expr": 'count distinct(account) where status = "disputed"'})
                    st.close()
                    turns.append(read_log(d)[-1 if k > 1 or not query else -2])
            finally:
                dm.stop()
            log = read_log(d)
            rows.append({"arm": arm, "workload": wl, "tool_list_tokens": next(e["tools_tokens"] for e in log if "list" in e),
                         "result_tokens": [t.get("tokens") for t in turns], "routes": sorted({t.get("route") for t in turns}),
                         "head": turns[0]["text"][:80].replace("\n", " "), "query": query[:140]})
            print(json.dumps(rows[-1]), flush=True)
    return []


# ------------------------------------------------------------------ main

def read_raw():
    return [json.loads(x) for x in RAW.read_text().splitlines() if x.strip()] if RAW.exists() else []


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["mock", "run", "report", "estimate"])
    ap.add_argument("--smoke", action="store_true", help="one task per workload")
    ap.add_argument("--models", default="claude-haiku")
    ap.add_argument("--arms", default=",".join(ARMS))
    ap.add_argument("--only", default="", help="comma-separated task ids")
    ap.add_argument("--budget-usd", type=float, default=None)
    ap.add_argument("--repeats", type=int, default=1)
    ap.add_argument("--rotate-arms", action="store_true",
                    help="start each task and repeat with a different arm, so every arm runs first equally often. "
                         "A CLI's prompt cache stays warm between runs, so the arm that runs right after another "
                         "pays less for the same input; a fixed order biases cost (seen on Claude Haiku).")
    ap.add_argument("--set", choices=["dev", "heldout"], default="dev")
    ap.add_argument("--round", default="", help="keep records in results/rounds/<round>/ (default: results/raw_runs.jsonl)")
    a = ap.parse_args()
    global RAW
    out = RESULTS / "rounds" / a.round if a.round else RESULTS
    out.mkdir(parents=True, exist_ok=True)
    RAW = out / "raw_runs.jsonl"
    if a.cmd == "report":
        import report
        report.write(read_raw(), out / "REPORT.md")
        print(f"wrote {out / 'REPORT.md'}")
        return
    if a.cmd == "mock":
        for r in (mock_heldout(WORK / "mock-heldout") if a.set == "heldout" else mock(WORK / "mock")):
            print(json.dumps(r))
        return
    if a.budget_usd is None:
        sys.exit("--budget-usd is required for a live run")
    source = heldout.tasks() if a.set == "heldout" else workloads.tasks()
    tasks = [dict(t, set=a.set) for t in source if (not a.smoke or t["id"] in workloads.SMOKE) and (not a.only or t["id"] in a.only.split(","))]
    models, arms = a.models.split(","), a.arms.split(",")
    done = {(r["model"], r["arm"], r["task_id"], r["repeat"]) for r in read_raw()}
    spent = sum(r.get("cost") or 0 for r in read_raw())
    excl = RAW.parent / "excluded_runs.jsonl"
    if excl.exists():  # excluded runs were paid for too
        spent += sum(json.loads(l).get("cost") or 0 for l in excl.read_text().splitlines() if l.strip())
    def arm_order(ti, rep):
        k = (ti + rep - 1) % len(arms) if a.rotate_arms else 0
        return arms[k:] + arms[:k]
    todo = [(m, t, arm, rep) for rep in range(1, a.repeats + 1) for ti, t in enumerate(tasks) for m in models
            for arm in arm_order(ti, rep) if (m, arm, t["id"], rep) not in done]
    print(f"{len(todo)} runs to do; spent so far ${spent:.4f} of ${a.budget_usd:.2f}", flush=True)
    for m, t, arm, rep in todo:
        if spent >= a.budget_usd:
            print(f"budget reached (${spent:.4f}); stopping", flush=True)
            break
        for attempt in range(1, NO_TOOL_ATTEMPTS + 1):
            rec = run_task(m, t, arm, rep, WORK / "runs", attempt)
            spent += rec.get("cost") or 0
            rec["attempt"] = attempt
            if not skipped_tools(t, rec):
                break
            # The agent never called a tool, so it never saw the data: a harness/model fault, not an answer about the data.
            rec["no_tool_call"] = True
            if attempt < NO_TOOL_ATTEMPTS and spent < a.budget_usd:
                rec["excluded_reason"] = f"no tool call in the whole run (attempt {attempt}/{NO_TOOL_ATTEMPTS}); re-run"
                with (RAW.parent / "excluded_runs.jsonl").open("a") as f:
                    f.write(json.dumps(rec) + "\n")
                print(f"{m:13} {arm:16} {t['id']:17} no tool call; excluded and re-running (cost=${rec['cost']:.4f} total=${spent:.4f})", flush=True)
                continue
            break  # still no tool call after the last attempt: kept and scored as a miss, flagged no_tool_call
        with RAW.open("a") as f:
            f.write(json.dumps(rec) + "\n")
        print(f"{m:13} {arm:16} {t['id']:17} ok={rec['exact_correct']!s:5} cost=${rec['cost']:.4f} tools={rec['tool_calls']} "
              f"turns={rec['agent_turns']} err={rec['retries_or_errors']} total=${spent:.4f}", flush=True)


if __name__ == "__main__":
    main()
