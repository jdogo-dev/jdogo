"""Matched-turn comparisons for L2b / L2b' (Amendment 3).

For each pair of sessions (same model, workload, seed) only turns that both completed without a harness error count.
Per (phase, model, arm, workload) the complete session is used, else the longest partial one; the others are listed as
excluded. Usage: python3 l2_matched.py > results/l2/l2b2/matched.json
"""
import json, sys
from pathlib import Path

HERE = Path(__file__).parent
def load(phase):
    best, dropped = {}, []
    for l in open(HERE / "results" / "l2" / phase / "sessions.jsonl"):
        r = json.loads(l); k = (r["model"], r["arm"], r["workload"])
        cur = best.get(k)
        rank = lambda x: (x["complete"], len(x["turns"]))
        if cur is None or rank(r) > rank(cur):
            if cur: dropped.append(cur)
            best[k] = r
        else: dropped.append(r)
    return best, dropped

old, old_drop = load("l2b")
new, new_drop = load("l2b2")
ok = lambda t: not t.get("error")
def pair(x, y):
    tx = {t["turn"]: t for t in x["turns"] if ok(t)}; ty = {t["turn"]: t for t in y["turns"] if ok(t)}
    m = sorted(set(tx) & set(ty), key=int)
    c = lambda T: sum(float(T[i]["cost"] or 0) for i in m)
    k = lambda T: sum(1 for i in m if T[i]["correct"])
    s = lambda T: sum(1 for i in m if T[i]["stale"])
    return {"turns": len(m), "cost": [round(c(tx), 4), round(c(ty), 4)], "correct": [k(tx), k(ty)], "stale": [s(tx), s(ty)],
            "change": round(c(tx) / c(ty) - 1, 3) if c(ty) else None}

COMPARE = [  # (label, model, (src, arm), (src, arm))
    ("D new vs A", "codex", ("new", "D"), ("old", "A")),
    ("D new vs D old", "codex", ("new", "D"), ("old", "D")),
    ("D new vs E", "codex", ("new", "D"), ("new", "E")),
    ("E vs A", "codex", ("new", "E"), ("old", "A")),
    ("D old vs E", "codex", ("old", "D"), ("new", "E")),
    ("F vs A", "codex", ("new", "F"), ("old", "A")),
    ("C new vs A", "codex", ("new", "C"), ("old", "A")),
    ("C new vs C old", "codex", ("new", "C"), ("old", "C")),
    ("D new vs A", "claude-haiku", ("new", "D"), ("old", "A")),
    ("D new vs D old", "claude-haiku", ("new", "D"), ("old", "D")),
    ("C new vs A", "claude-haiku", ("new", "C"), ("old", "A")),
    ("C new vs C old", "claude-haiku", ("new", "C"), ("old", "C")),
]
src = {"old": old, "new": new}
out = {"comparisons": [], "excluded": []}
for label, model, (sa, aa), (sb, ab) in COMPARE:
    for wl in ("k8s", "orders", "stats"):
        x = src[sa].get((model, aa, wl)); y = src[sb].get((model, ab, wl))
        if not x or not y: continue
        p = pair(x, y); p.update(model=model, label=label, workload=wl)
        out["comparisons"].append(p)
for ph, d in (("l2b", old_drop), ("l2b2", new_drop)):
    for r in d: out["excluded"].append({"phase": ph, "model": r["model"], "arm": r["arm"], "workload": r["workload"], "turns": len(r["turns"]),
                                         "reason": next((t["error"][:90] for t in r["turns"] if t.get("error")), "shorter duplicate")})
json.dump(out, sys.stdout, indent=1)
