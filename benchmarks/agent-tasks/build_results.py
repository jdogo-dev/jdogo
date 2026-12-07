#!/usr/bin/env python3
"""Collects the benchmark results into one file for the website and the playground: results/benchmark.json.

    node scenario_sizes.mjs <proxy dist> <toon module> results/sizes.json data/scn ../2026-12/datasets
    python3 build_results.py                 # reads results/sizes.json, runs-cli-v3/ and runs-scn/

benchmark.json holds, each as plain rows a page can chart:

- sizes:   tokens of each dataset in each format (o200k_base, no model involved);
- budget:  how many rows of a dataset fit in a token budget, per format;
- parts:   tokens of a result the server cut by lines or characters, per format (spec 2.4 rule 3.10);
- volume:  what 1,000 calls cost in input tokens and dollars, per format, read once or carried through a 5-step task;
- chat:    the chat runs (chat_bench.py): a question and the data in one message, no tools; each run with its CLI and
           the model that was called, totals per CLI and format, and JDogo against each format;
- agent:   the agent-CLI runs, summed per CLI, category and format, and JDogo against each format, paired by task
           and repeat with a bootstrap 95% interval. `uncached` is input not read from the provider's cache (the part
           billed at full price); `cost` is the dollar cost Claude Code reports (other CLIs report none).

It also prints the tables of RESULTS-scenarios.md.
"""
import collections
import datetime
import json
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import agent  # noqa: E402
import chat_bench  # noqa: E402
import scenarios  # noqa: E402

WORK = Path.home() / ".cache/jdogo-cli-bench/work"
OUT = HERE / "results"
FORMATS = ("json", "minjson", "toon", "jdogo")
ARM = {"direct": "json", "minjson": "minjson", "toon": "toon", "proxy": "jdogo"}
LABEL = {"json": "JSON", "minjson": "Minified JSON", "toon": "TOON", "jdogo": "JDogo"}
PRICE = 3.0  # illustrative dollars per million input tokens
CACHE_WRITE, CACHE_READ = 1.25, 0.10  # Anthropic's multipliers for prompt caching
STEPS = 5
RUNS = {"after rules 3.9, 3.10 and 5.1": "runs-cli-v5"}
CLI_NAME = {"claude-sonnet": "Claude Code", "codex": "Codex", "agy-gemini-4-neon": "Antigravity"}


def volume(sizes):
    """1,000 calls of each dataset: tokens, and dollars for a result read once and for one carried through STEPS steps."""
    out = []
    for d in sizes["datasets"]:
        for f in FORMATS:
            t = d["tokens"][f]
            out.append({"dataset": d["name"], "format": f, "calls": 1000, "tokens_per_call": t,
                        "usd_read_once": round(1000 * t * PRICE / 1e6, 2),
                        "usd_task_no_cache": round(1000 * t * STEPS * PRICE / 1e6, 2),
                        "usd_task_cached": round(1000 * t * (CACHE_WRITE + (STEPS - 1) * CACHE_READ) * PRICE / 1e6, 2)})
    return out


def load_runs():
    expect = {t["id"]: t for t in agent.build_tasks("http://127.0.0.1:PORT")}
    cat = {t["id"]: t["category"] for t in scenarios.tasks()}
    recs = []
    for label, d in RUNS.items():
        for f in sorted((HERE / d).glob("*.jsonl")):
            for line in f.read_text().splitlines():
                r = json.loads(line)
                if r.get("error") or r["task"] not in expect:
                    continue
                cost = None
                out = WORK / d / r["model"] / str(r["repeat"]) / r["task"] / r["arm"] / "cli.out"
                if r["cli"] == "claude" and out.exists():
                    try:
                        cost = json.loads(out.read_text().split("\n--- stderr")[0]).get("total_cost_usd")
                    except json.JSONDecodeError:
                        pass
                converted = bool(r.get("rewritten"))
                recs.append({"run": label, "cli": CLI_NAME.get(r["model"], r["model"]), "task": r["task"], "repeat": r["repeat"],
                             "category": cat.get(r["task"], "lookup" if converted or r["arm"] == "direct" else "lookup"),
                             "format": ARM[r["arm"]], "solved": bool(agent.grade(r.get("answer"), expect[r["task"]]["expect"])),
                             "input": r.get("input", 0), "uncached": r.get("input", 0) - r.get("cached", 0), "output": r.get("output", 0),
                             "cost": cost, "calls": r.get("mcp_calls", 0), "turns": r.get("turns"), "tool_tokens": r.get("tool_tokens", 0),
                             "converted": converted, "seconds": round(r.get("secs", 0), 1)})
    # a pair is "converted" when the JDogo run of that task and repeat was: the unconverted ones (paged fetch results)
    # read the same text in every format
    conv = {(r["run"], r["cli"], r["task"], r["repeat"]) for r in recs if r["format"] == "jdogo" and r["converted"]}
    for r in recs:
        r["pair_converted"] = (r["run"], r["cli"], r["task"], r["repeat"]) in conv
    return recs


def ci(pairs, other, key, n=5000):
    rnd = random.Random(7)
    out = []
    for _ in range(n):
        s = [rnd.choice(pairs) for _ in pairs]
        den = sum(p[other][key] for p in s)
        if den:
            out.append(100 * (sum(p["jdogo"][key] for p in s) / den - 1))
    out.sort()
    return [round(out[int(0.025 * len(out))], 1), round(out[int(0.975 * len(out)) - 1], 1)] if out else None


def agent_tables(recs):
    groups = collections.defaultdict(lambda: collections.defaultdict(dict))
    for r in recs:
        if r["pair_converted"]:
            groups[(r["run"], r["cli"], r["category"])][(r["task"], r["repeat"])][r["format"]] = r
    totals, compare = [], []
    for (run, cli, cat), by in sorted(groups.items()):
        pairs = [p for p in by.values() if len(p) == 4]
        if not pairs:
            continue
        for f in FORMATS:
            x = [p[f] for p in pairs]
            has_cost = all(v["cost"] is not None for v in x)
            totals.append({"run": run, "cli": cli, "category": cat, "format": f, "runs": len(x), "solved": sum(v["solved"] for v in x),
                           "input": sum(v["input"] for v in x), "uncached": sum(v["uncached"] for v in x),
                           "tool_tokens": sum(v["tool_tokens"] for v in x), "calls": sum(v["calls"] for v in x),
                           "seconds": round(sum(v["seconds"] for v in x), 1),
                           "cost": round(sum(v["cost"] for v in x), 4) if has_cost else None})
        for f in FORMATS[:3]:
            row = {"run": run, "cli": cli, "category": cat, "against": f, "pairs": len(pairs),
                   "solved_jdogo": sum(p["jdogo"]["solved"] for p in pairs), "solved_other": sum(p[f]["solved"] for p in pairs)}
            keys = ["input", "uncached", "tool_tokens", "calls", "seconds"] + (["cost"] if all(v["cost"] is not None for p in pairs for v in p.values()) else [])
            for k in keys:
                den = sum(p[f][k] for p in pairs)
                row[k + "_pct"] = round(100 * (sum(p["jdogo"][k] for p in pairs) / den - 1), 1) if den else None
                row[k + "_ci"] = ci(pairs, f, k)
            compare.append(row)
    return totals, compare


def pct(row, k):
    if row.get(k + "_pct") is None:
        return "n/a"
    c = row[k + "_ci"]
    return f"{row[k + '_pct']:+.1f}% ({c[0]:+.1f} to {c[1]:+.1f})"


def main():
    sizes = json.loads((OUT / "sizes.json").read_text())
    recs = load_runs()
    totals, compare = agent_tables(recs)
    doc = {"generated": datetime.date.today().isoformat(), "tokenizer": sizes["tokenizer"],
           "formats": [{"id": f, "label": LABEL[f]} for f in FORMATS],
           "notes": {"jdogo": "as @jdogo/mcp-proxy sends it: instruction line and readable JDogo, every value in full",
                     "toon": "TOON " + sizes["toon"] + " with its one-line note", "json": "pretty JSON, 2 spaces, as most MCP servers send it",
                     "price": f"${PRICE:g} per million input tokens (illustrative); cache write x{CACHE_WRITE}, cache read x{CACHE_READ}; task of {STEPS} steps",
                     "agent": "paired by task and repeat; only pairs whose result the proxy converted; 95% bootstrap intervals"},
           "sizes": sizes["datasets"], "budget": sizes["budget"], "volume": volume(sizes),
           # how Claude counts each format, against the o200k counts above (claude_tokens.py; an estimate)
           "claude_tokens": json.loads((OUT / "claude_tokens.json").read_text()) if (OUT / "claude_tokens.json").exists() else None,
           # parts of an array (part_sizes.mjs): what a client receives when the server cuts a file by lines or characters
           "parts": json.loads((OUT / "parts.json").read_text()) if (OUT / "parts.json").exists() else [],
           "agent": {"totals": totals, "jdogo_against": compare, "runs": recs},
           # chat_bench.py: the data in the message itself, no tools; every run with the model that was called
           "chat": chat_bench.summary("runs-chat") if (HERE / "runs-chat").exists() else None}
    (OUT / "benchmark.json").write_text(json.dumps(doc, indent=1) + "\n")

    print("## Agent runs: JDogo against each format\n")
    print("| Run | CLI | Category | Against | Pairs | Solved (JDogo / other) | Uncached input | Cost | Tool calls | Time |")
    print("|---|---|---|---|---|---|---|---|---|---|")
    for r in compare:
        print(f"| {r['run']} | {r['cli']} | {r['category']} | {LABEL[r['against']]} | {r['pairs']} | {r['solved_jdogo']} / {r['solved_other']} "
              f"| {pct(r, 'uncached')} | {pct(r, 'cost')} | {pct(r, 'calls')} | {pct(r, 'seconds')} |")
    print(f"\nwrote {OUT / 'benchmark.json'}: {len(recs)} runs, {len(sizes['datasets'])} datasets")


if __name__ == "__main__":
    main()
