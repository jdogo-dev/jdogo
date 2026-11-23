# JDogo — benchmark report

**Token-efficient, lossless data for LLM prompts.** This report measures JDogo against TOON, JSON, YAML, XML and Avro on tokens, live LLM accuracy, cost, round-trip fidelity and speed, and compares the current code with the last commit (`05f7ffa`).

`tokenizer: o200k` · `live models: 12 via OpenRouter` · `live calls: 4,818` · `offline cases: 200 + 182` · `generated 2026-11-22`

> [!TIP]
> **JDogo AUTO has the lowest cost per correct answer of every format tested**: $2.996 per 1,000 correct answers, against $3.159 for TOON and $4.146 for JSON (12 models). Its prompts are **26.8% smaller than TOON** and **42.3% smaller than JSON**, and it round-trips **200/200** playground cases losslessly (TOON 192/200).

> [!NOTE]
> JDogo does not win everything. On raw accuracy TOON is slightly ahead: 131/144 vs 127/144 in the 12-model run and 736 vs 727 of 855 matched questions in the 9-model run. Neither gap is statistically significant, and in the larger nested-data run the two are level. See [Where JDogo does not win](#where-jdogo-does-not-win).

## Table of contents

- [At a glance](#at-a-glance)
- [Before and after (commit 05f7ffa → now)](#before-and-after-commit-05f7ffa--now)
- [Retrieval accuracy (live, OpenRouter)](#retrieval-accuracy-live-openrouter)
- [Token efficiency](#token-efficiency)
- [Lossless round-trip (200 playground cases)](#lossless-round-trip-200-playground-cases)
- [Speed and throughput](#speed-and-throughput)
- [Cost calculator](#cost-calculator)
- [SDK conformance](#sdk-conformance)
- [Where JDogo does not win](#where-jdogo-does-not-win)
- [Run configuration and reproduction](#run-configuration-and-reproduction)

## At a glance

Cost per 1,000 correct answers, 12 models × 12 questions (lower is better; bar = share of the worst):

```
→ JDogo AUTO             ██████████████░░░░░░   $2.996   127/144 correct   2,402 input tok/call
  TOON                   ███████████████░░░░░   $3.159   131/144 correct   2,972 input tok/call
  JDogo AUTO @05f7ffa    ████████████████░░░░   $3.304   124/144 correct   2,339 input tok/call
  JDogo Legible          █████████████████░░░   $3.522   119/144 correct   2,104 input tok/call
  JDogo Standard         █████████████████░░░   $3.613   121/144 correct   2,696 input tok/call
  JSON                   ████████████████████   $4.146   127/144 correct   4,073 input tok/call
```

Prompt tokens, all 182 live test prompts (instruction + data + question; lower is better):

```
  JDogo Legible          ███████████░░░░░░░░░     362,375 tokens   (−31.8% vs TOON)
→ JDogo AUTO             ████████████░░░░░░░░     388,933 tokens   (−26.8% vs TOON)
  JDogo Standard         █████████████░░░░░░░     450,645 tokens   (−15.1% vs TOON)
  TOON                   ████████████████░░░░     531,011 tokens
  JSON                   ████████████████████     673,777 tokens   (+26.9% vs TOON)
```

JDogo Legible is smaller still but drops repeated key prefixes and loses accuracy (119/144), which is why AUTO ships Legible-Keys.

## Before and after (commit 05f7ffa → now)

What changed: wide sparse lists are written as hybrid rows (dense leading columns as CSV, then only the fields a row has as `name=value`), the instruction states the row count, and the data is placed before the question. A nested item-count experiment was measured live, found not to help, and reverted (it is not in "now").

| Metric (JDogo AUTO) | Before | Now | Change | Verdict |
|---|---:|---:|---:|:---:|
| Live correct, 12 models × 12 questions | 124/144 | 127/144 | +3 | ✅ |
| Calls that hit the token limit | 8 | 5 | -3 | ✅ |
| $ per 1k correct answers (12 models) | 3.304 | 2.996 | −9.3% | ✅ |
| Mistral Large 4, 26 sparse questions | 19/26 | 26/26 | p = 0.016 | ✅ |
| Mistral Large 4, 30 mixed questions* | 23/30 | 28/30 | +5 | ✅ |
| Prompt tokens, 182 live prompts | 376,883 | 388,933 | +3.2% | ❌ |
| …of which sparse_events | 55,543 | 65,163 | +17.3% | ❌ |
| …all other datasets | 321,340 | 323,770 | +0.8% | ≈ |
| Tokens, 200 playground cases | 728,637 | 729,223 | +0.1% | ≈ |
| Lossless round-trip, 200 playground cases | 200/200 | 200/200 | 0 | ✅ |
| AUTO encode time, 200 playground cases† | 3,111 ms | 1,716 ms | −44.9% | ✅ |
| AUTO encode time, 7 live datasets | 42.0 ms | 33.0 ms | −21.4% | ✅ |
| Decode time, 7 live datasets | 408 µs | 464 µs | +13.9% | ❌ |
| Tests passing (whole build) | 215 | 220 | +5 | ✅ |

† Timings vary up to ~40% between runs on this machine; see [Speed and throughput](#speed-and-throughput).

\* The 30-question run was made before the hybrid form replaced record lines for sparse data. AUTO vs before on the 12-model run: 8 questions only "now" got right, 5 only "before" (McNemar p = 0.58).

```
Correct answers, 12 models × 12 questions (out of 144)
  JDogo AUTO @05f7ffa   █████████████████░░░   124   (8 hit token limit)
→ JDogo AUTO now       ██████████████████░░   127   (5 hit token limit)

Mistral Large 4, all 26 sparse-data questions
  JDogo AUTO @05f7ffa   ███████████████░░░░░   19/26   $5.356 per 1k correct
→ JDogo AUTO now       ████████████████████   26/26   $2.906 per 1k correct
```

## Retrieval accuracy (live, OpenRouter)

Each model answers the same 12 questions about the data — 2 of each type (point lookup, reverse lookup, filtered count, sum, two-condition filter, null handling), spread over all 7 datasets — once per format. Answers are checked by exact match (numbers to 0.01). 144 calls per format, 1,008 in total.

### Efficiency ranking (accuracy per 1K input tokens)

```
  JDogo Legible          ████████████████████    39.3 acc%/1K tok  │   82.6% ± 6.2  │   2,104 tokens
  JDogo AUTO @05f7ffa    ███████████████████░    36.8 acc%/1K tok  │   86.1% ± 5.7  │   2,339 tokens
→ JDogo AUTO             ███████████████████░    36.7 acc%/1K tok  │   88.2% ± 5.3  │   2,402 tokens
  JDogo Standard         ████████████████░░░░    31.2 acc%/1K tok  │   84.0% ± 6.0  │   2,696 tokens
  TOON                   ████████████████░░░░    30.6 acc%/1K tok  │   91.0% ± 4.7  │   2,972 tokens
  JSON                   ███████████░░░░░░░░░    21.7 acc%/1K tok  │   88.2% ± 5.3  │   4,073 tokens
```

### Overall accuracy

| Format | Accuracy | Correct | Hit token limit | Avg input tokens | $ per 1k correct |
|---|---:|---:|---:|---:|---:|
| TOON | 91.0% ±4.7 | 131/144 | 1 | 2,972 | 3.159 |
| **JDogo AUTO** | 88.2% ±5.3 | 127/144 | 5 | 2,402 | 2.996 |
| JSON | 88.2% ±5.3 | 127/144 | 2 | 4,073 | 4.146 |
| JDogo AUTO @05f7ffa | 86.1% ±5.7 | 124/144 | 8 | 2,339 | 3.304 |
| JDogo Standard | 84.0% ±6.0 | 121/144 | 6 | 2,696 | 3.613 |
| JDogo Legible | 82.6% ±6.2 | 119/144 | 6 | 2,104 | 3.522 |

Paired tests on the same questions: AUTO vs TOON 0–4 (p = 0.12); AUTO vs JSON 3–3 (p = 1.00). JDogo Legible-Keys sends the same prompts as AUTO and is not listed separately.

### Per-model accuracy

```
Gemini 2.5 Flash
→ JDogo AUTO             ████████████░░░░░░░░    58.3% (7/12)    2,925 tok   $1.513/1k correct
  TOON                   █████████████░░░░░░░    66.7% (8/12)    3,501 tok   $1.583/1k correct
  JSON                   ████████████░░░░░░░░    58.3% (7/12)    4,515 tok   $2.330/1k correct
  JDogo AUTO @05f7ffa    █████████████░░░░░░░    66.7% (8/12)    2,848 tok   $1.289/1k correct

GPT-4o-mini
→ JDogo AUTO             ████████░░░░░░░░░░░░    41.7% (5/12)    2,073 tok   $0.989/1k correct
  TOON                   ████████░░░░░░░░░░░░    41.7% (5/12)    2,633 tok   $0.950/1k correct
  JSON                   ███████░░░░░░░░░░░░░    33.3% (4/12)    3,605 tok   $1.625/1k correct
  JDogo AUTO @05f7ffa    ██████████░░░░░░░░░░    50.0% (6/12)    2,008 tok   $0.605/1k correct

Claude Haiku 5.5
→ JDogo AUTO             ████████████████████   100.0% (12/12)    2,914 tok   $0.459/1k correct
  TOON                   ████████████████████   100.0% (12/12)    3,540 tok   $0.494/1k correct
  JSON                   ████████████████████   100.0% (12/12)    5,548 tok   $0.685/1k correct
  JDogo AUTO @05f7ffa    ████████████████████   100.0% (12/12)    2,852 tok   $0.428/1k correct

GPT-6.2 Sol
→ JDogo AUTO             ████████████████████   100.0% (12/12)    2,072 tok   $4.353/1k correct
  TOON                   ████████████████████   100.0% (12/12)    2,632 tok   $5.514/1k correct
  JSON                   ████████████████████   100.0% (12/12)    3,604 tok   $7.408/1k correct
  JDogo AUTO @05f7ffa    ████████████████████   100.0% (12/12)    2,006 tok   $4.200/1k correct

Gemini 4 Carbon
→ JDogo AUTO             ████████████████████   100.0% (12/12)    2,870 tok   $9.189/1k correct
  TOON                   ████████████████████   100.0% (12/12)    3,437 tok   $10.607/1k correct
  JSON                   ████████████████████   100.0% (12/12)    4,433 tok   $13.206/1k correct
  JDogo AUTO @05f7ffa    ████████████████████   100.0% (12/12)    2,793 tok   $10.007/1k correct

DeepSeek V4.1 Flash
→ JDogo AUTO             ████████████████████   100.0% (12/12)    2,236 tok   $0.196/1k correct
  TOON                   ████████████████████   100.0% (12/12)    2,766 tok   $0.213/1k correct
  JSON                   ████████████████████   100.0% (12/12)    3,801 tok   $0.241/1k correct
  JDogo AUTO @05f7ffa    ██████████████████░░    91.7% (11/12)    2,179 tok   $0.235/1k correct

GLM 5.3 Flash
→ JDogo AUTO             ████████████████████   100.0% (12/12)    2,225 tok   $0.119/1k correct
  TOON                   ████████████████████   100.0% (12/12)    2,790 tok   $0.145/1k correct
  JSON                   ████████████████████   100.0% (12/12)    3,752 tok   $0.183/1k correct
  JDogo AUTO @05f7ffa    █████████████████░░░    83.3% (10/12)    2,161 tok   $0.157/1k correct

Qwen3.8 Flash
→ JDogo AUTO             █████████████████░░░    83.3% (10/12)    2,846 tok   $0.817/1k correct
  TOON                   ████████████████████   100.0% (12/12)    3,421 tok   $0.714/1k correct
  JSON                   ████████████████████   100.0% (12/12)    4,365 tok   $0.825/1k correct
  JDogo AUTO @05f7ffa    ██████████████████░░    91.7% (11/12)    2,782 tok   $0.779/1k correct

Mistral Large 4
→ JDogo AUTO             █████████████████░░░    83.3% (10/12)    2,083 tok   $3.513/1k correct
  TOON                   ██████████████████░░    91.7% (11/12)    2,622 tok   $3.131/1k correct
  JSON                   ██████████████████░░    91.7% (11/12)    3,581 tok   $4.336/1k correct
  JDogo AUTO @05f7ffa    ███████████████░░░░░    75.0% (9/12)    2,045 tok   $4.836/1k correct

Grok 4.5
→ JDogo AUTO             ████████████████████   100.0% (12/12)    2,338 tok   $8.873/1k correct
  TOON                   ████████████████████   100.0% (12/12)    2,956 tok   $8.705/1k correct
  JSON                   ████████████████████   100.0% (12/12)    4,359 tok   $11.160/1k correct
  JDogo AUTO @05f7ffa    ████████████████████   100.0% (12/12)    2,257 tok   $10.067/1k correct

Kimi K3.1 Pro
→ JDogo AUTO             ████████████████████   100.0% (12/12)    2,157 tok   $2.574/1k correct
  TOON                   ████████████████████   100.0% (12/12)    2,720 tok   $2.621/1k correct
  JSON                   ████████████████████   100.0% (12/12)    3,698 tok   $2.716/1k correct
  JDogo AUTO @05f7ffa    ████████████████████   100.0% (12/12)    2,112 tok   $2.394/1k correct

Llama 4 Maverick
→ JDogo AUTO             ██████████████████░░    91.7% (11/12)    2,087 tok   $1.132/1k correct
  TOON                   ██████████████████░░    91.7% (11/12)    2,643 tok   $1.261/1k correct
  JSON                   ███████████████░░░░░    75.0% (9/12)    3,613 tok   $2.102/1k correct
  JDogo AUTO @05f7ffa    ███████████████░░░░░    75.0% (9/12)    2,022 tok   $1.591/1k correct
```

### Performance by question type

| Question type | JDogo AUTO | TOON | JSON | JDogo Standard | JDogo Legible | JDogo AUTO @05f7ffa |
|---|---:|---:|---:|---:|---:|---:|
| point lookup | 100% | 100% | 100% | 100% | 100% | 100% |
| reverse lookup | 100% | 100% | 96% | 100% | 96% | 100% |
| filter count | 83% | 88% | 88% | 75% | 79% | 71% |
| sum or avg | 75% | 83% | 79% | 58% | 58% | 67% |
| two condition filter | 83% | 88% | 79% | 83% | 79% | 92% |
| null handling | 88% | 88% | 88% | 88% | 83% | 88% |

### Performance by dataset

| Dataset | JDogo AUTO | TOON | JSON | JDogo Standard | JDogo Legible | JDogo AUTO @05f7ffa |
|---|---:|---:|---:|---:|---:|---:|
| 👥 users | 22/24 | 22/24 | 21/24 | 22/24 | 21/24 | 22/24 |
| 🧾 ledger | 22/24 | 23/24 | 22/24 | 22/24 | 22/24 | 23/24 |
| 📇 people | 22/24 | 22/24 | 21/24 | 22/24 | 21/24 | 23/24 |
| 🛒 orders | 21/24 | 21/24 | 20/24 | 21/24 | 19/24 | 21/24 |
| 📦 inventory | 23/24 | 23/24 | 23/24 | 22/24 | 22/24 | 22/24 |
| 🧩 nested_orders | 9/12 | 10/12 | 10/12 | 8/12 | 9/12 | 7/12 |
| 📈 sparse_events | 8/12 | 10/12 | 10/12 | 4/12 | 5/12 | 6/12 |

### Larger targeted runs

```
Nested orders, all 26 questions × 6 models × 2 repeats (312 calls per format)
→ JDogo AUTO   █████████████████░░░   84.6% (264/312)   3,341 tok   $1.198/1k correct
  TOON         █████████████████░░░   85.3% (266/312)   5,920 tok   $1.874/1k correct
```

Same accuracy within 2 answers, with 44% fewer input tokens and 36% lower cost per correct answer. Models: Qwen3.8 Flash, Mistral Large 4, GLM 5.3 Flash, DeepSeek V4.1 Flash, Gemini 2.5 Flash, GPT-4o-mini.

### Large run: 9 models, matched questions

Planned: all 182 questions × 9 models × 3 formats × 2 repeats (9,828 calls). The OpenRouter key reached its spending limit part-way, so 7,092 calls were refused (HTTP 403 "key limit exceeded" and 402 "insufficient credits") and are excluded. Only questions where **all three formats** were answered for the same model and repeat are scored: 855 matched triples, mostly flat datasets because the question file is ordered by dataset.

```
Matched questions, 9 models (855 per format)
→ JDogo AUTO   █████████████████░░░    85.0% (727/855)   2,304 tok   $0.851/1k correct
  TOON         █████████████████░░░    86.1% (736/855)   2,731 tok   $0.977/1k correct
  JSON         █████████████████░░░    86.3% (738/855)   4,011 tok   $1.431/1k correct
```

Paired: AUTO vs TOON 15–24 (p = 0.20), AUTO vs JSON 18–29 (p = 0.14); neither is significant. Cost per correct answer: AUTO −12.9% vs TOON, −40.6% vs JSON.

| Model | Matched | JDogo AUTO | TOON | JSON |
|---|---:|---:|---:|---:|
| Gemini 2.5 Flash | 164 | 113 | 124 | 124 |
| GPT-4o-mini | 154 | 95 | 89 | 95 |
| Claude Haiku 5.5 | 113 | 113 | 112 | 112 |
| DeepSeek V4.1 Flash | 106 | 106 | 106 | 104 |
| GLM 5.3 Flash | 93 | 91 | 91 | 92 |
| Llama 4 Maverick | 72 | 58 | 61 | 59 |
| Qwen3.8 Flash | 64 | 62 | 64 | 63 |
| GPT-6.2 Sol | 60 | 60 | 60 | 60 |
| Mistral Large 4 | 29 | 29 | 29 | 29 |

Matched questions per dataset: users 242, ledger 208, people 171, orders 112, inventory 66, nested_orders 35, sparse_events 21. Gemini 2.5 Flash (no reasoning step) accounts for most of the gap: 12 questions it got right with TOON and wrong with AUTO, mostly two-condition counts and sums; the misses show no format-specific pattern.

## Token efficiency

### Live test prompts (182 prompts, 7 datasets)

Full prompts as sent to the models. TOON is the reference row; Unicode minus means JDogo is smaller.

```
👥 users  ┊  flat, 100 rows  ┊  26 prompts
   → JDogo AUTO          █████████░░░░░░░░░░░     36,395 tokens   (−25.1% vs TOON)
     TOON                ████████████░░░░░░░░     48,563 tokens
     ├─ JSON             ████████████████████     79,191 tokens   (+63.1%)
     └─ JDogo Standard   ███████████░░░░░░░░░     43,597 tokens   (−10.2%)

🧾 ledger  ┊  flat, 100 rows, code-like IDs  ┊  26 prompts
   → JDogo AUTO          ████████████░░░░░░░░     55,522 tokens   (−3.9% vs TOON)
     TOON                █████████████░░░░░░░     57,758 tokens
     ├─ JSON             ████████████████████     88,880 tokens   (+53.9%)
     └─ JDogo Standard   ████████████░░░░░░░░     55,392 tokens   (−4.1%)

📇 people  ┊  flat, 90 rows, emails  ┊  26 prompts
   → JDogo AUTO          ██████████░░░░░░░░░░     46,365 tokens   (−20.3% vs TOON)
     TOON                ████████████░░░░░░░░     58,183 tokens
     ├─ JSON             ████████████████████     93,465 tokens   (+60.6%)
     └─ JDogo Standard   ███████████░░░░░░░░░     53,737 tokens   (−7.6%)

🛒 orders  ┊  flat, 80 rows, UUID keys, nulls  ┊  26 prompts
   → JDogo AUTO          ██████████████░░░░░░     80,840 tokens   (−3.7% vs TOON)
     TOON                ██████████████░░░░░░     83,986 tokens
     ├─ JSON             ████████████████████    117,006 tokens   (+39.3%)
     └─ JDogo Standard   ███████████████░░░░░     85,468 tokens   (+1.8%)

📦 inventory  ┊  flat, 80 rows  ┊  26 prompts
   → JDogo AUTO          █████████░░░░░░░░░░░     30,403 tokens   (−23.6% vs TOON)
     TOON                ███████████░░░░░░░░░     39,789 tokens
     ├─ JSON             ████████████████████     70,365 tokens   (+76.8%)
     └─ JDogo Standard   ███████████░░░░░░░░░     40,023 tokens   (+0.6%)

🧩 nested_orders  ┊  60 rows, nested objects + item lists  ┊  26 prompts
   → JDogo AUTO          ███████████░░░░░░░░░     74,245 tokens   (−47.0% vs TOON)
     TOON                ████████████████████    139,999 tokens
     ├─ JSON             ████████████████████    137,087 tokens   (−2.1%)
     └─ JDogo Standard   █████████████████░░░    116,859 tokens   (−16.5%)

📈 sparse_events  ┊  100 rows, 16 optional fields, ~30% filled  ┊  26 prompts
   → JDogo AUTO          █████████████░░░░░░░     65,163 tokens   (−36.6% vs TOON)
     TOON                ████████████████████    102,733 tokens
     ├─ JSON             █████████████████░░░     87,783 tokens   (−14.6%)
     └─ JDogo Standard   ███████████░░░░░░░░░     55,569 tokens   (−45.9%)

──────────────────────────────── Total ────────────────────────────────
   → JDogo AUTO          ████████████░░░░░░░░    388,933 tokens   (−26.8% vs TOON)
     TOON                ████████████████░░░░    531,011 tokens
     ├─ JSON             ████████████████████    673,777 tokens   (+26.9%)
     └─ JDogo Standard   █████████████░░░░░░░    450,645 tokens   (−15.1%)
```

### Provider tokenizers (12 models, as billed)

Input tokens reported by each provider for the same 12 prompts per format, so each model's own tokenizer is used.

```
Gemini 2.5 Flash     Google       █████████████░░░░░░░   AUTO 35,101  │  −16.4% vs TOON  │  −35.2% vs JSON
GPT-4o-mini          OpenAI       ███████████░░░░░░░░░   AUTO 24,877  │  −21.3% vs TOON  │  −42.5% vs JSON
Claude Haiku 5.5     Anthropic    ███████████░░░░░░░░░   AUTO 34,972  │  −17.7% vs TOON  │  −47.5% vs JSON
GPT-6.2 Sol          OpenAI       ███████████░░░░░░░░░   AUTO 24,865  │  −21.3% vs TOON  │  −42.5% vs JSON
Gemini 4 Carbon      Google       █████████████░░░░░░░   AUTO 34,445  │  −16.5% vs TOON  │  −35.3% vs JSON
DeepSeek V4.1 Flash  DeepSeek     ████████████░░░░░░░░   AUTO 26,833  │  −19.2% vs TOON  │  −41.2% vs JSON
GLM 5.3 Flash        Z.ai (GLM)   ████████████░░░░░░░░   AUTO 26,701  │  −20.2% vs TOON  │  −40.7% vs JSON
Qwen3.8 Flash        Qwen         █████████████░░░░░░░   AUTO 34,146  │  −16.8% vs TOON  │  −34.8% vs JSON
Mistral Large 4      Mistral AI   ████████████░░░░░░░░   AUTO 25,001  │  −20.5% vs TOON  │  −41.8% vs JSON
Grok 4.5             xAI (Grok)   ███████████░░░░░░░░░   AUTO 28,050  │  −20.9% vs TOON  │  −46.4% vs JSON
Kimi K3.1 Pro        Moonshot AI  ████████████░░░░░░░░   AUTO 25,887  │  −20.7% vs TOON  │  −41.7% vs JSON
Llama 4 Maverick     Meta         ████████████░░░░░░░░   AUTO 25,045  │  −21.0% vs TOON  │  −42.2% vs JSON
```

(Bar = AUTO as a share of JSON for that model.) The saving holds on every tokenizer family tested: OpenAI, Anthropic, Google, Meta, Qwen, Mistral, DeepSeek, GLM, xAI and Moonshot.

### Playground suite (200 cases, 8 groups)

Payload tokens (o200k) per format across all 200 cases; JDogo AUTO includes its instruction line.

```
→ JDogo compact        ██████░░░░░░░░░░░░░░      601,106 tokens   (−28.8% vs TOON)
→ JDogo AUTO           ███████░░░░░░░░░░░░░      729,223 tokens   (−13.6% vs TOON)
  TOON (JToon 2.0.9)   ████████░░░░░░░░░░░░      843,814 tokens
  JSON (minified)      ████████████░░░░░░░░    1,229,794 tokens   (+45.7% vs TOON)
  Avro (base64)        ██████████████░░░░░░    1,404,560 tokens   (+66.5% vs TOON)
  YAML                 ████████████████░░░░    1,593,608 tokens   (+88.9% vs TOON)
  XML                  ██████████████████░░    1,780,492 tokens   (+111.0% vs TOON)
  JSON (pretty)        ████████████████████    2,023,440 tokens   (+139.8% vs TOON)
```

| Group | Cases | JDogo compact | JDogo AUTO | TOON | JSON | YAML | AUTO vs TOON |
|---|---:|---:|---:|---:|---:|---:|---:|
| Tabular | 25 | 249,556 | 301,918 | 355,020 | 556,714 | 711,536 | −15.0% |
| Nested | 25 | 61,066 | 86,816 | 95,127 | 93,476 | 146,217 | −8.7% |
| Irregular | 25 | 6,654 | 9,290 | 13,415 | 13,178 | 18,099 | −30.7% |
| Edge values | 25 | 1,508 | 1,664 | 2,879 | 2,862 | 3,362 | −42.2% |
| Global & Multi-Lingual | 35 | 3,807 | 4,301 | 4,197 | 5,196 | 5,806 | +2.5% |
| AI Agents & Reasoning | 25 | 2,019 | 2,376 | 2,567 | 2,533 | 3,064 | −7.4% |
| Enterprise & Scale | 25 | 275,853 | 322,101 | 369,557 | 555,064 | 704,676 | −12.8% |
| Extreme Delimiters | 15 | 643 | 757 | 1,052 | 771 | 848 | −28.0% |

The playground counts TOON payloads without TOON's own instruction line (about 10 tokens), while JDogo AUTO includes its instruction, so small cases are measured in TOON's favour.

JDogo compact is the playground's default encoder (dictionaries, deltas, hoisted prefixes): smallest, but meant for storage and transport; AUTO is the accuracy-first form for prompts. Avro is binary and is counted as base64 text.

## Lossless round-trip (200 playground cases)

Encode, decode, compare with the input (numbers by value, key order kept). Cases cover tabular, nested, irregular, edge values, multilingual text, agent traces, enterprise scale and extreme delimiters.

```
→ JDogo compact        ████████████████████   200/200
→ JDogo typed          ████████████████████   200/200
→ JDogo AUTO           ████████████████████   200/200
  JSON (minified)      ████████████████████   200/200
  YAML                 ████████████████████   200/200
  Avro (base64)        ████████████████████   197/200
  TOON (JToon 2.0.9)   ███████████████████░   192/200
```

TOON (JToon 2.0.9) changes the data in 8 cases: high-precision decimals and very large exponents (e.g. 1E+308, 6.022E+23) and some deeply nested children. Avro loses precision on 3 decimal cases. JDogo compiled schemas apply to the 108 cases with a stable shape and pass all of them. Before and after are identical here (200/200 → 200/200 for AUTO).

## Speed and throughput

Throughput in MB/s of the equivalent minified-JSON input, so formats are comparable (higher is better). Median of 11 batches after warm-up; Java 17 on an Intel i7-6820HQ. Reference TOON is JavaScript and was timed on Node 16, so it is not a same-runtime comparison.

### 7 live datasets (660 rows)

```
Encode
  JSON (Jackson)           ████████████████████     235.0 MB/s
→ JDogo Standard           ████████████████░░░░     191.5 MB/s
→ JDogo Legible-Keys       ██████░░░░░░░░░░░░░░      66.8 MB/s
  TOON reference (Node)    ██░░░░░░░░░░░░░░░░░░      25.0 MB/s
→ JDogo AUTO               ░░░░░░░░░░░░░░░░░░░░       2.5 MB/s

Decode
→ JDogo AUTO               ████████████████████     176.2 MB/s
→ JDogo Legible-Keys       ████████████████████     176.0 MB/s
→ JDogo Standard           ███████████████████░     171.6 MB/s
  JSON (Jackson)           █████████████████░░░     145.5 MB/s
  TOON reference (Node)    █░░░░░░░░░░░░░░░░░░░       8.2 MB/s
```

AUTO encode includes choosing the format (it tokenizes each candidate), so it is slower than a plain encoder call: about 3–7 ms per dataset. Decoding an AUTO payload is a plain decode.

### 200 playground cases (3.4 MB of JSON in total)

| Format | Encode MB/s before → now | Decode MB/s before → now |
|---|---:|---:|
| JSON (minified) | 121 → 181 | 96 → 125 |
| JDogo compact | 69 → 107 | 68 → 114 |
| JDogo typed | 77 → 125 | 82 → 113 |
| JDogo AUTO | 1 → 2 | 61 → 91 |
| TOON (JToon 2.0.9) | 30 → 49 | 10 → 17 |
| Avro (base64) | 126 → 230 | 89 → 137 |

Formats whose code did not change between the builds (JSON, TOON, Avro) also moved, by up to 41% (Avro), because the second run was faster overall. Read this table as same-run comparisons between formats, not as before/after speed changes. The AUTO encode speed-up shows in both benchmarks (−21% on the live datasets, −33% here), but its exact size is uncertain.

## Cost calculator

`CostEstimator` (jdogo-optimizer) and `jdogo cost` turn a dataset, model prices and traffic into a monthly bill for JSON and for JDogo AUTO, counting tokens with the model's tokenizer and billing the cached instruction+data prefix at the cached rate.

```bash
jdogo cost users.json --model gpt-4o-mini --price-in 0.15 --price-out 0.60 \
  --calls 1000000 --output-tokens 20 --question "What is the sum of id for users with role Analyst?"
```

```
Format      Input tok/call       $/call          $/month
JSON                 3,040     0.000468           468.00
JDOGO_AUTO           1,395     0.000221           221.25
Saving: $246.75/month (52.7% of the bill, 54.1% of input tokens)
```

The share of the bill saved falls when answers are long (output tokens are the same for both formats) and when most calls hit the prompt cache.

## SDK conformance

`conformance_wire_vectors.json` holds payloads written by the Java encoder (hybrid rows, prefix/suffix and constant columns, nested headers, nulls, quoting). The Java test fails if the encoder output changes; the Python and TypeScript SDKs must decode every vector to the same data.

```
→ Java        ████████████████████   5/5 vectors match the encoder and decode
→ Python      ████████████████████   5/5 vectors decode (42 SDK tests pass)
→ TypeScript  ████████████████████   5/5 vectors decode (all SDK suites pass)
```

Writing these vectors exposed that both SDKs ignored suffix columns (`col$S`) and nulls inside affix columns, so they returned wrong values for AUTO payloads; both are fixed.

## Where JDogo does not win

- **Raw accuracy on the 12-model run:** TOON 131/144, JDogo AUTO 127/144, JSON 127/144. TOON's 4 extra answers are on nested and sparse questions, 3 of them AUTO calls that ran out of the 2,000-token budget. Not significant (p = 0.12); in the larger nested run the gap is 2 of 312.
- **Token limit:** AUTO hit the limit 5 times, TOON 1, JSON 2. Reasoning models sometimes re-check row by row after finding the answer; the item-count experiment that targeted this did not help overall and was reverted.
- **Sparse data size:** the hybrid rows that fixed sparse accuracy cost 17% more tokens than the previous CSV form (still 37% fewer than TOON), and sparse encode/decode is about 2× slower than before.
- **Sparse data is still the weakest dataset in the 12-model run:** AUTO 8/12, TOON and JSON 10/12. The larger Mistral run (26/26) shows the hybrid form works, but not yet across every model.
- **Small multilingual tables:** in the playground's Global & Multi-Lingual group (35 tables of 2–5 rows) AUTO is +2.5% against TOON, counting AUTO's instruction but not TOON's. With TOON's 10-token instruction added, AUTO is −5.4%. On such small tables the instruction line is a large share of the prompt; trimming it to the features each payload uses took this group from +8.3% to +2.5%.
- **Weak models stay weak:** GPT-4o-mini (4–6 of 12) and Gemini 2.5 Flash (7–8 of 12) score low with every format.
- **Ledger and orders:** with code-like IDs and UUID keys kept verbatim for accuracy, AUTO is only about 4% smaller than TOON.
- **Sample size:** the 12-model run has 12 questions per model; differences of a few answers are within noise. The large run was cut short by the API key's spending limit and covers nested and sparse data only thinly.
- **Not yet tested on real customer data:** every dataset here is synthetic or hand-built.

## Run configuration and reproduction

<details>
<summary>Show run configuration</summary>

- Models (OpenRouter): Gemini 2.5 Flash, GPT-4o-mini, Claude Haiku 5.5, GPT-6.2 Sol, Gemini 4 Carbon, DeepSeek V4.1 Flash, GLM 5.3 Flash, Qwen3.8 Flash, Mistral Large 4, Grok 4.5, Kimi K3.1 Pro, Llama 4 Maverick.
- max_tokens 2000, temperature default, 1 repeat (nested run: 2 repeats). Every logged call stores the SHA-256 of its prompt; all match the item files.
- Tokenizer o200k (jtokkit 1.1.0). Reference TOON `@toon-format/toon@4.4.0`; the playground uses JToon 2.0.9 (Java).
- Prompt layout for every format: `[instruction]` then `Data:` then the payload then `Question:`.
- Before = commit `05f7ffa`, built in a separate worktree; now = commit `b67c622` plus the uncommitted working tree (small-table instruction, SDK fixes, cost calculator).

| Data | File |
|---|---|
| 12-model live run | `benchmarks/results/live_runs/live_2per_type_all_models.jsonl` |
| 9-model large run (partial) | `benchmarks/results/live_runs/live_large_*.jsonl` |
| SDK wire vectors | `conformance_wire_vectors.json` |
| Nested live run | `benchmarks/results/live_runs/live_nested_counted.jsonl` |
| Mistral sparse / mixed runs | `live_sparse_three_way_mistral.jsonl`, `live_commit_vs_now_mistral.jsonl` |
| 200 playground cases | `benchmarks/results/before_after/playground_200_*.tsv` (harness `Pg200.java`) |
| Throughput | `benchmarks/results/before_after/throughput_*.tsv` (`Bench.java`, `toonbench.mjs`) |
| Live prompt tokens | `benchmarks/results/before_after/live_prompt_tokens.tsv` |
| This report | `python3 benchmarks/results/before_after/make_report.py` |

</details>
