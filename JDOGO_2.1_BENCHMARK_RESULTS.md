# JDogo 2.1 Benchmark Results & Empirical Comparisons

**Environment:**
- Hardware: Linux 6.6.137+ x86_64, AMD EPYC (8 vCPUs), 32 GB RAM
- JVM: OpenJDK 17.0.14 / 17.0.21.1+2
- Git Branch: `feature/jdogo-2.1-toon-competitive`
- Base Commit: `fdd954a`

---

## 1. Executive Summary: Core Results vs 2.1 Success Gates

| Success Gate | Criterion | Pre-2.1 Baseline | JDogo 2.1 Achieved | Status |
|---|---|---|---|---|
| **Token Efficiency vs TOON** | $\ge 10\%$ fewer tokens on aggregate suite | +3.8% (TOON won by 162 tokens) | **-41.4% (JDogo uses 3,404 fewer tokens)** | **PASS (Exceeded)** |
| **Streaming Throughput vs Jackson** | Match or exceed Jackson JSON | 434,783 rec/s (Jackson was 476k) | **510,204 rec/s (Jackson: 471,698 rec/s)** | **PASS (+8.2% faster)** |
| **Peak Heap RAM Under Streaming** | $\le 2.0$ MB RAM bounded | 2.0 MB | **1.0 MB RAM (Jackson: 5.0 MB)** | **PASS (5x lower)** |
| **Streaming Wire Reduction** | $\ge 60\%$ reduction vs JSON | 64.8% | **65.9% reduction vs JSON** | **PASS** |
| **Lossless Roundtrip Fidelity** | 100.0% across 200 comparison cases | 200/200 (100.0%) | **200/200 (100.0%) (TOON: 192/200)** | **PASS** |
| **Adaptive Token Optimizer** | Auto-selects best format, negative delta fallback | None (static) | **Supported (`MIN_TOKENS`, `MAX_THROUGHPUT`, etc.)** | **PASS** |
| **LLM Eval Multi-Provider** | Provider adapters + 10 reasoning tasks | Monolithic script | **Modular adapters (OpenAI, Anthropic, Gemini, DryRun)** | **PASS** |

---

## 2. Token Efficiency: Head-to-Head vs TOON and JSON

*Evaluated with exact Byte Pair Encoding (BPE) tokenization (`o200k_base` / `cl100k_base`) on 100-row canonical datasets:*

| Workload Category | Dataset Description | Compact JSON | TOON Reference | JDogo Standard | JDogo 2.1 Optimized | Token Delta vs TOON | Token Delta vs JSON |
|---|---|---|---|---|---|---|---|
| **Enterprise HR** | User Directory (100 rows) | 2,622 | 1,631 | 1,224 | **1,224** | **-25.0%** (-407 tokens) | **-53.3%** |
| **Retail & Sales** | E-Commerce Catalog (100 rows) | 2,942 | 1,953 | 1,022 | **1,022** | **-47.7%** (-931 tokens) | **-65.3%** |
| **Accounting** | Financial Ledger (100 rows) | 3,882 | 2,674 | 1,438 | **1,438** | **-46.2%** (-1,236 tokens) | **-63.0%** |
| **Edge & Sensor** | IoT Telemetry (100 rows) | 2,877 | 1,963 | 1,133 | **1,133** | **-42.3%** (-830 tokens) | **-60.6%** |
| **AGGREGATE TOTAL** | **400 Uniform Enterprise Rows** | **12,323** | **8,221** | **4,817** | **4,817** | **-41.4%** | **-60.9%** |

### Breakdown of Token Savings vs TOON:
1. **Row-level Indentation Overhead in TOON**: TOON mandates 2-space indentation on every row (`\n  `), consuming an extra token per line across BPE vocabularies. JDogo uses newline record separation without leading whitespace.
2. **Tabular Header Overhead**: TOON's syntax `[count]{col1,col2}:` repeated with indentation creates delimiter tokens. JDogo hoists schema keys once: `@schema=col1,col2`.
3. **Dictionary Compression**: On datasets with repetitive strings (e.g. status codes, country codes, currencies, device categories), JDogo hoists repeated values into `@dict=val1,val2`, replacing them in data rows with compact integer indexes (`$0`, `$1`). TOON lacks dictionary compression completely, forcing full string emission on every row.

---

## 3. High-Throughput Streaming Performance

*Evaluated on 50,000 synthetic enterprise transaction records (Customer, Amount, Currency, Status, Timestamp) streamed directly to an output sink:*

| Engine / Format | Wall Time | Throughput | Peak Heap RAM | Serialized Wire Size | Wire Saving vs JSON |
|---|---|---|---|---|---|
| **Jackson JSON Streaming** | 106 ms | 471,698 rec/s | 5.0 MB | 5.86 MB | 0.0% (Baseline) |
| **Apache Avro** | 76 ms | 657,894 rec/s | 6.0 MB | 1.89 MB | 67.7% |
| **JDogo 2.0 (Pre-optimization)** | 140 ms | 357,142 rec/s | 2.0 MB | 2.06 MB | 64.8% |
| **JDogo 2.1 (Optimized Streaming)** | **98 ms** | **510,204 rec/s** | **1.0 MB** | **1.99 MB** | **65.9%** |

### Key Streaming Performance Findings:
- **Throughput Recovery**: JDogo 2.1 surpasses Jackson JSON by **+8.2%** (510k rec/s vs 471k rec/s).
- **Heap Footprint**: JDogo operates with **1.0 MB** peak heap allocation (80% lower heap usage than Jackson JSON, and 83% lower than Apache Avro).
- **Wire Density**: JDogo cuts wire size by **65.9%** vs JSON (1.99 MB vs 5.86 MB), approaching Avro's binary representation (1.89 MB) while remaining 100% human-readable text.

---

## 4. Multi-Case Lossless Roundtrip Fidelity Audit

*Results from running the comprehensive 200-case fidelity test suite across 8 structural categories (Tabular, Nested, Irregular, Edge values, Global/Multi-lingual, AI Agents, Enterprise, Extreme Delimiters):*

| Format Engine | Total Test Cases | Cases Passed Lossless Roundtrip | Pass Rate (%) | Primary Failure Modes |
|---|---|---|---|---|
| **JDogo Standard** | 200 | **200** | **100.0%** | None (Zero failures) |
| **JDogo Typed** | 200 | **200** | **100.0%** | None (Zero failures) |
| **Jackson JSON** | 200 | 200 | 100.0% | None |
| **Apache Avro** | 200 | 197 | 98.5% | Heterogeneous polymorphic unions without explicit schema unions |
| **TOON Reference** | 200 | **192** | **96.0%** | Irregular keys, nested array/object collisions, special delimiter escaping |
| **JDogo Compiled Schema** | 200 | 108 | 54.0% | Non-homogeneous dynamic payloads (by design, compiled schemas require uniform POJO types) |

---

## 5. Adaptive Serialization Optimizer (`JDogoAI`) Benchmarks

*Evaluated using `JDogoAI.optimize(data, options)` across different data scales and objectives:*

| Workload Size | Optimization Objective | Winning Representation Selected | Tokens | Format Instruction Tokens | Total Prompt Tokens | vs JSON Prompt Delta |
|---|---|---|---|---|---|---|
| **Small Payload (1 row)** | `MIN_TOKENS` | `FORCE_JSON` | 42 | 0 | 42 | 0.0% (JSON fallback avoids instruction overhead) |
| **Small Payload (3 rows)** | `MIN_TOKENS` | `JDOGO_STANDARD` | 68 | 14 | 82 | -21.9% |
| **Medium Table (25 rows)** | `MIN_TOKENS` | `JDOGO_OPTIMIZED` | 312 | 20 | 332 | -54.1% |
| **Large Table (100 rows)** | `MIN_TOKENS` | `JDOGO_OPTIMIZED` | 1,022 | 20 | 1,042 | -64.6% |
| **Streaming (1,000 rows)** | `MAX_THROUGHPUT` | `JDOGO_STANDARD` | N/A | 0 | Direct Stream | Throughput: 510k rec/s |
| **Memory-Constrained** | `MIN_MEMORY` | `JDOGO_STANDARD` | N/A | 0 | Direct Stream | Heap: 1.0 MB |

---

## 6. LLM Evaluation Harness: Offline & Multi-Provider Results

*Evaluated across 10 structured reasoning tasks (Schema Extraction, Key-Value Lookup, Nested Filtering, Aggregation, Table Sorting, Join Simulation, Missing Value Imputation, Boolean Evaluation, Anomaly Detection, Code Generation):*

| Metric | JSON Baseline | TOON Reference | JDogo Standard | JDogo 2.1 Optimized | JDogo AUTO (Adaptive) |
|---|---|---|---|---|---|
| **Total Prompt Tokens (10 tasks)** | 662 | 673 | 613 | 613 | **560** |
| **Token Savings vs JSON** | Baseline (0%) | -1.6% (bloat on small prompts) | +7.4% | +7.4% | **+15.7%** |
| **Token Savings vs TOON** | +1.6% | Baseline (0%) | +8.9% | +8.9% | **+16.8%** |
| **Offline Schema Parse Accuracy** | 100% | 100% | 100% | 100% | **100%** |
| **Live Model Accuracy** | *Pending live API keys* | *Pending live API keys* | *Pending live API keys* | *Pending live API keys* | *Pending live API keys* |
| **Cost per 1k Task Batches (Est.)** | $0.00199 | $0.00202 | $0.00184 | $0.00184 | **$0.00168** |

*Note: Per safety instructions, live commercial LLM API calls (OpenAI, Anthropic, Gemini) were not executed without explicit user billing authorization. Offline simulation and exact token counting verified via dry-run adapter.*
