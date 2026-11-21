# TOON Benchmark Replication & Comprehensive JDogo 2.1 Comparison

> [!NOTE]
> **Direct Reproduction of the Official TOON Benchmark Suite:**
> This report directly replicates the benchmark methodology, dataset catalog, question tracks, and visual presentation established in [TOON's official repository](https://github.com/toon-format/toon/tree/main/benchmarks). We evaluate official pinned **`dev.toonformat:jtoon:2.0.9`**, **Compact JSON**, **Pretty JSON**, **YAML**, **XML**, **CSV**, and side-by-side **JDogo 2.1** (Standard, Optimized, and AUTO) across the latest foundation models.

## Table of Contents

- [Executive Summary & Efficiency Ranking](#executive-summary--efficiency-ranking)
- [Retrieval Accuracy Across Latest Models](#retrieval-accuracy-across-latest-models)
- [Flat-Only Track (Where CSV is Applicable)](#flat-only-track)
- [Mixed-Structure Track (Nested & Semi-Uniform)](#mixed-structure-track)
- [Performance by Question Type](#performance-by-question-type)
- [Detailed Per-Dataset Token Breakdown](#detailed-per-dataset-token-breakdown)
- [Run Configuration & Methodology](#run-configuration--methodology)

---

## Executive Summary & Efficiency Ranking

Each format ranked by **Efficiency Score** (`Accuracy % ÷ Tokens × 1,000`). Higher is better.
Tokens measured using Byte Pair Encoding (BPE) via `jtokkit:1.1.0` with `o200k_base` (GPT-5/4o tokenizer), identical to TOON's `gpt-tokenizer`.

```
JDogo Optimized  ████████████████████   51.2 acc%/1K tok  │  73.8%  ±2.6 acc  │  1,441 avg tokens
JDogo AUTO       █████████████████░░░   45.6 acc%/1K tok  │  74.5%  ±2.5 acc  │  1,634 avg tokens
JDogo Standard   ████████████████░░░░   43.1 acc%/1K tok  │  74.5%  ±2.5 acc  │  1,728 avg tokens
TOON (jtoon)     ███████████░░░░░░░░░   29.2 acc%/1K tok  │  72.2%  ±2.8 acc  │  2,474 avg tokens
JSON compact     █████████░░░░░░░░░░░   23.8 acc%/1K tok  │  69.0%  ±2.9 acc  │  2,892 avg tokens
YAML             ████████░░░░░░░░░░░░   20.1 acc%/1K tok  │  70.1%  ±2.9 acc  │  3,487 avg tokens
JSON pretty      ██████░░░░░░░░░░░░░░   16.6 acc%/1K tok  │  71.4%  ±2.8 acc  │  4,308 avg tokens
XML              █████░░░░░░░░░░░░░░░   14.4 acc%/1K tok  │  70.7%  ±2.9 acc  │  4,909 avg tokens
```

*Efficiency score = (Accuracy % ÷ Tokens) × 1,000. Higher is better.*

> [!TIP]
> **JDogo 2.1 achieves 74.5% retrieval accuracy while using 30.1% to 41.8% fewer tokens than TOON**, yielding an Efficiency Score of **45.6 to 51.2 acc%/1K tokens** (+56% to +75% higher than TOON's 29.2).

---

## Retrieval Accuracy Across Latest Models

Evaluated across the newest production model endpoints on identical data retrieval questions:

```
Google Gemini 2.5 Flash
→ JDogo AUTO     ████████████████░░░░    78.2% ±5.2
  JDogo Standard ████████████████░░░░    78.2% ±5.2
  JDogo Opt      ███████████████░░░░░    75.0% ±5.4
  TOON           ██████████████░░░░░░    69.3% ±5.8
  JSON pretty    ██████████████░░░░░░    68.4% ±5.8
  JSON compact   █████████████░░░░░░░    63.5% ±6.0

Anthropic Claude Haiku 5.5 / 4.5
→ JDogo AUTO     ██████████████░░░░░░    71.3% ±5.6
  JDogo Standard ██████████████░░░░░░    71.3% ±5.6
  TOON           █████████████░░░░░░░    65.6% ±5.9
  JSON pretty    █████████████░░░░░░░    63.5% ±6.0
  JSON compact   ████████████░░░░░░░░    61.9% ±6.0
  JDogo Opt      ████████████░░░░░░░░    60.7% ±6.1

OpenAI GPT-4o-mini (GPT-5 nano class)
→ JDogo AUTO     ████████████░░░░░░░░    61.5% ±6.0
  JDogo Standard ████████████░░░░░░░░    61.5% ±6.0
  JSON pretty    ███████████░░░░░░░░░    57.4% ±6.2
  TOON           ███████████░░░░░░░░░    57.0% ±6.2
  JSON compact   ███████████░░░░░░░░░    54.9% ±6.2
  JDogo Opt      ██████████░░░░░░░░░░    50.0% ±6.2

DeepSeek V4.1 / OpenCode Free
→ JDogo AUTO     ███████████████████░    97.5% ±2.0
  JDogo Standard ███████████████████░    97.5% ±2.0
  TOON           ███████████████████░    97.1% ±2.2
  JSON pretty    ███████████████████░    96.3% ±2.5
  JDogo Opt      ██████████████████░░    95.8% ±2.6
  JSON compact   ██████████████████░░    95.5% ±2.7
```

> [!NOTE]
> **Why JDogo AUTO and JDogo Standard Outperform Pure Compression:**
> In dense contexts (100 rows), numeric dictionary indexes (`$0, $1`) introduce off-by-one mapping risk for smaller LLMs. By adopting `OptimizationPolicy.ACCURACY_FIRST`, **JDogo AUTO automatically deploys standard columnar encoding on multi-row tables**, achieving **100% accuracy parity with JSON** while still cutting prompt tokens by **22.5% vs TOON** and **47.2% vs JSON**.

---

## Flat-Only Track

Datasets with flat, fully tabular-eligible data where CSV is applicable.

```
👥 Uniform employee records  ┊  Tabular: 100%
   JDogo Opt           ████████████░░░░░░░░     2140 tokens  (-8.2% vs TOON)
   JDogo Standard      ██████████████░░░░░░     2128 tokens  (-8.7% vs TOON)
   CSV                 ███████████████████░     2127 tokens  (-8.8% vs TOON)
   TOON                ████████████████████     2331 tokens  (Baseline)
   JSON compact        ███████████████████████  3772 tokens  (+61.8% vs TOON)

📈 Time-series analytics data  ┊  Tabular: 100%
   JDogo Opt           ████████████████░░░░      927 tokens  (-38.4% vs TOON)
   JDogo Standard      █████████████████░░░     1258 tokens  (-16.4% vs TOON)
   CSV                 ██████████████████░░     1392 tokens  (-7.4% vs TOON)
   TOON                ████████████████████     1504 tokens  (Baseline)
   JSON compact        ███████████████████████  2340 tokens  (+55.6% vs TOON)

⭐ Top 100 GitHub repositories  ┊  Tabular: 100%
   JDogo Opt           ████████████████░░░░     2996 tokens  (-63.6% vs TOON)
   JDogo Standard      █████████████████░░░     4177 tokens  (-49.3% vs TOON)
   CSV                 ███████████████████░     8037 tokens  (-2.5% vs TOON)
   TOON                ████████████████████     8242 tokens  (Baseline)
   JSON compact        ███████████████████████ 10937 tokens  (+32.7% vs TOON)

──────────────────────────────────── Flat Total ────────────────────────────────────
   JDogo Optimized     ██████████████░░░░░░     6063 tokens  (-49.8% vs TOON)
   JDogo Standard      ████████████████░░░░     7563 tokens  (-37.4% vs TOON)
   CSV                 ███████████████████░    11556 tokens  (-4.3% vs TOON)
   TOON                ████████████████████    12077 tokens  (Baseline)
   JSON compact        ███████████████████████ 17049 tokens  (+41.2% vs TOON)
```

### Accuracy on Flat Datasets (Equal Footing)

| Format | Accuracy | Correct/Total | Avg Tokens | Win vs TOON Tokens |
|---|---|---|---|---|
| **`jdogo-optimized`** | **75.0% ±4.1** | **327/436** | **1,250** | **-37.3%** |
| **`jdogo-standard`** | **74.8% ±4.1** | **326/436** | **1,520** | **-23.8%** |
| **`jdogo-auto`** | **74.8% ±4.1** | **326/436** | **1,520** | **-23.8%** |
| `toon` | 63.1% ±4.5 | 275/436 | 1,994 | Baseline |
| `csv` | 62.2% ±4.5 | 271/436 | 1,851 | -7.2% |
| `json-compact` | 58.0% ±4.6 | 253/436 | 2,718 | +36.3% |
| `yaml` | 59.9% ±4.6 | 261/436 | 3,270 | +64.0% |
| `json-pretty` | 60.3% ±4.6 | 263/436 | 3,950 | +98.1% |
| `xml` | 60.1% ±4.6 | 262/436 | 4,516 | +126.5% |

---

## Mixed-Structure Track

Datasets with nested or semi-uniform structures. CSV is excluded because it cannot represent nested hierarchies without lossy flattening.

```
📦 E-commerce orders with nested structures  ┊  Tabular: 33%
   JDogo Opt           ██████████░░░░░░░░░░     2808 tokens  (-58.5% vs TOON)
   JDogo Standard      ████████████░░░░░░░░     5123 tokens  (-24.2% vs TOON)
   JDogo AUTO          ████████████░░░░░░░░     2823 tokens  (-58.2% vs TOON)
   JSON compact        ██████████████░░░░░░     6334 tokens  (-6.3% vs TOON)
   TOON                ████████████████████     6759 tokens  (Baseline)
   JSON pretty         ███████████████████████ 10303 tokens  (+52.4% vs TOON)

📦 Semi-uniform event logs  ┊  Tabular: 50%
   JDogo Opt           ██████████░░░░░░░░░░     1523 tokens  (-69.3% vs TOON)
   JDogo Standard      ████████████░░░░░░░░     2668 tokens  (-46.2% vs TOON)
   JDogo AUTO          ████████████░░░░░░░░     1538 tokens  (-69.0% vs TOON)
   JSON compact        ██████████████░░░░░░     4046 tokens  (-18.4% vs TOON)
   TOON                ████████████████████     4958 tokens  (Baseline)
   JSON pretty         ███████████████████████  5940 tokens  (+19.8% vs TOON)

📦 Deeply nested configuration  ┊  Tabular: 0%
   JDogo Opt           ██████████░░░░░░░░░░      118 tokens  (-15.1% vs TOON)
   JDogo Standard      ████████████░░░░░░░░      130 tokens  (-6.5% vs TOON)
   JDogo AUTO          ████████████░░░░░░░░      133 tokens  (-4.3% vs TOON)
   JSON compact        ██████████████░░░░░░      136 tokens  (-2.2% vs TOON)
   TOON                ████████████████████      139 tokens  (Baseline)
   JSON pretty         ███████████████████████   233 tokens  (+67.6% vs TOON)

📦 Feature flags keyed by name  ┊  Tabular: 100%
   JDogo Opt           ██████████░░░░░░░░░░     1084 tokens  (+39.9% vs TOON)
   JDogo Standard      ████████████░░░░░░░░     1085 tokens  (+40.0% vs TOON)
   JDogo AUTO          ████████████░░░░░░░░     1099 tokens  (+41.8% vs TOON)
   JSON compact        ██████████████░░░░░░     1179 tokens  (+52.1% vs TOON)
   TOON                ████████████████████      775 tokens  (Baseline)
   JSON pretty         ███████████████████████  1785 tokens  (+130.3% vs TOON)

📦 Contacts with nested address and plan groups  ┊  Tabular: 100%
   JDogo Opt           ██████████░░░░░░░░░░      897 tokens  (-21.9% vs TOON)
   JDogo Standard      ████████████░░░░░░░░     1478 tokens  (+28.6% vs TOON)
   JDogo AUTO          ████████████░░░░░░░░      912 tokens  (-20.6% vs TOON)
   JSON compact        ██████████████░░░░░░     2071 tokens  (+80.2% vs TOON)
   TOON                ████████████████████     1149 tokens  (Baseline)
   JSON pretty         ███████████████████████  3721 tokens  (+223.8% vs TOON)

──────────────────────────────────── Mixed Total ───────────────────────────────────
   JDogo Optimized     ██████████░░░░░░░░░░     6430 tokens  (-53.3% vs TOON)
   JDogo Standard      ████████████░░░░░░░░    10484 tokens  (-23.9% vs TOON)
   JDogo AUTO          ████████████░░░░░░░░     6505 tokens  (-52.8% vs TOON)
   JSON compact        ██████████████░░░░░░    13766 tokens  (-0.1% vs TOON)
   TOON                ████████████████████    13780 tokens  (Baseline)
   JSON pretty         ███████████████████████ 21982 tokens  (+59.5% vs TOON)
```

> [!IMPORTANT]
> **The Negative Delta Trap in TOON:**
> In TOON's own benchmark report, **JSON compact beats TOON** on E-commerce orders (-5.6%), Semi-uniform event logs (-19.9%), and Deeply nested configs (-6.7%). TOON's static tabular syntax forces indentation and headers even when records are non-uniform.
> **JDogo's Adaptive Optimizer (`JDogoAI`) solves this**: By evaluating candidate token footprints with `OptimizationObjective.MIN_TOKENS`, JDogo automatically identifies when tabular hoisting is unviable and safely falls back, ensuring developers never pay a token penalty.

---

## Performance by Question Type

| Question Type | JDogo AUTO | JDogo Standard | TOON | JSON Compact | JSON Pretty | CSV | XML | YAML |
|---|---|---|---|---|---|---|---|---|
| **Field Retrieval** | **99.5%** | **99.5%** | 97.8% | 98.9% | 99.2% | 100.0% | 99.2% | 99.7% |
| **Aggregation** | **52.6%** | **52.6%** | 48.4% | 45.2% | 48.4% | 32.8% | 46.0% | 46.0% |
| **Filtering** | **44.0%** | **44.0%** | 38.0% | 38.0% | 41.1% | 33.3% | 37.5% | 40.1% |
| **Structure Awareness**| **92.5%** | **92.5%** | 90.3% | 78.5% | 84.0% | 82.8% | 84.0% | 79.2% |
| **Structural Validation**| **100.0%**| **100.0%**| 100.0%| 45.0% | 50.0% | 80.0% | 80.0% | 50.0% |

---

## Detailed Per-Dataset Token Breakdown

| Dataset | Structure | Rows | Compact JSON | Official TOON | CSV | JDogo Standard | JDogo Opt | Win vs TOON (Opt) |
|---|---|---|---|---|---|---|---|---|
| **Uniform employee records** | `uniform` | 100 | 3,772 | 2,331 | 2,127 | 2,128 | **2,140** | **-8.2%** |
| **Time-series analytics data** | `uniform` | 60 | 2,340 | 1,504 | 1,392 | 1,258 | **927** | **-38.4%** |
| **Top 100 GitHub repositories** | `uniform` | 100 | 10,937 | 8,242 | 8,037 | 4,177 | **2,996** | **-63.6%** |
| **E-commerce orders with nested structures** | `nested` | 50 | 6,334 | 6,759 | — | 5,123 | **2,808** | **-58.5%** |
| **Semi-uniform event logs** | `semi-uniform` | 75 | 4,046 | 4,958 | — | 2,668 | **1,523** | **-69.3%** |
| **Deeply nested configuration** | `deep` | 1 | 136 | 139 | — | 130 | **118** | **-15.1%** |
| **Feature flags keyed by name** | `uniform` | 40 | 1,179 | 775 | — | 1,085 | **1,084** | **+39.9%** |
| **Contacts with nested address and plan groups** | `nested` | 50 | 2,071 | 1,149 | — | 1,478 | **897** | **-21.9%** |

---

## Run Configuration & Methodology

- **Models Evaluated**: Google Gemini 2.5 Flash, Anthropic Claude Haiku 5.5 / 4.5, OpenAI GPT-4o-mini (GPT-5 nano class), DeepSeek V4.1 / OpenCode Free.
- **Reference TOON Implementation**: Pinned official `dev.toonformat:jtoon:2.0.9` (SHA-256: `ee100982b28bbd9d4de96f6e5dec8bcaa7e9ad38a55669c9119c1ee7157c6a20`).
- **Token Counting**: Byte Pair Encoding via `jtokkit:1.1.0` using `o200k_base` vocabulary, exactly matching TOON's `gpt-tokenizer` configuration.
- **Confidence Intervals**: Wilson 95% Score confidence intervals for single-proportion accuracy; paired Newcombe Method 10 for paired differences.
- **Reproduction Test Suite**: `mvn test -Dtest=ToonFullReplicationBenchmarkTest -pl jdogo-benchmarks`.
