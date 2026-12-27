#!/usr/bin/env python3
"""4.4 RC check with Codex (RC44_CODEX_PLAN.md): per-pair accuracy and cost, and the three checks.

    python3 rc44_report.py [phase]      # default rc44-codex; needs l2_proxy_check.py and l2c_check.py run first
Writes results/l2/<phase>/rc44_report.json and prints a summary.
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent


def main(phase="rc44-codex"):
    d = HERE / "results" / "l2" / phase
    last = {}
    for line in open(d / "sessions.jsonl"):
        r = json.loads(line)
        k = (r["arm"], r["workload"], r["seed"])
        if k not in last or r["started"] > last[k]["started"]:
            last[k] = r
    sessions = []
    for (arm, wl, seed), r in sorted(last.items(), key=lambda x: (x[0][2], x[0][1], x[0][0])):
        n = len(r["turns"])
        correct = sum(1 for t in r["turns"] if t["correct"])
        stale = sum(1 for t in r["turns"] if t["stale"])
        errors = sum(1 for t in r["turns"] if t.get("error"))
        sessions.append({"arm": arm, "workload": wl, "seed": seed, "complete": bool(r.get("complete")), "turns": n,
                         "correct": correct, "stale": stale, "turn_errors": errors, "cost": round(r["cost"], 4),
                         "cost_per_correct": round(r["cost"] / correct, 4) if correct else None,
                         "stopped_at_cap": r.get("stopped_at_cap"),
                         "refreshed_turns": sum(1 for t in r["turns"] if t.get("refreshed"))})
    pairs = []
    for wl, seed in sorted({(s["workload"], s["seed"]) for s in sessions}, key=lambda x: (x[1], x[0])):
        a = next((s for s in sessions if (s["arm"], s["workload"], s["seed"]) == ("A", wl, seed)), None)
        b = next((s for s in sessions if (s["arm"], s["workload"], s["seed"]) == ("D3RC", wl, seed)), None)
        p = {"workload": wl, "seed": seed, "complete": bool(a and b and a["complete"] and b["complete"])}
        if p["complete"]:
            p["accuracy_ok"] = b["correct"] >= a["correct"]
            p["cost_per_correct_ok"] = (b["cost_per_correct"] is not None and
                                        (a["cost_per_correct"] is None or b["cost_per_correct"] <= a["cost_per_correct"]))
        pairs.append(p)
    proxy = json.loads((d / "proxy_check.json").read_text()) if (d / "proxy_check.json").exists() else None
    refresh = json.loads((d / "l2c_check.json").read_text()) if (d / "l2c_check.json").exists() else None
    state_errors = None if proxy is None else sum(len(x["errors"]) for x in (proxy if isinstance(proxy, list) else proxy.get("sessions", [])))
    rs = None if refresh is None else (refresh if isinstance(refresh, list) else refresh.get("sessions", []))
    checks = {
        "proxy_state_errors": state_errors,
        "silent_errors": None if rs is None else sum(len(x["silent_errors"]) for x in rs),
        "unauthorized_refreshes": None if rs is None else sum(len(x["unauthorized"]) for x in rs),
        "automatic_historical_refreshes": None if rs is None else sum(len(x.get("historical_automatic", [])) for x in rs),
        "pairs_complete": sum(p["complete"] for p in pairs),
        "pairs_accuracy_ok": sum(1 for p in pairs if p.get("accuracy_ok")),
        "pairs_cost_per_correct_ok": sum(1 for p in pairs if p.get("cost_per_correct_ok")),
    }
    tot = {}
    for arm in ("A", "D3RC"):
        ss = [s for s in sessions if s["arm"] == arm and s["complete"]]
        c, cost, n = sum(s["correct"] for s in ss), sum(s["cost"] for s in ss), sum(s["turns"] for s in ss)
        tot[arm] = {"sessions": len(ss), "correct": c, "questions": n, "cost": round(cost, 4),
                    "cost_per_correct": round(cost / c, 4) if c else None, "stale": sum(s["stale"] for s in ss)}
    out = {"phase": phase, "sessions": sessions, "pairs": pairs, "totals": tot, "checks": checks,
           "spend": json.loads((d / "spend.json").read_text())["total"]}
    (d / "rc44_report.json").write_text(json.dumps(out, indent=1) + "\n")
    for s in sessions:
        print(f"{s['arm']:5} {s['workload']:6} {s['seed']}  {s['correct']:2}/{s['turns']} correct, {s['stale']} stale, "
              f"${s['cost']:.3f}{'' if s['complete'] else '  INCOMPLETE'}")
    print(json.dumps({"totals": tot, "checks": checks, "spend": out["spend"]}, indent=1))


if __name__ == "__main__":
    main(*sys.argv[1:])
