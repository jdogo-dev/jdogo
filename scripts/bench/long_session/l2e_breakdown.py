#!/usr/bin/env python3
"""L2e descriptive breakdown (not a pre-registered criterion): D4's increment over D3, kept apart from both proxy
arms' improvement over raw JSON (A). Reads the same paired cells as l2e_report.py and the proxy's tool logs.

    python3 l2e_breakdown.py l2e     # writes results/l2/<phase>/l2e_breakdown.json and prints the tables

Every number is descriptive. The acceptance criteria F1-F7 and the decision come only from l2e_report.py.
"""
import json
import os
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ARMS = ("A", "D3", "D4")
NEW_SELECTORS = ("at", "from", "to", "label")  # D4-only addressing (D3 already has `version`)
NEW_OPS = ("history", "checkpoint")


def load(phase):
    d = HERE / "results" / "l2" / phase
    exf = d / "excluded.json"
    excluded = {(x["arm"], x["workload"], x["seed"], x["started"]) for x in json.loads(exf.read_text())} if exf.exists() else set()
    recs = [json.loads(x) for x in (d / "sessions.jsonl").read_text().splitlines() if x.strip()]
    recs = [r for r in recs if r.get("complete") and r.get("questions") == 3 and r["arm"] in ARMS
            and (r["arm"], r["workload"], r["seed"], r.get("started")) not in excluded]
    by = {}
    for r in recs:
        by[(r["workload"], r["seed"], r["arm"])] = r
    cells = sorted({(w, s) for (w, s, a) in by if all((w, s, x) in by for x in ARMS)})
    return d, by, cells


def tool_log(rec):
    p = Path(rec["run_dir"].replace("~", os.environ["HOME"], 1)) / "tool_log.jsonl"
    return [json.loads(x) for x in p.read_text().splitlines() if x.strip()] if p.exists() else []


def session_stats(rec):
    turns = rec["turns"]
    cat = lambda c: [t for t in turns if t.get("category") == c]  # noqa: E731
    log = tool_log(rec) if rec["arm"] != "A" else []
    new_sel = new_ops = version_param = 0
    temporal_turns = set()
    for t in turns:
        for e in log[t["log_from"]:t["log_to"]]:
            if e.get("tool") != "jdogo_ctx":
                continue
            a = e.get("args") or {}
            if a.get("op") in NEW_OPS:
                new_ops += 1
                temporal_turns.add(t["turn"])
            if any(a.get(k) is not None for k in NEW_SELECTORS):
                new_sel += 1
                temporal_turns.add(t["turn"])
            if a.get("version") is not None:
                version_param += 1
    time_q = [t for t in turns if t.get("category") in ("historical", "expired", "unavailable")]
    post = [t for t in turns if t.get("after_compaction") and t.get("category") == "current"]
    return {
        "correct": sum(t["correct"] for t in turns), "n": len(turns), "cost": rec["cost"],
        "hist_correct": sum(t["correct"] for t in cat("historical")), "hist_n": len(cat("historical")),
        "unavail_correct": sum(t["correct"] for t in cat("unavailable")), "unavail_n": len(cat("unavailable")),
        "expired_correct": sum(t["correct"] for t in cat("expired")), "expired_n": len(cat("expired")),
        "post_stale": sum(bool(t.get("stale")) for t in post), "post_n": len(post),
        "model_requests": rec.get("model_requests") or sum(t.get("model_requests") or 0 for t in turns),
        "refreshes": sum(t.get("refreshed") or 0 for t in turns),
        "tool_calls": rec.get("tool_calls") or sum(t.get("tool_calls") or 0 for t in turns),
        "new_selector_calls": new_sel, "new_op_calls": new_ops, "version_param_calls": version_param,
        "time_q_n": len(time_q), "time_q_with_temporal": sum(t["turn"] in temporal_turns for t in time_q),
    }


def agg(rows, num, den):
    d = sum(r[den] for r in rows)
    return None if d == 0 else sum(r[num] for r in rows) / d


def boot(cells, fn, n=2000, seed=20261228):
    rnd = random.Random(seed)
    vals = []
    for _ in range(n):
        v = fn([rnd.choice(cells) for _ in cells])
        if v is not None:
            vals.append(v)
    if not vals:
        return None
    vals.sort()
    return [round(vals[int(0.025 * len(vals))], 4), round(vals[int(0.975 * len(vals)) - 1], 4)]


def main(phase):
    d, by, cells = load(phase)
    S = {k: session_stats(r) for k, r in by.items() if (k[0], k[1]) in cells}

    def arm_rows(a, cs):
        return [S[(w, s, a)] for (w, s) in cs]

    def metric(a, cs, m):
        rows = arm_rows(a, cs)
        if m == "accuracy":
            return agg(rows, "correct", "n")
        if m == "historical":
            return agg(rows, "hist_correct", "hist_n")
        if m == "unavailable":
            return agg(rows, "unavail_correct", "unavail_n")
        if m == "expired":
            return agg(rows, "expired_correct", "expired_n")
        if m == "post_stale":
            return agg(rows, "post_stale", "post_n")
        if m == "cost_per_correct":
            c = sum(r["correct"] for r in rows)
            return None if c == 0 else sum(r["cost"] for r in rows) / c
        if m == "requests_per_session":
            return sum(r["model_requests"] for r in rows) / len(rows)
        if m == "refreshes_per_session":
            return sum(r["refreshes"] for r in rows) / len(rows)
        raise KeyError(m)

    metrics = ("accuracy", "historical", "unavailable", "expired", "post_stale", "cost_per_correct",
               "requests_per_session", "refreshes_per_session")
    table = {a: {m: metric(a, cells, m) for m in metrics} for a in ARMS}

    def diff(a, b, m):
        def f(cs):
            x, y = metric(a, cs, m), metric(b, cs, m)
            return None if x is None or y is None else x - y
        return {"point": f(cells), "ci95": boot(cells, f)}

    def ratio(a, b, m):
        def f(cs):
            x, y = metric(a, cs, m), metric(b, cs, m)
            return None if x is None or not y else x / y - 1
        return {"point": f(cells), "ci95": boot(cells, f)}

    increment = {m: diff("D4", "D3", m) for m in ("accuracy", "historical", "unavailable", "expired", "post_stale",
                                                  "requests_per_session", "refreshes_per_session")}
    increment["cost_per_correct_rel"] = ratio("D4", "D3", "cost_per_correct")
    over_raw = {a: {"accuracy_pp": diff(a, "A", "accuracy"), "historical_pp": diff(a, "A", "historical"),
                    "cost_per_correct_rel": ratio(a, "A", "cost_per_correct")} for a in ("D3", "D4")}
    per_workload = {w: {a: {"accuracy": metric(a, [c for c in cells if c[0] == w], "accuracy"),
                            "historical": metric(a, [c for c in cells if c[0] == w], "historical"),
                            "cost_per_correct": metric(a, [c for c in cells if c[0] == w], "cost_per_correct")}
                        for a in ARMS} for w in sorted({c[0] for c in cells})}
    d4 = arm_rows("D4", cells)
    d3 = arm_rows("D3", cells)
    adoption = {
        "D4_time_questions": sum(r["time_q_n"] for r in d4),
        "D4_time_questions_using_temporal": sum(r["time_q_with_temporal"] for r in d4),
        "D4_new_selector_calls": sum(r["new_selector_calls"] for r in d4),
        "D4_history_or_checkpoint_calls": sum(r["new_op_calls"] for r in d4),
        "D4_version_param_calls": sum(r["version_param_calls"] for r in d4),
        "D3_version_param_calls": sum(r["version_param_calls"] for r in d3),
    }
    l2e = d / "l2e_check.json"
    exact = {}
    if l2e.exists():
        for s in json.loads(l2e.read_text()):
            for k, v in (s.get("by_class") or {}).items():
                exact[k] = exact.get(k, 0) + v
    out = {"cells": len(cells), "arms": table, "D4_minus_D3": increment, "proxy_over_raw": over_raw,
           "per_workload": per_workload, "temporal_adoption": adoption, "D4_resolution_classes": exact}
    (d / "l2e_breakdown.json").write_text(json.dumps(out, indent=1))

    f = lambda v: "-" if v is None else f"{v:.3f}"  # noqa: E731
    print(f"{len(cells)} paired cells")
    print(f"{'arm':4} " + " ".join(f"{m[:12]:>12}" for m in metrics))
    for a in ARMS:
        print(f"{a:4} " + " ".join(f"{f(table[a][m]):>12}" for m in metrics))
    print("D4 - D3:")
    for k, v in increment.items():
        print(f"  {k}: {f(v['point'])} CI95 {v['ci95']}")
    print("proxy over raw:", json.dumps(over_raw))
    print("adoption:", adoption)
    print("D4 resolution classes:", exact)


if __name__ == "__main__":
    main(sys.argv[1])
