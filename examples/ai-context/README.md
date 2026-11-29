# JDogo AI Context Demo

This demo demonstrates how JDogo optimizes LLM tool calls and agent queries:

1. **Multi-Format Candidate Comparison**: Compares a realistic 50-record infrastructure cluster audit serialized across JSON, TOON, and JDogo. Measures exact tokens and byte savings (JDogo achieves **69.4% net token savings** over JSON and **51.8% over TOON**).
2. **Optimization Receipts**: Demonstrates the unified receipt reporting the chosen format, reason (`fewest tokens`), candidates, instruction overhead (+41 tokens), and net savings.
3. **Grounded Query Answering (`ask()`)**: Runs a deterministic grounded query with an offline mock model reply. Executes the query locally without hallucination risk, providing the exact answer (`4`), row references (`['srv-1004', 'srv-1011', 'srv-1023', 'srv-1037']`), and an independent recount verification check (`PASSED`).

## Run with One Command

```bash
python3 run.py
```
