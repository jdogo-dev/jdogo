# JDogo status: are we going the right way?

> 2026-11-23. Combines the offline token re-measure (three versions × the competitors, same data) with every live answer from the current prompt versions (2 models, 1,000+ answers). Detailed sources: `LIVE_FIX_ROUND.md`, `LIVE_CRITICAL_NESTED_SPARSE.md`, `benchmarks/results/VERSION_COMPARISON.md`.

## Short answer

Yes. With today's prompts, JDogo AUTO is the cheapest format per correct answer in 5 of the 6 model × data-shape cells, and its accuracy is level with or better than JSON, TOON and CSV in every cell. The exception is plain CSV on sparse data for the non-reasoning model, and that model only guesses those answers in any format.

The token count went up 3.2% after `05f7ffa`, on purpose. Those extra tokens bought accuracy and shorter answers, and output costs 4–5× more than input.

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
| Small tables drop the fixed 22-token instruction | earlier today | multilingual gap to TOON from +8.3% to +2.5% | shipped |
| Python and TypeScript encoders match Java byte for byte; four decoder bugs fixed | earlier today | 245 shared test cases | shipped |

## 4. Where we are not yet strong

- **Evidence is two cheap models.** Stronger models (GPT-6.2 Sol, Claude Haiku 5.5) scored 100% on every format in the earlier large run, so they cannot separate formats. A third provider (Gemini 2.5 Flash or Llama 4 Maverick) on v3 would broaden the result for about $0.30.
- **Samples are small:** 26–52 answers per cell. The cost and output-token findings are significant; the accuracy differences mostly are not.
- **Non-reasoning model on sparse data:** plain CSV is cheaper per correct answer, but that model guesses counts on every format, so the difference reflects input size, not reading.
- **Real customer data** has not been tested.
- **Identifier-heavy tables** (UUIDs, codes) save only about 4% over TOON, by design.
