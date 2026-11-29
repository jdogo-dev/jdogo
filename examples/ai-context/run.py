#!/usr/bin/env python3
"""
JDogo AI Context Showcase:
Demonstrates multi-format tool response serialization (JSON vs TOON vs JDogo),
token measurement, optimization receipts, and deterministic grounded ask() execution.
"""

import os
import sys
import json

repo_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(repo_root, "sdk", "python"))

import jdogo
from jdogo.optimizer import _encode_toon

# Sample tool call response: production cluster health check
servers = [
    {"id": f"srv-{1000 + i}", "zone": f"us-east-{1 + (i % 3)}", "role": "api" if i % 2 == 0 else "db",
     "status": "CRITICAL" if i in (4, 11, 23, 37) else "HEALTHY",
     "cpu_util": 88.5 if i in (4, 11, 23, 37) else 35.0 + (i % 40),
     "active": True}
    for i in range(50)
]

print("===================================================================")
print("  JDOGO AI CONTEXT SHOWCASE: Multi-Format Serialization & Ask()")
print("===================================================================\n")

# 1. Format comparison
json_text = json.dumps(servers, separators=(",", ":"))
toon_text = _encode_toon(servers)
jdogo_text = jdogo.encode(servers)

json_tokens = jdogo.estimate_tokens(json_text)
toon_tokens = jdogo.estimate_tokens(toon_text)
jdogo_tokens = jdogo.estimate_tokens(jdogo_text)

print(f"Candidate Serialization Comparison (50 server audit records):")
print(f"  • JSON:       {json_tokens:>5} tokens ({len(json_text):>5} bytes) [Baseline]")
print(f"  • TOON:       {toon_tokens:>5} tokens ({len(toon_text):>5} bytes) [{(1 - toon_tokens/json_tokens)*100:.1f}% net savings]")
print(f"  • JDogo:      {jdogo_tokens:>5} tokens ({len(jdogo_text):>5} bytes) [{(1 - jdogo_tokens/json_tokens)*100:.1f}% net savings]")
print()

# 2. Optimization receipt
opt = jdogo.optimize(servers)
print(f"Optimization Receipt:")
print(f"  Chosen:      {opt.receipt['chosen'].upper()} (Reason: {opt.receipt['reason']})")
print(f"  Tokenizer:   {opt.receipt['tokenizer']}")
print(f"  Candidates:  {opt.receipt['candidates']}")
print(f"  Net Savings: {opt.receipt['savedPercent']}% vs JSON (Overhead: +{opt.receipt['instructionTokens']} tokens)")
print()

# 3. Grounded query execution with recorded model reply (no API key needed)
question = "How many servers are in CRITICAL status with cpu_util > 85.0?"
print(f"Grounded Compute Query: \"{question}\"")

# Recorded mock LLM generating compute routing expression
def mock_llm(prompt: str) -> str:
    return "COMPUTE: count where status = \"CRITICAL\" and cpu_util > 85.0"

res = jdogo.ask(question, servers, llm=mock_llm)

print(f"  • Routing:       COMPUTE")
print(f"  • Expression:    {res.expression}")
print(f"  • Answer:        {res.answer}")
print(f"  • Matched Rows:  {res.matched_rows}")
print(f"  • Row Provenance:{res.row_refs}")
print(f"  • Check:         {res.check.upper()} (independent recount verified)")
print()
print("===================================================================")
print("✓ AI Context Showcase Completed Successfully")
print("===================================================================\n")
