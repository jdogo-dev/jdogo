# Live check: nested and sparse data (2 cheap models, 468 answers)

> Run 2026-11-22 through OpenRouter. 416 API calls, $0.20 reported spend, 0 errors.
> Raw logs: `benchmarks/results/live_runs/critical_ns_gpt-4o-mini.jsonl`, `critical_ns_deepseek-v4.1-flash.jsonl`.
> Items: the 26 `nested_orders` and 26 `sparse_events` questions of `scripts/live_test_items.json`. These two datasets come from seeded random data, so their answers cannot be guessed (20–24 distinct answers per 26 questions). The flat datasets repeat in cycles of 5 ("20" is the answer to 9 of 26 `users` questions), so they were left out.
> Formats: JSON (minified), TOON (reference encoder 4.4.0), JDogo AUTO (what ships), JDogo DENSE (candidate: sparse rows as one table with empty cells), plain CSV (flat data only). One repeat, temperature 0, max_tokens 2000. On nested data, DENSE and AUTO are the same prompt, sent once.

## DeepSeek V4.1 Flash (cheap reasoning model; it actually works through the rows)

| Dataset | Format | Correct | Input tokens | Output tokens | Truncated | $ per 1k correct |
|---|---|---:|---:|---:|---:|---:|
| nested_orders | JSON | 26/26 | 5,682 | 361 | 0 | 0.356 |
| | TOON | 26/26 | 5,649 | 397 | 0 | 0.362 |
| | **JDogo AUTO** | 25/26 | **3,122** | 543 | 1 | **0.275** |
| sparse_events | JSON | 25/26 | 3,626 | 506 | 1 | 0.294 |
| | TOON | 25/26 | 4,101 | 578 | 1 | 0.334 |
| | **JDogo AUTO** | **25/26** | 2,617 | 627 | 1 | **0.266** |
| | JDogo DENSE | 15/26 | 2,371 | 1,017 | 11 | 0.558 |
| | plain CSV | 18/26 | 2,342 | 1,034 | 8 | 0.468 |

Paired against AUTO on the same questions (exact McNemar):
- AUTO vs JSON and vs TOON: no significant difference on either dataset (at most 1 discordant pair).
- **AUTO vs DENSE (sparse): 10–0, p = 0.002. AUTO vs CSV (sparse): 7–0, p = 0.02.**

On sparse data, DENSE and CSV fail every sum, two-condition and null question (CSV gets 3/4 on two-condition): the model runs out of its 2,000-token budget counting commas. AUTO's `name=value` rows avoid that.

## GPT-4o-mini (non-reasoning; answers in 1–4 tokens)

| Dataset | JSON | TOON | JDogo AUTO | DENSE | CSV |
|---|---:|---:|---:|---:|---:|
| nested_orders | 13/26 | 13/26 | 13/26 | (same as AUTO) | — |
| sparse_events | 12/26 | 10/26 | 11/26 | 10/26 | 12/26 |
| $ per 1k correct, nested | 1.586 | 1.619 | **0.861** | | |
| $ per 1k correct, sparse | 1.104 | 1.547 | 0.897 | 0.848 | 0.694 |

Every format gets every lookup right and guesses every count over 60–100 rows (it answers "20", "24", "38" without counting), so accuracy is identical and only the input size differs.

## Decisions

1. **Keep the `@:` hybrid rows for sparse data. Reject DENSE, and never send sparse data as plain CSV.** Two models now agree (Mistral Large 4 earlier: 100% vs 73%; DeepSeek here: 25/26 vs 15/26). On the reasoning model, the 10% input saving of CSV on sparse data costs 27 accuracy points and 76% more per correct answer. (On GPT-4o-mini, CSV is cheaper per correct answer on sparse data, but only because that model guesses the counts whatever the format.)
2. **AUTO is the cheapest per correct answer on both datasets and both models**, and it is as accurate as JSON and TOON. Per correct answer it is 23% cheaper than JSON on nested data and 10% cheaper on sparse data (DeepSeek), and 46% / 19% cheaper (GPT-4o-mini).
3. **Open issue: on nested data the reasoning model writes about 50% more output with AUTO** (543 vs 361 tokens; the sum and two-condition questions show the largest gaps, e.g. `nest_sum_sku1005` 1,628 vs 772). The halved input still wins on cost, but the one truncation (`nest_cnt_3plus_items`, 2,000 tokens) came from this. Fixed in `LIVE_FIX_ROUND.md` (row-guide instruction, −16% output).
4. **Benchmark issue: the flat datasets measure guessing.** Their data repeats in cycles of 5, and non-reasoning models answer counts without counting. Replaced by item set v3 (`LIVE_FIX_ROUND.md`).
