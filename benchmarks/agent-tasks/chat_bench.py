#!/usr/bin/env python3
"""Chat benchmark: the data is in the message itself, in one of four formats, and the model answers. No tools, no files.

    source ~/.cache/jdogo-cli-bench/cli_env.sh         # PROXY_DIST, TOON_MODULE
    python3 chat_bench.py run --out runs-chat [--only id,id] [--repeats 1] [--formats json,minjson,toon,jdogo]
    python3 chat_bench.py report runs-chat

Each task is a question over one scenario dataset (scenarios.py), with its answer computed from the data. The message
is the question, then the data as JSON (indented), minified JSON, TOON with its note, or JDogo exactly as
@jdogo/mcp-proxy writes it (its instruction sentence, then the table). The model gets no word about any format beyond
what that text itself says. Claude Code runs with every tool off, so a run is one turn.

Measured per run: solved, the cost Claude Code reports, input that was not read from the cache, output tokens, time.
"""
import argparse
import collections
import json
import os
import random
import re
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import agent  # noqa: E402
import scenarios  # noqa: E402

WORK = Path.home() / ".cache/jdogo-cli-bench/work"
FORMATS = ("json", "minjson", "toon", "jdogo")
LABEL = {"json": "JSON", "minjson": "Minified JSON", "toon": "TOON", "jdogo": "JDogo"}
BUILTINS = "Bash,Read,Write,Edit,Glob,Grep,LS,WebFetch,WebSearch,Task,Agent,NotebookEdit,NotebookRead,TodoWrite,ToolSearch,Skill"
ENV = {**os.environ, "ENABLE_TOOL_SEARCH": "false"}
TIMEOUT = 600


def tasks():
    """The scenario tasks over one dataset, reworded for a message that holds the data."""
    out = []
    for t in scenarios.tasks():
        if len(t["script"]) != 1:
            continue  # the session tasks read several files
        path = t["script"][0][1]["path"]
        q = t["prompt"].replace(f"In the file {path}, ", "In the data below, ").replace(f"in the file {path}", "in the data below")
        assert path not in q, q
        out.append({"id": t["id"], "category": t["category"], "file": path, "question": q[0].upper() + q[1:], "expect": t["expect"]})
    return out


def forms(path):
    cache = WORK / "chat-forms" / (Path(path).stem + ".json")
    if not cache.exists() or cache.stat().st_mtime < Path(path).stat().st_mtime:
        cache.parent.mkdir(parents=True, exist_ok=True)
        out = subprocess.run(["node", str(HERE / "chat_formats.mjs"), os.environ["PROXY_DIST"], os.environ["TOON_MODULE"], path],
                             capture_output=True, text=True, check=True, env=ENV).stdout
        cache.write_text(out)
    return json.loads(cache.read_text())


def message(task, fmt):
    return (f"{task['question']}\n\n{forms(task['file'])[fmt]}\n\n"
            "Answer from this data only. End with a short answer whose last line is: ANSWER: <the answer>.")


def claude(prompt, run_dir, model):
    (run_dir / "cwd").mkdir(parents=True, exist_ok=True)
    (run_dir / "prompt.txt").write_text(prompt)
    (run_dir / "mcp.json").write_text('{"mcpServers":{}}')
    cmd = ["claude", "-p", "--output-format", "json", "--model", model, "--mcp-config", str(run_dir / "mcp.json"),
           "--strict-mcp-config", "--disallowedTools", BUILTINS]
    t = time.time()
    try:
        p = subprocess.run(cmd, cwd=run_dir / "cwd", env=ENV, input=prompt, capture_output=True, text=True, timeout=TIMEOUT)
        out, err = p.stdout, p.stderr
    except subprocess.TimeoutExpired:
        out, err = "", "timeout"
    secs = time.time() - t
    (run_dir / "cli.out").write_text(out + "\n--- stderr ---\n" + (err or "")[-3000:])
    try:
        d = json.loads(out)
    except json.JSONDecodeError:
        return {"error": (err or out)[-300:], "secs": secs}
    u = d.get("usage") or {}
    return {"answer": d.get("result") or "", "secs": secs, "turns": d.get("num_turns"), "cost": d.get("total_cost_usd"),
            "fresh": u.get("input_tokens", 0) + u.get("cache_creation_input_tokens", 0), "cached": u.get("cache_read_input_tokens", 0),
            "output": u.get("output_tokens", 0), "error": d.get("result") if d.get("is_error") else None,
            "model": ",".join(d.get("modelUsage") or {}) or None}


def execute(cmd, prompt, run_dir, stdin=True):
    (run_dir / "cwd").mkdir(parents=True, exist_ok=True)
    (run_dir / "prompt.txt").write_text(prompt)
    t = time.time()
    try:
        p = subprocess.run(cmd, cwd=run_dir / "cwd", env=ENV, input=prompt if stdin else None,
                           stdin=None if stdin else subprocess.DEVNULL, capture_output=True, text=True, timeout=TIMEOUT)
        out, err = p.stdout, p.stderr
    except subprocess.TimeoutExpired:
        out, err = "", "timeout"
    (run_dir / "cli.out").write_text(out + "\n--- stderr ---\n" + (err or "")[-3000:])
    return out, err, time.time() - t


def events(text):
    out = []
    for line in text.splitlines():
        if line.strip().startswith("{"):
            try:
                out.append(json.loads(line))
            except json.JSONDecodeError:
                pass
    return out


def codex(prompt, run_dir, model):
    """Codex with its shell, web search and the user's own MCP servers off; the message comes on stdin."""
    import cli_bench
    flags = ["-c", 'approval_policy="never"', "-c", 'web_search="disabled"']
    for feat in cli_bench.CODEX_OFF:
        flags += ["-c", f"features.{feat}=false"]
    for name in cli_bench.user_codex_servers():
        flags += ["-c", f"mcp_servers.{name}.enabled=false"]
    out, err, secs = execute(["codex", "exec", "--skip-git-repo-check", "--json", "-s", "read-only"] + flags + ["-m", model, "-"], prompt, run_dir)
    r = {"answer": "", "secs": secs, "turns": 0, "cost": None, "fresh": 0, "cached": 0, "output": 0, "error": None, "tools": []}
    ev = events(out)
    for e in ev:
        item = e.get("item") or {}
        if e.get("type") == "item.completed":
            if item.get("type") == "agent_message":
                r["answer"] = item.get("text") or ""
            elif item.get("type") not in ("reasoning", "todo_list"):
                r["tools"].append(item.get("type"))
        if e.get("type") == "turn.completed":
            u = e.get("usage") or {}
            r["turns"] += 1
            r["fresh"] += u.get("input_tokens", 0) - u.get("cached_input_tokens", 0)
            r["cached"] += u.get("cached_input_tokens", 0)
            r["output"] += u.get("output_tokens", 0)
        if e.get("type") in ("error", "turn.failed"):
            r["error"] = json.dumps(e)[:300]
    if not ev:
        r["error"] = (err or out)[-300:]
    return r


ARG_MAX_CHARS = 120_000  # Linux passes at most 131,072 bytes in one argument, and agy takes the message as one


def agy(prompt, run_dir, model):
    """Antigravity with commands, URLs and file writes denied; its global MCP config must be empty (it is checked)."""
    mcp = Path.home() / ".gemini/config/mcp_config.json"
    if mcp.exists() and mcp.stat().st_size:
        return {"error": "agy MCP config is not empty", "secs": 0}
    if len(prompt.encode()) > ARG_MAX_CHARS:
        return {"error": "message too long for one argument", "secs": 0, "skipped": True}
    cmd = ["agy", "-p", prompt, "--output-format", "stream-json", "--print-timeout", f"{TIMEOUT - 30}s", "--model", model,
           "--settings", json.dumps({"permissions": {"allow": [], "deny": ["command(*)", "read_url(*)", "write_file(*)"]}})]
    out, err, secs = execute(cmd, prompt, run_dir, stdin=False)
    r = {"answer": "", "secs": secs, "turns": 1, "cost": None, "fresh": 0, "cached": 0, "output": 0, "error": None, "tools": []}
    seen = False
    for e in events(out):
        seen = True
        su = e.get("step_update") or {}
        if su.get("step_type") == "tool" and su.get("state") == "DONE":
            r["tools"].append(su.get("tool_name"))
        res = e.get("result")
        if res:
            u = res.get("usage") or {}
            r["answer"] = res.get("response") or ""
            r["fresh"] = u.get("input_tokens", 0)
            r["cached"] = u.get("cache_read_tokens", 0)
            r["output"] = u.get("output_tokens", 0) + u.get("thinking_tokens", 0)
            if res.get("status") != "SUCCESS":
                r["error"] = res.get("status")
    if not seen or (not r["answer"] and not r["error"]):
        r["error"] = (err or out)[-300:]
    return r


CLIS = {"claude-sonnet": (claude, "sonnet"), "codex": (codex, "gpt-6.1-terra"), "agy-gemini-4-neon": (agy, "gemini-4-neon-medium")}
CLI_NAME = {"claude-sonnet": "Claude Code", "codex": "Codex", "agy-gemini-4-neon": "Antigravity"}


def run(a):
    out = HERE / a.out
    out.mkdir(exist_ok=True)
    f = out / f"{a.cli}.jsonl"
    call, model = CLIS[a.cli]
    is_claude = a.cli == "claude-sonnet"
    done = set()
    if f.exists():
        done = {(r["task"], r["format"], r["repeat"]) for r in map(json.loads, f.read_text().splitlines()) if not r.get("error")}
    todo = [t for t in tasks() if not a.only or t["id"] in a.only.split(",")]
    fmts = [x for x in FORMATS if x in a.formats.split(",")]
    # Claude Code's own prompt (about 30,000 tokens) is written to the provider's cache by the first call and read from
    # it by the next ones. A warm-up call pays that once, so no format's run does; a run that still read nothing from
    # the cache is run again.
    if is_claude:
        claude("Reply with the one word: ready", WORK / a.out / "warmup", model)
    for rep in range(a.repeats):
        for t in todo:
            order = fmts[:]
            random.Random(f"{t['id']}:{rep}").shuffle(order)
            for fmt in order:
                if (t["id"], fmt, rep) in done:
                    continue
                prompt = message(t, fmt)
                run_dir = WORK / a.out / a.cli / str(rep) / t["id"] / fmt
                r = call(prompt, run_dir, model)
                if is_claude and not r.get("error") and not r.get("cached"):
                    r = call(prompt, run_dir, model)
                if r.get("error") and not r.get("skipped"):  # one more try: a CLI can fail to start under load
                    r = call(prompt, run_dir, model)
                r.update({"cli": a.cli, "model": r.get("model") or model, "task": t["id"], "category": t["category"], "format": fmt, "repeat": rep, "chars": len(prompt),
                          "solved": bool(agent.grade(r.get("answer"), t["expect"]))})
                with f.open("a") as h:
                    h.write(json.dumps(r) + "\n")
                print(f"rep {rep} {t['id']:20s} {fmt:8s} solved={r['solved']!s:5s} chars={len(prompt):7d} cost={r.get('cost') or 0:.4f} "
                      f"out={r.get('output', 0):5d} {r['secs']:4.0f}s {'ERROR ' + str(r['error'])[:80] if r.get('error') else ''}", flush=True)


def ci(pairs, other, key, n=5000):
    rnd = random.Random(7)
    out = []
    for _ in range(n):
        s = [rnd.choice(pairs) for _ in pairs]
        den = sum(p[other][key] for p in s)
        if den:
            out.append(100 * (sum(p["jdogo"][key] for p in s) / den - 1))
    out.sort()
    return (out[int(0.025 * len(out))], out[int(0.975 * len(out)) - 1]) if out else (0, 0)


KEYS = ("cost", "input", "fresh", "output", "secs")


def load(d):
    """Every run without an error, per CLI; input is all input tokens, fresh the part not read from the provider's cache."""
    out = {}
    for f in sorted((HERE / d).glob("*.jsonl")):
        recs = [r for r in map(json.loads, f.read_text().splitlines()) if not r.get("error")]
        for r in recs:
            r["input"] = r["fresh"] + r["cached"]
            r.setdefault("cli", f.stem)
            if not r.get("model") and f.stem in CLIS:
                r["model"] = CLIS[f.stem][1]
        out[f.stem] = recs
    return out


def summary(d):
    """For results/benchmark.json: the runs, the totals per CLI and format, and JDogo against each format with intervals."""
    doc = {"design": "one message per run: a question, then the data in one format; no tools; JDogo as @jdogo/mcp-proxy writes it",
           "clis": [], "totals": [], "jdogo_against": [], "runs": []}
    for cli, recs in load(d).items():
        by = collections.defaultdict(dict)
        for r in recs:
            by[(r["task"], r["repeat"])][r["format"]] = r
            doc["runs"].append({"cli": CLI_NAME.get(cli, cli), "model": r.get("model"), "task": r["task"], "category": r["category"],
                                "repeat": r["repeat"], "format": r["format"], "solved": r["solved"], "message_chars": r["chars"],
                                "input": r["input"], "fresh_input": r["fresh"], "output": r["output"], "cost": r.get("cost"),
                                "seconds": round(r["secs"], 1)})
        pairs = [p for p in by.values() if len(p) == len(FORMATS)]
        doc["clis"].append({"cli": CLI_NAME.get(cli, cli), "models": sorted({r.get("model") for r in recs if r.get("model")}),
                            "runs": len(recs), "complete_sets": len(pairs)})
        for f in FORMATS:
            x = [p[f] for p in pairs]
            has_cost = bool(x) and all(v.get("cost") is not None for v in x)
            doc["totals"].append({"cli": CLI_NAME.get(cli, cli), "format": f, "runs": len(x), "solved": sum(v["solved"] for v in x),
                                  "message_chars": sum(v["chars"] for v in x), "input": sum(v["input"] for v in x),
                                  "fresh_input": sum(v["fresh"] for v in x), "output": sum(v["output"] for v in x),
                                  "seconds": round(sum(v["secs"] for v in x), 1),
                                  "cost": round(sum(v["cost"] for v in x), 4) if has_cost else None})
        for f in FORMATS[:3]:
            row = {"cli": CLI_NAME.get(cli, cli), "against": f, "pairs": len(pairs),
                   "solved_jdogo": sum(p["jdogo"]["solved"] for p in pairs), "solved_other": sum(p[f]["solved"] for p in pairs)}
            for k in KEYS:
                if not pairs or any(v.get(k) is None for p in pairs for v in p.values()):
                    continue
                den = sum(p[f][k] for p in pairs)
                if den:
                    lo, hi = ci(pairs, f, k)
                    row[k + "_pct"] = round(100 * (sum(p["jdogo"][k] for p in pairs) / den - 1), 1)
                    row[k + "_ci"] = [round(lo, 1), round(hi, 1)]
            doc["jdogo_against"].append(row)
    return doc


def report(a):
    doc = summary(a.dir)
    for c in doc["clis"]:
        print(f"\n## {c['cli']} ({', '.join(c['models']) or 'model not recorded'})\n")
        print(f"Complete sets: {c['complete_sets']} (task and repeat, all {len(FORMATS)} formats); runs: {c['runs']}\n")
        print("| Format | Solved | Message characters | Input tokens | Not from cache | Output tokens | Seconds | Cost |")
        print("|---|---|---|---|---|---|---|---|")
        for t in doc["totals"]:
            if t["cli"] == c["cli"]:
                print(f"| {LABEL[t['format']]} | {t['solved']} of {t['runs']} | {t['message_chars']:,} | {t['input']:,} | {t['fresh_input']:,} "
                      f"| {t['output']:,} | {t['seconds']:.0f} | {'$%.3f' % t['cost'] if t['cost'] is not None else 'not reported'} |")
        print("\n| JDogo against | Solved (JDogo / other) | Input tokens | Cost | Output tokens | Time |")
        print("|---|---|---|---|---|---|")
        cell = lambda r, k: f"{r[k + '_pct']:+.1f}% ({r[k + '_ci'][0]:+.1f} to {r[k + '_ci'][1]:+.1f})" if k + "_pct" in r else "n/a"  # noqa: E731
        for r in doc["jdogo_against"]:
            if r["cli"] == c["cli"]:
                print(f"| {LABEL[r['against']]} | {r['solved_jdogo']} / {r['solved_other']} | {cell(r, 'input')} | {cell(r, 'cost')} "
                      f"| {cell(r, 'output')} | {cell(r, 'secs')} |")
        for r in doc["runs"]:
            if r["cli"] == c["cli"] and not r["solved"]:
                print(f"\nNot solved: {r['task']} in {LABEL[r['format']]}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run")
    r.add_argument("--out", required=True)
    r.add_argument("--only", default="")
    r.add_argument("--repeats", type=int, default=1)
    r.add_argument("--formats", default=",".join(FORMATS))
    r.add_argument("--cli", default="claude-sonnet", choices=list(CLIS))
    p = sub.add_parser("report")
    p.add_argument("dir")
    a = ap.parse_args()
    run(a) if a.cmd == "run" else report(a)
