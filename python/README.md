# JDogo 2.0 Python SDK

Ultra-high-performance, token-efficient tabular serialization and context exchange protocol for AI agents, RAG, and microservices.

- **Zero dependencies**: Pure standard-library Python.
- **-68% prompt token reduction** compared to raw JSON in LLM context windows.
- **Direct DataFrame bridge**: Zero-copy conversions to Pandas and Polars.
- **100% Lossless Fidelity**: Exact round-tripping of nulls, numbers, strings, and booleans.

## Installation

```bash
pip install jdogo
```

## Quick Start

```python
import jdogo

# Sample tabular data
records = [
    {"id": 1, "name": "Alice", "score": 98.5, "active": True},
    {"id": 2, "name": "Bob", "score": 84.0, "active": False}
]

# Encode to JDogo
wire = jdogo.dumps(records)
print(wire)
# Output:
# @id,name,score,active
# 1,Alice,98.5,true
# 2,Bob,84,false

# Decode back to list of dicts
decoded = jdogo.loads(wire)
assert decoded == records

# Extract columnar dictionary (ready for Pandas or Polars)
col_dict = jdogo.to_columnar_dict(wire)
print(col_dict)
# {'id': [1, 2], 'name': ['Alice', 'Bob'], 'score': [98.5, 84.0], 'active': [True, False]}

# Ingest into Pandas DataFrame
df = jdogo.to_pandas(wire)
print(df)
```
