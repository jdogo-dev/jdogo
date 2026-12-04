#!/usr/bin/env python3
"""Powered row-numbering test: numbered vs plain, 3 repeats each, with a same-prompt noise control.

    python3 scripts/power_report.py [model ...]
"""
import collections
import json
import os
import random
import sys

os.environ.setdefault("JDOGO_CASES", "cases_power")
os.environ.setdefault("JDOGO_RUNS", "runs_power")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import summarize as S  # noqa: E402


def boot(cases, f, n=4000, seed=1):
    """95% interval of f over a case bootstrap."""
    r = random.Random(seed)
    vals = sorted(f([r.choice(cases) for _ in cases]) for _ in range(n))
    return vals[int(0.025 * n)], vals[int(0.975 * n)]


def main(only):
    cases, man, logs, models = S.load()
    for m, L in logs.items():
        if only and m not in only:
            continue
        R = collections.defaultdict(dict)
        for r in L["records"]:
            R[r["case"]][r["arm"]] = r["correct"]
        ids = [k for k, v in R.items() if len(v) == 6]
        if not ids:
            continue
        num = lambda cs: sum(sum(R[c][a] for a in ("NUM_A", "NUM_B", "NUM_C")) for c in cs) / (3 * len(cs))
        pla = lambda cs: sum(sum(R[c][a] for a in ("PLAIN_A", "PLAIN_B", "PLAIN_C")) for c in cs) / (3 * len(cs))
        diff = lambda cs: 100 * (num(cs) - pla(cs))
        ctrl = lambda cs: 100 * sum(R[c]["NUM_A"] - R[c]["NUM_B"] for c in cs) / len(cs)
        flips = sum(R[c]["NUM_A"] != R[c]["NUM_B"] for c in ids)
        lo, hi = boot(ids, diff)
        clo, chi = boot(ids, ctrl)
        print(f"### {m}: {len(ids)} questions x 6 calls, billed ${L['billed']:.3f}\n")
        print("| | Numbered (3 runs) | Plain (3 runs) | Numbered minus plain (95% CI) |")
        print("|---|---|---|---|")
        by = collections.defaultdict(list)
        for c in ids:
            by[cases[c]["block"]].append(c)
        for name, cs in [("All", ids)] + sorted(by.items()):
            l2, h2 = boot(cs, diff)
            print(f"| {name} ({len(cs)}) | {100 * num(cs):.1f}% | {100 * pla(cs):.1f}% | {diff(cs):+.1f} pts ({l2:+.1f} to {h2:+.1f}) |")
        print(f"\nNoise control, the same numbered prompt twice (A vs B): {ctrl(ids):+.1f} pts ({clo:+.1f} to {chi:+.1f}); "
              f"the answer flipped between right and wrong on {flips} of {len(ids)} questions.")
        tok = collections.defaultdict(list)
        for r in L["records"]:
            tok[r["arm"][:3]].append(r.get("prompt_tokens") or 0)
        print(f"Input tokens per call: numbered {sum(tok['NUM']) / len(tok['NUM']):,.0f}, plain "
              f"{sum(tok['PLA']) / len(tok['PLA']):,.0f} ({100 * (sum(tok['NUM']) / sum(tok['PLA']) - 1):+.1f}%)\n")


if __name__ == "__main__":
    main(sys.argv[1:])
