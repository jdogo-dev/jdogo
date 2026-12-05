#!/usr/bin/env python3
import sys
"""
Evaluate five grounded-compute questions against examples/data/ledger.json and write the results to
benchmarks/evidence/grounded-compute.json. The jdogo-website repo syncs that file and renders the
"Grounded compute" docs page from it, so every answer on the page is one this SDK computed.
"""

import json
import html
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "sdk" / "python"))

from jdogo.compute import run_compute
from jdogo._ai import _verify_compute_result

DATA_FILE = ROOT / "examples" / "data" / "ledger.json"
OUT_FILE = ROOT / "benchmarks" / "evidence" / "grounded-compute.json"

def main(check=False):
    if not DATA_FILE.exists():
        import subprocess
        subprocess.check_call(["python3", str(ROOT / "scripts" / "generate_ledger.py")])

    with open(DATA_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)

    questions = [
        (
            "How many completed transactions are there?",
            'count where status = "COMPLETED"'
        ),
        (
            "What is the total fee collected from completed credit card transactions?",
            'sum(fee) where status = "COMPLETED" and method = "credit_card"'
        ),
        (
            "What is the average transaction amount for USD orders?",
            'avg(amount) where currency = "USD" and type = "ORDER"'
        ),
        (
            "How many distinct customers had pending transactions?",
            'count distinct(customer_id) where status = "PENDING"'
        ),
        (
            "What is the maximum transaction amount among crypto payments?",
            'max(amount) where method = "crypto"'
        )
    ]

    results = []
    for q, expr in questions:
        res = run_compute(expr, data, with_refs=True)
        val = res["value"]
        chk = _verify_compute_result(expr, data, val)
        results.append({
            "question": q,
            "expression": expr,
            "value": val,
            "matched_rows": res["matched_rows"],
            "row_refs": res["row_refs"],
            "row_refs_capped": res["row_refs_capped"],
            "check": chk
        })

    doc = {
        "source": "examples/data/ledger.json",
        "rows": len(data),
        "generator": "scripts/generate_grounded_compute_docs.py",
        # The page shows the first few row refs; the full list is up to 1,000 ids per answer
        "results": [{**r, "row_refs": r["row_refs"][:5], "row_refs_named": len(r["row_refs"])} for r in results],
    }
    content = json.dumps(doc, indent=2, ensure_ascii=False, default=str) + "\n"

    if check:
        if not OUT_FILE.exists() or OUT_FILE.read_text(encoding="utf-8") != content:
            print(f"{OUT_FILE} does not match examples/data/ledger.json: run scripts/generate_grounded_compute_docs.py")
            return 1
        print("grounded-compute.json matches the ledger data")
        return 0

    OUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    OUT_FILE.write_text(content, encoding="utf-8")
    print(f"Generated {OUT_FILE}")
    return 0

if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser(description="Write benchmarks/evidence/grounded-compute.json from examples/data/ledger.json.")
    ap.add_argument("--check", action="store_true", help="fail if the file is out of date instead of rewriting it")
    sys.exit(main(ap.parse_args().check))
