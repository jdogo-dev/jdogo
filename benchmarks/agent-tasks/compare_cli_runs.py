#!/usr/bin/env python3
"""Before and after an instruction change: two CLI runs (cli_bench.py) on the same tasks.

    python3 compare_cli_runs.py runs-cli runs-cli-v2

Answers are graded again with the current scorer. It prints, for the tasks the newer run covers:

- each format in the older run and in the newer one (solved, input, output and tool-output tokens);
- the same formats paired across the two runs by model, task and repeat;
- JDogo against each format inside the newer run, paired, as in analyze_cli.py.

Across runs the pairs are not the same calls (provider load, caching and the model's sampling differ), so a
difference there counts only if it is larger than the same format's own drift between the runs.
"""
import collections
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import agent  # noqa: E402
from analyze_cli import NAMES, compare, token_ci  # noqa: E402

EXPECT = {t["id"]: t["expect"] for t in agent.build_tasks("http://127.0.0.1:PORT")}


def load(d, tasks=None):
    out = []
    for f in sorted((HERE / d).glob("*.jsonl")):
        for line in f.read_text().splitlines():
            r = json.loads(line)
            if r.get("error") or r.get("bypass") or (tasks and r["task"] not in tasks):
                continue
            r["solved"] = agent.grade(r.get("answer"), EXPECT[r["task"]])
            r.setdefault("input", 0)
            r.setdefault("output", 0)
            out.append(r)
    return out


def table(old, new):
    print("| Format | Run | Runs | Solved | Input tokens | Output tokens | Tool-output tokens |")
    print("|---|---|---|---|---|---|---|")
    for arm in agent.ARMS:
        for name, rs in (("before", old), ("after", new)):
            x = [r for r in rs if r["arm"] == arm]
            print(f"| {NAMES[arm]} | {name} | {len(x)} | {sum(r['solved'] for r in x)} | {sum(r['input'] for r in x):,} "
                  f"| {sum(r['output'] for r in x):,} | {sum(r['tool_tokens'] for r in x):,} |")


def drift(old, new):
    """The same format, before against after, paired by model, task and repeat."""
    print("\n| Format | Pairs | Solved before / after | Input tokens, after vs before (95% CI) | Output tokens |")
    print("|---|---|---|---|---|")
    for arm in agent.ARMS:
        a = {(r["model"], r["task"], r["repeat"]): r for r in old if r["arm"] == arm}
        b = {(r["model"], r["task"], r["repeat"]): r for r in new if r["arm"] == arm}
        keys = sorted(a.keys() & b.keys())
        if not keys:
            continue
        pairs = [{"proxy": b[k], "direct": a[k]} for k in keys]  # token_ci compares "proxy" with the named key
        lo, hi = token_ci(pairs, "direct")
        ia, ib = sum(a[k]["input"] for k in keys), sum(b[k]["input"] for k in keys)
        oa, ob = sum(a[k]["output"] for k in keys), sum(b[k]["output"] for k in keys)
        print(f"| {NAMES[arm]} | {len(keys)} | {sum(a[k]['solved'] for k in keys)} / {sum(b[k]['solved'] for k in keys)} "
              f"| {100 * (ib / ia - 1):+.1f}% ({lo:+.1f} to {hi:+.1f}) | {100 * (ob / max(oa, 1) - 1):+.1f}% |")


def main():
    old_dir, new_dir = sys.argv[1], sys.argv[2]
    new = load(new_dir)
    tasks = {r["task"] for r in new}
    old = load(old_dir, tasks)
    print(f"Tasks: {len(tasks)}. Runs: before {len(old)}, after {len(new)}.\n")
    table(old, new)
    drift(old, new)
    compare(new, "JDogo against each format, after the change (paired inside the newer run)")
    compare(old, "The same, before the change (same tasks)")
    by_model = collections.defaultdict(list)
    for r in new:
        by_model[r["model"]].append(r)
    for m, rs in by_model.items():
        compare(rs, f"After the change: {m}")


if __name__ == "__main__":
    main()
