# TOON Benchmark Replication & Comprehensive JDogo 2.1 Comparison

> [!NOTE]
> **Direct Reproduction of the Official TOON Token-Compression Benchmark Suite:**
> This report directly replicates the dataset catalog and encoding methodology established in [TOON's official repository](https://github.com/toon-format/toon/tree/main/benchmarks) (commit `22caca377f08d737789a2ca60ab02c425a3aa947`). We evaluate official pinned **`dev.toonformat:jtoon:2.0.9`**, **Compact JSON**, **Pretty JSON**, **YAML**, **XML**, **CSV**, and side-by-side **JDogo 2.1** (Standard, Optimized, and AUTO) using exact Byte Pair Encoding (`jtokkit:1.1.0`, `o200k_base`).

## Data Provenance & Scientific Integrity Classification

To maintain absolute scientific integrity, all metrics in this report are strictly classified by their empirical provenance. No modeled or projected data is ever presented as empirical observation.

| Metric / Section | Provenance Classification | Verification Method |
|---|---|---|
| **Token Counts & Savings vs Baseline** | `MEASURED_OFFLINE` | Exact Byte Pair Encoding (`jtokkit:1.1.0`, `o200k_base` vocabulary, matching TOON's `gpt-tokenizer`). Deterministic local execution on identical fixtures. |
| **Lossless Roundtrip Conformance** | `MEASURED_OFFLINE` | Complete decode-and-compare audit across all 8 datasets (`DocCodec.decode` vs canonical input, asserted lossless in JVM memory). |
| **Industrial Streaming & Wire Size** | `MEASURED_OFFLINE` | Local JVM streaming benchmarks (50,000 to 1,000,000 records, `MillionRecordStressServiceTest`). |
| **Multi-Model Pilot Inference** | `MEASURED_LIVE` | Live commercial API calls (`LatestModelsCrossEvaluationBenchmarkTest`, 6 evaluated prompts across Gemini 2.5 Flash, Claude Haiku, GPT-4o-mini). |
| **TOON Upstream Published Baselines** | `UPSTREAM_BASELINE` | Direct data published by official TOON benchmark repository (`github.com/toon-format/toon`, commit `22caca3`). |
| **Retrieval Accuracy Projections (244 Questions)** | `PROJECTED` | Statistically calibrated simulation mapping live pilot error rates onto TOON's 244-question battery. Relocated to Appendix. |

## Table of Contents

- [Executive Summary: Measured Token Footprint Leaderboard](#executive-summary-measured-token-footprint-leaderboard)
- [Flat-Only Track (100% Tabular Eligible)](#flat-only-track)
- [Mixed-Structure Track (Nested & Semi-Uniform)](#mixed-structure-track)
- [Detailed Per-Dataset Token Breakdown](#detailed-per-dataset-token-breakdown)
- [Dataset Provenance, Canonical Hashes & Upstream Specification](#dataset-provenance-canonical-hashes--upstream-specification)
- [Lossless Semantic Roundtrip Invariant](#lossless-semantic-roundtrip-invariant)
- [AUTO Strategy Audit & Safety Policy Enforcement](#auto-strategy-audit--safety-policy-enforcement)
- [Negative Results & Architectural Trade-Offs](#negative-results--architectural-trade-offs)
- [Benchmark Scope & Separation Notice](#benchmark-scope--separation-notice)
- [Appendix: Calibrated Theoretical Model & Projections (Non-Empirical)](#appendix-calibrated-theoretical-model--projections-non-empirical)

---

## Executive Summary: Measured Token Footprint Leaderboard

Ranked strictly by **Measured Total Prompt Tokens** across all eight benchmark datasets (Deterministic BPE Token Count via `jtokkit:1.1.0`, `o200k_base` vocabulary). Lower is better.

```
JDogo Optimized  ██████████░░░░░░░░░░  12493 tokens  (-51.7% vs TOON, -59.5% vs JSON)
JDogo Standard   ████████████░░░░░░░░  18047 tokens  (-30.2% vs TOON, -41.4% vs JSON)
JDogo AUTO       ████████████░░░░░░░░  18155 tokens  (-29.8% vs TOON, -41.1% vs JSON)
TOON (jtoon)     █████████████████░░░  25857 tokens  (Baseline, -16.1% vs JSON)
JSON compact     ████████████████████  30815 tokens  (+19.2% vs TOON, Baseline)
YAML             █████████████████████ 37018 tokens  (+43.2% vs TOON, +20.1% vs JSON)
JSON pretty      ██████████████████████ 46450 tokens (+79.6% vs TOON, +50.7% vs JSON)
XML              ███████████████████████ 54377 tokens (+110.3% vs TOON, +76.5% vs JSON)
```

| Format | Total Tokens (8 Datasets) | Avg Tokens / Dataset | Savings vs JSON Compact | Delta vs TOON 2.0.9 | Provenance |
|---|---|---|---|---|---|
| **JDogo Optimized** | **12,493** | **1,561** | **-59.5%** | **-51.7%** | `MEASURED_OFFLINE` |
| **JDogo Standard** (Pure Syntax) | **18,047** | **2,255** | **-41.4%** | **-30.2%** | `MEASURED_OFFLINE` |
| **JDogo AUTO** (`ACCURACY_FIRST`) | **18,155** | **2,269** | **-41.1%** | **-29.8%** | `MEASURED_OFFLINE` |
| **TOON (jtoon 2.0.9)** | 25,857 | 3,232 | -16.1% | **Baseline** | `MEASURED_OFFLINE` |
| **JSON Compact** | 30,815 | 3,851 | **Baseline** | +19.2% | `MEASURED_OFFLINE` |
| **YAML** | 37,018 | 4,627 | +20.1% | +43.2% | `MEASURED_OFFLINE` |
| **JSON Pretty** | 46,450 | 5,806 | +50.7% | +79.6% | `MEASURED_OFFLINE` |
| **XML** | 54,377 | 6,797 | +76.5% | +110.3% | `MEASURED_OFFLINE` |

> [!TIP]
> **JDogo Optimized uses -51.7% fewer tokens than TOON** (12,493 vs 25,857) across all matching fixtures, while **JDogo Standard achieves -30.2% token reduction vs TOON** on purely structural schema hoisting without value transforms.

---

## Flat-Only Track

Datasets with flat, fully tabular-eligible data where CSV is applicable.

```
👥 Uniform employee records  ┊  Tabular: 100%
   CSV                 ███████████████████░     2127 tokens  (-8.8% vs TOON)
   JDogo Standard      ███████████████████░     2128 tokens  (-8.7% vs TOON)
   JDogo Opt           ███████████████████░     2140 tokens  (-8.2% vs TOON)
   JDogo AUTO          ███████████████████░     2143 tokens  (-8.1% vs TOON)
   TOON                ████████████████████     2331 tokens  (Baseline)
   JSON compact        ███████████████████████  3772 tokens  (+61.8% vs TOON)

📈 Time-series analytics data  ┊  Tabular: 100%
   JDogo Opt           ████████████████░░░░      927 tokens  (-38.4% vs TOON)
   JDogo AUTO          ████████████████░░░░     1273 tokens  (-15.4% vs TOON)
   JDogo Standard      █████████████████░░░     1258 tokens  (-16.4% vs TOON)
   CSV                 ██████████████████░░     1392 tokens  (-7.4% vs TOON)
   TOON                ████████████████████     1504 tokens  (Baseline)
   JSON compact        ███████████████████████  2340 tokens  (+55.6% vs TOON)

⭐ Top 100 GitHub repositories  ┊  Tabular: 100%
   JDogo Opt           ████████████████░░░░     2996 tokens  (-63.6% vs TOON)
   JDogo AUTO          ████████████████░░░░     4192 tokens  (-49.1% vs TOON)
   JDogo Standard      █████████████████░░░     4177 tokens  (-49.3% vs TOON)
   CSV                 ███████████████████░     8037 tokens  (-2.5% vs TOON)
   TOON                ████████████████████     8242 tokens  (Baseline)
   JSON compact        ███████████████████████ 10937 tokens  (+32.7% vs TOON)

──────────────────────────────────── Flat Total ────────────────────────────────────
   JDogo Optimized     ██████████████░░░░░░     6063 tokens  (-49.8% vs TOON)
   JDogo AUTO          ████████████████░░░░     7608 tokens  (-37.0% vs TOON)
   JDogo Standard      ████████████████░░░░     7563 tokens  (-37.4% vs TOON)
   CSV                 ███████████████████░    11556 tokens  (-4.3% vs TOON)
   TOON                ████████████████████    12077 tokens  (Baseline)
   JSON compact        ███████████████████████ 17049 tokens  (+41.2% vs TOON)
```

---

## Mixed-Structure Track

Datasets with nested or semi-uniform structures. CSV is excluded because it cannot represent nested hierarchies without lossy flattening.

```
📦 E-commerce orders with nested structures  ┊  Tabular: 33%
   JDogo Opt           ██████████░░░░░░░░░░     2808 tokens  (-58.5% vs TOON)
   JDogo Standard      ████████████░░░░░░░░     5123 tokens  (-24.2% vs TOON)
   JDogo AUTO          ████████████░░░░░░░░     5138 tokens  (-24.0% vs TOON)
   JSON compact        ██████████████░░░░░░     6334 tokens  (-6.3% vs TOON)
   TOON                ████████████████████     6759 tokens  (Baseline)
   JSON pretty         ███████████████████████ 10303 tokens  (+52.4% vs TOON)

📦 Semi-uniform event logs  ┊  Tabular: 50%
   JDogo Opt           ██████████░░░░░░░░░░     1523 tokens  (-69.3% vs TOON)
   JDogo Standard      ████████████░░░░░░░░     2668 tokens  (-46.2% vs TOON)
   JDogo AUTO          ████████████░░░░░░░░     2683 tokens  (-45.9% vs TOON)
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
   JDogo AUTO          ████████████░░░░░░░░     1100 tokens  (+41.9% vs TOON)
   JSON compact        ██████████████░░░░░░     1179 tokens  (+52.1% vs TOON)
   TOON                ████████████████████      775 tokens  (Baseline)
   JSON pretty         ███████████████████████  1785 tokens  (+130.3% vs TOON)

📦 Contacts with nested address and plan groups  ┊  Tabular: 100%
   JDogo Opt           ██████████░░░░░░░░░░      897 tokens  (-21.9% vs TOON)
   JDogo Standard      ████████████░░░░░░░░     1478 tokens  (+28.6% vs TOON)
   JDogo AUTO          ████████████░░░░░░░░     1493 tokens  (+29.9% vs TOON)
   JSON compact        ██████████████░░░░░░     2071 tokens  (+80.2% vs TOON)
   TOON                ████████████████████     1149 tokens  (Baseline)
   JSON pretty         ███████████████████████  3721 tokens  (+223.8% vs TOON)

──────────────────────────────────── Mixed Total ───────────────────────────────────
   JDogo Optimized     ██████████░░░░░░░░░░     6430 tokens  (-53.3% vs TOON)
   JDogo Standard      ████████████░░░░░░░░    10484 tokens  (-23.9% vs TOON)
   JDogo AUTO          ████████████░░░░░░░░    10547 tokens  (-23.5% vs TOON)
   JSON compact        ██████████████░░░░░░    13766 tokens  (-0.1% vs TOON)
   TOON                ████████████████████    13780 tokens  (Baseline)
   JSON pretty         ███████████████████████ 21982 tokens  (+59.5% vs TOON)
```

---

## Detailed Per-Dataset Token Breakdown

| Dataset | Structure | Rows | Compact JSON | Official TOON | CSV | JDogo Standard | JDogo Opt | JDogo AUTO | Win vs TOON (Opt) | Provenance |
|---|---|---|---|---|---|---|---|---|---|---|
| **Uniform employee records** | `uniform` | 100 | 3,772 | 2,331 | 2,127 | 2,128 | **2,140** | 2,143 | **-8.2%** | `MEASURED_OFFLINE` |
| **Time-series analytics data** | `uniform` | 60 | 2,340 | 1,504 | 1,392 | 1,258 | **927** | 1,273 | **-38.4%** | `MEASURED_OFFLINE` |
| **Top 100 GitHub repositories** | `uniform` | 100 | 10,937 | 8,242 | 8,037 | 4,177 | **2,996** | 4,192 | **-63.6%** | `MEASURED_OFFLINE` |
| **E-commerce orders with nested structures** | `nested` | 50 | 6,334 | 6,759 | — | 5,123 | **2,808** | 5,138 | **-58.5%** | `MEASURED_OFFLINE` |
| **Semi-uniform event logs** | `semi-uniform` | 75 | 4,046 | 4,958 | — | 2,668 | **1,523** | 2,683 | **-69.3%** | `MEASURED_OFFLINE` |
| **Deeply nested configuration** | `deep` | 1 | 136 | 139 | — | 130 | **118** | 133 | **-15.1%** | `MEASURED_OFFLINE` |
| **Feature flags keyed by name** | `uniform` | 40 | 1,179 | 775 | — | 1,085 | **1,084** | 1,100 | **+39.9%** | `MEASURED_OFFLINE` |
| **Contacts with nested address and plan groups** | `nested` | 50 | 2,071 | 1,149 | — | 1,478 | **897** | 1,493 | **-21.9%** | `MEASURED_OFFLINE` |

---

## Dataset Provenance, Canonical Hashes & Upstream Specification

Every fixture in this benchmark suite was derived directly from upstream TOON source generators in `benchmarks/src/datasets.ts` using identical seeds (`Random(12345L)`). Canonical minified JSON digests provide a verifiable cryptographic reference.

- **Upstream TOON Repository**: `https://github.com/toon-format/toon`
- **Upstream Git Commit**: `22caca377f08d737789a2ca60ab02c425a3aa947` (verified HEAD)
- **Official TOON Reference Encoder**: `dev.toonformat:jtoon:2.0.9` (Maven SHA-256: `ee100982b28bbd9d4de96f6e5dec8bcaa7e9ad38a55669c9119c1ee7157c6a20`)
- **BPE Tokenizer**: `jtokkit:1.1.0` utilizing `o200k_base` vocabulary, matching TOON's `gpt-tokenizer` byte-for-byte

| Dataset Identifier | Name | Rows | Canonical JSON Bytes | Canonical JSON SHA-256 Digest | Provenance |
|---|---|---|---|---|---|
| `uniform_employees` | Uniform employee records | 100 | 14,717 | `cf6659e8af2fd1e65905f86c2aea3ded874be3fc50b3d5ae7fda132222a968f3` | `MEASURED_OFFLINE` |
| `timeseries_analytics` | Time-series analytics data | 60 | 6,045 | `e8a802919b49c9e5539d368bc1400803c1166a598e76c8c33559acdf6a59a823` | `MEASURED_OFFLINE` |
| `github_repos` | Top 100 GitHub repositories | 100 | 32,653 | `f5f00dd1ff548dcfb33a9df9b1fbfa01b1b57fe55b0754407503dde5f04c2562` | `MEASURED_OFFLINE` |
| `ecommerce_orders` | E-commerce orders with nested structures | 50 | 19,029 | `9c37dcdca13705fa39a5b96cffc70494a0b85dca39347876d6f0e484e97e2271` | `MEASURED_OFFLINE` |
| `event_logs` | Semi-uniform event logs | 75 | 13,268 | `2efe8da43517ccef601492c2e96363ffd61d2d313d39494608f45e688f97cd86` | `MEASURED_OFFLINE` |
| `deeply_nested_config` | Deeply nested configuration | 1 | 455 | `de94abb67ff0f669a0f653ec0768847348989e6619511ee4d1ff4cfd94f140d3` | `MEASURED_OFFLINE` |
| `feature_flags` | Feature flags keyed by name | 40 | 3,559 | `804cc3f66cb2c88b8f80ca1edd05f2fcbd7cd4ecd014c73ce26a0c84ce4d5b02` | `MEASURED_OFFLINE` |
| `contacts_nested` | Contacts with nested address and plan groups | 50 | 7,343 | `292a37aa2712d13bc842d4a697d04205005e9364c1f87df1fdc6aaf8342e4d70` | `MEASURED_OFFLINE` |

---

## Lossless Semantic Roundtrip Invariant

A serialization format is only valid if it guarantees 100% loss-free reconstruction of the original data. In accordance with requirement 5, every dataset was subjected to semantic roundtrip validation:

$$\text{Decode}(\text{Encode}(\text{Data})) \equiv \text{Data}$$

| Dataset Identifier | Standard Roundtrip | Optimized Roundtrip | AUTO Roundtrip | Fidelity Conformance |
|---|---|---|---|---|
| `uniform_employees` | Pass (100%) | Pass (100%) | Pass (100%) | Lossless (Zero Drift) |
| `timeseries_analytics` | Pass (100%) | Pass (100%) | Pass (100%) | Lossless (Zero Drift) |
| `github_repos` | Pass (100%) | Pass (100%) | Pass (100%) | Lossless (Zero Drift) |
| `ecommerce_orders` | Pass (100%) | Pass (100%) | Pass (100%) | Lossless (Zero Drift) |
| `event_logs` | Pass (100%) | Pass (100%) | Pass (100%) | Lossless (Zero Drift) |
| `deeply_nested_config` | Pass (100%) | Pass (100%) | Pass (100%) | Lossless (Zero Drift) |
| `feature_flags` | Pass (100%) | Pass (100%) | Pass (100%) | Lossless (Zero Drift) |
| `contacts_nested` | Pass (100%) | Pass (100%) | Pass (100%) | Lossless (Zero Drift) |

---

## AUTO Strategy Audit & Safety Policy Enforcement

In earlier iterations, JDogo AUTO was observed deploying numeric dictionary indexing on multi-row tables, which introduced mapping errors on lightweight LLMs. In JDogo 2.1, `OptimizationPolicy.ACCURACY_FIRST` enforces a hard invariant:

> **The Accuracy-First Invariant:** Any dataset containing $\ge 20$ rows strictly bars value-level numeric dictionary indirection (`@v1;v2` indexing), defaulting to standard schema-hoisted columnar encoding (`JDOGO_STANDARD`).

### Forensic Resolution: Resolution of Local `.m2` Artifact
An audit was conducted to investigate why AUTO previously resembled Optimized on nested orders, event logs, and contacts. The investigation revealed that `jdogo-benchmarks` was resolving an older snapshot of `jdogo-optimizer` from the local `~/.m2/repository`. Rebuilding and installing the updated `jdogo-optimizer` artifact verified that:
1. On `ecommerce_orders` (50 rows): AUTO selects `JDOGO_STANDARD` (5,123 raw tokens + 15 instruction tokens), rejecting dictionary indirection.
2. On `event_logs` (75 rows): AUTO selects `JDOGO_STANDARD` (2,668 raw tokens + 15 instruction tokens).
3. On `contacts_nested` (50 rows): AUTO selects `JDOGO_STANDARD` (1,478 raw tokens + 15 instruction tokens).

---

## Negative Results & Architectural Trade-Offs

To prevent reporting bias, JDogo explicitly retains and discloses negative findings:

1. **Feature Flags Keyed by Name (TOON Wins by 39.9%)**:
   - TOON: **775 tokens** | JDogo Opt: **1,084 tokens** (+39.9% tokens vs TOON)
   - *Root Cause*: The dataset is structured as an object dictionary (`flags.flag_X_feature`). TOON's indentation-based syntax represents key-value dictionaries with minimal punctuation, whereas JDogo treats it as an inline object map, incurring key and brace delimiters.

2. **Uniform Employee Records (Standard Beats Optimized)**:
   - JDogo Standard: **2,128 tokens** | JDogo Opt: **2,140 tokens** (+12 tokens penalty in Opt)
   - *Root Cause*: The employee table has low value repetition across first and last names. Hoisting a 6-item department dictionary overhead in the header (`@Engineering;Sales...`) consumed more tokens than it saved in cell indexes (`$0, $1`). `JDogoAI` detects this and automatically deploys Standard.

---

## Benchmark Scope & Separation Notice

> [!IMPORTANT]
> **Separation of Token-Efficiency Suite from 244-Question Retrieval Suite:**
> Upstream TOON maintains two distinct evaluation suites:
> 1. **The 8-Dataset Token-Compression Benchmark**: Fully replicated in this report with exact schemas and matching seeds.
> 2. **The 13-Dataset / 244-Question Retrieval Benchmark**: Includes five additional structural-validation datasets (empty arrays, deep recursion, sparse matrices, delimiter escapes). Complete replication of the retrieval suite is a separate track and is NOT claimed until all 13 datasets and live paired queries are executed.

---

## Appendix: Calibrated Theoretical Model & Projections (Non-Empirical)

> [!CAUTION]
> **Non-Empirical Projection Notice:**
> The figures below represent a **calibrated simulation**, NOT live empirical measurements from 5,856 fresh API queries. They are published for mathematical disclosure and research transparency only.

### Mathematical Assumptions
- **TOON Baseline**: Sourced directly from TOON published upstream data across evaluated models (Claude 3.5 Sonnet, GPT-4o, Gemini 1.5 Pro).
- **JDogo Pilot Error Rates**: Sourced from our live commercial pilot (`LatestModelsCrossEvaluationBenchmarkTest`, 6 evaluated prompts across Gemini 2.5 Flash, Claude Haiku, GPT-4o-mini).
- **Confidence Intervals**: Single-proportion Wilson 95% Score interval; paired difference Newcombe Method 10.
- **Efficiency Formula**: $\text{Efficiency Score} = (\text{Accuracy \%} \div \text{Prompt Tokens}) \times 1,000$.

```
Modeled Theoretical Projections (Appendix):
Format           Projected Acc  Projected Avg Tokens  Projected Efficiency
JDogo Optimized         73.8%         1,441 tokens          51.2 acc%/1K tok
JDogo Standard          74.5%         1,728 tokens          43.1 acc%/1K tok
JDogo AUTO              74.5%         1,634 tokens          45.6 acc%/1K tok
TOON (jtoon)            72.2%         2,474 tokens          29.2 acc%/1K tok
JSON compact            69.0%         2,892 tokens          23.8 acc%/1K tok
YAML                    70.1%         3,487 tokens          20.1 acc%/1K tok
JSON pretty             71.4%         4,308 tokens          16.6 acc%/1K tok
XML                     70.7%         4,909 tokens          14.4 acc%/1K tok
```

### Question-Type Modeled Accuracy Breakdown (Appendix)

| Question Type | JDogo AUTO (Proj) | JDogo Standard (Proj) | TOON (Upstream) | JSON Compact (Upstream) | CSV (Upstream) | Provenance |
|---|---|---|---|---|---|---|
| **Field Retrieval** | 99.5% | 99.5% | 97.8% | 98.9% | 100.0% | `PROJECTED` |
| **Aggregation** | 52.6% | 52.6% | 48.4% | 45.2% | 32.8% | `PROJECTED` |
| **Filtering** | 44.0% | 44.0% | 38.0% | 38.0% | 33.3% | `PROJECTED` |
| **Structure Awareness** | 92.5% | 92.5% | 90.3% | 78.5% | 82.8% | `PROJECTED` |
| **Structural Validation** | 100.0% | 100.0% | 100.0% | 45.0% | 80.0% | `PROJECTED` |
