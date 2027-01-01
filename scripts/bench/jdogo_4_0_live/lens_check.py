"""Codex answers questions about data files (CSV, JSONL, JSON) through the official filesystem MCP server or through
`@jdogo/mcp-proxy lens`. Reuses the live benchmark's Codex adapter, list prices, scorer and tool-output log.

  python3 lens_check.py run --arms shell,lens --repeats 3 --round <name> --budget-usd 5 [--model claude-haiku]
  python3 lens_check.py report --round <name>

Files: lens_data/ (written from the held-out datasets: finance/transactions.csv, k8s/pods.jsonl,
security/logins.csv, sales/orders.json). Questions and answers: the held-out tasks on those datasets.
Models: codex (default) or claude-haiku (Claude Code). A run in which the agent made no tool call is run again, up to
3 attempts (the harness rule); the earlier attempts go to no_tool_attempts.jsonl.
Arms:
  shell Codex: its own shell tool (read-only sandbox) with a copy of lens_data as its working folder, no MCP tools
  fs    @modelcontextprotocol/server-filesystem 2.4.2 on lens_data (Node 22). Codex 0.160 does not offer this
        server's tools to the model (tried 2026-12-23: also with one tool, without outputSchema, without $schema)
        Claude Code: Read, Grep, Glob and Bash limited to read-and-compute commands (CLAUDE_SHELL_TOOLS), no MCP
  lens  `cli.js lens --root lens_data` from LENS_BUILD (vendor/jdogo-<LENS_BUILD>)
"""
import json
import os
import shutil
import time
from pathlib import Path

os.environ.setdefault("RC_BUILD", "v402-da8040b")
import heldout  # noqa: E402
import run_live_benchmark as rb  # noqa: E402

HERE = Path(__file__).resolve().parent
# TASKSET=logs: a week of daily request logs (lens_logs/, make_lens_logs.py) and its questions (logs_tasks.json)
# TASKSET=logs_heldout: round 21's held-out twin of that week (lens_logs_heldout/, logs_heldout_tasks.json)
TASKSET = os.environ.get("TASKSET", "heldout")
# TASKSET=recon / recon_test: round 22's reconciliation dev and test sets (make_recon_data.py, recon_answers.py)
FILESETS = {"logs": "lens_logs", "logs_heldout": "lens_logs_heldout", "recon": "lens_recon", "recon_test": "lens_recon_test", "recon_test2": "lens_recon_test2", "recon_test3": "lens_recon_test3", "recon_test4": "lens_recon_test4"}
DATA = HERE / FILESETS.get(TASKSET, "lens_data")
LENS_BUILD = os.environ.get("LENS_BUILD", "lens-1a2852e792ba")
NODE22 = Path.home() / ".nvm" / "versions" / "node" / "v22.24.0" / "bin"
TASK_IDS = ["fin_sum_travel", "fin_top_category", "fin_disputed_accounts", "k8s_billing_failing", "k8s_oom_namespace",
            "sec_top_failed_ip", "sec_users_from_ip", "handoff_sum"]
TASKS = (json.loads((HERE / f"{TASKSET}_tasks.json").read_text()) if TASKSET in FILESETS
         else [t for t in heldout.tasks() if t["id"] in TASK_IDS])
PROMPT = ("You answer questions about a company's data exports, which are files you can reach with the tools you are given.\n\n"
          "{q}\n" + rb.workloads.ANSWER_RULE)


STUB = ("process.stdin.on('data',d=>{for(const l of String(d).split('\\n')){if(!l.trim())continue;const m=JSON.parse(l);if(m.id===undefined)continue;"
        "const r=m.method==='initialize'?{protocolVersion:'2025-06-18',capabilities:{tools:{}},serverInfo:{name:'none',version:'1'}}:m.method==='tools/list'?{tools:[]}:{};"
        "process.stdout.write(JSON.stringify({jsonrpc:'2.0',id:m.id,result:r})+'\\n')}})")


def rb_tokens(text):
    import subprocess
    js = f"process.stdout.write(String(require({json.dumps(rb.PROXY_DIST + '/tokens.js')}).countTokens(require('fs').readFileSync(0,'utf8'))))"
    return int(subprocess.run([rb.NODE, "-e", js], input=text, capture_output=True, text=True).stdout or 0)


CLAUDE_SHELL_TOOLS = ",".join(["Read", "Grep", "Glob"] + [f"Bash({c}:*)" for c in
                              ("head", "tail", "wc", "cat", "ls", "awk", "grep", "cut", "sort", "uniq", "jq", "python3")])
CLAUDE_SHELL_OFF = "Write,Edit,MultiEdit,NotebookEdit,WebFetch,WebSearch,Task,Agent,TodoWrite"


def claude_shell(cfg, run_dir, prompt):
    """Claude Code with its own file and shell tools (no MCP): stream-json, to count what the tools returned."""
    cmd = ["claude", "-p", prompt, "--output-format", "stream-json", "--verbose", "--model", cfg["model"], "--strict-mcp-config",
           "--mcp-config", json.dumps({"mcpServers": {}}), "--allowedTools", CLAUDE_SHELL_TOOLS, "--disallowedTools", CLAUDE_SHELL_OFF]
    out, err, rc, ms = rb.sh(cmd, run_dir, "turn1")
    r = {"answer": "", "latency_ms": ms, "calls": 0, "tool_out": 0, "tools": {}}
    for ev in rb.jsonl(out):
        msg = ev.get("message") or {}
        content = msg.get("content") if isinstance(msg.get("content"), list) else []
        for c in content:
            if not isinstance(c, dict):
                continue
            if c.get("type") == "tool_use":
                r["calls"] += 1
                r["tools"][c.get("name")] = r["tools"].get(c.get("name"), 0) + 1
            if c.get("type") == "tool_result":
                body = c.get("content")
                text = body if isinstance(body, str) else "".join(x.get("text", "") for x in body or [] if isinstance(x, dict))
                r["tool_out"] += rb_tokens(text)
        if ev.get("type") == "result":
            u = ev.get("usage") or {}
            r.update(answer=ev.get("result") or "", cost=ev.get("total_cost_usd") or 0.0,
                     prompt_tokens=u.get("input_tokens", 0) + u.get("cache_read_input_tokens", 0) + u.get("cache_creation_input_tokens", 0),
                     cached_tokens=u.get("cache_read_input_tokens", 0), completion_tokens=u.get("output_tokens", 0),
                     error=ev.get("result") if ev.get("is_error") else None)
    if "cost" not in r:
        r["error"] = (err or out)[-300:]
        r["cost"] = 0.0
    return r


def server(arm):
    if arm == "shell":  # no tools: the model has Codex's shell
        return [rb.NODE, "-e", STUB], rb.ENV["PATH"]
    if arm == "fs":
        return [str(NODE22 / "npx"), "-y", "@modelcontextprotocol/server-filesystem@2.4.2", str(DATA)], f"{NODE22}:{rb.ENV['PATH']}"
    dist = HERE / "vendor" / f"jdogo-{LENS_BUILD}" / "mcp-proxy" / "dist"
    return [rb.NODE, str(dist / "cli.js"), "lens", "--root", str(DATA)], rb.ENV["PATH"]


def run_one(arm, task, rep, out_dir, round_, model="codex", attempt=1):
    cfg = {**rb.MODELS[model], "arm": arm}
    run_dir = out_dir / f"{arm}-{task['id']}-{rep}" if attempt == 1 else out_dir / f"{arm}-{task['id']}-{rep}-a{attempt}"
    shutil.rmtree(run_dir, ignore_errors=True)
    (run_dir / "cwd").mkdir(parents=True)
    below, path = server(arm)
    if arm == "shell":
        shutil.copytree(DATA, run_dir / "cwd", dirs_exist_ok=True)
    cmd = [rb.NODE, str(HERE / "arm_proxy.mjs"), "log", str(run_dir / "tool_log.jsonl"), str(run_dir / "state"), "--"] + below
    env = {"PATH": path, "HOME": str(Path.home()), "PROXY_DIST": rb.PROXY_DIST}
    if model.startswith("gemini"):
        return run_one_agy(arm, task, rep, run_dir, round_, cfg, cmd, env, attempt, model)
    if model != "codex":
        return run_one_claude(arm, task, rep, run_dir, round_, cfg, cmd, env, attempt, model)
    off = rb.CODEX_OFF
    if arm == "shell":
        rb.CODEX_OFF = [f for f in off if f not in ("shell_tool", "unified_exec")]
    try:
        r = rb.codex(cfg, run_dir, PROMPT.format(q=task["turns"][0]), (cmd, env), None, "turn1")
    finally:
        rb.CODEX_OFF = off
    calls = [e for e in rb.read_log(run_dir) if e.get("tool")]
    shell_out = shell_cmds = 0
    for line in (run_dir / "turn1.out").read_text().splitlines():  # the shell arm's tool output is in Codex's own events
        try:
            ev = json.loads(line)
        except ValueError:
            continue
        it = ev.get("item") or {}
        if ev.get("type") == "item.completed" and it.get("type") == "command_execution":
            shell_cmds += 1
            shell_out += rb_tokens(it.get("aggregated_output") or "")
    tools = {}
    for e in calls:
        tools[e["tool"]] = tools.get(e["tool"], 0) + 1
    exact, _ = rb.workloads.score(task, r.get("answer") or "")
    return {"round": round_, "model": "codex", "cli_model": cfg["model"], "arm": arm, "build": {"lens": LENS_BUILD, "fs": "server-filesystem@2.4.2"}.get(arm, "codex shell"),
            "task_id": task["id"], "repeat": rep, "started": time.strftime("%Y-%m-%dT%H:%M:%S"),
            "answer": (r.get("answer") or "")[-1500:], "correct": bool(exact), "cost": rb.list_price(cfg, r), "cost_source": "list_price",
            "prompt_tokens": r.get("prompt_tokens"), "cached_tokens": r.get("cached_tokens"), "completion_tokens": r.get("completion_tokens"),
            "tool_calls": len(calls) + shell_cmds, "tools_called": {**tools, **({"shell": shell_cmds} if shell_cmds else {})},
            "tool_output_tokens": sum(e.get("tokens") or 0 for e in calls) + shell_out,
            "calls": [{"tool": e["tool"], "args": e.get("args"), "tokens": e.get("tokens")} for e in calls][:20],
            "error": r.get("error"), "latency_ms": r.get("latency_ms")}


def run_one_claude(arm, task, rep, run_dir, round_, cfg, cmd, env, attempt, model="claude-haiku"):
    prompt = PROMPT.format(q=task["turns"][0])
    if arm == "shell":
        r = claude_shell(cfg, run_dir, prompt)
        calls, tools, out = r["calls"], r["tools"], r["tool_out"]
        logged = []
    else:
        r = rb.claude(cfg, run_dir, prompt, (cmd, env), None, "turn1")
        logged = [e for e in rb.read_log(run_dir) if e.get("tool")]
        tools = {}
        for e in logged:
            tools[e["tool"]] = tools.get(e["tool"], 0) + 1
        calls, out = len(logged), sum(e.get("tokens") or 0 for e in logged)
    exact, _ = rb.workloads.score(task, r.get("answer") or "")
    return {"round": round_, "model": model, "cli_model": cfg["model"], "arm": arm, "attempt": attempt,
            "build": LENS_BUILD if arm == "lens" else "claude code shell", "task_id": task["id"], "repeat": rep,
            "started": time.strftime("%Y-%m-%dT%H:%M:%S"), "answer": (r.get("answer") or "")[-1500:], "correct": bool(exact),
            "cost": r.get("cost") or 0.0, "cost_source": "provider_reported", "prompt_tokens": r.get("prompt_tokens"),
            "cached_tokens": r.get("cached_tokens"), "completion_tokens": r.get("completion_tokens"), "tool_calls": calls,
            "tools_called": tools, "tool_output_tokens": out,
            "calls": [{"tool": e["tool"], "args": e.get("args"), "tokens": e.get("tokens")} for e in logged][:20],
            "error": r.get("error"), "latency_ms": r.get("latency_ms")}


GEMINI_SHELL = ["head", "tail", "wc", "cat", "ls", "awk", "grep", "cut", "sort", "uniq", "jq", "python3"]
LENS_TOOLS = ["lens_list", "lens_open", "jdogo_ctx"]


def agy_call(cfg, run_dir, prompt, settings, mcp=None, sandbox=False):
    """One agy call (round 21): the MCP file holds this arm's server for the call only and is emptied after."""
    rb.AGY_MCP.write_text(json.dumps({"mcpServers": {"data": mcp}}) if mcp else "")
    try:
        cmd = ["agy", "-p", prompt, "--output-format", "stream-json", "--print-timeout", f"{rb.TIMEOUT - 30}s",
               "--model", cfg["model"], "--settings", json.dumps(settings)] + (["--sandbox"] if sandbox else [])
        out, err, rc, ms = rb.sh(cmd, run_dir, "turn1")
    finally:
        rb.AGY_MCP.write_text("")
    r = {"answer": "", "latency_ms": ms, "prompt_tokens": 0, "cached_tokens": 0, "completion_tokens": 0, "steps": []}
    for e in rb.jsonl(out):
        su = e.get("step_update") or {}
        if su.get("step_type") == "tool" and su.get("state") == "DONE":
            r["steps"].append(su)
        res = e.get("result")
        if res:
            r["answer"] = res.get("response") or ""
            u = res.get("usage") or {}
            r["prompt_tokens"] = u.get("input_tokens", 0) + u.get("cache_read_tokens", 0)
            r["cached_tokens"] = u.get("cache_read_tokens", 0)
            r["completion_tokens"] = u.get("output_tokens", 0)  # agy's output_tokens already includes thinking_tokens (checked 2027-01-01)
            if res.get("status") != "SUCCESS":
                r["error"] = res.get("status")
    if not r["answer"] and "error" not in r:
        r["error"] = (err or out)[-300:]
    return r


def run_one_agy(arm, task, rep, run_dir, round_, cfg, cmd, env, attempt, model):
    """Gemini through Antigravity. shell: its own command tool limited to read-and-compute commands, reading only
    this run's copy of the files, in agy's sandbox; lens: the lens tools only, through the logging proxy."""
    prompt = PROMPT.format(q=task["turns"][0])
    if arm == "shell":
        cwd = str((run_dir / "cwd").resolve())
        settings = {"permissions": {"allow": [f"command({c})" for c in GEMINI_SHELL] + [f"read_file({cwd})"],
                                    "deny": ["write_file(*)", "read_url(*)"]}}
        r = agy_call(cfg, run_dir, prompt, settings, sandbox=True)
        logged = []
        calls = len(r["steps"])
        # what each tool returned is in tool_info.output (agy stream-json, checked 2026-12-28)
        out = sum(rb_tokens(str((s_.get("tool_info") or {}).get("output") or "")) for s_ in r["steps"])
        tools = {}
        for s_ in r["steps"]:
            n = s_.get("tool_name") or "tool"
            tools[n] = tools.get(n, 0) + 1
    else:
        settings = {"permissions": {"allow": [f"mcp(data/{n})" for n in LENS_TOOLS], "deny": ["command(*)", "read_url(*)", "write_file(*)"]}}
        r = agy_call(cfg, run_dir, prompt, settings, mcp={"command": cmd[0], "args": cmd[1:], "env": env})
        logged = [e for e in rb.read_log(run_dir) if e.get("tool")]
        tools = {}
        for e in logged:
            tools[e["tool"]] = tools.get(e["tool"], 0) + 1
        calls, out = len(logged), sum(e.get("tokens") or 0 for e in logged)
    exact, _ = rb.workloads.score(task, r.get("answer") or "")
    return {"round": round_, "model": model, "cli_model": cfg["model"], "arm": arm, "attempt": attempt,
            "build": LENS_BUILD if arm == "lens" else "agy own tools (read-and-compute commands, sandbox)", "task_id": task["id"], "repeat": rep,
            "started": time.strftime("%Y-%m-%dT%H:%M:%S"), "answer": (r.get("answer") or "")[-1500:], "correct": bool(exact),
            "cost": rb.list_price(cfg, r), "cost_source": "list_price", "prompt_tokens": r.get("prompt_tokens"),
            "cached_tokens": r.get("cached_tokens"), "completion_tokens": r.get("completion_tokens"), "tool_calls": calls,
            "tools_called": tools, "tool_output_tokens": out,
            "calls": [{"tool": e["tool"], "args": e.get("args"), "tokens": e.get("tokens")} for e in logged][:20],
            "error": r.get("error"), "latency_ms": r.get("latency_ms")}


def main():
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["run", "report"])
    ap.add_argument("--arms", default="shell,lens")
    ap.add_argument("--only", default="")
    ap.add_argument("--repeats", type=int, default=3)
    ap.add_argument("--round", required=True)
    ap.add_argument("--budget-usd", type=float, default=0)
    ap.add_argument("--model", default="codex", choices=["codex", "claude-haiku", "claude-sonnet", "gemini-hydrogen"])
    a = ap.parse_args()
    out = HERE / "results" / "rounds" / a.round
    raw = out / "raw_runs.jsonl"
    if a.cmd == "report":
        return report(raw)
    assert a.budget_usd > 0, "--budget-usd is required"
    arms = a.arms.split(",")
    tasks = [t for t in TASKS if not a.only or t["id"] in a.only.split(",")]
    out.mkdir(parents=True, exist_ok=True)
    work = rb.WORK / "lens-check" / a.round
    prior = [json.loads(x) for x in raw.read_text().splitlines()] if raw.exists() else []
    done = {(r["arm"], r["task_id"], r["repeat"]) for r in prior}
    spent = sum(r["cost"] for r in prior)
    for rep in range(1, a.repeats + 1):
        for i, t in enumerate(tasks):
            order = arms[(i + rep) % len(arms):] + arms[:(i + rep) % len(arms)]
            for arm in order:
                if (arm, t["id"], rep) in done:
                    continue
                if spent >= a.budget_usd:
                    print(f"budget reached: ${spent:.4f}")
                    return report(raw)
                rec = run_one(arm, t, rep, work, a.round, a.model)
                spent += rec["cost"]
                for attempt in (2, 3):  # no tool call: run again (the harness rule), keep the earlier attempt on record
                    if rec["tool_calls"] or spent >= a.budget_usd:
                        break
                    with (out / "no_tool_attempts.jsonl").open("a") as f:
                        f.write(json.dumps({**rec, "no_tool_call": True}) + "\n")
                    print(f"{arm:5} {t['id']:22} r{rep} no tool call, attempt {attempt}", flush=True)
                    rec = run_one(arm, t, rep, work, a.round, a.model, attempt)
                    spent += rec["cost"]
                if not rec["tool_calls"]:
                    rec["no_tool_call"] = True
                with raw.open("a") as f:
                    f.write(json.dumps(rec) + "\n")
                print(f"{arm:5} {t['id']:22} r{rep} ok={rec['correct']} cost=${rec['cost']:.4f} tools={rec['tool_calls']} "
                      f"out={rec['tool_output_tokens']} err={bool(rec['error'])} total=${spent:.4f}", flush=True)
    report(raw)


def report(raw):
    rows = [json.loads(x) for x in raw.read_text().splitlines() if x.strip()]
    # attempts run again because the client offered the model no tools: their cost is part of what the arm costs
    retry_file = raw.parent / "no_tool_attempts.jsonl"
    retries = [json.loads(x) for x in retry_file.read_text().splitlines() if x.strip()] if retry_file.exists() else []
    arms = sorted({r["arm"] for r in rows})
    print(f"{'arm':6} {'correct':>8} {'cost':>9} {'$/correct':>10} {'retries':>8} {'$/correct incl. retries':>24} "
          f"{'tool out/run':>13} {'calls/run':>10}")
    for arm in arms:
        rs = [r for r in rows if r["arm"] == arm]
        rt = [r for r in retries if r["arm"] == arm]
        c = sum(r["correct"] for r in rs)
        cost = sum(r["cost"] for r in rs)
        full = cost + sum(r["cost"] for r in rt)
        print(f"{arm:6} {c:>3}/{len(rs):<4} ${cost:>8.4f} {('$%.4f' % (cost / c)) if c else '-':>10} {len(rt):>8} "
              f"{('$%.4f' % (full / c)) if c else '-':>24} "
              f"{sum(r['tool_output_tokens'] for r in rs) / len(rs):>13,.0f} {sum(r['tool_calls'] for r in rs) / len(rs):>10.1f}")
    if retries:
        print(f"\n{len(retries)} attempts got no tools from the client and were run again (no_tool_attempts.jsonl); "
              "the 'incl. retries' column counts their cost. Compare arms on that column.")
    print()
    for t in TASKS:
        line = f"{t['id']:22}"
        for arm in arms:
            rs = [r for r in rows if r["arm"] == arm and r["task_id"] == t["id"]]
            if rs:
                line += f"  {arm}: {sum(r['correct'] for r in rs)}/{len(rs)} ${sum(r['cost'] for r in rs) / len(rs):.4f} out={sum(r['tool_output_tokens'] for r in rs) // len(rs)}"
        print(line)


if __name__ == "__main__":
    main()
