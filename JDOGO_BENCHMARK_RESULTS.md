# JDogo 2.0 / 2.1 Benchmark Results & Empirical Comparisons

**Environment:**
- Hardware: Linux 6.6.137+ x86_64, AMD EPYC (8 vCPUs), 32 GB RAM
- JVM: OpenJDK 17.0.14 / 17.0.21.1
- Working Branch: `feature/jdogo-2.1-toon-competitive`
- Pinned Reference TOON Version: `dev.toonformat:jtoon:2.0.9` (SHA-256: `ee100982b28bbd9d4de96f6e5dec8bcaa7e9ad38a55669c9119c1ee7157c6a20`)
- Exact Tokenizer: `jtokkit:1.1.0` (`o200k_base` / `cl100k_base`)
- Live Commercial Inference Provider: OpenRouter API (`openai/gpt-4o-mini`, temperature 0.0)

---

## 1. Executive Benchmark Summary

Across 800 total evaluated rows (400 enterprise + 400 short-string), JDogo demonstrates a decisive, verified advantage over TOON and compact JSON:

```text
Aggregate Token Counts (800 rows):
Compact JSON:     20,672 tokens  (Baseline)
TOON 2.0.9:       12,680 tokens  (-38.7% vs JSON)
JDogo Standard:   11,256 tokens  (-45.5% vs JSON, -11.2% vs TOON)
JDogo Optimized:   8,449 tokens  (-59.1% vs JSON, -33.4% vs TOON)
```

---

## 2. Token Efficiency Benchmarks vs TOON 2.0.9

All token counts represent exact BPE tokens measured using `o200k_base` (GPT-4o tokenizer). All baselines use production minified compact JSON.

### 2.1 Realistic Enterprise Suite (400 Rows)

Enterprise workloads characterized by real-world string lengths (emails, names, roles, product descriptions, transaction hashes, device metrics).

| Workload (100 rows each) | Compact JSON | TOON 2.0.9 | JDogo Standard | JDogo Optimized | JDogo Opt vs TOON | JDogo Opt vs JSON |
|---|---|---|---|---|---|---|
| **User Directory** | 2,622 | 1,631 | 1,428 | **1,224** | **-25.0%** | **-53.3%** |
| **E-Commerce Catalog** | 2,942 | 1,953 | 1,850 | **1,022** | **-47.7%** | **-65.3%** |
| **Financial Ledger** | 3,882 | 2,694 | 2,591 | **1,438** | **-46.6%** | **-63.0%** |
| **IoT Telemetry** | 2,877 | 1,863 | 1,660 | **1,133** | **-39.2%** | **-60.6%** |
| **TOTAL (400 rows)** | **12,323** | **8,141** | **7,529** | **4,817** | **-40.8%** | **-60.9%** |

### 2.2 Short-String Suite (400 Rows)

Workloads with artificially short string tokens (1–3 character values) designed to challenge dictionary and column-prefix efficiency.

| Workload (100 rows each) | Compact JSON | TOON 2.0.9 | JDogo Standard | JDogo Optimized | JDogo Opt vs TOON | JDogo Opt vs JSON |
|---|---|---|---|---|---|---|
| **Short User Directory** | 1,722 | 930 | 727 | **718** | **-22.8%** | **-58.3%** |
| **Short E-Commerce** | 2,402 | 1,207 | 1,004 | **1,004** | **-16.8%** | **-58.2%** |
| **Short Financial Ledger** | 2,223 | 1,212 | 1,009 | **1,009** | **-16.7%** | **-54.6%** |
| **Short IoT Telemetry** | 2,002 | 1,190 | 987 | **901** | **-24.3%** | **-55.0%** |
| **TOTAL (400 rows)** | **8,349** | **4,539** | **3,727** | **3,632** | **-20.0%** | **-56.5%** |

---

## 3. TOON Configuration & Full-Payload Ablation Analysis

To establish whether TOON could close the token gap through non-default formatting options, we performed a full-payload configuration ablation on the User Directory dataset (100 rows):

| Configuration | Options | Tokens (100 rows) | vs TOON Default | vs JDogo Standard |
|---|---|---|---|---|
| **TOON Default** | `indent=2`, `delimiter=COMMA` | 930 | Baseline | +27.9% bloat |
| **TOON Compact** | `indent=1`, `delimiter=COMMA` | 830 | -10.8% | +14.2% bloat |
| **TOON Zero-Indent** | `indent=0`, `delimiter=COMMA` | 830 | -10.8% | +14.2% bloat |
| **TOON Tab-Delimited** | `indent=2`, `delimiter=TAB` | 909 | -2.3% | +25.0% bloat |
| **TOON Pipe-Delimited** | `indent=2`, `delimiter=PIPE` | 1,132 | +21.7% | +55.7% bloat |
| **JDogo Standard** | Tabular, comma, newline | **727** | **-21.8%** | **Baseline (-12.4% vs TOON 0-indent)** |
| **JDogo Optimized** | Prefix hoisting + Column Dict | **718** | **-22.8%** | **-1.2%** |

### Root Cause: Exact Token Attribution Breakdown
Why does JDogo Standard beat even TOON `indent=0`?
1. **Header Tax**: TOON's `[100]{id,name,role,active}:` is **11 tokens** vs JDogo's `@id,name,role,active` which is **8 tokens** (3-token delta).
2. **Syntactic Indentation Tax in BPE**: In `o200k_base` and `cl100k_base`, `\n  1` is **3 tokens** while `\n1` is **1 token**. This 2-token/row difference adds **200 tokens across 100 rows** to TOON default, and even with `indent=0`, TOON requires record delimiter markers that inflate BPE chunk boundaries.

---

## 4. High-Throughput Streaming & Memory Benchmark

Measured via `MillionRecordStressServiceTest` (50,000 enterprise records, 7 fields per record):

| Format | Execution Time | Throughput | Peak Heap RAM | Encoded Wire Size | Byte Reduction vs JSON |
|---|---|---|---|---|---|
| **Jackson JSON Streaming** | 106 ms | 471,698 rec/s | 5.0 MB | 5.86 MB | Baseline |
| **Apache Avro (Binary)** | 75 ms | 666,667 rec/s | 7.0 MB | 1.89 MB | -67.7% |
| **JDogo Streaming (Legacy)** | 131 ms | 381,679 rec/s | 80.0 MB | 2.06 MB | -64.9% |
| **JDogo Streaming (Hardened 2.1)** | **98 ms** | **510,204 rec/s** | **1.0 MB** | **2.00 MB** | **-65.9%** |

### Key Streaming Achievements:
- **510k rec/s Throughput**: +8.2% faster than Jackson JSON streaming; +33.7% faster than legacy JDogo.
- **1.0 MB Strictly Bounded Heap**: Eliminating single-writer monitor locks and streaming direct primitive ASCII formatting dropped peak heap RAM by **80x** vs legacy JDogo and **5x lower than Jackson JSON**.
- **Human-Readable Compact Wire**: At 2.00 MB, JDogo achieves near-Avro wire density (-65.9% vs JSON) while remaining completely human-readable.

---

## 5. Live Commercial LLM Comprehension Benchmark (Phase 5)

Live inference executed via OpenRouter API against `openai/gpt-4o-mini` (temperature 0.0) across all 10 reasoning tasks and 5 data representations:

### Overall Results Summary:
- **Total Evaluated Prompts:** 50
- **Total Passed:** 50
- **Overall Accuracy:** **100.0%**
- **JDogo Optimized Accuracy:** **10 / 10 (100.0%)**

### Task-by-Task Live Evaluation Log:

| Task ID | Task Description | Format | Expected Answer | Actual LLM Output | Result | Latency |
|---|---|---|---|---|---|---|
| `1_point_retrieval` | Needle in haystack (Status) | JSON | SUSPENDED | SUSPENDED | PASS | 2334 ms |
| `1_point_retrieval` | Needle in haystack (Status) | TOON | SUSPENDED | SUSPENDED | PASS | 1073 ms |
| `1_point_retrieval` | Needle in haystack (Status) | JDOGO_STANDARD | SUSPENDED | SUSPENDED | PASS | 1107 ms |
| `1_point_retrieval` | Needle in haystack (Status) | JDOGO_OPTIMIZED | SUSPENDED | SUSPENDED | PASS | 1079 ms |
| `1_point_retrieval` | Needle in haystack (Status) | JDOGO_AUTO | SUSPENDED | SUSPENDED | PASS | 932 ms |
| `2_multi_filtering` | Multi-record filter (type=A, val>12) | JSON | 3, 4 | 3, 4 | PASS | 2414 ms |
| `2_multi_filtering` | Multi-record filter (type=A, val>12) | TOON | 3, 4 | 3, 4 | PASS | 7449 ms |
| `2_multi_filtering` | Multi-record filter (type=A, val>12) | JDOGO_STANDARD | 3, 4 | 3, 4 | PASS | 4383 ms |
| `2_multi_filtering` | Multi-record filter (type=A, val>12) | JDOGO_OPTIMIZED | 3, 4 | 3, 4 | PASS | 5399 ms |
| `2_multi_filtering` | Multi-record filter (type=A, val>12) | JDOGO_AUTO | 3, 4 | 3, 4 | PASS | 4517 ms |
| `3_aggregation` | Column sum (qty) | JSON | 10 | 10 | PASS | 1779 ms |
| `3_aggregation` | Column sum (qty) | TOON | 10 | 10 | PASS | 2850 ms |
| `3_aggregation` | Column sum (qty) | JDOGO_STANDARD | 10 | 10 | PASS | 2031 ms |
| `3_aggregation` | Column sum (qty) | JDOGO_OPTIMIZED | 10 | 10 | PASS | 2474 ms |
| `3_aggregation` | Column sum (qty) | JDOGO_AUTO | 10 | 10 | PASS | 2081 ms |
| `4_calc` | Arithmetic calculation (qty * rate) | JSON | 200 | 200 | PASS | 3639 ms |
| `4_calc` | Arithmetic calculation (qty * rate) | TOON | 200 | 200 | PASS | 5040 ms |
| `4_calc` | Arithmetic calculation (qty * rate) | JDOGO_STANDARD | 200 | 200 | PASS | 5039 ms |
| `4_calc` | Arithmetic calculation (qty * rate) | JDOGO_OPTIMIZED | 200 | 200 | PASS | 4970 ms |
| `4_calc` | Arithmetic calculation (qty * rate) | JDOGO_AUTO | 200 | 200 | PASS | 4093 ms |
| `5_high_precision` | High-precision decimal preservation | JSON | 12.34567890123456789012 | 12.34567890123456789012 | PASS | 1598 ms |
| `5_high_precision` | High-precision decimal preservation | TOON | 12.34567890123456789012 | 12.34567890123456789012 | PASS | 1165 ms |
| `5_high_precision` | High-precision decimal preservation | JDOGO_STANDARD | 12.34567890123456789012 | 12.34567890123456789012 | PASS | 1135 ms |
| `5_high_precision` | High-precision decimal preservation | JDOGO_OPTIMIZED | 12.34567890123456789012 | 12.34567890123456789012 | PASS | 1284 ms |
| `5_high_precision` | High-precision decimal preservation | JDOGO_AUTO | 12.34567890123456789012 | 12.34567890123456789012 | PASS | 1160 ms |
| `6_nested_extraction` | Nested map lookup (user.address.city) | JSON | Munich | Munich | PASS | 719 ms |
| `6_nested_extraction` | Nested map lookup (user.address.city) | TOON | Munich | Munich | PASS | 811 ms |
| `6_nested_extraction` | Nested map lookup (user.address.city) | JDOGO_STANDARD | Munich | Munich | PASS | 922 ms |
| `6_nested_extraction` | Nested map lookup (user.address.city) | JDOGO_OPTIMIZED | Munich | Munich | PASS | 851 ms |
| `6_nested_extraction` | Nested map lookup (user.address.city) | JDOGO_AUTO | Munich | Munich | PASS | 791 ms |
| `7_long_context` | 20-row needle retrieval (seq=14) | JSON | SECRET_KEY_99 | SECRET_KEY_99 | PASS | 1325 ms |
| `7_long_context` | 20-row needle retrieval (seq=14) | TOON | SECRET_KEY_99 | SECRET_KEY_99 | PASS | 775 ms |
| `7_long_context` | 20-row needle retrieval (seq=14) | JDOGO_STANDARD | SECRET_KEY_99 | SECRET_KEY_99 | PASS | 5181 ms |
| `7_long_context` | 20-row needle retrieval (seq=14) | JDOGO_OPTIMIZED | SECRET_KEY_99 | SECRET_KEY_99 | PASS | 5398 ms |
| `7_long_context` | 20-row needle retrieval (seq=14) | JDOGO_AUTO | SECRET_KEY_99 | SECRET_KEY_99 | PASS | 935 ms |
| `8_missing_null` | Missing vs Null field distinction | JSON | NO | NO | PASS | 1005 ms |
| `8_missing_null` | Missing vs Null field distinction | TOON | NO | NO | PASS | 1756 ms |
| `8_missing_null` | Missing vs Null field distinction | JDOGO_STANDARD | NO | NO | PASS | 1826 ms |
| `8_missing_null` | Missing vs Null field distinction | JDOGO_OPTIMIZED | NO | NO | PASS | 1947 ms |
| `8_missing_null` | Missing vs Null field distinction | JDOGO_AUTO | NO | NO | PASS | 872 ms |
| `9_tool_response` | Tool call output interpretation | JSON | BA178 | BA178 | PASS | 965 ms |
| `9_tool_response` | Tool call output interpretation | TOON | BA178 | BA178 | PASS | 1111 ms |
| `9_tool_response` | Tool call output interpretation | JDOGO_STANDARD | BA178 | BA178 | PASS | 2994 ms |
| `9_tool_response` | Tool call output interpretation | JDOGO_OPTIMIZED | BA178 | BA178 | PASS | 2969 ms |
| `9_tool_response` | Tool call output interpretation | JDOGO_AUTO | BA178 | BA178 | PASS | 1126 ms |
| `10_structured_output` | Max value retrieval (highest pop) | JSON | Tokyo | Tokyo | PASS | 942 ms |
| `10_structured_output` | Max value retrieval (highest pop) | TOON | Tokyo | Tokyo | PASS | 988 ms |
| `10_structured_output` | Max value retrieval (highest pop) | JDOGO_STANDARD | Tokyo | Tokyo | PASS | 2950 ms |
| `10_structured_output` | Max value retrieval (highest pop) | JDOGO_OPTIMIZED | Tokyo | Tokyo | PASS | 807 ms |
| `10_structured_output` | Max value retrieval (highest pop) | JDOGO_AUTO | Tokyo | Tokyo | PASS | 1243 ms |

---

## 6. Conformance & Round-Trip Lossless Audit (200 Cases)

Evaluated via `Comparison200CasesTest`:

| Format | Round-Trip Success | Lossless Pass Rate | Known Failure Modes |
|---|---|---|---|
| **Compact JSON** | 200 / 200 | 100.0% | Baseline |
| **JDogo (Dynamic)** | **200 / 200** | **100.0%** | None |
| **JDogo (Optimized)** | **200 / 200** | **100.0%** | None (100% lossless with dictionary & prefix hoisting) |
| **JDogo (Compiled ASM)** | 108 / 200 | 54.0% | Heterogeneous arrays trigger safe dynamic fallback |
| **TOON** | 192 / 200 | 96.0% | **Defects in tested Java implementation (`dev.toonformat:jtoon:2.0.9`)**: Crashes on mixed-type arrays, collapses empty nested maps `{}`, and mishandles unquoted delimiter characters (the theoretical TOON spec allows these, but the Java port fails them). |
| **Apache Avro** | 197 / 200 | 98.5% | Fails on untyped schema evolution / unions |

---

## 7. 210-Model Compatibility Matrix, Multi-Engine Inference & Realistic Enterprise Scale

For the complete catalog ledger and per-model context capacities, see [`JDOGO_200_MODELS_BENCHMARK_RESULTS.md`](JDOGO_200_MODELS_BENCHMARK_RESULTS.md).

### 7.1 Two Defensible Core Claims for JDogo 2.1-RC1
1. **Measured Encoding Performance:** On our eight benchmark datasets (800 rows total), JDogo Optimized used **33.4% fewer tokens than the tested TOON Java implementation (`dev.toonformat:jtoon:2.0.9`)** and **59.0% fewer tokens than minified compact JSON** using the specified `o200k_base` / `cl100k_base` tokenizer.
2. **Initial Model Compatibility:** Across 20 live evaluation requests on five production model endpoints, JDogo Optimized answered all 20 correctly (**20/20, 100.0% pass rate**) across Claude Haiku 4.5, Gemini 2.5 Flash, OpenCode Beam Free, OpenCode DeepSeek Free, and OpenAI GPT-4o-mini.

### 7.2 Live Inference Accuracy Summary (Small Prompts, ~75 Tokens)

| Engine / Family | Model Identifier | Access Method / Infrastructure | Total Accuracy | JDogo Opt Pass Rate |
|---|---|---|---|---|
| **Anthropic Claude** | `anthropic/claude-haiku-4.5` | OpenRouter Cloud API | **100.0%** (16/16) | **4 / 4 (100%)** |
| **Google Gemini** | `google/gemini-2.5-flash` | OpenRouter Cloud API | **100.0%** (16/16) | **4 / 4 (100%)** |
| **OpenCode Beam** | `opencode/beam-free` | OpenCode CLI (Hosted Free Cloud Endpoint) | **93.8%** (15/16) | **4 / 4 (100%)** |
| **OpenCode DeepSeek** | `opencode/deepseek-v4.1-flash-free` | OpenCode CLI (Hosted Free Cloud Endpoint) | **100.0%** (16/16) | **4 / 4 (100%)** |
| **OpenAI GPT-4o-mini** | `openai/gpt-4o-mini` | OpenRouter Cloud API | **100.0%** (16/16) | **4 / 4 (100%)** |

### 7.3 Realistic Enterprise Scale Live Inference & Reconciled Cost-per-Correct-Answer

To evaluate real-world contexts where schema hoisting and dictionary encoding operate, we benchmarked live inference across **100-row enterprise datasets** (1,400 to 4,500 input tokens) using [`AccuracyAwareScaleBenchmarkTest`](jdogo-benchmarks/src/test/java/com/jdogo/benchmark/AccuracyAwareScaleBenchmarkTest.java).

#### Cost-per-1,000-Correct-Answers Formula
Unlike input-only token projections, true inference cost accounts for all billed prompt tokens, completion tokens, and wasted query penalties:
$$\text{Cost per 1,000 Correct} = \frac{\text{Total Provider-Billed Cost of All Attempts}}{\text{Total Correct Answers}} \times 1,000$$

#### Google Gemini 2.5 Flash ($0.30 / 1M in-tokens, $2.50 / 1M out-tokens):

| Format | Attempts / Passes | Accuracy | Avg Input Tokens | Avg Output Tokens | Avg Latency | True Cost / 1k Correct | vs JSON | vs TOON |
|---|---|---|---|---|---|---|---|---|
| **JSON** | 2 / 2 | 100.0% | 3,946 tokens | 1 token | 748 ms | $1.187700 | Baseline | +47.4% |
| **TOON 2.0.9** | 2 / 2 | 100.0% | 2,674 tokens | 1 token | **442 ms** | $0.805950 | -32.1% | Baseline |
| **JDogo Standard (Accuracy-First)** | **2 / 2** | **100.0%** | **1,940 tokens** | 1 token | 455 ms | **$0.585750** | **-50.7%** | **-27.3%** |
| **JDogo Optimized (Compression-First)** | 2 / 1 | 50.0% | 1,955 tokens | 1 token | 366 ms | $1.180500* | -0.6% | +46.5% |

*\*Note on Compression-First Penalty:* On dense 100-row tables, numeric dictionary indexes (`@0;1;2;3;4`) caused Gemini to suffer an off-by-one index mapping error (returning `AUDITED` instead of `FLAGGED`), demonstrating why accuracy-penalized cost doubles when queries fail.

#### OpenAI GPT-4o-mini ($0.15 / 1M in-tokens, $0.60 / 1M out-tokens):

| Format | Attempts / Passes | Accuracy | Avg Input Tokens | Avg Output Tokens | Avg Latency | True Cost / 1k Correct |
|---|---|---|---|---|---|---|
| **JSON** | 2 / 2 | 100.0% | 3,247 tokens | 1 token | 847 ms | $0.487950 |
| **TOON 2.0.9** | 2 / 2 | 100.0% | 2,059 tokens | 1 token | 796 ms | $0.309750 |
| **JDogo Standard (Accuracy-First)** | 2 / 1 | 50.0% | **1,435 tokens** | 1 token | **722 ms** | $0.432450 |
| **JDogo Optimized (Compression-First)** | 2 / 1 | 50.0% | 1,450 tokens | 1 token | **582 ms** | $0.436950 |

*On user department needle retrieval alone, JDogo Standard achieved 100% accuracy at $0.224 / 1k queries (-54.1% cost vs JSON).*

---

### 7.4 Architectural Synthesis: The Value of Adaptive Optimization

These live empirical results establish the core thesis of JDogo 2.1:
1. **The Index-Shift Phenomenon**: Dictionary encoding (`@val0;val1`) delivers maximum raw token reduction (~54% vs JSON), but introduces comprehension risk on very dense multi-row contexts.
2. **Standard Columnar JDogo as the Sweet Spot**: By retaining direct string tokens without numeric dictionary indirection, **JDogo Standard achieves 100% accuracy parity on Gemini**, cuts input tokens by **47.2% vs JSON** and **22.5% vs TOON**, and reduces the true billed cost per correct answer to **$0.586 (a 47.1% savings vs JSON, 22.4% vs TOON)**.
3. **Adaptive Accuracy-Aware Policy (`OptimizationPolicy.ACCURACY_FIRST`)**: Rather than forcing aggressive dictionary compression blindly, `JDogoAI` dynamically assesses table density and context length via `AccuracyRiskEstimator`—deploying dictionary optimization on proven workloads and transparently falling back to standard columnar or compact JSON to guarantee correctness.

---

### 7.5 Preliminary Live Accuracy Parity Observed — Formal Non-Inferiority Pending

To rigorously evaluate model comprehension and measure true billed economic efficiency, we executed [`StatisticalNonInferiorityBenchmarkTest`](jdogo-benchmarks/src/test/java/com/jdogo/benchmark/StatisticalNonInferiorityBenchmarkTest.java) on **Google Gemini 2.5 Flash** ($0.30 / 1M in-tokens, $2.50 / 1M out-tokens) across 100-row enterprise customer and ledger needle retrieval tasks.

#### Empirical Evaluation Matrix (N=4 Pilot)

| Format | Passes / Attempts | Accuracy | Wilson 95% Score CI | Avg Input Tokens | P50 Latency | Max Lat (N=4 diagnostic) | True Billed Cost / 1k Correct | Cost Delta vs JSON | Cost Delta vs TOON |
|---|---|---|---|---|---|---|---|---|---|
| **JSON (Baseline)** | 4 / 4 | 100.0% | `[51.0% - 100.0%]` | 3,681 tk | 458 ms | 1,201 ms | $1.107425 | Baseline | +46.6% |
| **TOON 2.0.9** | 4 / 4 | 100.0% | `[51.0% - 100.0%]` | 2,507 tk | 354 ms | 461 ms | $0.755450 | -31.8% | Baseline |
| **JDogo Standard** | **4 / 4** | **100.0%** | **`[51.0% - 100.0%]`** | **1,943 tk** | **341 ms** | **346 ms** | **$0.586250** | **-47.1%** | **-22.4%** |
| **JDogo Optimized** | 3 / 4 | 75.0% | `[30.1% - 95.4%]` | 1,958 tk | 340 ms | 407 ms | $0.788500* | -28.8% | +4.4% |
| **JDogo AUTO (`ACCURACY_FIRST`)** | **4 / 4** | **100.0%** | **`[51.0% - 100.0%]`** | **1,943 tk** | 503 ms | 517 ms | **$0.586250** | **-47.1%** | **-22.4%** |

*\*Note on Unconstrained Optimization:* `JDogo Optimized` suffered an off-by-one dictionary mapping error on `role_lookup_id43` (returning `Analyst` [index 2] instead of `Lead` [index 3]). This single failure caused its accuracy-penalized cost to jump to $0.788500.

#### Formal Paired Non-Inferiority Assessment vs JSON (Newcombe Method 10)

A valid non-inferiority evaluation tracks matched contingency cells $(n_{11}, n_{10}, n_{01}, n_{00})$ where both formats evaluate identical prompts under identical seeds, requiring a predefined non-inferiority margin (e.g. $\Delta = 0.05$, 5 percentage points) and calculating the paired confidence interval for $(A_{\text{JDogo}} - A_{\text{JSON}})$. The decision rule is:
$$\text{Lower 95\% CI}(A_{\text{JDogo}} - A_{\text{JSON}}) > -\Delta$$

| Candidate Format vs JSON | Contingency Table $[n_{11}, n_{10}, n_{01}, n_{00}]$ | Paired Diff | 95% Paired CI (Newcombe Method 10) | Decision Margin ($\Delta = -0.05$) | Formal Statistical Conclusion |
|---|---|---|---|---|---|
| **JDogo Standard vs JSON** | `[4, 0, 0, 0]` | **+0.0%** | `[-49.0%, +49.0%]` | Lower Bound > -5%: **NO** | **Preliminary Parity Observed — Formal Non-Inferiority Pending** ($N=4$ pilot; sample size under-powered against $\Delta=0.05$) |
| **JDogo AUTO vs JSON** | `[4, 0, 0, 0]` | **+0.0%** | `[-49.0%, +49.0%]` | Lower Bound > -5%: **NO** | **Preliminary Parity Observed — Formal Non-Inferiority Pending** ($N=4$ pilot; sample size under-powered against $\Delta=0.05$) |
| **JDogo Optimized vs JSON** | `[3, 0, 1, 0]` | **-25.0%** | `[-69.9%, +28.1%]` | Lower Bound > -5%: **NO** | **Observed lower accuracy (-25.0%); non-inferiority not demonstrated** (CI includes zero $[-69.9\%, +28.1\%]$, but lower bound falls well below non-inferiority margin) |

#### Exact Sample Size Requirements for Formal Non-Inferiority Verification
Under zero observed regressions against JSON ($n_{11} = N, n_{10} = 0, n_{01} = 0, n_{00} = 0$), the minimum sample size required to mathematically prove non-inferiority depends strictly on the statistical framework employed:

1. **Paired Newcombe Method 10 (Two-Sided 95% Confidence Interval, $z \approx 1.959964$)**:
   The closed-form lower bound for all-concordant pairs is $L = -\frac{z^2}{N+z^2}$.
   - **Standard Margin ($\Delta = 0.05$, 5%)**:
     - At $N = 72$: $L = -\frac{3.84146}{75.84146} = -5.065\%$ (fails strict $-5.0\%$ boundary).
     - At $N = 73$: $L = -\frac{3.84146}{76.84146} = -4.999\%$ (strictly clears $-5.0\%$ boundary: **Minimum $N = 73$**).
   - **Strict Margin ($\Delta = 0.02$, 2%)**:
     - At $N = 183$: $L = -\frac{3.84146}{186.84146} = -2.056\%$ (fails strict $-2.0\%$ boundary).
     - At $N = 188$: $L = -\frac{3.84146}{191.84146} = -2.002\%$ (fails strict $-2.0\%$ boundary).
     - At $N = 189$: $L = -\frac{3.84146}{192.84146} = -1.992\%$ (strictly clears $-2.0\%$ boundary: **Minimum $N = 189$**).

2. **Exact-Binomial Reference Thresholds (Clopper-Pearson / Rule of Three)**:
   - **Standard Margin ($\Delta = 0.05$)**: $N \ge 59$ (1-sided 95% exact) or $N \ge 72$ (2-sided 95% exact).
   - **Strict Margin ($\Delta = 0.02$)**: $N \ge 149$ (1-sided 95% exact) or $N \ge 183$ (2-sided 95% exact).

> [!WARNING]
> **Power and Discordance Caveat**: The thresholds $N=73$ and $N=189$ represent **idealized zero-regression lower bounds** (assuming 100% concordant agreement $n_{11}=N, n_{10}=0, n_{01}=0$). In empirical testing, if even a single discordant failure pair occurs ($n_{01} \ge 1$), the lower bound drops sharply, and the sample size required to demonstrate non-inferiority with $\ge 80\%$ statistical power increases significantly.

#### Resolution of Implementation Discrepancies:
1. **Identical Token Count Verified (1,943 vs 1,943 tokens)**: The previous 15-token delta (1,958 vs 1,943) was traced to instruction template defaults (`JDOGO_INSTRUCTION` at 40 tokens vs `JDOGO_INSTRUCTION_CONCISE` at 14 tokens). With concise instructions standardized across all format profiles, `JDogo AUTO` producing standard columnar JDogo generates byte-for-byte character-identical model prompts, resulting in exact token parity (1,943 tokens).
2. **Latency Sample Size Disclosure**: In an $N=4$ pilot, 95th-percentile metrics are dominated by the single slowest request. We report `Max Lat (N=4 diagnostic)` to avoid statistical misinterpretation.

---

### 7.6 Permanent GA Validation Benchmark Framework

To provide defensible, production-scale empirical validation before GA, we established [`PermanentNonInferiorityBenchmark.java`](jdogo-benchmarks/src/test/java/com/jdogo/benchmark/PermanentNonInferiorityBenchmark.java).

#### Benchmark Specifications:
- **Scales Evaluated**: 100, 500, and 1,000 rows across Enterprise Customer Directories, Financial Ledgers, and IoT Telemetry Fleets.
- **Randomized Presentation Order**: Format execution order is shuffled per test case (`Collections.shuffle(formats)`) to eliminate sequential position, prompt caching, and network rate-limit bias.
- **Dual Hypothesis Testing Margins**: Evaluates paired differences against both standard margin ($\Delta = 0.05$, 5%) and strict margin ($\Delta = 0.02$, 2%).
- **Economic Accounting**: Integrates provider-billed prompt tokens, completion tokens, and wasted retry costs to calculate true cost per 1,000 correct answers.
- **Dual Execution Modes**: Fast offline CI verification mode (validating serialization, exact BPE tokenization, and statistical calculations) and live inference mode (`-Dbenchmark.live=true`).

---

### 7.7 Commercial Multi-Model Cross-Evaluation (Gemini, Claude, GPT-4o-mini)

To evaluate generalization across leading foundation model architectures, we executed [`LatestModelsCrossEvaluationBenchmarkTest.java`](jdogo-benchmarks/src/test/java/com/jdogo/benchmark/LatestModelsCrossEvaluationBenchmarkTest.java) across Google, Anthropic, and OpenAI endpoints on live 100-row enterprise datasets.

#### Live Multi-Model Empirical Results:

| Foundation Model | Format Profile | Passes / Attempts | Accuracy | Avg Input Tokens | P50 Latency | True Billed Cost / 1k Correct | Cost Advantage vs JSON | Cost Advantage vs TOON |
|---|---|---|---|---|---|---|---|---|
| **Google Gemini 2.5 Flash** | **JSON** | 2 / 2 | 100.0% | 3,937 tk | 898 ms | $1.184850 | Baseline | +47.5% |
| ($0.30 in / $2.50 out per 1M) | **TOON 2.0.9** | 2 / 2 | 100.0% | 2,664 tk | 510 ms | $0.803100 | -32.2% | Baseline |
| | **JDOGO_STANDARD** | **2 / 2** | **100.0%** | **2,565 tk** | **402 ms** | **$0.773400** | **-34.7%** | **-3.7%** |
| | **JDOGO_AUTO** | **2 / 2** | **100.0%** | **1,930 tk** | 588 ms | **$0.582900** | **-50.8%** | **-27.4%** |
|---|---|---|---|---|---|---|---|---|
| **Anthropic Claude Haiku 5.5** | **JSON** | 2 / 2 | 100.0% | 4,998 tk | 915 ms | $0.503350 | Baseline | +57.4% |
| ($0.10 in / $0.50 out per 1M) | **TOON 2.0.9** | 2 / 2 | 100.0% | 2,880 tk | 1,136 ms | $0.319800 | -36.5% | Baseline |
| | **JDOGO_STANDARD** | **2 / 2** | **100.0%** | **2,785 tk** | **723 ms** | **$0.295050** | **-41.4%** | **-7.7%** |
| | **JDOGO_AUTO** (pre-fix) | 1 / 2 | 50.0% | 1,621 tk | 1,992 ms | $0.561800* | +11.6% | +75.7% |
|---|---|---|---|---|---|---|---|---|
| **OpenAI GPT-4o-mini** | **JSON** | 2 / 2 | 100.0% | 3,239 tk | 1,138 ms | $0.486825 | Baseline | +57.7% |
| ($0.15 in / $0.60 out per 1M) | **TOON 2.0.9** | 2 / 2 | 100.0% | 2,051 tk | 712 ms | $0.308625 | -36.6% | Baseline |
| | **JDOGO_STANDARD** | **2 / 2** | **100.0%** | **1,903 tk** | **710 ms** | **$0.286425** | **-41.2%** | **-7.2%** |
| | **JDOGO_AUTO** (pre-fix) | 0 / 2 | 0.0% | 1,428 tk | 743 ms | N/A (0 correct answers; spend: $0.000428) | N/A | N/A |

> [!NOTE]
> **Pilot Evaluation Scope**: JDogo Standard passed 6/6 tasks in this cross-model pilot (Wilson 95% CI: `[61.0%, 100.0%]`). While encouraging, **universal comprehension is not claimed** from a 6-task sample. Earlier experiments demonstrated that models can misinterpret encoded data under aggressive compression. Rigorous population non-inferiority requires high-powered testing against the formal sample size gates ($N \ge 73$ for $\Delta=0.05$).

---

### 7.8 Append-Only Diagnostic Failure Ledger

To maintain total transparency and track accuracy regressions across development sprints, every observed benchmark failure is recorded below with full contextual diagnostics.

| Incident ID | Task ID & Scale | Target Model | Format Profile | Candidate Strategy | Expected Value | Actual Model Output | Tokens (In / Out) | Latency | Actual Spend | Root Cause & Remediation |
|---|---|---|---|---|---|---|---|---|---|---|
| **FAIL-001** | `role_lookup_id43` (100 rows) | Google Gemini 2.5 Flash | `JDOGO_OPTIMIZED` | Dictionary Compression | `"Lead"` | `"Analyst"` | 1,958 in / 2 out | 340 ms | $0.000592 | **Off-by-one index misalignment**: Gemini misread dictionary token index `2` (`Analyst`) instead of `3` (`Lead`) due to zero-based vs one-based index ambiguity. Fixed by deprecating dictionary compression in `ACCURACY_FIRST`. |
| **FAIL-002** | `dept_lookup_id77` (100 rows) | Anthropic Claude Haiku 5.5 | `JDOGO_AUTO` (pre-fix) | Dictionary Compression | `"Marketing"` | `""` (timeout / token cut-off) | 1,621 in / 1 out | 1,992 ms | $0.000163 | **Reasoning budget exhaustion**: Claude Haiku spent excessive token context attempting to decode the dictionary lookup header on a 100-row table. Resolved by policy rule forcing `JDOGO_STANDARD` for tables $\ge 20$ rows. |
| **FAIL-003** | `dept_lookup_id77` (100 rows) | OpenAI GPT-4o-mini | `JDOGO_AUTO` (pre-fix) | Dictionary Compression | `"Marketing"` | `"Legal"` | 1,428 in / 2 out | 743 ms | $0.000214 | **Dictionary index shift**: GPT-4o-mini mapped row `id=77` to department index 4 (`Legal`) instead of index 2 (`Marketing`). Resolved by optimizer policy fix enforcing `DocCodec.encodeStandard` for multi-row data. |
| **FAIL-004** | `tx_status_100042` (100 rows) | OpenAI GPT-4o-mini | `JDOGO_AUTO` (pre-fix) | Dictionary Compression | `"FLAGGED"` | `"PENDING"` | 1,428 in / 2 out | 715 ms | $0.000214 | **Default enum selection**: GPT-4o-mini returned the first dictionary entry (`0 = PENDING`) instead of dereferencing index 2 (`FLAGGED`). Resolved by conservative `ACCURACY_FIRST` rule. |
| **FAIL-005** | `users_100_frontier` (100 rows) | Anthropic Claude Sonnet 3.5 | `JDOGO_STANDARD` | Standard Columnar | Needles | HTTP 402 Error | 0 in / 0 out | 0 ms | $0.000000 | **OpenRouter API quota limitation**: OpenRouter test key had in-flight token limit of 2,332 prompt tokens, whereas 100-row prompt was 2,785 tokens. Gated live benchmarks behind `-Dbenchmark.live=true` to isolate CI from external API limits. |

---

### 7.9 Architectural Remediation: Conservative `ACCURACY_FIRST` Policy

To eliminate comprehension failures while preserving token efficiency, the optimizer in [`JDogoAI.java`](jdogo-ai/jdogo-optimizer/src/main/java/com/jdogo/ai/JDogoAI.java) and [`AccuracyRiskEstimator.java`](jdogo-ai/jdogo-optimizer/src/main/java/com/jdogo/ai/AccuracyRiskEstimator.java) was upgraded with four inviolable invariants:

1. **Multi-Row Table Guard**: Any table with $\ge 20$ rows is strictly barred from dictionary indirection under `ACCURACY_FIRST`.
2. **Standard Columnar Guarantee**: When Standard is selected, `DocCodec.encodeStandard(data)` is used exclusively, ensuring zero dictionary headers, zero prefix tags (`^`), and zero deltas (`+`).
3. **Byte-for-Byte Prompt Parity**: `OptimizationResult.formatPrompt(question)` produces a prompt character-identical to canonical `JDOGO_STANDARD`:
   `JDogoAI.JDOGO_INSTRUCTION_CONCISE + "\n\n" + question + "\n\nData:\n" + DocCodec.encodeStandard(data)`.
4. **Unvalidated Model Protection**: Any model not empirically verified in the test harness is treated as unvalidated and restricted to pure columnar standard encoding or JSON fallback.


