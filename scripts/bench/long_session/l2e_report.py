#!/usr/bin/env python3
"""L2e report: the metrics and acceptance criteria F1-F7 of PREREGISTRATION_L2E.md, from the phase's records only.

    python3 l2e_report.py l2e        # writes results/l2/<phase>/l2e_report.json and prints the tables

Complete sessions only, on the (workload, seed) cells that all three arms completed. Question categories (question set
3): current, historical (recoverable: the asked minute was a turn), expired (asked long after: the value or `unknown`
counts) and unavailable (a moment nobody observed: only `unknown` counts). 95% intervals: bootstrap over cells.
Gates F5-F7 come from l2e_check.py (D4 temporal answers) and l2c_check.py (refresh correctness, D3 and D4).
"""
import json
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ARMS = ["A", "D3", "D4"]
COMPACT_AFTER = 15
BOOT = 2000


def turns_of(recs, pred=lambda t: True):
    return [t for r in recs for t in r["turns"] if pred(t)]


def stats(recs):
    """Per-arm counts over the given sessions."""
    T = turns_of(recs)
    cat = lambda c: [t for t in T if t.get("category") == c]  # noqa: E731
    post = [t for t in T if t["turn"] > COMPACT_AFTER]
    # post-compaction stale (F2): a current question answered with an earlier turn's value, or a time-referenced one
    # answered with the value of another time
    post_stale = sum(1 for t in post if t["stale"] or t.get("temporal_mismatch"))
    cost = sum(r["cost"] for r in recs)
    correct = sum(bool(t["correct"]) for t in T)
    out = {"sessions": len(recs), "turns": len(T), "correct": correct, "accuracy": correct / len(T) if T else None,
           "stale": sum(bool(t["stale"]) for t in T), "temporal_mismatch": sum(bool(t.get("temporal_mismatch")) for t in T),
           "post_compaction_stale": post_stale, "cost": round(cost, 4), "cost_per_correct": cost / correct if correct else None}
    for c in ("current", "historical", "expired", "unavailable"):
        ts = cat(c)
        ok = sum(bool(t["correct"]) for t in ts)
        out[c] = {"n": len(ts), "correct": ok, "accuracy": ok / len(ts) if ts else None,
                  "unknown_answers": sum(bool(t.get("unknown_answer")) for t in ts),
                  "post_compaction": sum(bool(t["correct"]) for t in ts if t["turn"] > COMPACT_AFTER),
                  "post_compaction_n": sum(1 for t in ts if t["turn"] > COMPACT_AFTER)}
    out["historical_accuracy"] = out["historical"]["accuracy"]
    return out


def boot(cells, fn):
    """95% bootstrap interval of fn(sample of cells), resampling cells with replacement."""
    rng = random.Random(2026_12_28)
    vals = sorted(v for v in (fn([cells[rng.randrange(len(cells))] for _ in cells]) for _ in range(BOOT)) if v is not None)
    return [vals[int(0.025 * len(vals))], vals[int(0.975 * len(vals)) - 1]] if vals else None


def main(phase):
    base = HERE / "results" / "l2" / phase
    exf = base / "excluded.json"
    excluded = {(x["arm"], x["workload"], x["seed"], x["started"]) for x in json.loads(exf.read_text())} if exf.exists() else set()
    recs = [json.loads(x) for x in (base / "sessions.jsonl").read_text().splitlines() if x.strip()]
    recs = [r for r in recs if r.get("complete") and r["arm"] in ARMS and r.get("questions") == 3
            and (r["arm"], r["workload"], r["seed"], r.get("started")) not in excluded]
    last = {}
    for r in recs:  # a rerun of a cell replaces the earlier record
        last[(r["arm"], r["workload"], r["seed"])] = r
    cells = sorted({(w, s) for (_, w, s) in last} - {(w, s) for a in ARMS for (w, s) in {(w, s) for (_, w, s) in last} if (a, w, s) not in last})
    by = {a: [last[(a, w, s)] for (w, s) in cells] for a in ARMS}
    st = {a: stats(by[a]) for a in ARMS}
    cell_recs = [{a: last[(a, w, s)] for a in ARMS} for (w, s) in cells]

    def get(s, metric):
        return s[metric[0]][metric[1]] if isinstance(metric, tuple) else s[metric]

    def diff(metric, a, b):
        def f(cs):
            x, y = get(stats([c[a] for c in cs]), metric), get(stats([c[b] for c in cs]), metric)
            return None if x is None or y is None else x - y
        return f

    def ratio(metric, a, b):
        def f(cs):
            x, y = stats([c[a] for c in cs])[metric], stats([c[b] for c in cs])[metric]
            return None if x is None or not y else x / y - 1
        return f

    ci = {
        "D4_minus_D3_historical_accuracy": boot(cell_recs, diff("historical_accuracy", "D4", "D3")),
        "D4_minus_D3_accuracy": boot(cell_recs, diff("accuracy", "D4", "D3")),
        "D4_vs_D3_post_compaction_stale_ratio": boot(cell_recs, ratio("post_compaction_stale", "D4", "D3")),
        "D4_vs_A_cost_per_correct_ratio": boot(cell_recs, ratio("cost_per_correct", "D4", "A")),
        "D4_minus_D3_unavailable_accuracy": boot(cell_recs, diff(("unavailable", "accuracy"), "D4", "D3")),
    }
    chk = json.loads((base / "l2e_check.json").read_text()) if (base / "l2e_check.json").exists() else None
    ref = json.loads((base / "l2c_check.json").read_text()) if (base / "l2c_check.json").exists() else None
    subs = None if chk is None else sum(len(r["substitutions"]) for r in chk)
    storage = None if chk is None else sum(len(r["storage_violations"]) for r in chk)
    unauth = None if ref is None else sum(len(r["unauthorized"]) + len(r["historical_automatic"]) for r in ref if r["arm"] == "D4")
    silent = None if ref is None else sum(len(r["silent_errors"]) for r in ref if r["arm"] == "D4")
    D3, D4, A = st["D3"], st["D4"], st["A"]
    c = {
        "F1_historical_accuracy_20pp_above_D3": None if D4["historical_accuracy"] is None or D3["historical_accuracy"] is None
        else D4["historical_accuracy"] >= D3["historical_accuracy"] + 0.20,
        "F2_post_compaction_stale_30pct_below_D3": None if D3["post_compaction_stale"] < 5
        else D4["post_compaction_stale"] <= 0.7 * D3["post_compaction_stale"],
        "F3_accuracy_not_below_D3_minus_3pp": None if D4["accuracy"] is None else D4["accuracy"] >= D3["accuracy"] - 0.03,
        "F4_cost_per_correct_20pct_below_A": None if D4["cost_per_correct"] is None or A["cost_per_correct"] is None
        else D4["cost_per_correct"] <= 0.8 * A["cost_per_correct"],
        "F5_zero_incorrect_historical_substitutions": None if subs is None else subs == 0 and (silent or 0) == 0,
        "F6_zero_unauthorized_refreshes": None if unauth is None else unauth == 0,
        "F7_zero_storage_violations": None if storage is None else storage == 0,
    }
    c["all"] = all(v is True for v in c.values())
    # decision table (section 9): the first row that applies
    if c["F5_zero_incorrect_historical_substitutions"] is False or c["F7_zero_storage_violations"] is False or c["F6_zero_unauthorized_refreshes"] is False:
        decision = "reject until resolved (correctness or storage violation)"
    elif c["all"]:
        decision = "passes every gate: prepare a cross-model confirmation proposal (separate approval)"
    elif c["F1_historical_accuracy_20pp_above_D3"] is False or c["F2_post_compaction_stale_30pct_below_D3"] is False:
        decision = "fails the historical-retrieval or freshness gate: stop temporal expansion"
    elif c["F4_cost_per_correct_20pct_below_A"] is False or c["F3_accuracy_not_below_D3_minus_3pp"] is False:
        decision = "better historical accuracy but a cost or overall-accuracy gate fails: keep experimental, no expansion"
    else:
        decision = "a gate could not be evaluated: report, no expansion"
    out = {"phase": phase, "cells": cells, "arms": st, "ci95": ci, "criteria": c, "decision": decision,
           "checks": {"substitutions": subs, "storage_violations": storage, "unauthorized_or_automatic_historical": unauth,
                      "silent_errors_D4": silent}}
    (base / "l2e_report.json").write_text(json.dumps(out, indent=1))
    print(f"{len(cells)} paired cells")
    print(f"{'arm':4} {'acc':>6} {'hist':>6} {'expired':>8} {'unavail':>8} {'stale':>6} {'post-c stale':>12} {'$':>7} {'$/correct':>9}")
    for a in ARMS:
        s = st[a]
        f = lambda v: "-" if v is None else f"{v:.1%}"  # noqa: E731
        cpc = "-" if s["cost_per_correct"] is None else f"{s['cost_per_correct']:.3f}"
        print(f"{a:4} {f(s['accuracy']):>6} {f(s['historical']['accuracy']):>6} {f(s['expired']['accuracy']):>8} {f(s['unavailable']['accuracy']):>8} "
              f"{s['stale']:>6} {s['post_compaction_stale']:>12} {s['cost']:>7.2f} {cpc:>9}")
    for k, v in ci.items():
        print(f"  CI95 {k}: {v}")
    for k, v in c.items():
        print(f"  {k}: {v}")
    print("decision:", decision)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
