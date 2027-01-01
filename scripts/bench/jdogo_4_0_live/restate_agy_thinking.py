"""Gemini (agy) costs with thinking tokens counted once.

agy's `output_tokens` already includes `thinking_tokens` (a no-tool probe on 2027-01-01: "OK" was 29 output tokens of
which 27 thinking; a counted answer 2,052 of which 2,049; `total_tokens` = input + output). Until then the harness
added `thinking_tokens` to `output_tokens`, so each agy run's recorded cost holds its thinking tokens twice. This
script leaves `raw_runs.jsonl` as recorded and subtracts each run's thinking tokens once, at the output price, read
from the run's trace (`turn*.out` under the traces folder, by default ~/.cache/jdogo-live-bench/lens-check).

Usage: python3 restate_agy_thinking.py [--traces DIR]
"""
import argparse, glob, json, os

HERE = os.path.dirname(os.path.abspath(__file__))
OUTPUT_PRICE = json.load(open(os.path.join(HERE, "results", "prices.json")))["google/gemini-4-hydrogen"]["output"] / 1e6

# (label, lens raw runs, lens trace folder, shell raw runs, shell trace folder); the raw-runs folders are under
# results/rounds unless they start with "traces:", which means next to the traces (round 21l was not committed).
SETS = [
    ("round 21, round 19 log week", "traces:round21l-logs-gemini", "round21-logs-lens45a-gemini"),
    ("round 21, held-out week", "traces:round21l-heldout-gemini", "round21b-heldout-gemini"),
    ("round 22, test set 1 (2969d7c)", "round22-test-hydrogen", "round22-test-hydrogen"),
    ("round 22, test set 2 (b4f147a, stopped)", "round22-test2-hydrogen", "round22-test2-hydrogen"),
    ("round 22, test set 3 (ad89eb7)", "round22-test3-hydrogen", "round22-test3-hydrogen"),
    ("round 22, test set 4 (ce9dbf7, unseen)", "round22-test4-hydrogen", "round22-test4-hydrogen"),
]


def thinking(run_dir):
    total, seen = 0, False
    for f in sorted(glob.glob(os.path.join(run_dir, "turn*.out"))):
        for line in open(f):
            try:
                e = json.loads(line)
            except ValueError:
                continue
            res = e.get("result")
            if res:
                total += (res.get("usage") or {}).get("thinking_tokens", 0)
                seen = True
    return total, seen


def arm(folder, name, traces):
    raw = (os.path.join(traces, folder[7:], "raw_runs.jsonl") if folder.startswith("traces:")
           else os.path.join(HERE, "results", "rounds", folder, "raw_runs.jsonl"))
    tdir = os.path.join(traces, folder.split(":")[-1])
    a = {"cost": 0.0, "fixed": 0.0, "correct": 0, "runs": 0, "no_trace": 0}
    for line in open(raw):
        r = json.loads(line)
        if r["arm"] != name:
            continue
        t, seen = thinking(os.path.join(tdir, f"{r['arm']}-{r['task_id']}-{r['repeat']}"))
        a["cost"] += r["cost"]
        a["fixed"] += r["cost"] - t * OUTPUT_PRICE
        a["correct"] += bool(r["correct"])
        a["runs"] += 1
        a["no_trace"] += not seen
    return a


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--traces", default=os.path.expanduser("~/.cache/jdogo-live-bench/lens-check"))
    traces = ap.parse_args().traces
    print("| Set | Lens $/correct, recorded / thinking once | Shell $/correct, recorded / thinking once "
          "| Lens vs shell, recorded | Lens vs shell, thinking once |")
    print("|---|---|---|---:|---:|")
    for label, lens_f, shell_f in SETS:
        lens, shell = arm(lens_f, "lens", traces), arm(shell_f, "shell", traces)
        if not lens["correct"] or not shell["correct"]:
            continue
        assert lens["no_trace"] == 0 and shell["no_trace"] == 0, label
        pc = lambda a, k: a[k] / a["correct"]
        rec, fix = pc(lens, "cost") / pc(shell, "cost") - 1, pc(lens, "fixed") / pc(shell, "fixed") - 1
        print(f"| {label} | ${pc(lens, 'cost'):.4f} / ${pc(lens, 'fixed'):.4f} | ${pc(shell, 'cost'):.4f} / "
              f"${pc(shell, 'fixed'):.4f} | {rec:+.0%} | {fix:+.0%} |")


if __name__ == "__main__":
    main()
