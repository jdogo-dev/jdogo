#!/usr/bin/env python3
"""
Generate docs/site/grounded-compute.html by dynamically evaluating 5 grounded compute
questions against examples/data/ledger.json.
"""

import json
import html
from pathlib import Path
from jdogo.compute import run_compute
from jdogo.ai import _verify_compute_result

ROOT = Path(__file__).resolve().parent.parent
DATA_FILE = ROOT / "examples" / "data" / "ledger.json"
OUT_FILE = ROOT / "docs" / "site" / "grounded-compute.html"

def main():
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
        res = run_compute(expr, data)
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

    # Build HTML table rows
    table_rows = []
    for r in results:
        val_str = f"{r['value']:.2f}" if isinstance(r["value"], float) else str(r["value"])
        if r["row_refs_capped"]:
            rows_str = f"{r['matched_rows']:,} rows (capped at 1,000 refs cited)"
        else:
            rows_str = f"{r['matched_rows']:,} rows cited"
        
        sample_refs = ", ".join(str(x) for x in r["row_refs"][:3])
        if len(r["row_refs"]) > 3:
            sample_refs += ", …"

        badge_class = "success" if r["check"] == "passed" else "danger"

        table_rows.append(f"""    <tr>
      <td><strong>{html.escape(r['question'])}</strong></td>
      <td><code>{html.escape(r['expression'])}</code></td>
      <td class="num"><code>{html.escape(val_str)}</code></td>
      <td>
        <div>{html.escape(rows_str)}</div>
        <div style="font-size:0.8em;color:var(--dim)">e.g. {html.escape(sample_refs)}</div>
      </td>
      <td><span class="badge {badge_class}">{html.escape(r['check'])}</span></td>
    </tr>""")

    rendered_table = "\n".join(table_rows)

    doc_content = f"""<!-- title: Grounded compute -->
<!-- description: Flagship grounded compute: deterministic expressions with row-level provenance references and recount verification. -->
<h1>Grounded compute</h1>
<p class="lead">JDogo's flagship capability for eliminating LLM hallucinations over tabular data. Models generate structured queries over schema cards; JDogo evaluates them locally, cites the exact row references used, and independently verifies the result with an automated recount check.</p>

<h2>The arithmetic hallucination problem</h2>
<p>Standard language models struggle with precise mathematical operations and large aggregations over multi-row tabular payloads. Even when fed full tables, counting rows or summing floats often yields subtle, undetectable errors.</p>
<p><strong>Grounded compute</strong> solves this by dividing responsibility:</p>
<ul>
  <li><strong>The LLM acts as the planner</strong>: It reads a compact schema card (~150 tokens) and writes a single-line query expression.</li>
  <li><strong>JDogo executes locally</strong>: The SDK parses and computes the aggregation deterministically with zero code execution.</li>
  <li><strong>Provenance citation</strong>: Every compute result returns <code>matched_rows</code> and <code>row_refs</code> (the primary keys of the rows evaluated).</li>
  <li><strong>Independent verification</strong>: <code>AskResult.check</code> performs an automatic, independent iteration recount over the underlying dataset to ensure mathematical exactness before returning to your application.</li>
</ul>

<h2>Live demo: 2,000-row ledger dataset</h2>
<p>The following live answers are computed deterministically over <a href="https://github.com/khaledmos3ad/jdogo/blob/main/examples/data/ledger.json"><code>examples/data/ledger.json</code></a> (2,000 simulated orders and payment events generated with seed 42):</p>

<table>
  <thead>
    <tr>
      <th>Question</th>
      <th>Model-written expression</th>
      <th class="num">Answer</th>
      <th>Provenance (rows used)</th>
      <th>Recount check</th>
    </tr>
  </thead>
  <tbody>
{rendered_table}
  </tbody>
</table>

<h2>SDK usage and provenance API</h2>
<p>When you call <code>ask()</code>, the returned <code>AskResult</code> object provides complete auditability:</p>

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

<h2>Row reference resolution rules</h2>
<ol>
  <li><strong>ID column auto-detection</strong>: The engine inspects columns named <code>id</code>, <code>*_id</code>, or <code>*Id</code> containing non-empty, non-null, unique values across rows.</li>
  <li><strong>Index fallback</strong>: If no valid ID column is found, the zero-based array index (e.g. <code>[0, 1, 2, ...]</code>) is returned.</li>
  <li><strong>Safety cap</strong>: <code>row_refs</code> is capped at 1,000 items to prevent unbounded memory growth on massive tables, setting <code>row_refs_capped = True</code>. <code>matched_rows</code> always reports the exact total count.</li>
</ol>
"""

    with open(OUT_FILE, "w", encoding="utf-8") as f:
        f.write(doc_content)

    print(f"Generated {OUT_FILE}")

if __name__ == "__main__":
    main()
