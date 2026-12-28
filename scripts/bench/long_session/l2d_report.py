#!/usr/bin/env python3
"""L2d report: the metrics and acceptance criteria E1-E7 of PREREGISTRATION_L2D.md, from the phase's records only.

    python3 l2d_report.py l2d        # writes results/l2/<phase>/l2d_report.json and prints the tables

Same pooling and layers as l2c_report.py (complete sessions only; paired tables on pairs all arms completed), plus the
D3 operation counters the proxy writes to insights-1.json: refreshes by trigger (agent, policy, schema), deduplicated
and rate-limited asks, unchanged replies, explicit historical asks, upstream bytes and refresh latency.
"""
import json
import sys
from pathlib import Path

from l2c_report import pooled

HERE = Path(__file__).resolve().parent
ARMS = ["A", "D2", "D3"]
MAX_REFRESHES_PER_SESSION = 24   # E7: on average at most one upstream refresh per turn
MAX_REFRESH_P90_MS = 1000        # E7: against the local benchmark server


def operations(recs):
    """Sums of the proxy's freshness counters over sessions, with the largest per-session refresh p90."""
    out = {"sessions": len(recs), "requested": 0, "refreshed": 0, "failed": 0, "timedOut": 0, "notAllowed": 0,
           "agent": 0, "policy": 0, "schema": 0, "deduplicated": 0, "rateLimited": 0, "unchanged": 0, "historicalAsks": 0,
           "upstreamBytes": 0, "max_p90_ms": None, "max_requested_in_a_session": 0}
    for r in recs:
        f = r.get("proxy_freshness") or {}
        ref = f.get("refreshes") or {}
        for k in ("requested", "refreshed", "failed", "timedOut", "notAllowed"):
            out[k] += ref.get(k, 0)
        out["max_requested_in_a_session"] = max(out["max_requested_in_a_session"], ref.get("requested", 0))
        pol = f.get("policy") or {}
        for k in ("agent", "policy", "schema", "deduplicated", "rateLimited", "unchanged", "historicalAsks", "upstreamBytes"):
            out[k] += pol.get(k, 0)
        p90 = (pol.get("latency") or {}).get("p90Ms")
        if p90 is not None:
            out["max_p90_ms"] = p90 if out["max_p90_ms"] is None else max(out["max_p90_ms"], p90)
    out["requested_per_session"] = out["requested"] / len(recs) if recs else None
    out["unchanged_share"] = out["unchanged"] / out["refreshed"] if out["refreshed"] else None
    return out


def criteria(p, A, D2, ops, checks):
    c = {}
    c["E1_stale_not_above_A"] = p["stale"] <= A["stale"]
    c["E2_accuracy_not_below_D2_minus_5pp"] = p["accuracy"] >= D2["accuracy"] - 0.05
    c["E3_cost_per_correct_20pct_below_A"] = (p["cost_per_correct_actual"] is not None and A["cost_per_correct_actual"] is not None
                                              and p["cost_per_correct_actual"] <= 0.8 * A["cost_per_correct_actual"])
    c["E4_zero_silent_proxy_errors"] = checks["silent"].get("D3", 0) == 0 and checks["view_errors"].get("D3", 0) == 0
    # E5 as pre-registered (every refreshed historical query) and as amended after the start (Amendment 1: only the
    # proxy's own refreshes of an explicit historical query; agent version+latest conflicts are reported separately)
    c["E5_original_zero_unauthorized_or_historical_refreshes"] = checks["unauthorized"].get("D3", 0) == 0 and checks["historical_refreshed"].get("D3", 0) == 0
    c["E5_amended_zero_unauthorized_or_automatic_historical_refreshes"] = checks["unauthorized"].get("D3", 0) == 0 and checks["historical_automatic"].get("D3", 0) == 0
    c["E6_post_compaction_stale_30pct_below_D2"] = (None if D2["stale_after_compaction"] < 5
                                                    else p["stale_after_compaction"] <= 0.7 * D2["stale_after_compaction"])
    c["E7_bounded_upstream_calls_and_latency"] = (ops["requested_per_session"] is not None
                                                  and ops["requested_per_session"] <= MAX_REFRESHES_PER_SESSION
                                                  and ops["max_p90_ms"] is not None and ops["max_p90_ms"] <= MAX_REFRESH_P90_MS)
    c["all"] = all(v is not False for k, v in c.items() if not k.startswith("E5_original"))  # verdict under Amendment 1  # a not-evaluable criterion (None) is reported, not required
    return c


def main(phase):
    d = HERE / "results" / "l2" / phase
    recs = [json.loads(x) for x in (d / "sessions.jsonl").read_text().splitlines() if x.strip()]
    prices = json.loads((d / "prices.json").read_text()) if (d / "prices.json").exists() else None
    excluded = json.loads((d / "excluded.json").read_text()) if (d / "excluded.json").exists() else []
    bad = {(x["arm"], x["workload"], x["seed"], x["started"]) for x in excluded}
    complete = [r for r in recs if r["complete"] and (r["arm"], r["workload"], r["seed"], r.get("started")) not in bad]
    left_out = [{k: r[k] for k in ("model", "arm", "workload", "seed")} | {"turns": len(r["turns"])} for r in recs if not r["complete"]]
    checks = {"silent": {}, "unauthorized": {}, "view_errors": {}, "unlabelled": {}, "historical_refreshed": {}, "historical_agent_conflict": {}, "historical_automatic": {}, "unchecked": {}}
    if (d / "l2c_check.json").exists():
        for r in json.loads((d / "l2c_check.json").read_text()):
            a = r["arm"]
            checks["silent"][a] = checks["silent"].get(a, 0) + len(r["silent_errors"])
            checks["unauthorized"][a] = checks["unauthorized"].get(a, 0) + len(r["unauthorized"])
            checks["unlabelled"][a] = checks["unlabelled"].get(a, 0) + r["unlabelled"]
            checks["historical_refreshed"][a] = checks["historical_refreshed"].get(a, 0) + len(r.get("historical_refreshed", []))
            for k in ("historical_agent_conflict", "historical_automatic"):
                checks[k][a] = checks[k].get(a, 0) + len(r.get(k, []))
            checks["unchecked"][a] = checks["unchecked"].get(a, 0) + r["refresh_unchecked"]
    if (d / "proxy_check.json").exists():
        for r in json.loads((d / "proxy_check.json").read_text()):
            checks["view_errors"][r["arm"]] = checks["view_errors"].get(r["arm"], 0) + len(r["errors"])
    by_arm = {a: pooled([r for r in complete if r["arm"] == a], prices) for a in ARMS if any(r["arm"] == a for r in complete)}
    ops = {a: operations([r for r in complete if r["arm"] == a]) for a in ("D2", "D3") if a in by_arm}
    for a in by_arm:  # triggers seen in the answers, per turn (harness side)
        by_arm[a]["refresh_triggers"] = {}
        for r in complete:
            if r["arm"] == a:
                for t in r["turns"]:
                    for g in t.get("refresh_triggers") or []:
                        by_arm[a]["refresh_triggers"][g] = by_arm[a]["refresh_triggers"].get(g, 0) + 1
    pairs = sorted({(r["workload"], r["seed"]) for r in complete if all(
        any(x["arm"] == a and x["workload"] == r["workload"] and x["seed"] == r["seed"] for x in complete) for a in ARMS)})
    paired = {a: pooled([r for r in complete if r["arm"] == a and (r["workload"], r["seed"]) in pairs], prices) for a in ARMS} if pairs else {}
    verdict = criteria(by_arm["D3"], by_arm["A"], by_arm["D2"], ops["D3"], checks) if all(a in by_arm for a in ARMS) else {}
    per_session = [{k: r.get(k) for k in ("arm", "workload", "seed", "correct", "stale", "cost", "tool_output_tokens",
                                           "model_requests", "refresh_asks", "complete")} for r in recs]
    report = {"phase": phase, "prices": prices, "left_out": left_out, "pooled": by_arm, "operations": ops, "paired_pairs": pairs,
              "paired": paired, "checks": checks, "criteria": {"D3": verdict} if verdict else {}, "per_session": per_session}
    (d / "l2d_report.json").write_text(json.dumps(report, indent=1))
    cols = ["sessions", "correct", "accuracy", "stale", "stale_before_compaction", "stale_after_compaction", "trap_recovery",
            "cost_actual", "cost_per_correct_actual", "tool_output_tokens", "model_requests", "tool_calls", "refreshed"]
    print("arm  " + "  ".join(cols))
    for a, p in by_arm.items():
        print(f"{a:4} " + "  ".join(f"{p[c]:.3f}" if isinstance(p[c], float) else str(p[c]) for c in cols))
    for a, o in ops.items():
        print(a, "operations", o)
    if verdict:
        print("D3", "PASS" if verdict["all"] else "FAIL", {k: v for k, v in verdict.items() if k != "all"})
    if left_out:
        print("left out (incomplete):", left_out)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
