#!/usr/bin/env python3
"""
JDogo AI context demo: one tool response sent to a model as JSON or as JDogo, the receipt that
explains which one optimize() picks, and ask() answering a count exactly with its check.

No API key is needed: the model's reply is a fixed string, the one a model gives for this question.
Token counts are measured with tiktoken when it is installed, otherwise estimated (the output says which).
"""

import os
import sys

try:
    import jdogo
    pkg_source = "installed package"
except ImportError:
    repo_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    sys.path.insert(0, os.path.join(repo_root, "sdk", "python"))
    import jdogo  # noqa: E402
    pkg_source = "repository"

# Say exactly which SDK ran, so an old installed version is never mistaken for this checkout.
pkg_source += f" jdogo {jdogo.__version__} ({os.path.dirname(jdogo.__file__)})"

# A tool response: health of 50 servers
servers = [
    {"id": f"srv-{1000 + i}", "zone": f"us-east-{1 + (i % 3)}", "role": "api" if i % 2 == 0 else "db",
     "status": "CRITICAL" if i in (4, 11, 23, 37) else "HEALTHY",
     "cpu_util": 88.5 if i in (4, 11, 23, 37) else 35 + (i % 40),
     "active": True}
    for i in range(50)
]

print(f"JDogo AI context demo: 50 server records from a tool call (source: {pkg_source})\n")

# 1. What each format costs, with the instruction JDogo needs counted in
text, receipt = jdogo.optimize(servers)
tokens = {c["format"]: c["tokens"] for c in receipt["candidates"]}
jdogo_total = tokens["jdogo"] + receipt["instructionTokens"]
print(f"Tokens, {receipt['tokenizer']}:")
print(f"  JSON                       {tokens['json']:>6}")
print(f"  JDogo text                 {tokens['jdogo']:>6}")
print(f"  + instruction for the model{receipt['instructionTokens']:>6}")
print(f"  = JDogo total              {jdogo_total:>6}")
print(f"optimize() sends {receipt['chosen'].upper()}: {receipt['reason']}, "
      f"saving {receipt['savedTokens']} tokens ({receipt['savedPercent']}%) after the instruction.")
assert jdogo.decode(text) == servers, "the text sent must decode back to the records"
print("The text sent decodes back to the same 50 records.\n")

# 2. ask(): the model writes an expression, JDogo computes the answer locally and checks it
question = "How many servers are CRITICAL with cpu_util above 85?"


def fixed_model_reply(prompt: str) -> str:
    # A fixed reply, so the demo runs without a key. A real model returns the same kind of line.
    return 'COMPUTE: count where status = "CRITICAL" and cpu_util > 85'


res = jdogo.ask(question, servers, llm=fixed_model_reply)
print(f"ask(): {question}")
print(f"  expression   {res.expression}")
print(f"  answer       {res.answer}")
print(f"  rows used    {res.row_refs}")
print(f"  check        {res.check} (a second, independent evaluator recomputed it)")
assert res.answer == 4 and res.check == "passed"
print("\nDone.")
