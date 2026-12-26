"""Consolidated Codex comparison: raw JSON (A), generic JSON deltas (E), old JDogo D, new JDogo D.

Only turns that all four sessions of a workload completed without a harness error count. Per arm and workload:
cost, correct, stale, cost per correct answer, snapshots, arithmetic/listing query use and model requests on those
turns (estimated as tool calls + 1 per turn: each tool call is one model round trip). Money spent on failed turns stays in the phase ledgers (spend.json); it is not in these per-turn figures.
Usage: python3 l2_consolidated.py > results/l2/l2b2/consolidated.json
"""
import json, os, sys
from pathlib import Path

HERE = Path(__file__).parent
ARMS = [("A", ("l2b",), "A"), ("E", ("l2b2", "l2b"), "E"), ("D_old", ("l2b",), "D"), ("D_new", ("l2b2",), "D")]
# E uses no proxy, so its sessions from either phase are the same arm; the best one counts.


def best(phases, model, arm, wl):
    pick = None
    lines = [l for ph in phases for l in open(HERE / "results" / "l2" / ph / "sessions.jsonl")]
    for l in lines:
        r = json.loads(l)
        if (r["model"], r["arm"], r["workload"]) == (model, arm, wl):
            if pick is None or (r["complete"], len(r["turns"])) > (pick["complete"], len(pick["turns"])):
                pick = r
    return pick


def ctx_usage(r, turns):
    """Snapshots, arithmetic and listing answers among the given turns."""
    p = os.path.expanduser(r["run_dir"]) + "/tool_log.jsonl"
    if not os.path.exists(p):
        return 0, 0, 0
    log = [json.loads(x) for x in open(p) if x.strip()]
    snaps = arith = listing = 0
    for t in turns:
        for c in log[int(t["log_from"]):int(t["log_to"])]:
            if c.get("tool") != "jdogo_ctx":
                continue
            op = (c.get("args") or {}).get("op")
            text = c.get("text") or ""
            snaps += op == "snapshot"
            arith += op == "query" and '"derived_columns"' in text
            listing += op == "query" and '"listing":true' in text
    return snaps, arith, listing


def main():
    model = "codex"
    out = {"model": model, "workloads": {}}
    for wl in ("k8s", "orders", "stats"):
        rs = {name: best(phs, model, arm, wl) for name, phs, arm in ARMS}
        if any(v is None for v in rs.values()):
            out["workloads"][wl] = {"missing": [k for k, v in rs.items() if v is None]}
            continue
        ok = [{t["turn"] for t in r["turns"] if not t.get("error")} for r in rs.values()]
        matched = sorted(set.intersection(*ok), key=int)
        row = {"matched_turns": len(matched)}
        for name, r in rs.items():
            T = [t for t in r["turns"] if t["turn"] in matched]
            cost = sum(float(t["cost"] or 0) for t in T)
            corr = sum(1 for t in T if t["correct"])
            snaps, arith, listing = ctx_usage(r, T)
            row[name] = {"cost": round(cost, 4), "correct": corr, "stale": sum(1 for t in T if t["stale"]),
                         "cost_per_correct": round(cost / corr, 4) if corr else None, "snapshots": snaps,
                         "arith_queries": arith, "listing_queries": listing,
                         "model_requests_est": sum(int(t.get("tool_calls") or 0) + 1 for t in T),
                         "tool_output_tokens": sum(int(t.get("tool_output_tokens") or 0) for t in T),
                         "uncached_prompt_tokens": sum(int(t.get("prompt_tokens") or 0) - int(t.get("cached_tokens") or 0) for t in T),
                         "complete_session": r["complete"]}
        out["workloads"][wl] = row
    json.dump(out, sys.stdout, indent=1)


if __name__ == "__main__":
    main()
