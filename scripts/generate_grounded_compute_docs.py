#!/usr/bin/env python3
import sys
"""
Generate docs/site/grounded-compute.html by dynamically evaluating 5 grounded compute
questions against examples/data/ledger.json.
"""

import json
import html
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "sdk" / "python"))

from jdogo.compute import run_compute
from jdogo.ai import _verify_compute_result

DATA_FILE = ROOT / "examples" / "data" / "ledger.json"
OUT_FILE = ROOT / "docs" / "site" / "grounded-compute.html"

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

    # Build HTML table rows (existing docs styles only: no inline styles, no new classes)
    table_rows = []
    for r in results:
        val_str = f"{r['value']:,.2f}" if isinstance(r["value"], float) else f"{r['value']:,}"
        shown = len(r["row_refs"])
        first = ", ".join(str(x) for x in r["row_refs"][:3]) + (", …" if shown > 3 else "")
        table_rows.append(f"""    <tr>
      <td>{html.escape(r['question'])}<br><code>{html.escape(r['expression'])}</code></td>
      <td>{html.escape(val_str)}</td>
      <td>{r['matched_rows']:,} rows, starting {html.escape(first)}<br>Check: {html.escape(r['check'])}</td>
    </tr>""")

    rendered_table = "\n".join(table_rows)

    doc_content = f"""<!-- title: Grounded compute -->
<!-- description: Exact answers over tables: the model writes a query, JDogo computes it locally, names the rows it used and recomputes the result as a check. -->
<h1>Grounded compute</h1>
<p class="lead">For counts, totals and averages, the model writes a one-line query and JDogo computes the answer in your process. Every answer comes with the rows it used and a second, independent computation of the same result.</p>

<h2>Why</h2>
<p>Models reading rows miscount. In our recorded runs, models answering counting and totals questions by reading the rows got 74 of 150 right; writing a query that JDogo ran, they got 150 of 150. See <a href="/docs/use-analytics">Questions about large tables</a>.</p>
<ul>
  <li><strong>The model plans.</strong> It reads a short schema card instead of the table and writes an expression such as <code>sum(fee) where status = "COMPLETED"</code>.</li>
  <li><strong>JDogo computes.</strong> The expression is parsed and evaluated by the SDK. It can only filter and aggregate; it cannot run code.</li>
  <li><strong>You can see which rows.</strong> <code>matched_rows</code> is the number of rows that passed the filter, and <code>row_refs</code> names up to 1,000 of them.</li>
  <li><strong>You get a check.</strong> <code>check</code> recomputes the answer with a second, simpler evaluator that shares only the parser. It reports <code>passed</code>, <code>mismatch</code>, or <code>not checked</code> when the query goes beyond what it handles (nested fields, lists, group-by, mixed types).</li>
</ul>

<h2>Example: a 2,000-row ledger</h2>
<p>Five questions over <a href="https://github.com/jdogo-dev/jdogo/blob/main/examples/data/ledger.json"><code>examples/data/ledger.json</code></a>, 2,000 generated orders and payments (seed 42). The expressions are the kind a model writes; this page runs them directly, and <code>scripts/generate_grounded_compute_docs.py</code> rebuilds it from the data.</p>

<table>
  <thead>
    <tr>
      <th>Question and expression</th>
      <th>Answer</th>
      <th>Rows used and check</th>
    </tr>
  </thead>
  <tbody>
{rendered_table}
  </tbody>
</table>

<h2>In code</h2>
<p><code>ask()</code> returns the answer with everything needed to audit it:</p>

<codetabs>
<tab name="Python">
from jdogo import ask

result = ask("How many completed transactions are there?", ledger, llm=call_model)
print(result.answer)        # 1518
print(result.expression)    # count where status = "COMPLETED"
print(result.matched_rows)  # 1518
print(result.row_refs[:5])  # ["ORD-1001", "ORD-1003", "ORD-1004", ...]
print(result.check)         # "passed"
</tab>
<tab name="TypeScript">
import {{ ask }} from "jdogo";

const result = await ask("How many completed transactions are there?", ledger, callModel);
console.log(result.answer);       // 1518
console.log(result.expression);   // count where status = "COMPLETED"
console.log(result.matchedRows);  // 1518
console.log(result.rowRefs);      // ["ORD-1001", "ORD-1003", "ORD-1004", ...]
console.log(result.check);        // "passed"
</tab>
<tab name="Java">
JDogoAI.AskResult result = JDogoAI.ask(
    "How many completed transactions are there?",
    ledger,
    prompt -> callModel(prompt)
);
System.out.println(result.answer());       // 1518.0
System.out.println(result.expression());   // count where status = "COMPLETED"
System.out.println(result.matchedRows());  // 1518
System.out.println(result.rowRefs());      // ["ORD-1001", "ORD-1003", "ORD-1004", ...]
System.out.println(result.check());        // "passed"
</tab>
</codetabs>

<h2>Which rows are named</h2>
<ol>
  <li><strong>ID column.</strong> The first column named <code>id</code>, <code>*_id</code> or <code>*Id</code> whose values are all present and unique.</li>
  <li><strong>Otherwise, row positions.</strong> Zero-based indexes, for example <code>[0, 2]</code>, including when an ID column has duplicates.</li>
  <li><strong>At most 1,000.</strong> Beyond that, <code>row_refs_capped</code> is true; <code>matched_rows</code> is always the full count.</li>
  <li><strong>Only when asked for.</strong> <code>ask()</code> always includes them. For a direct call, pass <code>with_refs=True</code> (<code>{{ withRefs: true }}</code> in TypeScript, <code>runCompute(expr, data, true)</code> in Java); without it, compute skips the extra pass over the data.</li>
</ol>
"""

    if check:
        with open(OUT_FILE, encoding="utf-8") as f:
            if f.read() != doc_content:
                print(f"{OUT_FILE} does not match examples/data/ledger.json: run scripts/generate_grounded_compute_docs.py")
                return 1
        print("grounded-compute.html matches the ledger data")
        return 0

    with open(OUT_FILE, "w", encoding="utf-8") as f:
        f.write(doc_content)

    print(f"Generated {OUT_FILE}")
    return 0

if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser(description="Build docs/site/grounded-compute.html from examples/data/ledger.json.")
    ap.add_argument("--check", action="store_true", help="fail if the page is out of date instead of rewriting it")
    sys.exit(main(ap.parse_args().check))
