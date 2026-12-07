#!/usr/bin/env python3
"""Tables for the agent-task runs in runs/: solved tasks, tokens, billed cost and cost per solved task, per model
and arm, plus a paired comparison (same task, model and repeat) with an exact McNemar test.

Two scorings: strict (the last line says "ANSWER: <expected>", as December scored) and value (the expected values
appear anywhere in the final reply). The stored reply is its last 300 characters.

    python3 analyze.py            # markdown tables
"""
import collections
import json
import math
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import agent  # noqa: E402

TASKS = {t["id"]: t for t in agent.build_tasks()}


def value_ok(text, expect):
    got = agent.canon(text)
    for want in expect:
        w = agent.canon(want)
        try:
            x = float(w)
            if not any(abs(float(n) - x) < 0.006 for n in re.findall(r"-?\d+(?:\.\d+)?", got)):
                return False
        except ValueError:
            if w not in got:
                return False
    return True


def mcnemar_p(b, c):
    """Exact two-sided McNemar p-value for b and c discordant pairs."""
    n = b + c
    if n == 0:
        return 1.0
    k = min(b, c)
    p = sum(math.comb(n, i) for i in range(k + 1)) / 2 ** n
    return min(1.0, 2 * p)


def acc_ci(b, c, n):
    """95% interval for the paired difference in solve rate (JDogo minus other), in points: (b - c) / n."""
    if n == 0:
        return 0.0, 0.0, 0.0
    d = (b - c) / n
    se = math.sqrt(max(b + c - (b - c) ** 2 / n, 0)) / n
    return 100 * d, 100 * (d - 1.96 * se), 100 * (d + 1.96 * se)


def cost_ci(full, other, reps=2000):
    """95% bootstrap interval (pairs resampled, seed 1) for JDogo's billed cost relative to the other arm, in %."""
    import random
    rnd = random.Random(1)
    vals = []
    for _ in range(reps):
        s = [rnd.choice(full) for _ in full]
        co = sum(p[other]["cost"] for p in s)
        if co > 0:
            vals.append(100 * (sum(p["proxy"]["cost"] for p in s) / co - 1))
    vals.sort()
    return vals[int(0.025 * len(vals))], vals[int(0.975 * len(vals)) - 1]


# PLAN.md criterion 3: the tasks whose JSON tool output is 5,000 tokens or more in the mock run
BIG = {"fetch_audit_opened", "fetch_first_event", "fetch_order", "fetch_profile_login", "fetch_sensor_at", "fetch_sensor_max",
       "fs_audit_closer", "fs_audit_notes", "fs_first_logout", "fs_order_customer", "fs_patch_user", "fs_profile_city",
       "sqlite_audit_account", "sqlite_order_lookup", "sqlite_patch_address", "sqlite_profile_company"}


def main():
    recs = agent.read_runs()
    if "--big" in sys.argv:
        recs = [r for r in recs if r["task"] in BIG]
        print("Subgroup: the 16 large-result tasks (PLAN.md criterion 3)")
    for r in recs:
        r["value"] = value_ok(r.get("answer"), TASKS[r["task"]]["expect"])
    models = sorted({r["model"] for r in recs})
    print(f"{len(recs)} task runs, billed ${sum(r['cost'] for r in recs):.4f}\n")
    print("| Model | Arm | Solved (strict) | Solved (value) | Tool-output tokens | Prompt tokens | Billed | Cost per solved task |")
    print("|---|---|---|---|---|---|---|---|")
    for m in models + ["all"]:
        for arm in agent.ARMS:
            rs = [r for r in recs if r["arm"] == arm and (m == "all" or r["model"] == m)]
            if not rs:
                continue
            s = sum(r["solved"] for r in rs)
            v = sum(r["value"] for r in rs)
            cost = sum(r["cost"] for r in rs)
            name = "**all**" if m == "all" else m
            print(f"| {name} | {arm} | {s}/{len(rs)} | {v}/{len(rs)} | {sum(r['tool_tokens'] for r in rs):,} | "
                  f"{sum(r['prompt_tokens'] for r in rs):,} | ${cost:.4f} | {'$%.5f' % (cost / s) if s else '—'} |")
    # paired: same model, task and repeat; JDogo (proxy) against each other arm
    pairs = collections.defaultdict(dict)
    for r in recs:
        pairs[(r["model"], r["task"], r.get("repeat", 0))][r["arm"]] = r
    arms = [a for a in agent.ARMS if any(r["arm"] == a for r in recs)]
    print("\nJDogo (proxy) against each arm, paired by model, task and repeat:\n")
    print("| Against | Pairs | Solved JDogo / other | Only JDogo / only other | McNemar p | Accuracy difference, points (95% CI) | Prompt tokens | Billed (95% CI) | Cost per solved task, JDogo / other |")
    print("|---|---|---|---|---|---|---|---|---|")
    for other in [a for a in arms if a != "proxy"]:
        full = [p for p in pairs.values() if "proxy" in p and other in p]
        if not full:
            continue
        sj = sum(p["proxy"]["solved"] for p in full); so = sum(p[other]["solved"] for p in full)
        b = sum(1 for p in full if p["proxy"]["solved"] and not p[other]["solved"])
        c = sum(1 for p in full if p[other]["solved"] and not p["proxy"]["solved"])
        tj = sum(p["proxy"]["prompt_tokens"] for p in full); to = sum(p[other]["prompt_tokens"] for p in full)
        cj = sum(p["proxy"]["cost"] for p in full); co = sum(p[other]["cost"] for p in full)
        d, lo, hi = acc_ci(b, c, len(full))
        clo, chi = cost_ci(full, other)
        print(f"| {other} | {len(full)} | {sj} / {so} | {b} / {c} | {mcnemar_p(b, c):.3f} | {d:+.1f} ({lo:+.1f} to {hi:+.1f}) | "
              f"{100 * (tj / to - 1):+.1f}% | {100 * (cj / co - 1):+.1f}% ({clo:+.1f} to {chi:+.1f}) | "
              f"${cj / max(sj, 1):.5f} / ${co / max(so, 1):.5f} |")
    print("\nPer task: solved per arm, and prompt tokens per arm (all models and repeats):")
    for t in TASKS:
        line = []
        for a in arms:
            rs = [r for r in recs if r["task"] == t and r["arm"] == a]
            if rs:
                line.append(f"{a} {sum(r['solved'] for r in rs)}/{len(rs)} {sum(r['prompt_tokens'] for r in rs):,}")
        if line:
            print(f"- {t}: " + " | ".join(line))
    errs = [r for r in recs if r.get("error")]
    if errs:
        print(f"\nErrors ({len(errs)}):")
        for r in errs[:10]:
            print(f"- {r['model']} {r['task']} {r['arm']}: {r['error'][:120]}")


if __name__ == "__main__":
    main()
