#!/usr/bin/env python3
"""One model: held-out D4 (new data) next to the same model's run 2 D4, and the candidate fixes.

    python3 scripts/holdout_model.py deepseek/deepseek-v4.1-flash
"""
import collections
import importlib
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
HARD = "null_vs_absent"


def load(cases_dir, runs_dir):
    os.environ["JDOGO_CASES"], os.environ["JDOGO_RUNS"] = cases_dir, runs_dir
    for m in ("run", "summarize"):
        sys.modules.pop(m, None)
    S = importlib.import_module("summarize")
    cases, man, logs, models = S.load()
    S.resolve_auto(logs)
    return S, cases, logs


def table(model, cases, logs, block="d4"):
    if model not in logs:
        return None, None
    by = collections.defaultdict(dict)
    for r in logs[model]["records"]:
        if cases[r["case"]]["block"] == block:
            by[r["arm"]][r["case"]] = r
    return by, logs[model]["billed"]


def acc(rs, cases, hard=False):
    rs = [r for k, r in rs.items() if not hard or HARD in cases[k]["question_type"]]
    return sum(r["correct"] for r in rs), len(rs)


def main(model):
    S, hc, hl = load("cases_holdout", "runs_holdout")
    H, billed = table(model, hc, hl)
    _, mc, ml = load("cases", "runs_v2")
    M, _ = table(model, mc, ml)
    M = M or {}
    if H is None:
        sys.exit("no held-out records for " + model)
    f = lambda c: f"{c[0]}/{c[1]} ({100 * c[0] / c[1]:.0f}%)" if c[1] else "-"
    print(f"### {model}  (held-out billed ${billed:.3f})\n")
    print("| Arm | Run 2 D4 | Held-out D4 | Held-out null vs missing | Avg input tokens |")
    print("|---|---|---|---|---|")
    for a, name in [("JSON", "JSON"), ("JDOGO", "JDogo (now)"), ("JDOGO_GATED", "JDogo, count-only numbering"),
                    ("JDOGO_NULLWORD", "JDogo, null as word"), ("ASK_AUTO", "ask() auto")]:
        h = H.get(a, {})
        toks = sum((r.get("prompt_tokens") or 0) + (r.get("fallback_tokens") or 0) for r in h.values()) / max(1, len(h))
        print(f"| {name} | {f(acc(M.get(a, {}), mc)) if a in M else 'not run'} | {f(acc(h, hc))} | "
              f"{f(acc(h, hc, True))} | {toks:,.0f} |")
    print("\n| Comparison (held-out, paired) | Accuracy | Difference (95% CI) | p |")
    print("|---|---|---|---|")
    for a, b in [("JDOGO", "JSON"), ("ASK_AUTO", "JSON"), ("JDOGO_GATED", "JDOGO"), ("JDOGO_NULLWORD", "JDOGO"),
                 ("JDOGO_NULLWORD", "JSON")]:
        A, B = H.get(a, {}), H.get(b, {})
        common = set(A) & set(B)
        if not common:
            continue
        c = S.paired({k: A[k]["correct"] for k in common}, {k: B[k]["correct"] for k in common})
        print(f"| {a} vs {b} | {sum(A[k]['correct'] for k in common)} vs {sum(B[k]['correct'] for k in common)} "
              f"| {c['diff_pts']:+} pts ({c['ci95'][0]} to {c['ci95'][1]}) | {c['p']} |")
    if M.get("JDOGO") and M.get("JSON"):
        gm = acc(M["JDOGO"], mc)[0] - acc(M["JSON"], mc)[0]
        gh = acc(H["JDOGO"], hc)[0] - acc(H["JSON"], hc)[0]
        print(f"\nJDogo minus JSON: run 2 {gm:+d} of 90, held-out {gh:+d} of 90")


if __name__ == "__main__":
    main(sys.argv[1])
