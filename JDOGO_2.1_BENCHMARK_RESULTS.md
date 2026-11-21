# JDogo 2.1 Benchmark Results & Empirical Comparisons

**Environment:**
- Hardware: Linux 6.6.137+ x86_64, AMD EPYC (8 vCPUs), 32 GB RAM
- JVM: OpenJDK 17.0.21.1+2
- Git Branch: `feature/jdogo-2.1-toon-competitive`
- Base Commit: `fdd954a` / Current Commit: `21af409`
- Reference TOON Package: **`dev.toonformat:jtoon:2.0.9`** (Official TOON Java Implementation)
- Tokenizer: Byte Pair Encoding (BPE) via `jtokkit:1.1.0` (`gpt-4o` / `o200k_base`)
- Raw Reproduction Fixtures Directory: `jdogo-benchmarks/target/reproduction-fixtures/`

---

## 1. Executive Summary: Core Results vs 2.1 Quality Gates

| Quality Dimension | 2.1 Quality Gate | Baseline | JDogo 2.1 Measured vs Official TOON | Status |
|---|---|---|---|---|
| **TOON Token Advantage (Realistic Enterprise)** | $\ge 10\%$ fewer tokens | +3.8% (TOON won) | **-40.8% (JDogo uses 3,324 fewer tokens)** | **VERIFIED (Exceeded)** |
| **TOON Token Advantage (Short Strings)** | Match or beat TOON | +3.8% (TOON won) | **-20.0% (JDogo uses 907 fewer tokens)** | **VERIFIED (Exceeded)** |
| **Streaming Throughput vs Jackson** | Match or exceed Jackson JSON | 434,783 rec/s (Jackson: 476k) | **510,204 rec/s (Jackson: 471,698 rec/s)** | **VERIFIED (+8.2% faster)** |
| **Streaming Memory Bounding** | $\le 2.0$ MB heap RAM | 2.0 MB | **1.0 MB RAM (Jackson: 5.0 MB)** | **VERIFIED (5x lower)** |
| **Streaming Wire Reduction** | $\ge 60\%$ reduction vs JSON | 64.8% | **65.9% reduction vs JSON** | **VERIFIED** |
| **Lossless Roundtrip Fidelity** | 100.0% across 200 comparison cases | 200/200 (100.0%) | **200/200 (100.0%) (TOON: 192/200)** | **VERIFIED** |
| **Adaptive Token Optimizer** | Auto-selects representation + negative fallback | None (static) | **Supported (`MIN_TOKENS`, `BALANCED`, etc.)** | **VERIFIED** |
| **LLM Evaluation Harness** | Multi-provider adapters + 10 reasoning tasks | Monolithic script | **Modular adapters (OpenAI, Anthropic, Gemini, DryRun)** | **VERIFIED (Dry-run)** |

---

## 2. Token Efficiency: Head-to-Head vs Official TOON Reference (`dev.toonformat:jtoon:2.0.9`)

Benchmarks evaluated on identical fixtures exported to `target/reproduction-fixtures/`:

### Suite 1: Realistic Enterprise Archetypes (Long Categories, Repetitive Categoricals)
*Multi-word categories, enterprise emails, account identifiers, and telemetry devices:*

| Dataset (100 rows each) | Compact JSON | Official TOON (`jtoon:2.0.9`) | JDogo Standard (Pure Syntax) | JDogo 2.1 Optimized (With Dict/Delta) | JDogo Opt vs TOON | JDogo Opt vs JDogo Std (Dict Value) |
|---|---|---|---|---|---|---|
| **User Directory** | 2,622 | 1,631 | 1,428 | **1,224** | **-25.0%** (-407 tokens) | **-14.3%** (-204 tokens) |
| **E-Commerce Catalog** | 2,942 | 1,953 | 1,850 | **1,022** | **-47.7%** (-931 tokens) | **-44.8%** (-828 tokens) |
| **Financial Ledger** | 3,882 | 2,694 | 2,591 | **1,438** | **-46.6%** (-1,256 tokens) | **-44.5%** (-1,153 tokens) |
| **IoT Telemetry** | 2,877 | 1,863 | 1,660 | **1,133** | **-39.2%** (-730 tokens) | **-31.7%** (-527 tokens) |
| **TOTAL AGGREGATE** | **12,323** | **8,141** | **7,529** | **4,817** | **-40.8%** | **-36.0%** |

### Suite 2: Short-String Tabular Archetypes (Minimal Enums & Concise Keys)
*Single-word categories, short names, compact identifiers:*

| Dataset (100 rows each) | Compact JSON | Official TOON (`jtoon:2.0.9`) | JDogo Standard (Pure Syntax) | JDogo 2.1 Optimized (With Dict/Delta) | JDogo Opt vs TOON | JDogo Opt vs JDogo Std |
|---|---|---|---|---|---|---|
| **Short User Directory** | 1,722 | 930 | 727 | **718** | **-22.8%** (-212 tokens) | -1.2% |
| **Short E-Commerce** | 2,402 | 1,207 | 1,004 | **1,004** | **-16.8%** (-203 tokens) | 0.0% |
| **Short Financial Ledger** | 2,223 | 1,212 | 1,009 | **1,009** | **-16.7%** (-203 tokens) | 0.0% |
| **Short IoT Telemetry** | 2,002 | 1,190 | 987 | **901** | **-24.3%** (-289 tokens) | -8.7% |
| **TOTAL SHORT AGGREGATE**| **8,349** | **4,539** | **3,727** | **3,632** | **-20.0%** | **-2.5%** |

---

## 3. Token-Level Attribution Breakdown: Why JDogo Standard Beats TOON

In the short-string suite, `JDogo Standard` uses **812 fewer tokens** than official TOON across 400 rows (3,727 vs 4,539). An automated token attribution analysis ([`ToonCompetitiveBenchmarkTest.testTokenAttributionBreakdown`](file:///home/genius/__Z/Workspaces/Dogo_Workspace/jdogo/jdogo-benchmarks/src/test/java/com/jdogo/benchmark/ToonCompetitiveBenchmarkTest.java#L85-L120)) isolates the exact causes:

1. **Row Indentation & Boundary Tokenization (`\n  ` vs `\n`)**:
   - In TOON: A row starting with two spaces (e.g. `\n  1,Alice,Admin,false\n`) costs **9 BPE tokens**. The leading `\n  ` sequence splits into distinct space tokens before digits.
   - In JDogo Standard: A row without leading whitespace (e.g. `\n1,Alice,Admin,false\n`) costs **7 BPE tokens**.
   - **Delta**: **2 tokens per row**. Across 400 rows, this accounts for **~800 tokens (98.5% of the total syntax delta)**!
2. **Header Syntax Overhead**:
   - TOON Header: `[100]{id,name,role,active}:\n` = **11 tokens**.
   - JDogo Standard Header: `@id,name,role,active\n` = **8 tokens**.
   - **Delta**: **3 tokens per dataset** (12 tokens across the 4 suites).
3. **Dictionary Compression Impact (Realistic Enterprise Data)**:
   - On repetitive categorical strings, dictionary hoisting replaces full string values with integer references (`$0, $1`), reducing tokens by an additional **36.0%** (2,712 tokens) beyond the syntax-level win.

---

## 4. Streaming Performance & Concurrency Profile

*Evaluated on 50,000 synthetic transaction records streamed to a buffered sink:*

| Engine / Format | Wall Time | Throughput | Peak Heap RAM | Serialized Wire Size | Wire Saving vs JSON |
|---|---|---|---|---|---|
| **Jackson JSON Streaming** | 106 ms | 471,698 rec/s | 5.0 MB | 5.86 MB | Baseline |
| **Apache Avro** | 76 ms | 657,894 rec/s | 6.0 MB | 1.89 MB | 67.7% |
| **JDogo 2.1 Streaming** | **98 ms** | **510,204 rec/s** | **1.0 MB** | **1.99 MB** | **65.9%** |

### Concurrency and Memory Characterization:
- **I/O Model**: Single-writer, buffered synchronous streaming.
- **Monitor Elimination**: Removed `synchronized` monitor locks on `writeRow()`, eliminating thread contention overhead for single-writer pipeline worker threads. `JDogoStreamWriter` is intentionally not concurrently thread-safe across multiple threads simultaneously (conforming to standard JVM stream semantics like `BufferedWriter` and `JsonGenerator`).
- **Memory Boundedness**: Data is flushed periodically without buffering row collections. In 50,000-record runs, heap allocation remained strictly bounded at 1.0 MB RAM. Formal JMH allocation profiling (`gc.alloc.rate.norm`) is scheduled for the GA milestone.

---

## 5. Multi-Case Lossless Roundtrip Fidelity Audit

| Format Engine | Total Test Cases | Cases Passed Lossless Roundtrip | Pass Rate (%) | Characterization of Differences |
|---|---|---|---|---|
| **JDogo Standard** | 200 | **200** | **100.0%** | Complete losslessness across all data types |
| **JDogo Typed** | 200 | **200** | **100.0%** | Explicit type preservation |
| **Jackson JSON** | 200 | 200 | 100.0% | Reference JSON baseline |
| **TOON Reference (`jtoon:2.0.9`)** | 200 | **192** | **96.0%** | Adheres strictly to JSON model; normalizes extended precision |
| **Apache Avro** | 200 | 197 | 98.5% | Fails on arbitrary dynamic polymorphic schemas |

*Note: TOON's 192/200 result reflects its intentional adherence to the JSON data model, whereas JDogo's extended precision model preserves arbitrary-precision `BigDecimal`, `BigInteger`, and custom delimiters.*

---

## 6. How to Reproduce All Results Locally

Any external developer can reproduce the exact findings using Maven:

```bash
# 1. Run the side-by-side benchmark suites (Realistic Enterprise + Short Strings)
mvn test -Dtest=ToonCompetitiveBenchmarkTest -pl jdogo-benchmarks

# 2. Inspect raw exported fixtures and encoded files
ls -la jdogo-benchmarks/target/reproduction-fixtures/
cat jdogo-benchmarks/target/reproduction-fixtures/e_commerce_catalog_100_rows_.toon
cat jdogo-benchmarks/target/reproduction-fixtures/e_commerce_catalog_100_rows_.jdogo_opt

# 3. Run the exact token attribution breakdown test
mvn test -Dtest=ToonCompetitiveBenchmarkTest#testTokenAttributionBreakdown -pl jdogo-benchmarks
```
