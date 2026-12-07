#!/usr/bin/env python3
"""Tables for the CLI runs (cli_bench.py): solved tasks and tokens per model, tier and format, and JDogo against each
format paired by model, task and repeat. Runs where the data reached the model another way than the MCP tool
("bypass") and runs that ended in an error are left out of the comparison, and counted.

The CLIs bill no money per call, so the cost measure is the input tokens each CLI reports (cache reads included).

    python3 analyze_cli.py [runs-cli]            # markdown tables
    python3 analyze_cli.py runs-cli --debriefs   # every failed run with the model's own explanation
"""
import collections
import json
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import agent  # noqa: E402
from analyze import acc_ci, mcnemar_p  # noqa: E402

ARMS = agent.ARMS
NAMES = {"direct": "JSON", "minjson": "minified JSON", "toon": "TOON", "proxy": "JDogo"}


def load(d):
    return [json.loads(line) for f in sorted(Path(d).glob("*.jsonl")) for line in f.read_text().splitlines()]


def token_ci(pairs, other, key="input", reps=2000):
    rnd = random.Random(1)
    vals = []
    for _ in range(reps):
        s = [rnd.choice(pairs) for _ in pairs]
        o = sum(p[other][key] for p in s)
        if o > 0:
            vals.append(100 * (sum(p["proxy"][key] for p in s) / o - 1))
    vals.sort()
    return vals[int(0.025 * len(vals))], vals[int(0.975 * len(vals)) - 1]


def compare(recs, title):
    pairs = collections.defaultdict(dict)
    for r in recs:
        pairs[(r["model"], r["task"], r["repeat"])][r["arm"]] = r
    print(f"\n{title}\n")
    print("| JDogo against | Pairs | Solved JDogo / other | Only JDogo / only other | McNemar p | Accuracy, points (95% CI) "
          "| Input tokens (95% CI) | Tool-output tokens |")
    print("|---|---|---|---|---|---|---|---|")
    for other in ("direct", "minjson", "toon"):
        full = [p for p in pairs.values() if "proxy" in p and other in p]
        if not full:
            continue
        sj = sum(p["proxy"]["solved"] for p in full)
        so = sum(p[other]["solved"] for p in full)
        b = sum(1 for p in full if p["proxy"]["solved"] and not p[other]["solved"])
        c = sum(1 for p in full if p[other]["solved"] and not p["proxy"]["solved"])
        d, lo, hi = acc_ci(b, c, len(full))
        ij = sum(p["proxy"]["input"] for p in full)
        io = sum(p[other]["input"] for p in full)
        tj = sum(p["proxy"]["tool_tokens"] for p in full)
        to = sum(p[other]["tool_tokens"] for p in full)
        ilo, ihi = token_ci(full, other)
        print(f"| {NAMES[other]} | {len(full)} | {sj} / {so} | {b} / {c} | {mcnemar_p(b, c):.3f} | {d:+.1f} ({lo:+.1f} to {hi:+.1f}) "
              f"| {100 * (ij / io - 1):+.1f}% ({ilo:+.1f} to {ihi:+.1f}) | {100 * (tj / max(to, 1) - 1):+.1f}% |")


def main():
    d = next((a for a in sys.argv[1:] if not a.startswith("--")), "runs-cli")
    recs = load(HERE / d)
    expect = {t["id"]: t["expect"] for t in agent.build_tasks("http://127.0.0.1:PORT")}
    regraded = 0
    for r in recs:
        r.setdefault("input", 0)
        # graded again with the current scorer, so runs scored before a scorer fix count the same as later ones
        solved = agent.grade(r.get("answer"), expect[r["task"]])
        regraded += solved != r["solved"]
        r["solved"] = solved
    bad = [r for r in recs if r.get("error") or r.get("bypass")]
    ok = [r for r in recs if not (r.get("error") or r.get("bypass"))]
    if "--debriefs" in sys.argv:
        for r in recs:
            if r.get("debrief"):
                print(f"\n## {r['model']} / {r['task']} / {NAMES[r['arm']]} / repeat {r['repeat']}\n")
                print("Answer:", (r.get("answer") or "").strip().splitlines()[-1:] or "")
                print("\n" + r["debrief"].strip())
        return
    print(f"Regraded with the current scorer: {regraded} runs changed.\n")
    print(f"{len(recs)} task runs; compared: {len(ok)}; left out: {sum(1 for r in recs if r.get('error'))} errors, "
          f"{sum(1 for r in recs if r.get('bypass') and not r.get('error'))} bypasses\n")
    print("| Model | Tier | Format | Solved | Input tokens | Tool-output tokens | Results rewritten |")
    print("|---|---|---|---|---|---|---|")
    models = list(dict.fromkeys(r["model"] for r in recs))
    for m in models + ["all"]:
        for arm in ARMS:
            rs = [r for r in ok if r["arm"] == arm and (m == "all" or r["model"] == m)]
            if not rs:
                continue
            tier = rs[0]["tier"] if m != "all" else ""
            print(f"| {'**all**' if m == 'all' else m} | {tier} | {NAMES[arm]} | {sum(r['solved'] for r in rs)}/{len(rs)} "
                  f"| {sum(r['input'] for r in rs):,} | {sum(r['tool_tokens'] for r in rs):,} | {sum(r['rewritten'] for r in rs)} |")
    compare(ok, "All models")
    for tier in "ABC":
        compare([r for r in ok if r["tier"] == tier], f"Tier {tier}")
    # where every arm's result was actually converted: the runs where the format can matter
    applied = collections.defaultdict(dict)
    for r in ok:
        applied[(r["model"], r["task"], r["repeat"])][r["arm"]] = r
    keep = [r for p in applied.values() if len(p) == 4 and all(x["rewritten"] or x["arm"] == "direct" for x in p.values())
            for r in p.values()]
    compare(keep, "Only pairs where every format was applied (a result big enough and whole)")
    if bad:
        print("\nLeft out:")
        for r in bad[:20]:
            print(f"- {r['model']} {r['task']} {r['arm']}: " + (str(r.get("error"))[:120] if r.get("error") else
                                                                 "bypass " + ",".join(map(str, r.get("other_tools") or []))))


if __name__ == "__main__":
    main()
