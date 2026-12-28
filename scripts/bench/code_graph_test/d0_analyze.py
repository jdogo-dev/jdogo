#!/usr/bin/env python3
"""Phase D0: offline analysis of why native search beats JDogo Code on some models.

Reads only what earlier runs saved: results/<round>/raw_runs.jsonl and each run's transcript
(~/.cache/jdogo-code-graph-bench/runs/<round>/<arm>-<task>-<rep>/turn1.out). Runs no model.

  python3 d0_analyze.py [--rounds c-locked-codex,c-locked-haiku,c-locked-gemini] [--out results/phase_d0]

Writes runs.jsonl (one record per run, the extracted behaviour) and report.md.
"""
import argparse
import json
import os
import random
import re
import statistics as st
from collections import Counter, defaultdict
from pathlib import Path

import tasks as T

HERE = Path(__file__).resolve().parent
RUNS = Path(os.environ.get("CODE_GRAPH_BENCH", Path.home() / ".cache" / "jdogo-code-graph-bench")) / "runs"
ARMS = ("native", "graphify", "jdogo_code")
# $ per 1M tokens. Codex and Gemini as in run_live_benchmark.PRICES (the bench's list prices);
# Haiku 4.5 at Anthropic's list price, with 1h cache writes at 2x input. Haiku's own reported cost is the bench's cost.
PRICE = {
    "codex": dict(input=1.0, cached=0.05, write=0.0, output=5.0),
    "gemini-hydrogen": dict(input=1.5, cached=0.075, write=0.0, output=7.5),
    "claude-haiku": dict(input=1.0, cached=0.10, write=2.0, output=5.0),
}
SEARCH = re.compile(r"(^|[\s|;&(\"'])(rg|grep|egrep|find|fd|ls|git\s+grep|ag)\b")
READ = re.compile(r"(^|[\s|;&(\"'])(cat|sed|head|tail|nl|less|awk|wc)\b")


# ---------------------------------------------------------------- transcript parsing

def _jsonl(path):
    for line in path.read_text(errors="replace").splitlines():
        line = line.strip()
        if line.startswith("{"):
            try:
                yield json.loads(line)
            except json.JSONDecodeError:
                pass


def classify_command(cmd):
    c = cmd.replace("\\n", " ")
    kinds = []
    if SEARCH.search(c):
        kinds.append("search")
    if READ.search(c):
        kinds.append("read")
    return kinds or ["other"]


def steps_codex(path):
    steps, usage = [], {}
    for e in _jsonl(path):
        it = e.get("item", {})
        if e.get("type") == "item.completed" and it.get("type") == "command_execution":
            cmd = it.get("command", "")
            inner = re.sub(r"^/bin/bash -lc ", "", cmd)
            steps.append(dict(kind="native", tool="shell", ops=classify_command(inner), cmd=inner[:300],
                              piped=bool(re.search(r"\||&&|;", inner)), out=it.get("aggregated_output", "")))
        elif e.get("type") == "item.completed" and it.get("type") == "mcp_tool_call":
            res = it.get("result") or {}
            text = " ".join(c.get("text", "") for c in (res.get("content") or []) if isinstance(c, dict))
            steps.append(dict(kind="graph", tool=it.get("tool"), args=it.get("arguments"), out=text))
        elif e.get("type") == "turn.completed":
            u = e.get("usage", {})
            usage = dict(uncached=u.get("input_tokens", 0) - u.get("cached_input_tokens", 0),
                         cached=u.get("cached_input_tokens", 0), write=0, output=u.get("output_tokens", 0))
    return steps, None, usage  # codex exec does not report model requests


def steps_claude(path):
    steps, pending, msg_ids, usage = [], {}, set(), {}
    for e in _jsonl(path):
        if e.get("type") == "assistant":
            m = e.get("message", {})
            msg_ids.add(m.get("id"))
            for c in m.get("content", []):
                if c.get("type") != "tool_use":
                    continue
                name, inp = c.get("name", ""), c.get("input", {})
                if name.startswith("mcp__"):
                    s = dict(kind="graph", tool=name.split("__")[-1], args=inp)
                elif name == "Bash":
                    cmd = inp.get("command", "")
                    s = dict(kind="native", tool="shell", ops=classify_command(cmd), cmd=cmd[:300],
                             piped=bool(re.search(r"\||&&|;", cmd)))
                elif name in ("Grep", "Glob"):
                    s = dict(kind="native", tool=name, ops=["search"], cmd=json.dumps(inp)[:300], piped=False)
                elif name == "Read":
                    s = dict(kind="native", tool=name, ops=["read"], path=inp.get("file_path"), piped=False)
                else:
                    s = dict(kind="native", tool=name, ops=["other"], piped=False)
                pending[c.get("id")] = s
                steps.append(s)
        elif e.get("type") == "user":
            for c in (e.get("message", {}).get("content") or []):
                if isinstance(c, dict) and c.get("type") == "tool_result" and c.get("tool_use_id") in pending:
                    out = c.get("content")
                    if isinstance(out, list):
                        out = " ".join(x.get("text", "") for x in out if isinstance(x, dict))
                    pending[c["tool_use_id"]]["out"] = str(out or "")
        elif e.get("type") == "result":
            u = e.get("usage", {})
            usage = dict(uncached=u.get("input_tokens", 0), cached=u.get("cache_read_input_tokens", 0),
                         write=u.get("cache_creation_input_tokens", 0), output=u.get("output_tokens", 0))
    return steps, len(msg_ids), usage


def steps_agy(path):
    steps, requests = [], 0
    usage = dict(uncached=0, cached=0, write=0, output=0)
    for e in _jsonl(path):
        s = e.get("step_update")
        if not s or s.get("state") != "DONE":
            continue
        if s.get("step_type") == "agent_response":
            requests += 1
            u = s.get("usage", {})
            usage["uncached"] += u.get("input_tokens", 0)
            usage["cached"] += u.get("cache_read_tokens", 0)
            usage["output"] += u.get("output_tokens", 0) + u.get("thinking_tokens", 0)
        elif s.get("step_type") == "tool":
            info = s.get("tool_info", {})
            name, par, out = s.get("tool_name", ""), info.get("parameters", {}), str(info.get("output", ""))
            if name == "call_mcp_tool":
                steps.append(dict(kind="graph", tool=par.get("ToolName"), args=par.get("Arguments"), out=out))
            elif name == "read_file" and "/antigravity-cli/mcp/" in str(par.get("Path", "")):
                steps.append(dict(kind="discovery", tool="read_tool_schema", ops=["discovery"], piped=False, out=out))
            elif name == "run_command":
                cmd = par.get("CommandLine", "")
                steps.append(dict(kind="native", tool="shell", ops=classify_command(cmd), cmd=cmd[:300],
                                  piped=bool(re.search(r"\||&&|;", cmd)), out=out))
            elif name in ("read_file", "view_file"):
                steps.append(dict(kind="native", tool=name, ops=["read"], path=par.get("Path"), piped=False, out=out))
            elif name in ("grep_search", "find_by_name", "list_dir", "codebase_search"):
                steps.append(dict(kind="native", tool=name, ops=["search"], cmd=json.dumps(par)[:300], piped=False, out=out))
            else:
                steps.append(dict(kind="native", tool=name, ops=["other"], piped=False, out=out))
    return steps, requests, usage


PARSE = {"codex": steps_codex, "claude-haiku": steps_claude, "gemini-hydrogen": steps_agy}


# ---------------------------------------------------------------- per-run features

def _needles(task):
    """Short strings that must all appear in a tool output for it to hold the answer. None: cannot tell."""
    if task["type"] == "number":
        return None
    exp = task["expect"] if isinstance(task["expect"], list) else [task["expect"]]
    out = []
    for e in exp:
        s = str(e).split(":")[0]
        s = re.split(r"[./#]", s.rstrip("/"))
        s = [x for x in s if x and x not in ("py", "ts", "js", "java", "mjs")]
        out.append(s[-1] if s else str(e))
    return out


def features(r, task):
    d = RUNS / r["round"] / f"{r['arm']}-{r['task_id']}-{r['repeat']}" / "turn1.out"
    if not d.exists():
        return None
    steps, requests, usage = PARSE[r["model"]](d)
    p = PRICE[r["model"]]
    cost_parts = {k: usage.get(k, 0) * p[k if k != "uncached" else "input"] / 1e6 for k in ("uncached", "cached", "write", "output")}
    graph_idx = [i for i, s in enumerate(steps) if s["kind"] == "graph"]
    native = [s for s in steps if s["kind"] == "native"]
    first_graph = graph_idx[0] if graph_idx else None
    # first graph output that holds every expected item (offline use of the key: retrospective only)
    needles, sufficient_at = _needles(task), None
    if needles and graph_idx:
        seen = ""
        for i in graph_idx:
            seen += " " + steps[i].get("out", "")
            if all(n in seen for n in needles):
                sufficient_at = i
                break
    reads = [s.get("path") for s in native if "read" in s["ops"] and s.get("path")]
    return dict(
        round=r["round"], model=r["model"], arm=r["arm"], task_id=r["task_id"], repo=r["repo"], kind=task["kind"],
        type=task["type"], repeat=r["repeat"], correct=r["correct"] in (True, "True"), cost=float(r["cost"]),
        requests=requests, steps=len(steps), native=len(native), graph=len(graph_idx),
        discovery=sum(s["kind"] == "discovery" for s in steps),
        search=sum("search" in s["ops"] for s in native), read=sum("read" in s["ops"] for s in native),
        piped=sum(bool(s.get("piped")) for s in native),
        first=steps[0]["kind"] if steps else "none",
        native_after_graph=sum(1 for s in steps[first_graph + 1:] if s["kind"] == "native") if first_graph is not None else None,
        graph_sufficient=None if needles is None or not graph_idx else sufficient_at is not None,
        calls_after_sufficient=(len(steps) - sufficient_at - 1) if sufficient_at is not None else None,
        native_after_sufficient=sum(1 for s in steps[sufficient_at + 1:] if s["kind"] == "native") if sufficient_at is not None else None,
        repeated_reads=len(reads) - len(set(reads)),
        tok_uncached=usage.get("uncached", 0), tok_cached=usage.get("cached", 0), tok_write=usage.get("write", 0),
        tok_output=usage.get("output", 0), **{f"cost_{k}": round(v, 6) for k, v in cost_parts.items()},
        commands=[s.get("cmd") or s.get("path") or json.dumps(s.get("args"))[:200] for s in steps][:12],
    )


# ---------------------------------------------------------------- report

def mean(xs):
    xs = [x for x in xs if x is not None]
    return st.mean(xs) if xs else None


def fmt(x, nd=1):
    return "n/a" if x is None else f"{x:,.{nd}f}"


def by_task(rows, arm):
    g = defaultdict(list)
    for r in rows:
        if r["arm"] == arm:
            g[r["task_id"]].append(r)
    return g


def cpc(rows):
    c = sum(r["correct"] for r in rows)
    return sum(r["cost"] for r in rows) / max(c, 0.5)


def boot(tasks, f, n=5000, seed=7):
    rng = random.Random(seed)
    vals = sorted(f([rng.choice(tasks) for _ in tasks]) for _ in range(n))
    return vals[int(0.025 * n)], vals[int(0.975 * n)]


def report(R, out):
    L = ["# Phase D0: why native search beats JDogo Code on some models (offline)", "",
         "Source: the Phase C locked runs' saved transcripts. No model was run for this analysis. "
         "Codex's CLI does not report model requests per run, so that column is n/a for Codex.", ""]
    models = sorted({r["model"] for r in R})

    L += ["## 1. What each arm does per run (means)", "",
          "| model | arm | runs | $/run | model requests | tool calls | native: search / read | piped shell cmds | graph calls | schema reads | uncached in | cached in | output |",
          "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for m in models:
        for a in ARMS:
            rs = [r for r in R if r["model"] == m and r["arm"] == a]
            if not rs:
                continue
            L.append(f"| {m} | {a} | {len(rs)} | ${mean([r['cost'] for r in rs]):.4f} | {fmt(mean([r['requests'] for r in rs]))} | "
                     f"{fmt(mean([r['steps'] for r in rs]))} | {fmt(mean([r['search'] for r in rs]))} / {fmt(mean([r['read'] for r in rs]))} | "
                     f"{fmt(mean([r['piped'] for r in rs]))} | {fmt(mean([r['graph'] for r in rs]))} | {fmt(mean([r['discovery'] for r in rs]))} | "
                     f"{fmt(mean([r['tok_uncached'] for r in rs]),0)} | {fmt(mean([r['tok_cached'] for r in rs]),0)} | {fmt(mean([r['tok_output'] for r in rs]),0)} |")

    L += ["", "## 2. Where JDogo Code's extra cost comes from (JDogo Code minus native, $ per run)", "",
          "Cost split by token class at list price. Positive = JDogo Code pays more.", "",
          "| model | total Δ | uncached input | cached input | cache writes | output | Δ model requests | Δ tool calls |", "|---|---|---|---|---|---|---|---|"]
    for m in models:
        j = [r for r in R if r["model"] == m and r["arm"] == "jdogo_code"]
        n = [r for r in R if r["model"] == m and r["arm"] == "native"]
        if not j or not n:
            continue
        dd = {k: mean([r[k] for r in j]) - mean([r[k] for r in n]) for k in ("cost", "cost_uncached", "cost_cached", "cost_write", "cost_output", "steps")}
        dr = (mean([r["requests"] for r in j]) - mean([r["requests"] for r in n])) if j[0]["requests"] is not None else None
        L.append(f"| {m} | {dd['cost']:+.4f} | {dd['cost_uncached']:+.4f} | {dd['cost_cached']:+.4f} | {dd['cost_write']:+.4f} | {dd['cost_output']:+.4f} | {fmt(dr, 2)} | {dd['steps']:+.2f} |")

    L += ["", "## 3. Does the agent keep going after the graph already answered?", "",
          "A graph answer counts as sufficient when every expected item appears in the graph output so far "
          "(retrospective, uses the key; number questions excluded).", "",
          "| model | arm | runs with a checkable graph answer | graph output sufficient | of those, kept calling native tools | native calls after sufficient (mean) | $/run when it stopped | $/run when it kept going |",
          "|---|---|---|---|---|---|---|---|"]
    for m in models:
        for a in ("graphify", "jdogo_code"):
            rs = [r for r in R if r["model"] == m and r["arm"] == a and r["graph_sufficient"] is not None]
            if not rs:
                continue
            suf = [r for r in rs if r["graph_sufficient"]]
            kept = [r for r in suf if r["native_after_sufficient"]]
            stopped = [r for r in suf if not r["native_after_sufficient"]]
            L.append(f"| {m} | {a} | {len(rs)} | {len(suf)} ({100*len(suf)/len(rs):.0f}%) | {len(kept)} ({100*len(kept)/max(len(suf),1):.0f}%) | "
                     f"{fmt(mean([r['native_after_sufficient'] for r in suf]))} | ${fmt(mean([r['cost'] for r in stopped]),4)} | ${fmt(mean([r['cost'] for r in kept]),4)} |")

    L += ["", "## 4. By question kind: cost per correct answer, JDogo Code vs native", "",
          "Δ = JDogo Code / native − 1, with a 95% interval from resampling the questions of that kind.", "",
          "| kind | questions | " + " | ".join(f"{m} Δ" for m in models) + " |", "|---|---|" + "---|" * len(models)]
    kinds = sorted({r["kind"] for r in R})
    winners = defaultdict(dict)
    for k in kinds:
        cells, nq = [], len({r["task_id"] for r in R if r["kind"] == k})
        for m in models:
            rs = [r for r in R if r["model"] == m and r["kind"] == k]
            jt, nt = by_task(rs, "jdogo_code"), by_task(rs, "native")
            tasks = sorted(set(jt) & set(nt))
            if not tasks:
                cells.append("n/a")
                continue
            f = lambda ts: cpc([x for t in ts for x in jt[t]]) / cpc([x for t in ts for x in nt[t]]) - 1
            d = f(tasks)
            lo, hi = boot(tasks, f) if len(tasks) > 1 else (d, d)
            winners[m][k] = "jdogo_code" if d < 0 else "native"
            cells.append(f"{100*d:+.0f}% [{100*lo:+.0f}, {100*hi:+.0f}]")
        L.append(f"| {k} | {nq} | " + " | ".join(cells) + " |")

    L += ["", "## 5. Wrong JDogo Code answers, by cause", "",
          "Automatic first pass: graph output held the answer but the reply was wrong (agent error); graph output lacked it and the "
          "agent did not search (no fallback); lacked it and the agent searched but still missed (fallback failed); number questions "
          "cannot be checked this way.", "",
          "| model | wrong | graph had it, agent wrong | graph lacked it, no fallback | graph lacked it, fallback failed | no graph call | number question |", "|---|---|---|---|---|---|---|"]
    wrong_examples = []
    for m in models:
        w = [r for r in R if r["model"] == m and r["arm"] == "jdogo_code" and not r["correct"]]
        c = Counter()
        for r in w:
            if r["graph"] == 0:
                c["nograph"] += 1
            elif r["graph_sufficient"] is None:
                c["number"] += 1
            elif r["graph_sufficient"]:
                c["agent"] += 1
            elif r["native_after_graph"]:
                c["fallback_failed"] += 1
            else:
                c["no_fallback"] += 1
            wrong_examples.append(r)
        L.append(f"| {m} | {len(w)} | {c['agent']} | {c['no_fallback']} | {c['fallback_failed']} | {c['nograph']} | {c['number']} |")
    wt = Counter(r["task_id"] for r in wrong_examples)
    L += ["", "Questions with the most wrong JDogo Code runs: " + ", ".join(f"`{t}` ({n})" for t, n in wt.most_common(8)), ""]

    L += ["## 6. Choosing the arm per question: upper bound and a realistic router", "",
          "Oracle: for each question, the arm with the lowest cost per correct answer, chosen after the fact (an upper bound, not achievable). "
          "Kind router: choose the arm per question kind from half the questions, score it on the other half (2-fold by question, 200 random splits); "
          "it uses only the question's kind, never the key.", "",
          "| model | native $/correct | JDogo Code $/correct | oracle $/correct | kind router $/correct (mean of splits) |", "|---|---|---|---|---|"]
    for m in models:
        rs = [r for r in R if r["model"] == m]
        per = {a: by_task(rs, a) for a in ("native", "jdogo_code")}
        tasks = sorted(set(per["native"]) & set(per["jdogo_code"]))
        if not tasks:
            continue
        best = {t: min(("native", "jdogo_code"), key=lambda a: cpc(per[a][t])) for t in tasks}
        orc = cpc([x for t in tasks for x in per[best[t]][t]])
        kind_of = {t: per["native"][t][0]["kind"] for t in tasks}
        rng, scores = random.Random(11), []
        for _ in range(200):
            sh = tasks[:]
            rng.shuffle(sh)
            halves = (sh[: len(sh) // 2], sh[len(sh) // 2:])
            picked = []
            for train, test in (halves, halves[::-1]):
                choice = {}
                for k in set(kind_of.values()):
                    tr = [t for t in train if kind_of[t] == k]
                    choice[k] = min(("native", "jdogo_code"), key=lambda a: cpc([x for t in tr for x in per[a][t]])) if tr else "native"
                picked += [x for t in test for x in per[choice[kind_of[t]]][t]]
            scores.append(cpc(picked))
        L.append(f"| {m} | ${cpc([x for t in tasks for x in per['native'][t]]):.4f} | ${cpc([x for t in tasks for x in per['jdogo_code'][t]]):.4f} | ${orc:.4f} | ${st.mean(scores):.4f} |")

    L += ["", "## 7. Example traces", ""]
    for m in models:
        ex = [r for r in R if r["model"] == m and r["arm"] == "jdogo_code" and r["graph_sufficient"] and (r["native_after_sufficient"] or 0) >= 3]
        if ex:
            r = max(ex, key=lambda r: r["native_after_sufficient"])
            L += [f"**{m}, `{r['task_id']}` rep {r['repeat']}**: the graph answered at step "
                  f"{r['steps'] - r['calls_after_sufficient']}, then {r['native_after_sufficient']} native calls followed; ${r['cost']:.4f}, correct={r['correct']}.", "",
                  "```", *[str(c) for c in r["commands"]], "```", ""]
        nv = [r for r in R if r["model"] == m and r["arm"] == "native" and r["correct"]]
        if nv:
            r = min(nv, key=lambda r: r["cost"])
            L += [f"**{m}, native, cheapest correct run** (`{r['task_id']}`): {r['steps']} tool calls, ${r['cost']:.4f}.", "", "```", *[str(c) for c in r["commands"]], "```", ""]
    L = [re.sub(r"\S*/runs/[^/]+/[^/]+/cwd/", "", x).replace(str(Path.home()) + "/", "~/") for x in L]
    (out / "report.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--rounds", default="c-locked-codex,c-locked-haiku,c-locked-gemini")
    ap.add_argument("--out", default=str(HERE / "results" / "phase_d0"))
    a = ap.parse_args()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    by = {t["id"]: t for t in T.ALL_TASKS}
    R = []
    for rnd in a.rounds.split(","):
        for line in (HERE / "results" / rnd / "raw_runs.jsonl").read_text().splitlines():
            r = json.loads(line)
            if r.get("error") not in (None, "None"):
                continue
            r["correct"] = T.score(by[r["task_id"]], r["answer"])
            f = features(r, by[r["task_id"]])
            if f:
                R.append(f)
    (out / "runs.jsonl").write_text("".join(json.dumps(r) + "\n" for r in R).replace(str(Path.home()) + "/", "~/").replace(str(Path.home()), "~").replace("-" + Path.home().name + "-", "-USER-"))
    report(R, out)


if __name__ == "__main__":
    main()
