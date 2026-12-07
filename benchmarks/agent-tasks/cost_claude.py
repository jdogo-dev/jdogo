#!/usr/bin/env python3
"""Claude Code runs by what they cost: the dollar cost the CLI reports, and the input that is not read from cache.

    python3 cost_claude.py runs-cli-v3 [work dir, default ~/.cache/jdogo-cli-bench/work]

Total input counts Claude Code's own prompt and tool list again on every turn (about 45,000 tokens, read from cache at
a tenth of the price), so it hides the tool result, which is new text at full price. The comparison is paired by task
and repeat, for the tasks whose result the JDogo proxy converted, with a bootstrap 95% interval over the pairs. "Equal
steps" keeps the pairs where the four formats took the same number of turns (no stray step before the data was read).
"""
import collections
import json
import random
import sys
from pathlib import Path

ARMS = ("direct", "minjson", "toon", "proxy")
NAMES = {"direct": "JSON", "minjson": "minified JSON", "toon": "TOON"}


def load(run, work):
    by = collections.defaultdict(dict)
    for f in (work / run / "claude-sonnet").glob("*/*/*/cli.out"):
        rep, task, arm = f.parts[-4:-1]
        try:
            d = json.loads(f.read_text().split("\n--- stderr")[0])
            rec = json.loads((f.parent / "rec.json").read_text())
        except (json.JSONDecodeError, FileNotFoundError):
            continue
        if d.get("is_error") or rec.get("error"):
            continue
        u = d["usage"]
        by[(task, rep)][arm] = {"cost": d["total_cost_usd"], "turns": d["num_turns"], "solved": bool(rec.get("solved")),
                                "new": u["input_tokens"] + u["cache_creation_input_tokens"],
                                "input": u["input_tokens"] + u["cache_creation_input_tokens"] + u["cache_read_input_tokens"],
                                "rewritten": rec.get("rewritten")}
    return [v for v in by.values() if len(v) == 4]


def ci(pairs, other, key, n=10000):
    rnd = random.Random(7)
    out = []
    for _ in range(n):
        s = [rnd.choice(pairs) for _ in pairs]
        out.append(100 * (sum(v["proxy"][key] for v in s) / sum(v[other][key] for v in s) - 1))
    out.sort()
    return out[int(0.025 * n)], out[int(0.975 * n)]


def main():
    run = sys.argv[1]
    work = Path(sys.argv[2]) if len(sys.argv) > 2 else Path.home() / ".cache/jdogo-cli-bench/work"
    sets = load(run, work)
    conv = [v for v in sets if v["proxy"]["rewritten"]]
    groups = (("Converted results", conv),
              ("Converted results, equal steps", [v for v in conv if len({v[a]["turns"] for a in ARMS}) == 1]),
              ("Results no format converted", [v for v in sets if not v["proxy"]["rewritten"]]))
    for name, pairs in groups:
        if not pairs:
            continue
        print(f"\n### {name}: {len(pairs)} pairs\n")
        print("| JDogo against | Solved (JDogo / other) | Cost (95% CI) | Uncached input (95% CI) | Total input (95% CI) |")
        print("|---|---|---|---|---|")
        for a in ARMS[:3]:
            cells = []
            for key in ("cost", "new", "input"):
                d = 100 * (sum(v["proxy"][key] for v in pairs) / sum(v[a][key] for v in pairs) - 1)
                lo, hi = ci(pairs, a, key)
                cells.append(f"{d:+.1f}% ({lo:+.1f} to {hi:+.1f})")
            print(f"| {NAMES[a]} | {sum(v['proxy']['solved'] for v in pairs)} / {sum(v[a]['solved'] for v in pairs)} | " + " | ".join(cells) + " |")
        print("\nCost per run: " + ", ".join(f"{NAMES.get(a, 'JDogo')} ${sum(v[a]['cost'] for v in pairs) / len(pairs):.4f}" for a in ARMS))


if __name__ == "__main__":
    main()
