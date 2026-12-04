#!/usr/bin/env python3
"""Powered test of row numbering (spec 2.3 rule 3.4): does numbering long tables help models count?

Counting questions on tables of 20+ rows, where the numbered and unnumbered prompts differ:
  - D4 counting questions regenerated from new seeds (data no prompt fix was tuned on);
  - E1 counting questions (from run 2).
Each prompt is sent 3 times: NUM_A..C (numbered, what format_prompt sends) and PLAIN_A..C (numbering off).
NUM_A vs NUM_B is a same-prompt control: it measures run-to-run noise directly.

    TOON_MODULE=... python3 scripts/build_power.py      # writes cases_power/
"""
import collections
import hashlib
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_cases as B  # noqa: E402
import jdogo  # noqa: E402
import jdogo.legible as L  # noqa: E402
from jdogo.ai import is_count_question  # noqa: E402

OUT = "cases_power"
SEEDS = [2042, 3042, 4042, 5042, 6042, 7042]
WANT_D4 = 120
ARMS = ["NUM_A", "NUM_B", "NUM_C", "PLAIN_A", "PLAIN_B", "PLAIN_C"]


def prompt(arm, data, q):
    if arm.startswith("PLAIN"):
        keep = getattr(L, "NUMBER_ROWS_FROM", None)
        L.NUMBER_ROWS_FROM = 10 ** 9
        try:
            return jdogo.format_prompt(data, q)
        finally:
            L.NUMBER_ROWS_FROM = keep
    return jdogo.format_prompt(data, q)


def main():
    data, cases, used = {}, [], []
    for seed in SEEDS:
        if sum(c["block"] == "d4" for c in cases) >= WANT_D4:
            break
        B.SEED_BASE = seed
        try:
            d, cs = B.d4_cases()
        except SystemExit as e:          # a tie makes a question ambiguous: skip that seed
            print(f"seed {seed}: skipped ({e})")
            continue
        used.append(seed)
        for k, v in d.items():
            data[f"{k}_s{seed}"] = v
        for c in cs:
            c.update(id=f"P{seed}_{c['id']}", dataset=f"{c['dataset']}_s{seed}")
            cases.append(c)
    d, cs = B.e1_cases()
    data.update(d)
    cases += [dict(c, id="P_" + c["id"]) for c in cs]
    keep = []
    for c in cases:
        if not is_count_question(c["question"]) and not c["question_type"].endswith("count") \
                and c["question_type"] not in ("filter_count", "two_condition_filter"):
            continue
        dd = data[c["dataset"]]
        if prompt("NUM", dd, c["question"]) == prompt("PLAIN", dd, c["question"]):
            continue                      # under 20 rows: numbering changes nothing
        keep.append(dict(c, arms=ARMS))
    os.makedirs(os.path.join(B.HERE, OUT), exist_ok=True)
    os.makedirs(os.path.join(B.HERE, "datasets"), exist_ok=True)
    manifest = []
    for c in keep:
        dd = data[c["dataset"]]
        path = os.path.join(B.HERE, "datasets", c["dataset"] + ".json")
        if not os.path.exists(path):
            json.dump(dd, open(path, "w", encoding="utf-8"), ensure_ascii=False)
        for arm in ARMS:
            text = prompt(arm, dd, c["question"])
            sha = hashlib.sha256(text.encode("utf-8")).hexdigest()
            open(os.path.join(B.HERE, "prompts", sha + ".txt"), "w", encoding="utf-8").write(text)
            manifest.append({"case": c["id"], "block": c["block"], "dataset": c["dataset"], "arm": arm,
                             "sha256": sha, "o200k": len(B.O200K.encode(text))})
    meta = {"purpose": "powered row-numbering test", "d4_seeds": used,
            "counts": collections.Counter(c["block"] for c in keep), "calls_per_model": len(manifest)}
    json.dump({"meta": meta, "cases": keep}, open(os.path.join(B.HERE, OUT, "cases.json"), "w"), indent=1,
              ensure_ascii=False)
    with open(os.path.join(B.HERE, OUT, "prompts.jsonl"), "w") as f:
        for m in manifest:
            f.write(json.dumps(m) + "\n")
    tok = collections.defaultdict(int)
    for m in manifest:
        tok[m["arm"][:3]] += m["o200k"]
    print(json.dumps(meta, default=str), dict(tok))


if __name__ == "__main__":
    main()
