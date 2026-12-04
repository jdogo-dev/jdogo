#!/usr/bin/env python3
"""Report for one model of the current run: per block and arm, then JDogo against the alternatives.

    python3 scripts/model_report.py deepseek/deepseek-v4.1-flash
"""
import collections
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import summarize as S  # noqa: E402

NAMES = S.ARM_NAMES
PAIRS = [("reading", "JDOGO", "JSON"), ("reading", "JDOGO", "TOON"), ("reading", "ASK_AUTO", "JSON"),
         ("e1", "ASK_SCHEMA", "JDOGO"), ("e1", "JDOGO", "TOON"),
         ("d4", "JDOGO", "JSON"), ("d4", "JDOGO", "TOON"), ("d4", "ASK_AUTO", "JSON"),
         ("ctx", "JDOGO_CTX", "JSON_PATCH"), ("gen", "JDOGO_OUT", "JSON_OUT")]
TITLES = dict(S.BLOCKS)


def main(model):
    cases, man, logs, models = S.load()
    S.resolve_auto(logs)
    if model not in logs:
        sys.exit(f"no records for {model}")
    L = logs[model]
    recs = L["records"]
    print(f"## {model}: {len(recs)}/{len(man)} cases answered or attempted, billed ${L['billed']:.4f}\n")
    print("| Block | Arm | Correct | No answer | Avg input tokens | Avg output tokens | Cost |")
    print("|---|---|---|---|---|---|---|")
    by = collections.defaultdict(list)
    for r in recs:
        by[(r["block"], r["arm"])].append(r)
    for b, _ in S.BLOCKS:
        for (bb, a), rs in by.items():
            if bb != b:
                continue
            x = S.arm_stats(rs)
            print(f"| {TITLES[b].split(' (')[0]} | {NAMES.get(a, a)} | {x['correct']}/{x['n']} ({100 * x['accuracy']:.0f}%) | "
                  f"{x['no_answer']} | {round(x['prompt_tokens'] / x['n']):,} | {x['avg_completion']:,} | ${x['cost_usd']:.4f} |")
    print("\n| Comparison | Accuracy | Difference (95% CI) | p | Input tokens | Verdict |")
    print("|---|---|---|---|---|---|")
    for b, a, c in PAIRS:
        ra = {r["case"]: r for r in by.get((b, a), [])}
        rc = {r["case"]: r for r in by.get((b, c), [])}
        if not ra or not rc:
            continue
        comp = S.paired({k: v["correct"] for k, v in ra.items()}, {k: v["correct"] for k, v in rc.items()})
        ta = sum((r.get("prompt_tokens") or 0) + (r.get("fallback_tokens") or 0) for r in ra.values())
        tc = sum(r.get("prompt_tokens") or 0 for r in rc.values())
        acc = f"{sum(r['correct'] for r in ra.values())} vs {sum(r['correct'] for r in rc.values())}"
        print(f"| {TITLES[b].split(' (')[0]}: {NAMES[a]} vs {NAMES[c]} | {acc} | {comp['diff_pts']:+} pts "
              f"({comp['ci95'][0]} to {comp['ci95'][1]}) | {comp['p']} | {100 * (ta / tc - 1):+.0f}% | "
              f"{S.verdict(comp).replace('**', '')} |")


if __name__ == "__main__":
    main(sys.argv[1])
