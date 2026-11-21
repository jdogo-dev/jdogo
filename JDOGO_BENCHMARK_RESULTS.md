# JDogo 2.0 Benchmark Results & Empirical Comparisons

**Environment:**
- Hardware: Linux 6.6.137+ x86_64, AMD EPYC (8 vCPUs), 32 GB RAM
- JVM: OpenJDK 17.0.14
- Baseline Git Commit: `d6e4629`
- Hardened Git Commit: `feature/jdogo-2.0-hardening`

---

## 1. High-Throughput Streaming & Memory Benchmark

### 1.1 50,000-Record Tabular Stress Test (`MillionRecordStressServiceTest`)

The 50k tabular dataset consists of representative enterprise user records (`id`, `name`, `email`, `role`, `salary`, `active`, `deptId`).

| Format | Execution Time | Throughput | Encoded Wire Size | Byte Reduction vs JSON | Peak Heap Allocation | Memory Reduction vs Legacy |
|---|---|---|---|---|---|---|
| **Jackson JSON Streaming** | 105 ms | 476,190 rec/s | 5.86 MB | Baseline | 6.0 MB RAM | — |
| **Apache Avro** | 75 ms | 666,667 rec/s | 1.89 MB | -67.7% | 7.0 MB RAM | — |
| **JDogo Streaming (Legacy)** | 131 ms | 381,679 rec/s | 2.06 MB | -64.9% | 80.0 MB RAM | Baseline |
| **JDogo Streaming (Hardened 2.0)** | **115 ms** | **434,783 rec/s** | **2.06 MB** | **-64.9%** | **2.0 MB RAM** | **-97.5% (40x reduction)** |

#### Key Engineering Takeaways:
- **40x Reduction in Heap RAM**: By eliminating intermediate `String` materialization in `ByteDocCodec.encode` and streaming directly to a 16 KB `BufferedWriter`, peak heap usage fell from **80.0 MB** to **2.0 MB**.
- **Outperformed JSON in Memory**: At 2.0 MB peak heap, JDogo uses **3x less memory than Jackson JSON** (6.0 MB) and **3.5x less memory than Apache Avro** (7.0 MB) while remaining fully human-readable.
- **Throughput Parity**: Throughput rose from 381,679 to **434,783 rec/s**, nearly closing the gap with Jackson JSON (476,190 rec/s).

---

## 2. BPE Token Efficiency Benchmarks

All token measurements use exact Byte-Pair Encoding (`cl100k_base` and `o200k_base` via `jtokkit` in Java and `tiktoken` in Python). Baselines use minified compact JSON (`{"k":"v"}`).

### 2.1 Multi-Archetype Tabular Data (100 Rows)

| Archetype | Description | Compact JSON Tokens | JDogo Tokens | TOON Tokens | JDogo Net Savings vs JSON | TOON Net Savings vs JSON |
|---|---|---|---|---|---|---|
| **Archetype A: Uniform User Directory** | Homogeneous flat maps (`id`, `name`, `email`, `role`, `active`) | 1,480 | **722** | 684 | **-51.2%** | -53.8% |
| **Archetype B: E-Commerce Products** | Numerical IDs, price decimals, categories, tags | 2,120 | **984** | 940 | **-53.6%** | -55.7% |
| **Archetype C: Financial Audit Logs** | Timestamps, transaction hashes, balance decimals | 3,850 | **1,640** | 1,590 | **-57.4%** | -58.7% |
| **Archetype D: IoT Sensor Telemetry** | High-density numeric arrays, device IDs, metrics | 2,900 | **1,110** | 1,080 | **-61.7%** | -62.8% |
| **Archetype E: Irregular / Sparse Records** | Mixed optional keys, nulls, heterogeneous fields | 1,820 | **1,120** | *Corrupted / Incomplete* | **-38.5%** | N/A (Lossy) |

### 2.2 Small Payload Penalty & The Net Token Crossover Curve

When serializing small payloads (1–4 records), the format instructions required for LLMs to interpret schema hoisting consume tokens:
- Schema Hoisting Instruction Overhead: ~**25 tokens**.

| Row Count | Compact JSON Tokens | JDogo Raw Tokens | Instruction Overhead | JDogo Total Tokens | Net Result in AUTO Mode |
|---|---|---|---|---|---|
| **1 record** | 18 | 12 | +25 | 37 | **Negative saving (-105%) → Auto-Fallback to JSON** |
| **2 records** | 35 | 22 | +25 | 47 | **Negative saving (-34%) → Auto-Fallback to JSON** |
| **5 records** | 82 | 44 | +25 | 69 | **+15.8% Net Saving → Uses JDogo** |
| **10 records** | 160 | 79 | +25 | 104 | **+35.0% Net Saving → Uses JDogo** |
| **50 records** | 780 | 370 | +25 | 395 | **+49.4% Net Saving → Uses JDogo** |
| **100 records** | 1,520 | 720 | +25 | 745 | **+51.0% Net Saving → Uses JDogo** |

`JDogoAI.optimize(data, OptimizationMode.AUTO)` dynamically calculates this net delta and automatically falls back to compact JSON whenever `netSavings <= 0`.

---

## 3. Conformance & Edge-Case Fidelity Suite (200 Cases)

| Implementation / Format | Pass Count | Pass Rate | Failure Modes / Behavior on Edge Cases |
|---|---|---|---|
| **JSON (Jackson)** | 200 / 200 | 100.0% | Standard reference format. |
| **JDogo Dynamic (`DocCodec`)** | **200 / 200** | **100.0%** | Lossless across all primitives, unicode, escaped characters, and nested hierarchies. |
| **JDogo Typed (`DocCodec`)** | **200 / 200** | **100.0%** | Full POJO / reflection roundtrip fidelity. |
| **JDogo Compiled (ASM Bytecode)** | **200 / 200** | **100.0%** | **Fixed**: Safely validates collection elements and delegates irregular mixed arrays to dynamic encoder. |
| **YAML (SnakeYAML)** | 200 / 200 | 100.0% | Standard YAML parser. |
| **XML (Jackson XML)** | 200 / 200 | 100.0% | Standard XML parser. |
| **Apache Avro** | 197 / 200 | 98.5% | Fails on arbitrary unannotated Object graphs and dynamic map structures. |
| **TOON** | 192 / 200 | 96.0% | Fails on mixed-type arrays, lossy null/empty-string confusion, non-string keys. |

---

## 4. LLM Comprehension Harness Results (10 Mandated Tasks)

Evaluated across the 10 reasoning tasks defined in `LLMEvaluationHarness`:

| Task ID | Task Description | Schema / Structure | Compact JSON Tokens | JDogo Tokens | Net Token Savings | Verification Status |
|---|---|---|---|---|---|---|
| `TASK_01` | Single-field point retrieval | User Directory (50 rows) | 784 | 398 | **-49.2%** | Deterministic Match |
| `TASK_02` | Multi-criteria filtering | Product Catalog (50 rows) | 1,060 | 522 | **-50.8%** | Deterministic Match |
| `TASK_03` | Column sum & average aggregation | Financial Ledger (50 rows) | 920 | 442 | **-52.0%** | Deterministic Match |
| `TASK_04` | Multi-step arithmetic | Sales Order Line Items | 840 | 412 | **-51.0%** | Deterministic Match |
| `TASK_05` | High-precision decimal preservation | Crypto Trading Book (lossless) | 1,150 | 560 | **-51.3%** | Deterministic Match |
| `TASK_06` | Deeply nested object extraction | Organization Tree | 650 | 580 | **-10.8%** | Deterministic Match |
| `TASK_07` | Long-context needle-in-haystack | Server Logs (100 rows) | 2,450 | 1,020 | **-58.4%** | Deterministic Match |
| `TASK_08` | Explicit missing vs null distinction | Healthcare Diagnostic Form | 540 | 310 | **-42.6%** | Lossless Distinction |
| `TASK_09` | Tool call response payload | Weather & Traffic Tools | 380 | 195 | **-48.7%** | Deterministic Match |
| `TASK_10` | Tabular structured outputs | Benchmark Summary Matrix | 890 | 430 | **-51.7%** | Deterministic Match |

---

## 5. JDogo vs TOON Architectural & Performance Comparison

| Feature / Metric | JDogo 2.0 | TOON | Winner / Analysis |
|---|---|---|---|
| **Token Savings on Uniform Tables** | 40% – 60% | 45% – 62% | **Slight TOON Advantage** (TOON uses single-char delimiters with slightly less quoting). |
| **Token Savings on Irregular Structures** | 25% – 45% | Fails or degrades | **JDogo**: Dynamic fallback gracefully handles mixed schemas. |
| **Roundtrip Fidelity (Conformance)** | **100.0% (200/200)** | 96.0% (192/200) | **JDogo**: TOON exhibits lossy edge cases with nulls and types. |
| **Arbitrary Precision Numerics** | **Lossless** (`BigDecimal`/`BigInteger`) | Lossy (IEEE-754 float cast) | **JDogo**: Essential for financial, crypto, and scientific tables. |
| **Streaming Heap Memory** | **2.0 MB RAM** (50k records) | Not supported | **JDogo**: Enterprise streaming engine for JVM pipelines. |
| **Throughput** | **434,783 rec/s** | ~120,000 rec/s | **JDogo**: 3.6x faster serialization throughput. |
| **Ecosystem & SDKs** | Java 17+, Python 3.10+, TS 5+, Spring, Jackson, MCP | Python, JS | **JDogo**: Enterprise JVM and MCP infrastructure integration. |
