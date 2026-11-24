# JDogo status: are we going the right way?

> 2026-11-24. Combines the latest live held-out evaluations, strict rescoring (`correct_v2`), and cross-language parity verifications across 7 models. All accuracy counts reflect correct answers out of 74 without grounding under the sentence-tolerant strict scorer.

## Short answer

**Yes.** JDogo is level with JSON and TOON on accuracy and stays cheapest:
- **Accuracy Parity**: Across all direct models on held-out and pooled runs, JDogo matches JSON and TOON. The one prior gap—Gemini 2.5 Flash counting degradation—was resolved by the row-count label ("Data (60 rows):") and confirmed to hold on fresh held-out data.
- **Cost Lead is Stable**: 20–45% cheaper per correct answer than TOON and JSON across every tested model.
- **Evidence Integrity**: Progress is firmly in the evidence—held-out datasets with fresh seeds, sentence-tolerant strict scoring rejecting lenient false positives, exact McNemar tests with two-family Holm multi-hypothesis corrections, and 100% byte-for-byte cross-language prompt parity (Java, Python, TypeScript).

---

## Current Benchmark Results (Strict Scorer `correct_v2`, 74 Questions, Plain Mode)

Numbers are correct answers out of 74, without grounding, scored with the sentence-tolerant strict scorer (`correct_v2`):

| Model | Run | JDogo | JSON | TOON | JDogo $ / JSON $ / TOON $ (per 1k correct) |
|---|---|---|---|---|---|
| **Gemini 2.5 Flash** | old, before the row label | 47 | 52 | 52 | $1.18 / $1.68 / $1.52 |
| | after the row label | 52 | 51 | 51 | $1.07 / $1.72 / $1.55 |
| | new held-out data | 48 | 48 | 46 | $1.20 / $1.88 / $1.62 |
| **GPT-4o-mini** | held-out | 45 | 44 | 44 | $0.45 / $0.83 / $0.65 |
| **DeepSeek V3** | held-out | 50 | 50 | 52 | $0.77 / $1.37 / $1.08 |
| **DeepSeek V4.1 Flash** | held-out | 74 | 73 | 73 | $0.16 / $0.24 / $0.22 |

### Pooled Paired Statistics (Direct Models)
- **Against TOON**: **58–60**, a strict statistical tie.
- **Against JSON**: **74–53** in JDogo's favour ($p = 0.08$, non-significant trend).
- **Reasoning Model (V4.1 Flash)**: Every format scores 97–100% (JDogo 74, JSON 73, TOON 73), within statistical parity ($p_{holm} = 1.0000$).

### Grounding Evaluation & Error Analysis
- **Gemini 2.5 Flash**: Grounding lifted accuracy significantly across all formats (JDogo 48 → 63, JSON 48 → 63, TOON 46 → 64; $p_{holm} < 0.01$).
- **Other Models**: Grounding produced no statistically significant benefit on GPT-4o-mini ($p_{holm} = 1.0$), DeepSeek V3 ($p_{holm} = 0.7188$), or DeepSeek V4.1 Flash ($p_{holm} = 1.0$). On V4.1 Flash, it added ~33% unnecessary cost.
- **Four-Model Decision Rule**: Grounding won after Holm correction on only 1 of 4 models (Gemini). Per pre-registered protocol, **grounding remains opt-in (`grounded=False` by default)**.
- **DeepSeek V3 Error Analysis**: Grounded ID lists were evaluated at row level against ground-truth IDs:
  - No encoder-specific cause was found (zero errors on affix or constant columns, and nested misses were dominated by long-list truncation).
  - JDogo's grounded ID lists on DeepSeek V3 were weaker (16/36 exact, against 23/36 for TOON and 22/36 for JSON), though the overall format difference is non-significant after Holm adjustment ($p_{holm} = 0.4043$).

### Roadmap Priorities
The full enhancement plan is in [`docs/ENHANCEMENT_REVIEW.md`](docs/ENHANCEMENT_REVIEW.md):
1. **Compute Aggregates Locally (SDK "Compute Mode")**: Direct models get only 23–44% of 60-row counts exactly right. The model writes a filter expression, and the SDK evaluates it on the original data.
2. **Question-Aware Column Projection (`project=True`)**: Drops unneeded columns (held-out flat questions use only 2.5 of 5.7 columns), cutting payload tokens by ~48% with a safe fallback.
3. **Batched Queries**: Amortizes input data across 5–10 questions per LLM call.
4. **Scale Testing (Scenario S11)**: Benchmark 500 and 2,000 rows.
5. **Nested Item Sums**: Address nested-sum formatting via child rows / one-item-per-line.
6. **Real-World Payloads**: Test real-world APIs, 60-column wide tables, and multilingual text.

---

# History: Pre-Held-Out Benchmark Development

## 1. Input tokens: versions and competitors (offline, o200k, identical data)

Benchmark set v2 (182 prompts, 7 datasets):

| | Tokens | vs JSON | vs TOON |
|---|---:|---:|---:|
| JSON | 673,777 | — | +27% |
| TOON (reference 4.4.0) | 531,011 | −21% | — |
| JDogo `05f7ffa` | 376,883 | −44% | −29% |
| JDogo `b67c622` | 388,933 | −42% | −27% |
| **JDogo now** | **389,079** | **−42%** | **−27%** |

Against plain CSV (CSV exists only for the flat and sparse datasets):

| Data | CSV | JDogo now | JDogo vs CSV |
|---|---:|---:|---:|
| 5 flat datasets | 267,583 | 249,905 | −6.6% |
| sparse_events | 55,023 | 65,163 | +18% (on purpose, see section 2) |
| Markdown, flat | 293,271 | 249,905 | −15% |

On nested data (no CSV form exists), JDogo uses 74,011 tokens against JSON 137,087 (−46%) and TOON 139,999 (−47%).

Benchmark set v3 (74 prompts, questions that cannot be guessed):
- JDogo now: 127,833 tokens, against JSON 234,817 (−46%) and TOON 202,289 (−37%).
- 200 playground shapes: 729,305 tokens, 200/200 round-trip, for all three versions. Every prompt in both sets also round-trips.

What changed since `b67c622`: 146 more tokens across 182 prompts, from the clearer instructions. The 200 playground cases lost 229 tokens.

## 2. Live accuracy and cost (current prompts)

$ per 1k correct = list-price cost ÷ correct answers × 1,000; lower is better. "in" and "out" are mean tokens per call.

DeepSeek V4.1 Flash (cheap, reasons through the rows):

| Data | JSON | TOON | CSV | **JDogo AUTO** |
|---|---|---|---|---|
| flat (v3, 48 q) | 48/48 · in 2,196 · out 241 · $0.158 | 48/48 · 1,435 · 306 · $0.133 | 48/48 · 1,361 · 297 · $0.128 | **48/48 · 1,244 · 285 · $0.119** |
| nested (26 q × 2) | 52/52 · 5,681 · 353 · $0.355 | 26/26 · 5,648 · 397 · $0.362 | — | **51/52 · 3,112 · 413 · $0.243** |
| sparse (26 q) | 25/26 · 3,625 · 505 · $0.294 | 25/26 · 4,100 · 578 · $0.334 | 18/26 · 2,341 · 1,033 · $0.468 | **25/26 · 2,616 · 627 · $0.266** |

GPT-4o-mini (cheap, answers directly in 1–4 tokens):

| Data | JSON | TOON | CSV | **JDogo AUTO** |
|---|---|---|---|---|
| flat (v3, 48 q) | 27/48 · $0.547 | 31/48 · $0.305 | 33/48 · $0.266 | **33/48 · $0.248** |
| nested (26 q) | 13/26 · $1.586 | 13/26 · $1.619 | — | **13/26 · $0.858** |
| sparse (26 q) | 12/26 · $1.104 | 10/26 · $1.547 | **12/26 · $0.694** | 11/26 · $0.897 |

Cost per correct answer, JDogo AUTO against each competitor:

| | vs JSON | vs TOON | vs CSV |
|---|---:|---:|---:|
| DeepSeek, flat | −25% | −11% | −7% |
| DeepSeek, nested | −32% | −33% | — |
| DeepSeek, sparse | −10% | −20% | −43% |
| GPT-4o-mini, flat | −55% | −19% | −7% |
| GPT-4o-mini, nested | −46% | −47% | — |
| GPT-4o-mini, sparse | −19% | −42% | +29% |

Statistics on the paired differences:
- No accuracy difference against JSON or TOON is significant in any cell.
- The clear accuracy wins are JDogo over CSV on sparse data for DeepSeek (7–0, p = 0.02) and JDogo over JSON on `users3` for GPT-4o-mini (5–0, p = 0.06).

## 2b. Third provider: Gemini 2.5 Flash (v3, 74 questions, one repeat, $0.09)

Gemini on OpenRouter answers directly (2–4 output tokens), like GPT-4o-mini.

| Data | JSON | TOON | CSV | JDogo AUTO |
|---|---|---|---|---|
| flat (48 q) | 34/48 · $1.073 | 34/48 · **$0.745** | 31/48 · $0.782 | 30/48 · $0.763 |
| nested (26 q) | 18/26 · $2.838 | 18/26 · $2.978 | — | 17/26 · **$1.907** |
| all (74 q) | 52/74 · $1.684 | 52/74 · $1.518 | — | 47/74 · **$1.177** |

Dollar figures are per 1k correct answers.

- **Paired accuracy:** AUTO vs JSON 2–7 (p = 0.18); AUTO vs TOON 3–8 (p = 0.23); AUTO vs CSV 1–2.
- **Every AUTO-only miss is a count answered too high**, by 1 or 2 (e.g. 20 for 19, 5 for 4, 15 for 13). All table formats lean the same way on this model, but JDogo most.

| Format | Count answers too high | Too low | Exact |
|---|---:|---:|---:|
| JSON | 12 | 8 | 13 |
| TOON | 16 | 4 | 13 |
| CSV | 16 | 1 | 7 |
| JDogo AUTO | 19 | 5 | 9 |

A likely cause is the model counting the header line as a row. TOON declares the length (`[60]{…}`) and JSON has no header line. This is a hypothesis, not yet tested. A row-count marker was tried once before (on flat tables with other models) and made accuracy worse, so any fix must be tested on Gemini first.

## 2c. Fix for counting: the row count in the data label (live, $0.20)

Gemini's 33 counting questions (flat and nested), each asked twice, in five prompts. Two fixes were tried:
- **Clarify:** a clearer instruction, "a header line … then exactly 60 data rows; the header is not a row".
- **Label:** the data label carries the row count, "Data (60 rows):" instead of "Data:".

| Gemini 2.5 Flash | Exact | Too high | Too low | Mean error | Mean input |
|---|---:|---:|---:|---:|---:|
| JSON | 23/66 | 25 | 18 | +0.33 | 3,601 |
| TOON | 22/66 | 34 | 10 | +0.88 | 3,126 |
| JDogo AUTO (before) | 20/66 | 38 | 8 | +1.00 | 2,248 |
| Clarify | 20/66 | 42 | 4 | +1.38 | 2,258 |
| **Label (now AUTO)** | **29/66** | 30 | 7 | +0.82 | 2,252 |

- **Label vs the previous AUTO:** 9–0 on paired questions, p = 0.004.
- **Label vs JSON:** 14–8. **Label vs TOON:** 17–10. Neither is significant, but both now lean toward JDogo.
- **Clarify:** no gain, so it was dropped.

Check on the other models, same 33 questions × 2, previous AUTO vs label:

| Model | Exact, before | Exact, with label | Paired | Mean output tokens |
|---|---:|---:|---|---|
| DeepSeek V4.1 Flash | 64/66 | 64/66 | 0–0 | 637 → 584 (−8%) |
| GPT-4o-mini | 17/66 | 15/66 | 2–4, p = 0.69 | — |

The label costs about 4 input tokens per prompt. It is now in `OptimizationResult.formatPrompt` (`layoutCounted`), in the Python `format_prompt` and the TypeScript `formatPrompt`, and in `CostEstimator`'s token count. Payloads that are not row tables (JSON fallback, plain CSV, single objects) keep "Data:". Logs: `benchmarks/results/live_runs/v3_countfix_*.jsonl`.

## 3. Each change, and whether live data backs it

| Change | When | Live result | Verdict |
|---|---|---|---|
| Sparse lists as `name=value` rows instead of a table of empty cells | `b67c622` | Mistral 100% vs 73%; DeepSeek 25/26 vs 15/26 (p = 0.002) | right |
| Values the question quotes kept whole | `b67c622` | fewer wrong-column lookups (earlier runs) | right |
| Dense table for sparse data | tested today | DeepSeek 15/26 | rejected |
| Plain CSV without an instruction | tested today | +41% output on the reasoning model | kept off |
| Row-order instruction for nested data | today | −16% output, p = 0.002 | shipped |
| Named prefix/suffix columns in the instruction | today | −32% output, p = 0.001 | shipped |
| Named constant columns | tested today | +11% output, p = 0.19 | rejected |
| Row count in the data label ("Data (60 rows):") | today | Gemini counting 20/66 → 29/66, p = 0.004; no regression on DeepSeek or GPT-4o-mini | shipped |
| "The header is not a row" instruction | tested today | no gain on Gemini | rejected |
| Small tables drop the fixed 22-token instruction | earlier today | multilingual gap to TOON from +8.3% to +2.5% | shipped |
| Python and TypeScript encoders match Java byte for byte; four decoder bugs fixed | earlier today | 245 shared test cases | shipped |

## 4. Where we are not yet strong

- **Counting on Gemini 2.5 Flash** was the one place a competitor looked ahead on accuracy. It is fixed by the row-count label (section 2c). A full Gemini rerun of all 74 v3 questions with the new prompts would confirm the overall accuracy (about $0.10).
- **Evidence is three cheap models.** Stronger models (GPT-6.2 Sol, Claude Haiku 5.5) scored 100% on every format in the earlier large run, so they cannot separate formats.
- **Samples are small:** 26–52 answers per cell. The cost and output-token findings are significant; the accuracy differences mostly are not.
- **Non-reasoning model on sparse data:** plain CSV is cheaper per correct answer, but that model guesses counts on every format, so the difference reflects input size, not reading.
- **Real customer data** has not been tested.
- **Identifier-heavy tables** (UUIDs, codes) save only about 4% over TOON, by design.
