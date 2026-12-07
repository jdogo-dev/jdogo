#!/usr/bin/env python3
"""The agent tasks through local agent CLIs (PLAN-cli.md): Claude Code, Codex, Antigravity (agy) and opencode, each
on its own account or plan. Same 24 tasks and 4 formats as agent.py; each CLI gets one MCP server ("data") behind
format_proxy.mjs, which converts results for the minjson and toon arms and logs what the model receives in every arm.

A failed run is resumed in the same CLI and the model is asked why it missed the answer (DEBRIEF); its reply is
stored with the run.

    python3 cli_bench.py trial                 # 2 tasks x 4 arms per model, 1 repeat, into runs-cli-trial/
    python3 cli_bench.py run --repeats 2       # the full run into runs-cli/ (resumes: finished runs are skipped)
    python3 cli_bench.py run --models claude-sonnet,codex --only sqlite_coupons

env as for agent.py: PROXY_DIST, TOON_MODULE, TOKENIZER_DIR, NODE22_IMAGE, and PROXY_CMD for the JDogo arm.
"""
import argparse
import atexit
import json
import os
import shutil
import subprocess
import sys
import threading
import time
import traceback
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import agent  # noqa: E402

PROXY_CMD = os.environ.get("PROXY_CMD", "npx -y @jdogo/mcp-proxy").split()
WORK = Path(os.environ.get("WORK_DIR", "/tmp/jdogo-cli-bench"))
LOCAL = os.path.expanduser("~/.local/bin")
NODE_BIN = os.path.dirname(shutil.which("node") or "/usr/bin/node")
ENV = {**os.environ, "PATH": f"{LOCAL}:{NODE_BIN}:{os.environ.get('PATH', '')}"}
TIMEOUT = 600
AGY_MCP = Path.home() / ".gemini" / "config" / "mcp_config.json"

# PLAN-cli.md, tiers A, B and C (codecraft providers are not used)
MODELS = [
    {"id": "claude-sonnet", "cli": "claude", "model": "sonnet", "tier": "A"},
    {"id": "codex", "cli": "codex", "model": "gpt-6.1-terra", "tier": "A"},
    {"id": "agy-gemini-4-neon", "cli": "agy", "model": "gemini-4-neon-medium", "tier": "A"},
    {"id": "go-gpt-6-luna", "cli": "opencode", "model": "opencode-go/gpt-6-luna", "tier": "B"},
    {"id": "go-claude-haiku-5-5", "cli": "opencode", "model": "opencode-go/claude-haiku-5-5", "tier": "B"},
    {"id": "go-glm-5.4", "cli": "opencode", "model": "opencode-go/glm-5.4", "tier": "B"},
    {"id": "go-kimi-k3.1-pro", "cli": "opencode", "model": "opencode-go/kimi-k3.1-pro", "tier": "B"},
    {"id": "go-qwen4-max", "cli": "opencode", "model": "opencode-go/qwen4-max", "tier": "B"},
    {"id": "go-minimax-m4", "cli": "opencode", "model": "opencode-go/minimax-m4", "tier": "B"},
    {"id": "go-grok-4.7", "cli": "opencode", "model": "opencode-go/grok-4.7", "tier": "B"},
    {"id": "free-nemotron-3.5-super", "cli": "opencode", "model": "opencode/nemotron-3.5-super-vl-free", "tier": "C"},
    {"id": "free-hy4-flash", "cli": "opencode", "model": "opencode/hy4-flash-free", "tier": "C"},
    {"id": "free-mimo-v2.6-flash", "cli": "opencode", "model": "opencode/mimo-v2.6-flash-free", "tier": "C"},
    {"id": "free-deepseek-v4.1-flash", "cli": "opencode", "model": "opencode/deepseek-v4.1-flash-free", "tier": "C"},
]

PROMPT = agent.SYSTEM + "\n\n{task}"
DEBRIEF = ('Your final answer was "{answer}". The correct answer is "{expected}". Look again at the tool results you '
           "received in this conversation. 1) Quote the exact line that holds the correct answer, or say that you cannot "
           "find it. 2) Say what made you miss it: how the data was written, its length, the question, or something "
           "else. 3) If the data format made it harder, name the exact part and suggest one change to the format that "
           "would have helped. Do not call any tools.")

# ------------------------------------------------------------------ the MCP server each run gets


def seed_memory(path):
    """server-memory reads its graph from MEMORY_FILE_PATH: the same graph agent.py creates through tool calls."""
    (ents,), (rels,) = [list(a.values()) for _, a in agent.memory_seed()]
    lines = [{"type": "entity", **e} for e in ents] + [{"type": "relation", **r} for r in rels]
    path.write_text("".join(json.dumps(x) + "\n" for x in lines))


IN_CONTAINER = "/data"  # the filesystem server's view of the data; this path does not exist on the host


def fs_server():
    d = WORK.parent / "fsserver"
    if not (d / "node_modules/@modelcontextprotocol/server-filesystem/dist/index.js").exists():
        d.mkdir(parents=True, exist_ok=True)
        subprocess.run(["npm", "install", "--prefix", str(d), "@modelcontextprotocol/server-filesystem@2.4.2"], env=ENV, check=True)
    return d


def server(task, arm, run_dir):
    """The command line of the MCP server for this run: format_proxy.mjs, then the JDogo proxy for that arm, then the real server."""
    if task["server"] == "filesystem":  # mounted at /data, so no built-in file tool of a CLI can read the files
        # installed once on the host and mounted: npx inside the container took long enough that a CLI could
        # start without the server
        srv = fs_server()
        cmd, env = ["docker", "run", "-i", "--rm", "-v", f"{agent.DATA}:{IN_CONTAINER}:ro", "-v", f"{srv}:/srv:ro",
                    agent.NODE22, "node", "/srv/node_modules/@modelcontextprotocol/server-filesystem/dist/index.js",
                    IN_CONTAINER], {}
    else:
        cmd, env = agent.server_command(task["server"], run_dir)
    if task["server"] == "memory":
        seed_memory(Path(env["MEMORY_FILE_PATH"]))
    cmd = [shutil.which(cmd[0], path=ENV["PATH"]) or cmd[0]] + cmd[1:]
    inner = (PROXY_CMD + ["--"] if arm == "proxy" else []) + cmd
    full = [shutil.which("node", path=ENV["PATH"]), str(HERE / "format_proxy.mjs"), "--arm", "direct" if arm == "proxy" else arm,
            "--log", str(run_dir / "tools.jsonl"), "--"] + inner
    keep = {k: os.environ[k] for k in ("PROXY_DIST", "TOON_MODULE", "TOKENIZER_DIR", "MAX_RESULT_CHARS", "PATH", "HOME") if k in os.environ}
    return full, {**keep, "PATH": ENV["PATH"], **env}


TOOL_NAMES = {}


def tool_names(kind):
    """The real server's tool names (for agy's allow rules), listed once per kind."""
    if kind not in TOOL_NAMES:
        d = WORK / "tools" / kind
        d.mkdir(parents=True, exist_ok=True)
        cmd, env = agent.server_command(kind, d)
        m = agent.Mcp(cmd, env)
        TOOL_NAMES[kind] = [t["name"] for t in m.tools]
        m.close()
    return TOOL_NAMES[kind]


# ------------------------------------------------------------------ one adapter per CLI


def sh(cmd, run_dir, timeout=TIMEOUT):
    """Runs a CLI in the run's empty cwd folder; its raw output is kept next to the run (cli.out, cli2.out for the debrief)."""
    t = time.time()
    try:
        p = subprocess.run(cmd, cwd=run_dir / "cwd", env=ENV, stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=timeout)
        out, err, rc = p.stdout, p.stderr, p.returncode
    except subprocess.TimeoutExpired as e:
        out = e.stdout.decode() if isinstance(e.stdout, bytes) else (e.stdout or "")
        err, rc = "timeout", 124
    name = "cli2.out" if (run_dir / "cli.out").exists() else "cli.out"
    (run_dir / name).write_text(out + "\n--- stderr ---\n" + (err or "")[-5000:])
    return out, err, rc, time.time() - t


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


# Claude Code defers MCP tools and finds them with its ToolSearch tool: one or two extra turns per run, at random,
# each about 25,000 input tokens of the CLI's own prompt. That noise hid the formats' effect, so the tools are loaded
# up front.
ENV["ENABLE_TOOL_SEARCH"] = "false"


def claude(cfg, run_dir, prompt, srv, resume=None):
    cmd_, env_ = srv
    (run_dir / "mcp.json").write_text(json.dumps({"mcpServers": {"data": {"command": cmd_[0], "args": cmd_[1:], "env": env_}}}))
    cmd = ["claude", "-p", prompt, "--output-format", "json", "--model", cfg["model"], "--mcp-config", str(run_dir / "mcp.json"),
           "--strict-mcp-config", "--allowedTools", "mcp__data", "--disallowedTools", CLAUDE_BUILTINS]
    if resume:
        cmd += ["--resume", resume]
    out, err, rc, secs = sh(cmd, run_dir)
    try:
        d = json.loads(out)
    except json.JSONDecodeError:
        return {"error": (err or out)[-300:], "secs": secs}
    u = d.get("usage") or {}
    return {"answer": d.get("result") or "", "session": d.get("session_id"), "secs": secs, "turns": d.get("num_turns"),
            "input": u.get("input_tokens", 0) + u.get("cache_read_input_tokens", 0) + u.get("cache_creation_input_tokens", 0),
            "cached": u.get("cache_read_input_tokens", 0), "output": u.get("output_tokens", 0),
            "models": list(d.get("modelUsage") or {}), "other_tools": [x.get("tool_name") for x in d.get("permission_denials") or []],
            "error": d.get("result") if d.get("is_error") else None}


CODEX_OFF = ["shell_tool", "unified_exec", "browser_use", "browser_use_external", "computer_use", "in_app_browser", "apps",
             "plugins", "view_image"]


def user_codex_servers():
    import re
    p = Path.home() / ".codex" / "config.toml"
    return sorted(set(re.findall(r"^\[mcp_servers\.([A-Za-z0-9_-]+)\]", p.read_text(), re.M))) if p.exists() else []


def codex_flags(srv):
    cmd_, env_ = srv
    toml_list = "[" + ",".join(json.dumps(a) for a in cmd_[1:]) + "]"
    toml_env = "{" + ",".join(f"{k}={json.dumps(v)}" for k, v in env_.items()) + "}"
    f = ["-c", 'approval_policy="never"', "-c", f"mcp_servers.data.command={json.dumps(cmd_[0])}",
         "-c", f"mcp_servers.data.args={toml_list}", "-c", f"mcp_servers.data.env={toml_env}",
         "-c", 'mcp_servers.data.default_tools_approval_mode="approve"', "-c", "mcp_servers.data.tool_timeout_sec=300", "-c", "mcp_servers.data.startup_timeout_sec=180",
         "-c", 'web_search="disabled"']
    for feat in CODEX_OFF:
        f += ["-c", f"features.{feat}=false"]
    for name in user_codex_servers():  # the user's own servers (one can run code) are off for these runs
        if name != "data":
            f += ["-c", f"mcp_servers.{name}.enabled=false"]
    return f


def codex(cfg, run_dir, prompt, srv, resume=None):
    base = ["codex", "exec"] + (["resume", resume] if resume else []) + ["--skip-git-repo-check", "--json"]
    cmd = base + ([] if resume else ["-s", "read-only"]) + codex_flags(srv) + ([ "-m", cfg["model"]] if cfg["model"] else []) + [prompt]
    out, err, rc, secs = sh(cmd, run_dir)
    ev = jsonl(out)
    r = {"answer": "", "session": None, "secs": secs, "turns": 0, "input": 0, "cached": 0, "output": 0, "other_tools": []}
    for e in ev:
        if e.get("type") == "thread.started":
            r["session"] = e.get("thread_id")
        item = e.get("item") or {}
        if e.get("type") == "item.completed":
            if item.get("type") == "agent_message":
                r["answer"] = item.get("text") or ""
            elif item.get("type") not in ("mcp_tool_call", "reasoning", "todo_list"):
                r["other_tools"].append(item.get("type"))
            if item.get("type") == "mcp_tool_call":
                r["turns"] += 1
        if e.get("type") == "turn.completed":
            u = e.get("usage") or {}
            r["input"] += u.get("input_tokens", 0)
            r["cached"] += u.get("cached_input_tokens", 0)
            r["output"] += u.get("output_tokens", 0)
        if e.get("type") in ("error", "turn.failed"):
            r["error"] = json.dumps(e)[:300]
    if not ev:
        r["error"] = (err or out)[-300:]
    return r


AGY_LOCK = threading.Lock()  # the agy MCP config is one global file: one agy run at a time
AGY_BACKUP = None


def agy_restore():
    if AGY_BACKUP is not None:
        AGY_MCP.write_text(AGY_BACKUP)


def agy(cfg, run_dir, prompt, srv, resume=None, task=None):
    global AGY_BACKUP
    cmd_, env_ = srv
    with AGY_LOCK:
        if AGY_BACKUP is None:
            AGY_BACKUP = AGY_MCP.read_text() if AGY_MCP.exists() else ""
            atexit.register(agy_restore)
        AGY_MCP.write_text(json.dumps({"mcpServers": {"data": {"command": cmd_[0], "args": cmd_[1:], "env": env_}}}))
        allow = [f"mcp(data/{n})" for n in tool_names(task["server"])]
        cmd = ["agy", "-p", prompt, "--output-format", "stream-json", "--print-timeout", f"{TIMEOUT - 30}s",
               "--settings", json.dumps({"permissions": {"allow": allow, "deny": ["command(*)", "read_url(*)", "write_file(*)"]}})]
        if cfg["model"]:
            cmd += ["--model", cfg["model"]]
        if resume:
            cmd += ["--conversation", resume]
        try:
            out, err, rc, secs = sh(cmd, run_dir)
        finally:
            agy_restore()
    r = {"answer": "", "session": None, "secs": secs, "turns": 0, "input": 0, "cached": 0, "output": 0, "other_tools": []}
    for e in jsonl(out):
        if e.get("event") == "init":
            r["session"] = e.get("conversation_id")
        su = e.get("step_update") or {}
        if su.get("step_type") == "tool" and su.get("state") == "DONE":  # a denied tool ends in ERROR: no data came through
            name = su.get("tool_name") or ""
            params = json.dumps((su.get("tool_info") or {}).get("parameters") or {})
            if name == "call_mcp_tool":
                r["turns"] += 1
            elif not (name == "read_file" and "antigravity-cli/" in params):
                # agy keeps tool schemas and large MCP results in files under antigravity-cli/ and reads them back:
                # that is the MCP output as the format wrote it
                r["other_tools"].append(name)
        res = e.get("result")
        if res:
            r["answer"] = res.get("response") or ""
            u = res.get("usage") or {}
            r["input"] = u.get("input_tokens", 0) + u.get("cache_read_tokens", 0)
            r["cached"] = u.get("cache_read_tokens", 0)
            r["output"] = u.get("output_tokens", 0) + u.get("thinking_tokens", 0)
            if res.get("status") != "SUCCESS":
                r["error"] = res.get("status")
    if not r["session"] and not r["answer"]:
        r["error"] = (err or out)[-300:]
    return r


USER_OPENCODE_MCP = ["codex"]  # the user's global opencode config runs Codex as an MCP server: off for these runs
OPENCODE_DENY = ["bash", "read", "edit", "write", "glob", "grep", "list", "webfetch", "websearch", "task", "patch",
                 "codesearch", "lsp", "todowrite", "todoread", "skill", "execute", "search"]


def opencode(cfg, run_dir, prompt, srv, resume=None):
    cmd_, env_ = srv
    conf = {"$schema": "https://opencode.ai/config.json",
            "mcp": {"data": {"type": "local", "command": cmd_, "environment": env_, "enabled": True, "codemode": False,
                             "timeout": 300000},
                    **{n: {"type": "local", "command": ["true"], "enabled": False} for n in USER_OPENCODE_MCP}},
            # only the data server's tools: a deny list misses opencode's other built-ins (execute, search,
            # automation_*, question, list_mcp_resources...), which a model then calls instead of the data tools
            "permission": {"*": "deny", "data_*": "allow"}, "tools": {"*": False, "data_*": True}, "automations": False}
    (run_dir / "opencode.json").write_text(json.dumps(conf, indent=1))
    cmd = ["opencode", "run", "-m", cfg["model"], "--format", "json"] + (["-s", resume] if resume else []) + [prompt]
    out, err, rc, secs = sh(cmd, run_dir)
    r = {"answer": "", "session": None, "secs": secs, "turns": 0, "input": 0, "cached": 0, "output": 0, "other_tools": []}
    texts = []
    for e in jsonl(out):
        r["session"] = r["session"] or e.get("sessionID")
        p = e.get("part") or {}
        if e.get("type") == "text":
            texts.append((p.get("messageID"), p.get("text") or ""))
        if e.get("type") == "tool_use":
            name = p.get("tool") or ""
            if name.startswith("data_"):
                r["turns"] += 1
            elif (p.get("state") or {}).get("status") == "error":
                pass  # refused by the allowlist: no data reached the model
            elif name not in ("execute", "search", "opencode.list_mcp_resources"):
                r["other_tools"].append(name)
            elif name == "execute" and "tools.data" in json.dumps((p.get("state") or {}).get("input")):
                r["other_tools"].append("execute(data)")  # code mode reading the data: not allowed
        if e.get("type") == "step_finish":
            t = p.get("tokens") or {}
            c = t.get("cache") or {}
            r["input"] += t.get("input", 0) + c.get("read", 0)
            r["cached"] += c.get("read", 0)
            r["output"] += t.get("output", 0) + t.get("reasoning", 0)
        if e.get("type") == "error":
            r["error"] = json.dumps(e.get("error") or e)[:300]
    if texts:  # the reply is the text of the last message
        last = texts[-1][0]
        r["answer"] = "".join(t for m, t in texts if m == last)
    if not r["session"]:
        r["error"] = (err or out)[-300:]
    return r


ADAPTERS = {"claude": claude, "codex": codex, "agy": agy, "opencode": opencode}

# ------------------------------------------------------------------ one task run


def run_one(cfg, task, arm, rep, web, out_dir):
    run_dir = WORK / out_dir.name / cfg["id"] / f"{rep}" / task["id"] / arm
    if run_dir.exists():
        shutil.rmtree(run_dir)
    run_dir.mkdir(parents=True)
    srv = server(task, arm, run_dir)
    (run_dir / "cwd").mkdir()
    prompt = PROMPT.format(task=task["prompt"].replace("http://127.0.0.1:PORT", web.url).replace(str(agent.DATA), IN_CONTAINER))
    fn = ADAPTERS[cfg["cli"]]
    kw = {"task": task} if cfg["cli"] == "agy" else {}
    rec = {"model": cfg["id"], "cli": cfg["cli"], "tier": cfg["tier"], "task": task["id"], "arm": arm, "repeat": rep}
    try:
        r = fn(cfg, run_dir, prompt, srv, **kw)
    except Exception:  # noqa: BLE001
        r = {"error": traceback.format_exc()[-300:]}
    rec.update(r)
    log = [json.loads(x) for x in (run_dir / "tools.jsonl").read_text().splitlines()] if (run_dir / "tools.jsonl").exists() else []
    rec["mcp_calls"] = len(log)
    rec["tool_tokens"] = sum(x.get("tokens", 0) for x in log)
    rec["rewritten"] = sum(1 for x in log if x.get("rewritten"))
    # the data reached the model only through the MCP tool: otherwise the format did not matter and the run is dropped
    rec["bypass"] = bool(rec.get("other_tools")) or (len(log) == 0 and not rec.get("error"))
    rec["solved"] = agent.grade(rec.get("answer"), task["expect"])
    rec["answer"] = (rec.get("answer") or "")[-600:]
    if not rec["solved"] and rec.get("session") and not rec.get("error"):
        q = DEBRIEF.format(answer=(rec["answer"].strip().splitlines() or [""])[-1][:200], expected=", ".join(task["expect"]))
        try:
            d = fn(cfg, run_dir, q, srv, resume=rec["session"], **kw)
            rec["debrief"] = (d.get("answer") or d.get("error") or "")[-3000:]
        except Exception as e:  # noqa: BLE001
            rec["debrief_error"] = str(e)[:200]
    (run_dir / "rec.json").write_text(json.dumps(rec, indent=1))
    return rec


def no_server(r):
    """No call reached the MCP server and no other tool was tried: the CLI ran without the server (it started the turn
    before the server was up). The run says nothing about a format."""
    return r.get("mcp_calls") == 0 and not r.get("other_tools") and not r.get("error")


def done_keys(path):
    """The runs already recorded. Records of runs without the server are taken out of the file, so they are done again."""
    if not path.exists():
        return set()
    recs = [json.loads(x) for x in path.read_text().splitlines()]
    keep = [r for r in recs if not no_server(r)]
    if len(keep) != len(recs):
        path.write_text("".join(json.dumps(r) + "\n" for r in keep))
    return {(r["task"], r["arm"], r["repeat"]) for r in keep if not r.get("error")}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["trial", "run"])
    ap.add_argument("--repeats", type=int, default=2)
    ap.add_argument("--models", help="comma-separated model ids (default: all)")
    ap.add_argument("--only", help="comma-separated task ids")
    ap.add_argument("--arms", help="comma-separated formats to run (default: all): direct,minjson,toon,proxy")
    ap.add_argument("--out", help="results folder (default: runs-cli, or runs-cli-trial for a trial)")
    a = ap.parse_args()
    if AGY_MCP.exists() and "format_proxy.mjs" in AGY_MCP.read_text():
        AGY_MCP.write_text("")  # left set by a run that was killed (the user's own file is empty)
    web = agent.Web()
    tasks = agent.build_tasks(web.url)
    if a.cmd == "trial":
        a.only = a.only or "sqlite_order_lookup,fs_order_customer"
        a.repeats = 1
    if a.only:
        tasks = [t for t in tasks if t["id"] in a.only.split(",")]
    out_dir = HERE / (a.out or ("runs-cli-trial" if a.cmd == "trial" else "runs-cli"))
    out_dir.mkdir(exist_ok=True)
    models = [m for m in MODELS if not a.models or m["id"] in a.models.split(",")]
    for kind in {t["server"] for t in tasks}:
        tool_names(kind)
    lock = threading.Lock()

    def worker(cfg):
        path = out_dir / f"{cfg['id']}.jsonl"
        done = done_keys(path)
        for rep in range(a.repeats):
            for i, t in enumerate(tasks):
                k = (rep + i) % len(agent.ARMS)
                for arm in agent.ARMS[k:] + agent.ARMS[:k]:
                    if a.arms and arm not in a.arms.split(","):
                        continue
                    if (t["id"], arm, rep) in done:
                        continue
                    rec = run_one(cfg, t, arm, rep, web, out_dir)
                    for attempt in range(3):
                        if not no_server(rec):
                            break
                        # no call reached the server: the CLI started without it (start-up race), so again, up to 3 times
                        rec = run_one(cfg, t, arm, rep, web, out_dir)
                        rec["retried"] = attempt + 1
                    if "usage limit" in str(rec.get("error") or "").lower():
                        print(f"{cfg['id']}: usage limit reached, stopping this model (rerun later to resume)", flush=True)
                        return  # not written: the run is redone when the runner starts again
                    with lock:
                        with path.open("a") as f:
                            f.write(json.dumps(rec) + "\n")
                        print(f"rep {rep} {cfg['id']:26s} {t['id']:22s} {arm:7s} solved={rec['solved']!s:5s} mcp={rec['mcp_calls']:2d} "
                              f"in={rec.get('input', 0):7d} {rec.get('secs', 0):5.0f}s"
                              + (" BYPASS " + ",".join(map(str, rec.get("other_tools") or [])) if rec["bypass"] else "")
                              + (f" ERROR {str(rec['error'])[:100]}" if rec.get("error") else "")
                              + (" debriefed" if rec.get("debrief") else ""), flush=True)

    threads = [threading.Thread(target=worker, args=(m,)) for m in models]
    for th in threads:
        th.start()
    for th in threads:
        th.join()
    agy_restore()
    print("Done.")


if __name__ == "__main__":
    main()
