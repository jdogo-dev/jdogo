#!/usr/bin/env python3
"""Write optimizer_receipt_vectors.json: shared cases for optimize() in Java, Python and TypeScript.

Each case records the data, the expected choice and reason, and the o200k token counts measured
with tiktoken (Java's jtokkit gives the same counts). A case whose margin between JDogo (text plus
instruction) and JSON is under 15% is marked "near_line": an SDK that only estimates tokens
(TypeScript without a tokenizer) may choose either side there, so it checks only that the text
decodes back to the data.

    python3 scripts/build_optimizer_vectors.py           # rewrite the file
    python3 scripts/build_optimizer_vectors.py --check   # fail if the file is out of date

JDOGO_PYTHON_SDK and JDOGO_SPEC_FIXTURES point it at another Python SDK or spec checkout (a branch under review).
"""
import argparse
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.environ.get("JDOGO_PYTHON_SDK") or os.path.join(ROOT, "sdk", "python"))
import jdogo  # noqa: E402
from jdogo.prompt import instruction_for  # noqa: E402
from jdogo._optimizer import count_tokens, get_bpe_encoding  # noqa: E402

OUT = os.path.join(os.environ.get("JDOGO_SPEC_FIXTURES") or os.path.join(ROOT, "spec", "fixtures"),
                   "optimizer_receipt_vectors.json")
RECEIPT_FIELDS = ["chosen", "reason", "tokenizer", "candidates", "instructionTokens", "savedTokens", "savedPercent",
                  "fallback", "encodeMs", "rejected"]
BUDGET_FIELDS = ["budgetTokens", "overBudget"]
# (case name, token budget): the same data measured against a budget it misses and one it meets
BUDGET_CASES = [("orders_10_rows", 50), ("orders_10_rows", 10_000)]
NEAR = 0.15

# Integers and short decimals only, so every SDK writes the same numbers.
CASES = [
    ("uniform_table_50_rows", "Fifty uniform rows: JDogo wins by far.",
     [{"id": f"USR-{100 + i}", "name": f"Person_{i}", "role": ["Admin", "Editor", "Viewer"][i % 3],
       "active": i % 4 != 0, "score": 50 + i} for i in range(50)]),
    ("orders_10_rows", "Ten order rows with a shared prefix and repeated statuses.",
     [{"order_id": f"ORD-{1000 + i}", "customer": f"Customer_{i % 4}", "status": ["PENDING", "SHIPPED"][i % 2],
       "amount": 20 + 7 * i} for i in range(10)]),
    ("nested_values", "Rows with a list and an object in each.",
     [{"id": i, "tags": ["a", "b"], "meta": {"x": i, "y": "z"}} for i in range(8)]),
    ("strings_that_look_typed", "Strings that read as numbers, booleans or null must stay strings.",
     [{"id": str(i), "flag": "true", "note": "null"} for i in range(8)]),
    ("text_rows", "Rows dominated by free text: JDogo still wins after the instruction.",
     [{"id": i, "body": "The quick brown fox jumps over the lazy dog %d." % i} for i in range(20)]),
    ("small_gain_3_rows", "JDogo text is smaller, but the instruction costs more than it saves.",
     [{"a": 1, "b": 2}, {"a": 3, "b": 4}, {"a": 5, "b": 6}]),
    ("one_row", "A single row: the instruction outweighs the saving.",
     [{"id": 1, "name": "a"}]),
    ("uneven_rows", "Rows with different keys; no format may drop a column.",
     [{"a": 1}, {"b": 2, "c": 3}, {"a": 4, "d": [1]}] * 4),
    ("one_large_record", "One record with 40 fields: measured, not assumed tiny.",
     {f"field_{k}": f"value number {k}" for k in range(40)}),
    ("empty_list", "Nothing to save.", []),
    ("empty_object", "Nothing to save.", {}),
    ("scalar_string", "A single string.", "hello"),
    ("null", "A null value.", None),
]


def build():
    if get_bpe_encoding("gpt-4o") is None:
        sys.exit("tiktoken is required to measure the vectors (pip install tiktoken)")
    cases = []
    for name, description, data in CASES:
        r = jdogo.optimize(data).receipt
        if list(r) != RECEIPT_FIELDS:
            sys.exit(f"{name}: receipt fields {list(r)} != {RECEIPT_FIELDS}")
        if jdogo.decode(jdogo.optimize(data).text) != data:
            sys.exit(f"{name}: optimize() returned text that does not decode back to the data")
        jdogo_text = jdogo.encode(data)
        tokens = {"jdogo": count_tokens(jdogo_text), "instruction": count_tokens(instruction_for(jdogo_text)),
                  "json": count_tokens(json.dumps(data, separators=(",", ":"), ensure_ascii=False))}
        total = tokens["jdogo"] + tokens["instruction"]
        cases.append({
            "name": name,
            "description": description,
            "data": data,
            "expected_chosen": r["chosen"],
            "expected_reason": r["reason"],
            "expected_rejected": r["rejected"],
            "tokens_o200k": tokens,
            "near_line": abs(tokens["json"] - total) < NEAR * max(1, tokens["json"]),
        })
    budget_cases = []
    data_by_name = {n: d for n, _, d in CASES}
    for name, budget in BUDGET_CASES:
        r = jdogo.optimize(data_by_name[name], token_budget=budget).receipt
        if list(r) != RECEIPT_FIELDS + BUDGET_FIELDS:
            sys.exit(f"{name} with a budget: receipt fields {list(r)}")
        budget_cases.append({"name": f"{name}_budget_{budget}", "case": name, "token_budget": budget,
                             "expected_chosen": r["chosen"], "expected_budgetTokens": r["budgetTokens"],
                             "expected_overBudget": r["overBudget"]})
    return {
        "note": ("Shared cases for optimize(). Java and Python (with tiktoken) must match expected_chosen, "
                 "expected_reason, expected_rejected and tokens_o200k exactly. TypeScript estimates tokens: it must "
                 "match the choice and reason unless near_line, and its counts must be within 25% of tokens_o200k. "
                 "Every SDK's returned text must decode back to data. Every receipt has exactly receipt_fields, in any "
                 "order; with a token budget it also has budget_fields (budget_cases: the case's data measured "
                 "against token_budget; the choice does not change). Regenerate with "
                 "scripts/build_optimizer_vectors.py."),
        "receipt_fields": RECEIPT_FIELDS,
        "budget_fields": BUDGET_FIELDS,
        "cases": cases,
        "budget_cases": budget_cases,
    }


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--check", action="store_true", help="fail if the file is out of date")
    args = ap.parse_args()
    text = json.dumps(build(), indent=2, ensure_ascii=False) + "\n"
    if args.check:
        with open(OUT, encoding="utf-8") as f:
            if f.read() != text:
                print("optimizer_receipt_vectors.json is out of date: run scripts/build_optimizer_vectors.py")
                return 1
        print("optimizer_receipt_vectors.json is up to date")
        return 0
    with open(OUT, "w", encoding="utf-8") as f:
        f.write(text)
    print(f"wrote {len(CASES)} cases to {os.path.relpath(OUT, ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
