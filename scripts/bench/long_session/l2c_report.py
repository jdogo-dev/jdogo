#!/usr/bin/env python3
"""L2c report: the metrics and acceptance criteria of PREREGISTRATION_L2C.md, computed from the phase's records only.

    python3 l2c_report.py l2c        # writes results/l2/<phase>/l2c_report.json and prints the tables

Pooled per arm over its complete sessions. A session that stopped early (harness error, cap) is listed and left out
of the pooled numbers; paired tables use only (workload, seed) pairs every arm completed. Three layers:
  JDogo efficiency    tool-output tokens, proxy correctness (l2c_check.json, proxy_check.json), refreshes
  agent efficiency    correct, stale before/after compaction, recovery on changed-data turns, model requests, tool calls
  provider economics  actual cost (as the CLI reported it) and a standardized cost from prices.json under two fixed
                      cache assumptions: the measured split, and no cache at all (every input token uncached)
"""
import json
import os
import sys
from pathlib import Path

os.environ.setdefault("LS_SCALE", "0.27")
os.environ.setdefault("LS_QUESTIONS", "2")
import ls_sessions as SESS  # noqa: E402

HERE = Path(__file__).resolve().parent
ARMS = ["A", "D0", "D1", "D2"]
COMPACT_AFTER = 15


def trap_turns(workload, seed):
    """Turns whose right answer differs from an earlier turn's (an agent holding old data would answer wrongly)."""
    return {t["turn"] for t in SESS.session(workload, seed) if t["stale"]}


def std_cost(turns, prices, no_cache):
    """Dollars at the pinned per-million prices, from the CLI's own token split; None without the split."""
    tot = 0.0
    for t in turns:
        u, w, r, o = (t.get(k) for k in ("uncached_input_tokens", "cache_write_tokens", "cache_read_tokens", "completion_tokens"))
        if None in (u, w, r, o):
            return None
        if no_cache:
            tot += (u + w + r) * prices["input"] + o * prices["output"]
        else:
            tot += u * prices["input"] + w * prices["cache_write"] + r * prices["cache_read"] + o * prices["output"]
    return tot / 1e6


def pooled(recs, prices):
    turns = [t for r in recs for t in r["turns"]]
    n = len(turns)
    correct = sum(bool(t["correct"]) for t in turns)
    cost = sum(r["cost"] for r in recs)
    traps = [t for r in recs for t in r["turns"] if t["turn"] in trap_turns(r["workload"], r["seed"])]
    out = {
        "sessions": len(recs), "turns": n, "correct": correct, "accuracy": correct / n if n else None,
        "stale": sum(bool(t["stale"]) for t in turns),
        "stale_before_compaction": sum(bool(t["stale"]) for t in turns if t["turn"] <= COMPACT_AFTER),
        "stale_after_compaction": sum(bool(t["stale"]) for t in turns if t["turn"] > COMPACT_AFTER),
        "turns_after_compaction": sum(1 for t in turns if t["turn"] > COMPACT_AFTER),
        "trap_turns": len(traps), "trap_correct": sum(bool(t["correct"]) for t in traps),
        "cost_actual": round(cost, 4), "cost_per_correct_actual": round(cost / correct, 5) if correct else None,
        "tool_calls": sum(t.get("tool_calls") or 0 for t in turns),
        "tool_output_tokens": sum(t.get("tool_output_tokens") or 0 for t in turns),
        "ctx_calls": sum(len(t.get("ctx_ops") or []) for t in turns),
        "snapshots": sum((t.get("ctx_ops") or []).count("snapshot") for t in turns),
        "refresh_asks": sum(len(t.get("refresh_asks") or []) for t in turns),
        "refreshed": sum(t.get("refreshed") or 0 for t in turns),
        "refresh_failed": sum(t.get("refresh_failed") or 0 for t in turns),
    }
    out["trap_recovery"] = out["trap_correct"] / out["trap_turns"] if out["trap_turns"] else None
    for k in ("model_requests", "uncached_input_tokens", "cache_write_tokens", "cache_read_tokens", "completion_tokens"):
        vals = [t.get(k) for t in turns]
        out[k] = sum(vals) if vals and all(v is not None for v in vals) else None
    if prices:
        for label, nc in (("measured_cache", False), ("no_cache", True)):
            c = std_cost(turns, prices, nc)
            out[f"cost_std_{label}"] = round(c, 4) if c is not None else None
            out[f"cost_per_correct_std_{label}"] = round(c / correct, 5) if c is not None and correct else None
    return out


def criteria(arm, p, A, D0, checks):
    """The pre-registered criteria for one candidate arm (D1 or D2) against A and D0."""
    c = {}
    c["C1_stale_not_above_A"] = p["stale"] <= A["stale"]
    c["C2_cost_per_correct_20pct_below_A"] = (p["cost_per_correct_actual"] is not None and A["cost_per_correct_actual"] is not None
                                              and p["cost_per_correct_actual"] <= 0.8 * A["cost_per_correct_actual"])
    c["C3_accuracy_within_5pp_of_A"] = p["accuracy"] >= A["accuracy"] - 0.05
    c["C4_zero_silent_proxy_errors"] = checks.get("silent", {}).get(arm, 0) == 0 and checks.get("view_errors", {}).get(arm, 0) == 0
    c["C5_zero_unauthorized_refreshes"] = checks.get("unauthorized", {}).get(arm, 0) == 0
    # not evaluable when D0 itself has fewer than 5 stale answers after compaction (pre-registered floor)
    c["C6_post_compaction_stale_30pct_below_D0"] = (None if D0["stale_after_compaction"] < 5
                                                    else p["stale_after_compaction"] <= 0.7 * D0["stale_after_compaction"])
    c["C7_trap_recovery_not_below_D0_minus_5pp"] = (p["trap_recovery"] is not None and D0["trap_recovery"] is not None
                                                    and p["trap_recovery"] >= D0["trap_recovery"] - 0.05)
    c["all"] = all(v is not False for v in c.values())  # a not-evaluable criterion (None) is reported, not required
    return c


def main(phase):
    d = HERE / "results" / "l2" / phase
    recs = [json.loads(x) for x in (d / "sessions.jsonl").read_text().splitlines() if x.strip()]
    prices_path = d / "prices.json"
    prices = json.loads(prices_path.read_text()) if prices_path.exists() else None
    complete = [r for r in recs if r["complete"]]
    left_out = [{k: r[k] for k in ("model", "arm", "workload", "seed")} | {"turns": len(r["turns"])} for r in recs if not r["complete"]]
    checks = {"silent": {}, "unauthorized": {}, "view_errors": {}, "unlabelled": {}}
    if (d / "l2c_check.json").exists():
        for r in json.loads((d / "l2c_check.json").read_text()):
            checks["silent"][r["arm"]] = checks["silent"].get(r["arm"], 0) + len(r["silent_errors"])
            checks["unauthorized"][r["arm"]] = checks["unauthorized"].get(r["arm"], 0) + len(r["unauthorized"])
            checks["unlabelled"][r["arm"]] = checks["unlabelled"].get(r["arm"], 0) + r["unlabelled"]
    if (d / "proxy_check.json").exists():
        for r in json.loads((d / "proxy_check.json").read_text()):
            checks["view_errors"][r["arm"]] = checks["view_errors"].get(r["arm"], 0) + len(r["errors"])
    by_arm = {a: pooled([r for r in complete if r["arm"] == a], prices) for a in ARMS if any(r["arm"] == a for r in complete)}
    pairs = sorted({(r["workload"], r["seed"]) for r in complete if all(
        any(x["arm"] == a and x["workload"] == r["workload"] and x["seed"] == r["seed"] for x in complete) for a in ARMS)})
    paired = {a: pooled([r for r in complete if r["arm"] == a and (r["workload"], r["seed"]) in pairs], prices) for a in ARMS} if pairs else {}
    verdicts = {}
    if all(a in by_arm for a in ARMS):
        for a in ("D1", "D2"):
            verdicts[a] = criteria(a, by_arm[a], by_arm["A"], by_arm["D0"], checks)
    per_session = [{k: r.get(k) for k in ("arm", "workload", "seed", "correct", "stale", "cost", "tool_output_tokens",
                                           "model_requests", "refresh_asks", "complete")} for r in recs]
    report = {"phase": phase, "prices": prices, "left_out": left_out, "pooled": by_arm, "paired_pairs": pairs,
              "paired": paired, "checks": checks, "criteria": verdicts, "per_session": per_session}
    (d / "l2c_report.json").write_text(json.dumps(report, indent=1))
    cols = ["sessions", "correct", "accuracy", "stale", "stale_before_compaction", "stale_after_compaction", "trap_recovery",
            "cost_actual", "cost_per_correct_actual", "tool_output_tokens", "model_requests", "tool_calls", "refresh_asks", "refreshed"]
    print("arm  " + "  ".join(cols))
    for a, p in by_arm.items():
        print(f"{a:4} " + "  ".join(f"{p[c]:.3f}" if isinstance(p[c], float) else str(p[c]) for c in cols))
    for a, c in verdicts.items():
        print(a, "PASS" if c["all"] else "FAIL", {k: v for k, v in c.items() if k != "all"})
    if left_out:
        print("left out (incomplete):", left_out)
    if not prices:
        print("no prices.json: standardized costs not computed")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
