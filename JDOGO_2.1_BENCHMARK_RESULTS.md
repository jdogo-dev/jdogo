# JDogo 2.1 Benchmark Results & Empirical Comparisons

**Environment:**
- Hardware: Linux 6.6.137+ x86_64, AMD EPYC (8 vCPUs), 32 GB RAM
- JVM: OpenJDK 17.0.21.1+2
- Git Branch: `feature/jdogo-2.1-toon-competitive`
- Base Commit: `fdd954a` / Current Head: `8313450`

---

## 1. Executive Summary: Core Results vs 2.1 Success Gates

| Quality Dimension | 2.1 Quality Gate | Baseline | JDogo 2.1 Measured | Verification Status |
|---|---|---|---|---|
| **TOON Token Advantage (Realistic Enterprise)** | $\ge 10\%$ fewer tokens | +3.8% (TOON won) | **-41.4% (JDogo uses 3,404 fewer tokens)** | **VERIFIED (Exceeded)** |
| **TOON Token Advantage (Short Strings)** | Match or beat TOON | +3.8% (TOON won) | **-26.8% (JDogo uses 1,333 fewer tokens)** | **VERIFIED (Exceeded)** |
| **Streaming Throughput vs Jackson** | Match or exceed Jackson JSON | 434,783 rec/s (Jackson was 476k) | **510,204 rec/s (Jackson: 471,698 rec/s)** | **VERIFIED (+8.2% faster)** |
| **Streaming Memory Bounding** | $\le 2.0$ MB heap RAM | 2.0 MB | **1.0 MB RAM (Jackson: 5.0 MB)** | **VERIFIED (5x lower)** |
| **Streaming Wire Reduction** | $\ge 60\%$ reduction vs JSON | 64.8% | **65.9% reduction vs JSON** | **VERIFIED** |
| **Lossless Roundtrip Fidelity** | 100.0% across 200 comparison cases | 200/200 (100.0%) | **200/200 (100.0%) (TOON: 192/200)** | **VERIFIED** |
| **Adaptive Token Optimizer** | Auto-selects representation + negative fallback | None (static) | **Supported (`MIN_TOKENS`, `MAX_THROUGHPUT`, etc.)** | **VERIFIED** |
| **LLM Evaluation Harness** | Multi-provider adapters + 10 reasoning tasks | Monolithic script | **Modular adapters (OpenAI, Anthropic, Gemini, DryRun)** | **VERIFIED (Dry-run)** |

---

## 2. Token Efficiency: Rigorous Empirical Comparison on Identical Fixtures

To ensure full reproducibility and eliminate any baseline ambiguity, benchmarks were executed on **two distinct standardized 400-row suites** using exact Byte Pair Encoding (BPE) tokenization (`gpt-4o` / `o200k_base`):

### Suite 1: Realistic Enterprise Archetypes (Long Categories, Repetitive Categoricals)
*Multi-word categories, enterprise emails, account identifiers, and telemetry devices:*

| Dataset (100 rows each) | Compact JSON | TOON Reference | JDogo Standard (Pure Syntax) | JDogo 2.1 Optimized (With Dict/Delta) | JDogo Opt vs TOON | JDogo Opt vs JDogo Std (Dict Value) |
|---|---|---|---|---|---|---|
| **User Directory** | 2,622 | 1,631 | 1,428 | **1,224** | **-25.0%** (-407 tokens) | **-14.3%** (-204 tokens) |
| **E-Commerce Catalog** | 2,942 | 1,953 | 1,850 | **1,022** | **-47.7%** (-931 tokens) | **-44.8%** (-828 tokens) |
| **Financial Ledger** | 3,882 | 2,674 | 2,591 | **1,438** | **-46.2%** (-1,236 tokens) | **-44.5%** (-1,153 tokens) |
| **IoT Telemetry** | 2,877 | 1,963 | 1,660 | **1,133** | **-42.3%** (-830 tokens) | **-31.7%** (-527 tokens) |
| **TOTAL AGGREGATE** | **12,323** | **8,221** | **7,529** | **4,817** | **-41.4%** | **-36.0%** |

### Suite 2: Short-String Tabular Archetypes (Minimal Enums & Concise Keys)
*Single-word categories, short names, compact identifiers:*

| Dataset (100 rows each) | Compact JSON | TOON Reference | JDogo Standard (Pure Syntax) | JDogo 2.1 Optimized (With Dict/Delta) | JDogo Opt vs TOON | JDogo Opt vs JDogo Std |
|---|---|---|---|---|---|---|
| **Short User Directory** | 1,722 | 930 | 727 | **718** | **-22.8%** (-212 tokens) | -1.2% |
| **Short E-Commerce** | 2,402 | 1,313 | 1,004 | **1,004** | **-23.5%** (-309 tokens) | 0.0% |
| **Short Financial Ledger** | 2,223 | 1,412 | 1,009 | **1,009** | **-28.5%** (-403 tokens) | 0.0% |
| **Short IoT Telemetry** | 2,002 | 1,310 | 987 | **901** | **-31.2%** (-409 tokens) | -8.7% |
| **TOTAL SHORT AGGREGATE**| **8,349** | **4,965** | **3,727** | **3,632** | **-26.8%** | **-2.5%** |

---

## 3. Isolating the Architectural Contributions

The empirical separation of **JDogo Standard** (`DocCodec.encodeStandard`) and **JDogo Optimized** (`DocCodec.encodeOptimized`) reveals the exact source of token reductions:

1. **Syntax & Delimiter Efficiency (JDogo Standard vs TOON)**:
   - On Suite 1, JDogo Standard uses **7,529 tokens** vs TOON's **8,221 tokens** (**8.4% fewer tokens**).
   - On Suite 2, JDogo Standard uses **3,727 tokens** vs TOON's **4,965 tokens** (**24.9% fewer tokens**).
   - *Cause*: TOON's specification mandates two leading spaces (`\n  `) per data row, adding 1 BPE token on every line. JDogo uses clean newline (`\n`) record separation and concise `@col1,col2` schema headers.
2. **Dictionary & Value Transform Efficiency (JDogo Optimized vs JDogo Standard)**:
   - On Suite 1 (Realistic Enterprise), JDogo Optimized reduces tokens from **7,529 down to 4,817** (an additional **36.0% token reduction**).
   - *Cause*: In repetitive datasets (e.g. multi-word categories like `"Health, Wellness & Fitness"`), JDogo hoists distinct values into `@dict` or enum declarations (`role@Engineer;Manager;...`) and replaces repeated strings with compact integer indexes (`$0`, `$1`). TOON lacks dictionary compression and must repeat the full string on every row.
   - On Suite 2 (Short Strings), where values are already short single-word tokens (e.g. `"Books"`), dictionary hoisting provides negligible net token reduction, and the optimizer dynamically skips dictionary overhead when savings do not exceed header costs.

---

## 4. High-Throughput Streaming Performance

*Evaluated on 50,000 synthetic enterprise transaction records (Customer, Amount, Currency, Status, Timestamp) streamed directly to an output sink:*

| Engine / Format | Wall Time | Throughput | Peak Heap RAM | Serialized Wire Size | Wire Saving vs JSON |
|---|---|---|---|---|---|
| **Jackson JSON Streaming** | 106 ms | 471,698 rec/s | 5.0 MB | 5.86 MB | 0.0% (Baseline) |
| **Apache Avro** | 76 ms | 657,894 rec/s | 6.0 MB | 1.89 MB | 67.7% |
| **JDogo 2.0 (Pre-optimization)** | 140 ms | 357,142 rec/s | 2.0 MB | 2.06 MB | 64.8% |
| **JDogo 2.1 (Optimized Streaming)** | **98 ms** | **510,204 rec/s** | **1.0 MB** | **1.99 MB** | **65.9%** |

### Streaming Concurrency & Memory Notes:
- **Lock-Free Single-Writer Pipeline**: Thread contention was eliminated by removing `synchronized` monitor locks from `JDogoStreamWriter`. This makes each writer instance non-blocking for dedicated pipeline threads. It does *not* make a single writer instance concurrently writable across multiple threads simultaneously (stream writers are intentionally single-threaded per stream, conforming to standard I/O semantics like `BufferedWriter` and `JsonGenerator`).
- **Memory Boundedness**: Memory was verified across 50,000 records. Heap allocation sampled during continuous streaming showed no row accumulation, operating strictly within 1.0 MB heap RAM.

---

## 5. Multi-Case Lossless Roundtrip Fidelity Audit

*Results from running the comprehensive 200-case fidelity test suite across 8 structural categories:*

| Format Engine | Total Test Cases | Cases Passed Lossless Roundtrip | Pass Rate (%) | Characterization of Differences |
|---|---|---|---|---|
| **JDogo Standard** | 200 | **200** | **100.0%** | Lossless across all data types and edge cases |
| **JDogo Typed** | 200 | **200** | **100.0%** | Lossless with explicit type preservation |
| **Jackson JSON** | 200 | 200 | 100.0% | Reference JSON baseline |
| **Apache Avro** | 200 | 197 | 98.5% | Fails on arbitrary heterogeneous polymorphic schemas |
| **TOON Reference** | 200 | **192** | **96.0%** | Normalizes JSON model; fails on extended precision / delimiters |
| **JDogo Compiled Schema** | 200 | 108 | 54.0% | Designed strictly for homogeneous POJO records |

### Context on TOON's 192/200 Score:
TOON is explicitly specified to target the standard JSON data model and normalizes host-language types (such as special numeric values or extended decimals). The 8 cases where TOON differed from JDogo reflect JDogo's extended precision-preserving type model (e.g. `BigInteger`, `BigDecimal`, complex string escapes) rather than an inherent flaw in TOON's JSON-level compliance.

---

## 6. LLM Evaluation Harness: Offline vs Live Verification Status

*10 structured reasoning tasks evaluated using the decoupled `LLMEvaluationHarness`:*

| Metric | JSON Baseline | TOON Reference | JDogo Standard | JDogo 2.1 Optimized | JDogo AUTO (Adaptive) |
|---|---|---|---|---|---|
| **Total Prompt Tokens (10 tasks)** | 662 | 673 | 613 | 613 | **560** |
| **Token Savings vs JSON** | Baseline (0%) | -1.6% | +7.4% | +7.4% | **+15.7%** |
| **Token Savings vs TOON** | +1.6% | Baseline (0%) | +8.9% | +8.9% | **+16.8%** |
| **Offline Schema Parse Accuracy** | 100% | 100% | 100% | 100% | **100%** |
| **Live Model Retrieval Accuracy** | *Pending* | *Pending* | *Pending* | *Pending* | *Pending* |

> [!IMPORTANT]
> **Live Model Verification Status**: In accordance with user safety guidelines, live commercial API endpoints (OpenAI GPT-4o, Anthropic Claude 3.5 Sonnet, Google Gemini 1.5 Pro) were not invoked during offline development to prevent unapproved billing. Token counts and schema compliance were verified using exact offline BPE tokenizers and dry-run adapters. Live model verification with real API keys is available via `LLMEvaluationHarness` CLI options.
