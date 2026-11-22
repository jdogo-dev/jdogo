# JDogo 2.1 — Live OpenRouter Multi-Model Empirical Benchmark Report

> **Scientific Classification**: `MEASURED_LIVE`
> Raw per-call log: `benchmarks/results/live_runs/live_20261122T051052Z-86e34e.jsonl` (run ids: 20261122T051052Z-86e34e).
> Accuracy = correct / scored calls. API errors (after retries) are excluded from the denominator and
> counted in *Errors*; empty answers are scored as incorrect and counted in *Empty*. Only the visible
> answer (`message.content`) is scored, never reasoning text. List cost = tokens × list price (cache-free).
> Billed cost includes prompt caching discounts when billed by OpenRouter.

> **Warning**: the smallest cell has only 18 scored calls. The 95% Wilson intervals below are wide;
> do not read differences between formats as significant unless their intervals separate.

## Results per model and format

| Provider | Model | Format | Accuracy | Correct/Scored | 95% CI | Errors | Empty | Mean In | Mean Out | Mean Reasoning | Mean Cached | Median Latency | List cost / 1k calls | List cost / 1k correct | Billed (cache-affected) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Google | **Gemini 2.5 Flash**<br>`google/gemini-2.5-flash` | `JDOGO_AUTO` | = LEGIBLE_KEYS (same prompt) | — | — | — | — | — | — | — | — | — | — | — | — |
| Google | **Gemini 2.5 Flash**<br>`google/gemini-2.5-flash` | `JDOGO_LEGIBLE` | **61%** | 11/18 | 39–80% | 0 | 0 | 2,188 | 3 | 0 | 0 | 434 ms | $0.6631 | $1.0850 | $1.0850 |
| Google | **Gemini 2.5 Flash**<br>`google/gemini-2.5-flash` | `JDOGO_LEGIBLE_KEYS` | **72%** | 13/18 | 49–88% | 0 | 0 | 2,746 | 3 | 0 | 0 | 515 ms | $0.8306 | $1.1501 | $1.1501 |
| Google | **Gemini 2.5 Flash**<br>`google/gemini-2.5-flash` | `JDOGO_STANDARD` | **72%** | 13/18 | 49–88% | 0 | 0 | 3,048 | 3 | 0 | 0 | 448 ms | $0.9213 | $1.2757 | $1.2757 |
| Google | **Gemini 2.5 Flash**<br>`google/gemini-2.5-flash` | `JSON` | **72%** | 13/18 | 49–88% | 0 | 0 | 4,403 | 3 | 0 | 0 | 534 ms | $1.3277 | $1.8383 | $1.8383 |
| Google | **Gemini 2.5 Flash**<br>`google/gemini-2.5-flash` | `TOON` | **67%** | 12/18 | 44–84% | 0 | 0 | 3,141 | 2 | 0 | 0 | 434 ms | $0.9485 | $1.4227 | $1.4227 |
| OpenAI | **GPT-4o-mini**<br>`openai/gpt-4o-mini` | `JDOGO_AUTO` | = LEGIBLE_KEYS (same prompt) | — | — | — | — | — | — | — | — | — | — | — | — |
| OpenAI | **GPT-4o-mini**<br>`openai/gpt-4o-mini` | `JDOGO_LEGIBLE` | **50%** | 9/18 | 29–71% | 0 | 0 | 1,564 | 3 | 0 | 0 | 740 ms | $0.2366 | $0.4732 | $0.4732 |
| OpenAI | **GPT-4o-mini**<br>`openai/gpt-4o-mini` | `JDOGO_LEGIBLE_KEYS` | **61%** | 11/18 | 39–80% | 0 | 0 | 1,915 | 2 | 0 | 0 | 738 ms | $0.2883 | $0.4717 | $0.4717 |
| OpenAI | **GPT-4o-mini**<br>`openai/gpt-4o-mini` | `JDOGO_STANDARD` | **44%** | 8/18 | 25–66% | 0 | 0 | 2,181 | 2 | 0 | 0 | 800 ms | $0.3281 | $0.7383 | $0.7383 |
| OpenAI | **GPT-4o-mini**<br>`openai/gpt-4o-mini` | `JSON` | **56%** | 10/18 | 34–75% | 0 | 0 | 3,490 | 2 | 0 | 0 | 739 ms | $0.5246 | $0.9442 | $0.9442 |
| OpenAI | **GPT-4o-mini**<br>`openai/gpt-4o-mini` | `TOON` | **50%** | 9/18 | 29–71% | 0 | 0 | 2,313 | 2 | 0 | 0 | 806 ms | $0.3479 | $0.6959 | $0.6959 |
| Mistral AI | **Mistral Large 4**<br>`mistralai/mistral-large-4-0` | `JDOGO_AUTO` | = LEGIBLE_KEYS (same prompt) | — | — | — | — | — | — | — | — | — | — | — | — |
| Mistral AI | **Mistral Large 4**<br>`mistralai/mistral-large-4-0` | `JDOGO_LEGIBLE` | **50%** | 9/18 | 29–71% | 0 | 8 | 1,595 | 1,468 | 1,465 | 0 | 3092 ms | $4.1986 | $8.3972 | $8.7274 |
| Mistral AI | **Mistral Large 4**<br>`mistralai/mistral-large-4-0` | `JDOGO_LEGIBLE_KEYS` | **50%** | 9/18 | 29–71% | 0 | 9 | 1,946 | 1,357 | 1,354 | 0 | 3093 ms | $4.2111 | $8.4222 | $8.8103 |
| Mistral AI | **Mistral Large 4**<br>`mistralai/mistral-large-4-0` | `JDOGO_STANDARD` | **67%** | 12/18 | 44–84% | 0 | 6 | 2,160 | 1,119 | 1,115 | 0 | 3093 ms | $3.8612 | $5.7919 | $6.0255 |
| Mistral AI | **Mistral Large 4**<br>`mistralai/mistral-large-4-0` | `JSON` | **89%** | 16/18 | 67–97% | 0 | 2 | 3,470 | 781 | 777 | 0 | 3082 ms | $4.0695 | $4.5782 | $4.7510 |
| Mistral AI | **Mistral Large 4**<br>`mistralai/mistral-large-4-0` | `TOON` | **83%** | 15/18 | 61–94% | 0 | 3 | 2,289 | 845 | 841 | 0 | 3053 ms | $3.3770 | $4.0524 | $4.2046 |

## Paired Format Comparisons vs TOON (Exact McNemar Test)

> Evaluated across matched `(case, repeat)` pairs where both formats received scored responses.
> **b**: Format correct, TOON incorrect. **c**: Format incorrect, TOON correct.
> **Diff**: Accuracy(Format) - Accuracy(TOON) with 95% paired Wald CI.
> **p-value**: Exact two-sided binomial McNemar test ($H_0$: equal accuracy).

| Model | Comparison | Matched Pairs ($n$) | Format Acc | TOON Acc | Diff ($\hat{d}$) | 95% CI for Diff | Discordant ($b$ / $c$) | Exact McNemar $p$ | Significant? |
|---|---|---|---|---|---|---|---|---|---|
| `google/gemini-2.5-flash` | `JDOGO_LEGIBLE` vs `TOON` | 18 | 61.1% | 66.7% | -5.6% | [-24.2%, +13.1%] | b=1, c=2 | 1.0000 | No ($p \ge 0.05$) |
| `google/gemini-2.5-flash` | `JDOGO_LEGIBLE_KEYS` vs `TOON` | 18 | 72.2% | 66.7% | +5.6% | [-13.1%, +24.2%] | b=2, c=1 | 1.0000 | No ($p \ge 0.05$) |
| `openai/gpt-4o-mini` | `JDOGO_LEGIBLE` vs `TOON` | 18 | 50.0% | 50.0% | +0.0% | [-26.7%, +26.7%] | b=3, c=3 | 1.0000 | No ($p \ge 0.05$) |
| `openai/gpt-4o-mini` | `JDOGO_LEGIBLE_KEYS` vs `TOON` | 18 | 61.1% | 50.0% | +11.1% | [-3.4%, +25.6%] | b=2, c=0 | 0.5000 | No ($p \ge 0.05$) |
| `mistralai/mistral-large-4-0` | `JDOGO_LEGIBLE` vs `TOON` | 18 | 50.0% | 83.3% | -33.3% | [-55.1%, -11.6%] | b=0, c=6 | 0.0312 | **Yes** ($p < 0.05$) |
| `mistralai/mistral-large-4-0` | `JDOGO_LEGIBLE_KEYS` vs `TOON` | 18 | 50.0% | 83.3% | -33.3% | [-55.1%, -11.6%] | b=0, c=6 | 0.0312 | **Yes** ($p < 0.05$) |

## Incorrect and empty answers

| Model | Format | Case | Rep | Expected | Got (content) | Finish | Out tk |
|---|---|---|---|---|---|---|---|
| `google/gemini-2.5-flash` | `JDOGO_LEGIBLE` | ledger_rev_11 | 1 | TX_100011 | 100011 | stop | 6 |
| `google/gemini-2.5-flash` | `JSON` | orders_cnt_cancelled | 1 | 20 | 19 | stop | 2 |
| `google/gemini-2.5-flash` | `TOON` | orders_cnt_cancelled | 1 | 20 | 16 | stop | 2 |
| `google/gemini-2.5-flash` | `JSON` | people_cnt_berlin | 1 | 15 | 12 | stop | 2 |
| `google/gemini-2.5-flash` | `JDOGO_LEGIBLE` | people_cnt_berlin | 1 | 15 | 16 | stop | 2 |
| `google/gemini-2.5-flash` | `JDOGO_STANDARD` | people_cnt_berlin | 1 | 15 | 16 | stop | 2 |
| `google/gemini-2.5-flash` | `JSON` | inv_sum_qty_electronics | 1 | 2300 | 2270 | stop | 4 |
| `google/gemini-2.5-flash` | `JDOGO_LEGIBLE_KEYS` | inv_sum_qty_electronics | 1 | 2300 | 2860 | stop | 4 |
| `google/gemini-2.5-flash` | `JDOGO_STANDARD` | inv_sum_qty_electronics | 1 | 2300 | 2200 | stop | 4 |
| `google/gemini-2.5-flash` | `TOON` | inv_sum_qty_electronics | 1 | 2300 | 2000 | stop | 4 |
| `google/gemini-2.5-flash` | `JDOGO_LEGIBLE` | inv_sum_qty_electronics | 1 | 2300 | 2870 | stop | 4 |
| `google/gemini-2.5-flash` | `JDOGO_LEGIBLE_KEYS` | ledger_sum_audited | 1 | 103010.00 | 133507.5 | stop | 8 |
| `google/gemini-2.5-flash` | `TOON` | ledger_sum_audited | 1 | 103010.00 | 277030 | stop | 6 |
| `google/gemini-2.5-flash` | `JDOGO_LEGIBLE` | ledger_sum_audited | 1 | 103010.00 | 100000.5 | stop | 8 |
| `google/gemini-2.5-flash` | `JDOGO_STANDARD` | ledger_sum_audited | 1 | 103010.00 | 138075.0 | stop | 8 |
| `google/gemini-2.5-flash` | `TOON` | orders_sum_cancelled | 1 | 4000.00 | 3000 | stop | 4 |
| `google/gemini-2.5-flash` | `JSON` | orders_sum_cancelled | 1 | 4000.00 | 3000.0 | stop | 6 |
| `google/gemini-2.5-flash` | `JDOGO_LEGIBLE` | orders_sum_cancelled | 1 | 4000.00 | 5400.0 | stop | 6 |
| `google/gemini-2.5-flash` | `TOON` | users_two_engineering_developer | 1 | 20 | 50 | stop | 2 |
| `google/gemini-2.5-flash` | `JDOGO_LEGIBLE` | users_two_engineering_developer | 1 | 20 | 50 | stop | 2 |
| `google/gemini-2.5-flash` | `JDOGO_STANDARD` | users_two_engineering_developer | 1 | 20 | 50 | stop | 2 |
| `google/gemini-2.5-flash` | `JDOGO_STANDARD` | inv_two_electronics | 1 | 6 | 8 | stop | 1 |
| `google/gemini-2.5-flash` | `JSON` | inv_two_electronics | 1 | 6 | 7 | stop | 1 |
| `google/gemini-2.5-flash` | `JDOGO_LEGIBLE_KEYS` | inv_two_electronics | 1 | 6 | 8 | stop | 1 |
| `google/gemini-2.5-flash` | `TOON` | inv_two_electronics | 1 | 6 | 8 | stop | 1 |
| `google/gemini-2.5-flash` | `JDOGO_LEGIBLE` | inv_two_electronics | 1 | 6 | 8 | stop | 1 |
| `openai/gpt-4o-mini` | `JDOGO_LEGIBLE` | orders_pt_21 | 1 | DELIVERED | The status value is not found in the provided data for the order_id 550e8400-e29b-41d4-a716-446655440021. | stop | 34 |
| `openai/gpt-4o-mini` | `JDOGO_LEGIBLE` | ledger_rev_11 | 1 | TX_100011 | 100011 | stop | 2 |
| `openai/gpt-4o-mini` | `JDOGO_LEGIBLE_KEYS` | orders_cnt_cancelled | 1 | 20 | 10 | stop | 1 |
| `openai/gpt-4o-mini` | `TOON` | orders_cnt_cancelled | 1 | 20 | 15 | stop | 1 |
| `openai/gpt-4o-mini` | `JSON` | orders_cnt_cancelled | 1 | 20 | 15 | stop | 1 |
| `openai/gpt-4o-mini` | `JSON` | users_cnt_engineering | 1 | 20 | 10 | stop | 1 |
| `openai/gpt-4o-mini` | `JDOGO_STANDARD` | users_cnt_engineering | 1 | 20 | 10 | stop | 1 |
| `openai/gpt-4o-mini` | `JDOGO_STANDARD` | people_cnt_berlin | 1 | 15 | 12 | stop | 1 |
| `openai/gpt-4o-mini` | `JDOGO_LEGIBLE` | people_cnt_berlin | 1 | 15 | 10 | stop | 1 |
| `openai/gpt-4o-mini` | `TOON` | people_cnt_berlin | 1 | 15 | 8 | stop | 1 |
| `openai/gpt-4o-mini` | `JDOGO_STANDARD` | inv_sum_qty_electronics | 1 | 2300 | 1450 | stop | 2 |
| `openai/gpt-4o-mini` | `JDOGO_LEGIBLE_KEYS` | inv_sum_qty_electronics | 1 | 2300 | 1390 | stop | 2 |
| `openai/gpt-4o-mini` | `JSON` | inv_sum_qty_electronics | 1 | 2300 | 1390 | stop | 2 |
| `openai/gpt-4o-mini` | `JDOGO_LEGIBLE` | inv_sum_qty_electronics | 1 | 2300 | 1150 | stop | 2 |
| `openai/gpt-4o-mini` | `TOON` | inv_sum_qty_electronics | 1 | 2300 | 1260 | stop | 2 |
| `openai/gpt-4o-mini` | `JSON` | ledger_sum_audited | 1 | 103010.00 | 26500.0 | stop | 4 |
| `openai/gpt-4o-mini` | `JDOGO_LEGIBLE` | ledger_sum_audited | 1 | 103010.00 | 49500.0 | stop | 4 |
| `openai/gpt-4o-mini` | `JDOGO_STANDARD` | ledger_sum_audited | 1 | 103010.00 | 49500.0 | stop | 4 |
| `openai/gpt-4o-mini` | `TOON` | ledger_sum_audited | 1 | 103010.00 | 49500.0 | stop | 4 |
| `openai/gpt-4o-mini` | `JDOGO_LEGIBLE_KEYS` | ledger_sum_audited | 1 | 103010.00 | 24700.0 | stop | 4 |
| `openai/gpt-4o-mini` | `JDOGO_LEGIBLE_KEYS` | orders_sum_cancelled | 1 | 4000.00 | 1125.0 | stop | 4 |
| `openai/gpt-4o-mini` | `JDOGO_LEGIBLE` | orders_sum_cancelled | 1 | 4000.00 | 1875.0 | stop | 4 |
| `openai/gpt-4o-mini` | `TOON` | orders_sum_cancelled | 1 | 4000.00 | 1125.0 | stop | 4 |
| `openai/gpt-4o-mini` | `JSON` | orders_sum_cancelled | 1 | 4000.00 | 1875.0 | stop | 4 |
| `openai/gpt-4o-mini` | `TOON` | users_two_engineering_developer | 1 | 20 | 10 | stop | 1 |
| `openai/gpt-4o-mini` | `JDOGO_STANDARD` | users_two_engineering_developer | 1 | 20 | 15 | stop | 1 |
| `openai/gpt-4o-mini` | `JSON` | users_two_engineering_developer | 1 | 20 | 6 | stop | 1 |
| `openai/gpt-4o-mini` | `TOON` | people_two_london_mgr | 1 | 2 | 3 | stop | 1 |
| `openai/gpt-4o-mini` | `JSON` | people_two_london_mgr | 1 | 2 | 4 | stop | 1 |
| `openai/gpt-4o-mini` | `JDOGO_STANDARD` | people_two_london_mgr | 1 | 2 | 3 | stop | 1 |
| `openai/gpt-4o-mini` | `JDOGO_LEGIBLE_KEYS` | inv_two_electronics | 1 | 6 | 8 | stop | 1 |
| `openai/gpt-4o-mini` | `JDOGO_LEGIBLE` | inv_two_electronics | 1 | 6 | 8 | stop | 1 |
| `openai/gpt-4o-mini` | `TOON` | inv_two_electronics | 1 | 6 | 10 | stop | 1 |
| `openai/gpt-4o-mini` | `JDOGO_STANDARD` | inv_two_electronics | 1 | 6 | 10 | stop | 1 |
| `openai/gpt-4o-mini` | `JDOGO_LEGIBLE` | ledger_null_amount | 1 | 0 | 6 | stop | 1 |
| `openai/gpt-4o-mini` | `JDOGO_STANDARD` | orders_not_null_notes | 1 | 60 | 34 | stop | 1 |
| `openai/gpt-4o-mini` | `JDOGO_LEGIBLE` | orders_not_null_notes | 1 | 60 | 34 | stop | 1 |
| `openai/gpt-4o-mini` | `TOON` | orders_not_null_notes | 1 | 60 | 34 | stop | 1 |
| `openai/gpt-4o-mini` | `JSON` | orders_not_null_notes | 1 | 60 | 45 | stop | 1 |
| `mistralai/mistral-large-4-0` | `JDOGO_LEGIBLE` | ledger_rev_11 | 1 | TX_100011 | 100011 | stop | 286 |
| `mistralai/mistral-large-4-0` | `JDOGO_LEGIBLE_KEYS` | orders_cnt_cancelled | 1 | 20 | *(empty)* | length | 2,000 |
| `mistralai/mistral-large-4-0` | `TOON` | orders_cnt_cancelled | 1 | 20 | *(empty)* | length | 2,000 |
| `mistralai/mistral-large-4-0` | `JDOGO_LEGIBLE` | orders_cnt_cancelled | 1 | 20 | *(empty)* | length | 2,000 |
| `mistralai/mistral-large-4-0` | `JDOGO_STANDARD` | people_cnt_berlin | 1 | 15 | *(empty)* | length | 2,000 |
| `mistralai/mistral-large-4-0` | `JDOGO_LEGIBLE_KEYS` | people_cnt_berlin | 1 | 15 | *(empty)* | length | 2,000 |
| `mistralai/mistral-large-4-0` | `JDOGO_LEGIBLE` | inv_sum_qty_electronics | 1 | 2300 | *(empty)* | length | 2,000 |
| `mistralai/mistral-large-4-0` | `JDOGO_LEGIBLE` | ledger_sum_audited | 1 | 103010.00 | *(empty)* | length | 2,000 |
| `mistralai/mistral-large-4-0` | `JDOGO_LEGIBLE_KEYS` | ledger_sum_audited | 1 | 103010.00 | *(empty)* | length | 2,000 |
| `mistralai/mistral-large-4-0` | `JSON` | orders_sum_cancelled | 1 | 4000.00 | *(empty)* | length | 2,000 |
| `mistralai/mistral-large-4-0` | `TOON` | orders_sum_cancelled | 1 | 4000.00 | *(empty)* | length | 2,000 |
| `mistralai/mistral-large-4-0` | `JDOGO_LEGIBLE` | orders_sum_cancelled | 1 | 4000.00 | *(empty)* | length | 2,000 |
| `mistralai/mistral-large-4-0` | `JDOGO_LEGIBLE_KEYS` | orders_sum_cancelled | 1 | 4000.00 | *(empty)* | length | 2,000 |
| `mistralai/mistral-large-4-0` | `JDOGO_LEGIBLE` | people_two_london_mgr | 1 | 2 | *(empty)* | length | 2,000 |
| `mistralai/mistral-large-4-0` | `JDOGO_STANDARD` | inv_two_electronics | 1 | 6 | *(empty)* | length | 2,000 |
| `mistralai/mistral-large-4-0` | `JDOGO_LEGIBLE_KEYS` | inv_two_electronics | 1 | 6 | *(empty)* | length | 2,000 |
| `mistralai/mistral-large-4-0` | `JDOGO_LEGIBLE_KEYS` | ledger_null_amount | 1 | 0 | *(empty)* | length | 2,000 |
| `mistralai/mistral-large-4-0` | `JDOGO_STANDARD` | ledger_null_amount | 1 | 0 | *(empty)* | length | 2,000 |
| `mistralai/mistral-large-4-0` | `JDOGO_LEGIBLE_KEYS` | orders_not_null_notes | 1 | 60 | *(empty)* | length | 2,000 |
| `mistralai/mistral-large-4-0` | `JDOGO_LEGIBLE` | orders_not_null_notes | 1 | 60 | *(empty)* | length | 2,000 |
| `mistralai/mistral-large-4-0` | `JSON` | orders_not_null_notes | 1 | 60 | *(empty)* | length | 2,000 |
| `mistralai/mistral-large-4-0` | `TOON` | orders_not_null_notes | 1 | 60 | *(empty)* | length | 2,000 |
| `mistralai/mistral-large-4-0` | `JDOGO_LEGIBLE` | users_null_department | 1 | 0 | *(empty)* | length | 2,000 |

## API errors (excluded from accuracy)

None.
