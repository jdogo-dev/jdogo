#!/usr/bin/env python3
"""Summarize L1 replays: state errors, routes, and tool-output tokens per session by arm and change rate.

    python3 l1_report.py results/l1/replay.jsonl [results/l1/replay_small.jsonl ...]   # writes results/l1/REPORT.md
"""
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

ARMS = "ABCDEF"
NAMES = {"A": "raw JSON", "B": "encoding only", "C": "handles", "D": "handles + deltas", "E": "JSON handles + deltas", "F": "deltas only"}


def summarize(path):
    rows = [json.loads(x) for x in Path(path).read_text().splitlines() if x.strip()]
    L = [f"## {Path(path).name}", "", f"{len(rows)} tool calls replayed. State errors: **{sum(r.get('ok') is False for r in rows)}** "
         f"(not checked: {sum(r.get('ok') is None for r in rows)}, arm E).", ""]
    bad = [r for r in rows if r.get("ok") is False]
    for r in bad[:15]:
        L.append(f"- {r['arm']} {r['workload']} {r['schedule']} turn {r['turn']} {r['tool']} ({r.get('route')}): {r.get('error') or r.get('diff')}")
    if bad:
        L.append("")
    tot = defaultdict(int)
    routes = defaultdict(Counter)
    for r in rows:
        tot[(r["schedule"], r["workload"], r["arm"])] += r["tokens"] or 0
        routes[(r["schedule"], r["arm"])][r.get("route")] += 1
    schedules = list(dict.fromkeys(r["schedule"] for r in rows))
    workloads = list(dict.fromkeys(r["workload"] for r in rows))
    arms = [a for a in ARMS if any(r["arm"] == a for r in rows)]
    L += ["Tool-output tokens for a whole session (every whole-table tool called once per turn; summed over workloads). "
          "C and D exclude the `jdogo_ctx` questions a model would add.", "",
          "| schedule | " + " | ".join(f"{a} {NAMES[a]}" for a in arms) + " | D / A |", "|---|" + "---|" * (len(arms) + 1)]
    for s in schedules:
        vals = {a: sum(tot[(s, w, a)] for w in workloads) for a in arms}
        ratio = f"{100 * vals['D'] / vals['A']:.1f}%" if vals.get("A") and "D" in vals else "n/a"
        L.append(f"| {s} | " + " | ".join(f"{vals[a]:,}" for a in arms) + f" | {ratio} |")
    L += ["", "Routes of arm D per schedule (handle = a new handle card, patch, unchanged):", ""]
    for s in schedules:
        L.append(f"- {s}: " + ", ".join(f"{k} {v}" for k, v in routes[(s, 'D')].most_common()))
    return L + [""]


if __name__ == "__main__":
    out = ["# L1 offline replay", "", "No model was called. Proxy: @jdogo/mcp-proxy 4.3.1 (vendor/jdogo-v431-119288f).", ""]
    for p in sys.argv[1:]:
        out += summarize(p)
    restart = Path(__file__).resolve().parent / "results" / "l1" / "restart.json"
    if restart.exists():
        out += ["## Proxy restart (arm D, --context-dir)", ""]
        for k, ev in json.loads(restart.read_text()).items():
            out.append(f"- {k}: " + "; ".join(f"process {e['proxy_process']} turn {e['turn']} {e['route']}{'' if e['ok'] else ' STATE ERROR'}" for e in ev))
        out.append("")
    p = Path(__file__).resolve().parent / "results" / "l1" / "REPORT.md"
    p.write_text("\n".join(out) + "\n")
    print("\n".join(out))
