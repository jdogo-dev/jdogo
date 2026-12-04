#!/usr/bin/env python3
"""Held-out check (cases_holdout/, runs_holdout/): new D4 data, current JDogo prompt vs JSON, ask() auto,
and the two candidate fixes. Paired comparisons on the same questions, per model and pooled.

    JDOGO_CASES=cases_holdout JDOGO_RUNS=runs_holdout python3 scripts/holdout_report.py
"""
import collections
import os
import sys

os.environ.setdefault("JDOGO_CASES", "cases_holdout")
os.environ.setdefault("JDOGO_RUNS", "runs_holdout")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import summarize as S  # noqa: E402

NAMES = {"JSON": "JSON", "JDOGO": "JDogo (now)", "JDOGO_GATED": "JDogo, count-only numbering",
         "JDOGO_NULLWORD": "JDogo, null as word", "ASK_AUTO": "ask() auto"}
PAIRS = [("JDOGO", "JSON"), ("ASK_AUTO", "JSON"), ("JDOGO_GATED", "JDOGO"), ("JDOGO_NULLWORD", "JDOGO"),
         ("JDOGO_NULLWORD", "JSON")]
HARD = "null_vs_absent"


def main():
    cases, man, logs, models = S.load()
    S.resolve_auto(logs)
    qtype = {c["id"]: c["question_type"] for c in cases.values()} if isinstance(cases, dict) else \
        {c["id"]: c["question_type"] for c in cases}
    pooled = collections.defaultdict(dict)
    print("| Model | " + " | ".join(NAMES.values()) + " | Billed |")
    print("|---|" + "---|" * (len(NAMES) + 1))
    for m, L in logs.items():
        by = collections.defaultdict(dict)
        for r in L["records"]:
            by[r["arm"]][r["case"]] = r
        cells = []
        for a in NAMES:
            rs = by.get(a, {})
            cells.append(f"{sum(r['correct'] for r in rs.values())}/{len(rs)}")
            for k, r in rs.items():
                pooled[a][(m, k)] = r
        print(f"| {m} | " + " | ".join(cells) + f" | ${L['billed']:.2f} |")
    print("\n| Comparison (pooled) | Accuracy | Difference (95% CI) | p | Input tokens | Null vs missing questions |")
    print("|---|---|---|---|---|---|")
    for a, b in PAIRS:
        A, B = pooled.get(a, {}), pooled.get(b, {})
        common = set(A) & set(B)
        if not common:
            continue
        comp = S.paired({k: A[k]["correct"] for k in common}, {k: B[k]["correct"] for k in common})
        ta = sum((A[k].get("prompt_tokens") or 0) + (A[k].get("fallback_tokens") or 0) for k in common)
        tb = sum(B[k].get("prompt_tokens") or 0 for k in common)
        hard = [k for k in common if HARD in qtype[k[1]]]
        print(f"| {NAMES[a]} vs {NAMES[b]} | {sum(A[k]['correct'] for k in common)} vs "
              f"{sum(B[k]['correct'] for k in common)} of {len(common)} | {comp['diff_pts']:+} pts "
              f"({comp['ci95'][0]} to {comp['ci95'][1]}) | {comp['p']} | {100 * (ta / tb - 1):+.0f}% | "
              f"{sum(A[k]['correct'] for k in hard)} vs {sum(B[k]['correct'] for k in hard)} of {len(hard)} |")


if __name__ == "__main__":
    main()
