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
| **TOON** | 192 / 200 | 96.0% | Fails on empty nested maps, mixed types, escaping |
| **Apache Avro** | 197 / 200 | 98.5% | Fails on untyped schema evolution / unions |

---

## 7. 200+ Models Comprehensive Benchmark & Multi-Engine Live Inference

For full details across 210 production models and live on-device / cloud engines, see [`JDOGO_200_MODELS_BENCHMARK_RESULTS.md`](JDOGO_200_MODELS_BENCHMARK_RESULTS.md).

### Highlights:
- **210 Production Models Evaluated**: Covers Anthropic Claude, Google Gemini, OpenAI (cl100k & o200k), Meta Llama 3, DeepSeek, Alibaba Qwen, and Mistral Tekken.
- **Average Token Reduction**: **59.0% vs Compact JSON**, **33.4% vs TOON 2.0.9**.
- **Context Capacity Expansion**: **2.44x** more structured records fit into any model's context window.
- **Live Multi-Engine Comprehension**:
  - Anthropic Claude (`claude-haiku-4.5`): **100% accuracy** (16/16), 1,119 ms avg latency
  - Google Gemini (`gemini-2.5-flash`): **100% accuracy** (16/16), 780 ms avg latency
  - OpenCode Beam (`opencode/beam-free`, Local On-Device CLI): **93.8% accuracy** (15/16), 1,796 ms avg latency
  - OpenCode DeepSeek (`opencode/deepseek-v4.1-flash-free`, Local On-Device CLI): **100% accuracy** (16/16), 1,880 ms avg latency
  - OpenAI GPT-4o-mini (`gpt-4o-mini`): **100% accuracy** (16/16), 747 ms avg latency
- **JDogo Optimized Pass Rate Across All Engines**: **100.0% (20/20)**.

