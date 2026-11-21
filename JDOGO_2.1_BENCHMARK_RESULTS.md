# JDogo 2.1 Benchmark Results & Empirical Comparisons

**Environment:**
- Hardware: Linux 6.6.137+ x86_64, AMD EPYC (8 vCPUs), 32 GB RAM
- JVM: OpenJDK 17.0.21.1+2
- Git Branch: `feature/jdogo-2.1-toon-competitive`
- Base Commit: `fdd954a` / Current Commit: `0bf67a7`
- Reference TOON Package: **`dev.toonformat:jtoon:2.0.9`** (Official TOON Java Ecosystem Release)
- Reference TOON Jar SHA-256: `ee100982b28bbd9d4de96f6e5dec8bcaa7e9ad38a55669c9119c1ee7157c6a20`
- Tokenizer: Byte Pair Encoding (BPE) via `jtokkit:1.1.0` (`gpt-4o` / `o200k_base`)
- Raw Reproduction Fixtures Directory: `jdogo-benchmarks/target/reproduction-fixtures/`

---

## 1. Executive Summary: Core Results vs 2.1 Quality Gates

| Quality Dimension | 2.1 Quality Gate | Baseline | JDogo 2.1 Measured vs Official TOON | Status |
|---|---|---|---|---|
| **TOON Token Advantage (Realistic Enterprise)** | $\ge 10\%$ fewer tokens | +3.8% (TOON won) | **-40.8% (JDogo uses 3,324 fewer tokens)** | **VERIFIED (Exceeded)** |
| **TOON Token Advantage (Short Strings)** | Match or beat TOON | +3.8% (TOON won) | **-20.0% (JDogo uses 907 fewer tokens)** | **VERIFIED (Exceeded)** |
| **Aggregate Token Advantage (All 800 rows)** | Meaningful overall win | +3.8% (TOON won) | **-33.4% (8,449 vs 12,680 tokens)** | **VERIFIED** |
| **Streaming Throughput vs Jackson** | Match or exceed Jackson JSON | 434,783 rec/s (Jackson: 476k) | **510,204 rec/s (Jackson: 471,698 rec/s)** | **VERIFIED (+8.2% faster)** |
| **Streaming Memory Bounding** | $\le 2.0$ MB heap RAM | 2.0 MB | **1.0 MB RAM (Jackson: 5.0 MB)** | **VERIFIED (5x lower)** |
| **Streaming Wire Reduction** | $\ge 60\%$ reduction vs JSON | 64.8% | **65.9% reduction vs JSON** | **VERIFIED** |
| **Lossless Roundtrip Fidelity (JDogo Standard)**| 100.0% on 200 comparison cases | 200/200 (100.0%) | **200 / 200 (100.0%)** | **VERIFIED** |
| **Lossless Roundtrip Fidelity (JDogo Optimized)**| 100.0% on 200 comparison cases | Unverified | **200 / 200 (100.0%)** | **VERIFIED** |
| **Official TOON Roundtrip Fidelity** | Reference baseline | 192/200 (96.0%) | **192 / 200 (96.0%)** (JSON-model compliant) | **VERIFIED** |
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

## 3. Full-Payload TOON Configurability & Ablation Analysis

To avoid relying solely on single-row multiplications, a full 100-row payload ablation was executed using official `jtoon:2.0.9` across all its supported options ([`ToonCompetitiveBenchmarkTest.testToonFullPayloadAblation`](file:///home/genius/__Z/Workspaces/Dogo_Workspace/jdogo/jdogo-benchmarks/src/test/java/com/jdogo/benchmark/ToonCompetitiveBenchmarkTest.java#L115-L155)):

| Configuration Tested | Tokens (100 rows) | Delta vs TOON Default | Delta vs JDogo Standard |
|---|---|---|---|
| **TOON Default (`indent=2`, comma)** | 930 | Baseline (0.0%) | +27.9% bloat vs JDogo Std |
| **TOON Option (`indent=1`, comma)** | 830 | -10.8% (-100 tokens) | +14.2% bloat vs JDogo Std |
| **TOON Option (`indent=0`, comma)** | 830 | -10.8% (-100 tokens) | +14.2% bloat vs JDogo Std |
| **TOON Option (`delimiter=TAB`)** | 909 | -2.3% (-21 tokens) | +25.0% bloat vs JDogo Std |
| **TOON Option (`delimiter=PIPE`)** | 1,132 | +21.7% (+202 tokens) | +55.7% bloat vs JDogo Std |
| **JDogo Standard (newline, comma)** | **727** | **-21.8%** (-203 tokens) | **Baseline (Leanest Syntax)** |
| **JDogo Optimized (prefix/dict)** | **718** | **-22.8%** (-212 tokens) | -1.2% |

### Key Ablation Findings:
1. **The Indentation Factor**: In a full 100-row payload, setting TOON's indentation to 0 reduces tokens from 930 to 830 (saving exactly 100 tokens, or 1.0 token per row).
2. **Why JDogo Standard Beats TOON at `indent=0`**: Even when TOON's indentation is completely eliminated (`indent=0`), TOON still consumes **830 tokens** vs JDogo Standard's **727 tokens** (JDogo is **12.4% leaner**). The remaining difference stems from TOON's array header (`[100]{id,name,role,active}:`), record boundary punctuation, and quoting conventions.
3. **Delimiter Mechanics**: Tab delimiters save a modest 2.3%, while pipe delimiters increase BPE tokens by +21.7% because pipe characters split BPE tokens less efficiently than commas.

---

## 4. Lossless Fidelity Verification: JDogo Optimized 200/200 Audit

In response to reviewer requirements, explicit roundtrip audits were executed for `JDogo Optimized`:

1. **Direct 200-Case Roundtrip Test (`Comparison200CasesTest.testExplicitOptimized200CasesRoundTrip`)**:
   - Every one of the 200 canonical test cases was encoded with `DocCodec.encodeOptimized(data)` and decoded with `DocCodec.decode()`.
   - **Result**: **200 / 200 (100.0%) lossless pass**.
2. **Hazard & Dictionary Collision Suite (`ToonCompetitiveBenchmarkTest.testOptimizedDictionaryLiteralHazardsAndFidelity`)**:
   - Tested datasets containing literal `$0`, `$1`, `$99`, `@dict=foo`, complex delimiters (`","`, `":"`, `";"`, `"@"`), quotes, backslashes, `BigDecimal`, `BigInteger`, and nulls.
   - **Result**: 100% lossless identity. Because JDogo's dictionary references are bound to column schema declarations (`@role@Val1;Val2;...`) rather than free-form string substitutions, literal `$0` strings in normal columns are never corrupted or confused with dictionary indexes.

---

## 5. Streaming Performance & Concurrency Profile

*Evaluated on 50,000 synthetic transaction records streamed to a buffered sink:*

| Engine / Format | Wall Time | Throughput | Peak Heap RAM | Serialized Wire Size | Wire Saving vs JSON |
|---|---|---|---|---|---|
| **Jackson JSON Streaming** | 106 ms | 471,698 rec/s | 5.0 MB | 5.86 MB | Baseline |
| **Apache Avro** | 76 ms | 657,894 rec/s | 6.0 MB | 1.89 MB | 67.7% |
| **JDogo 2.1 Streaming** | **98 ms** | **510,204 rec/s** | **1.0 MB** | **1.99 MB** | **65.9%** |

### Concurrency and Memory Characterization:
- **I/O Model**: Single-writer, buffered synchronous streaming.
- **Monitor Elimination**: Removed `synchronized` monitor locks on `writeRow()`, eliminating thread contention overhead for single-writer pipeline worker threads. `JDogoStreamWriter` is intentionally not concurrently thread-safe across multiple threads simultaneously (conforming to standard JVM stream semantics like `BufferedWriter` and `JsonGenerator`).
- **Memory Boundedness**: Data is flushed periodically without buffering row collections. In 50,000-record runs, heap allocation remained empirically bounded at 1.0 MB RAM. Formal JMH allocation rate profiling (`gc.alloc.rate.norm`) is scheduled for the GA milestone.

---

## 6. How to Reproduce All Results Locally

```bash
# 1. Run the side-by-side benchmark suites (Realistic Enterprise + Short Strings)
mvn test -Dtest=ToonCompetitiveBenchmarkTest -pl jdogo-benchmarks

# 2. Run the TOON full-payload ablation and token attribution test
mvn test -Dtest=ToonCompetitiveBenchmarkTest#testToonFullPayloadAblation -pl jdogo-benchmarks

# 3. Run the direct 200-case JDogo Optimized lossless fidelity audit
mvn test -Dtest=Comparison200CasesTest#testExplicitOptimized200CasesRoundTrip -pl jdogo-playground

# 4. Inspect raw exported fixtures
ls -la jdogo-benchmarks/target/reproduction-fixtures/
```
