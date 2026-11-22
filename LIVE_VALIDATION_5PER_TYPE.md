# JDogo 2.1 — Live OpenRouter Multi-Model Empirical Benchmark Report

> **Scientific Classification**: `MEASURED_LIVE`
> Raw per-call log: `benchmarks/results/live_runs/live_validation_5per_type.jsonl` (run ids: 20261122T063911Z-40c12a).
> Accuracy = correct / scored calls. API errors (after retries) are excluded from the denominator and
> counted in *Errors*; empty answers are scored as incorrect and counted in *Empty*. Only the visible
> answer (`message.content`) is scored, never reasoning text. List cost = tokens × list price (cache-free).
> Billed cost includes prompt caching discounts when billed by OpenRouter.

## Results per model and format

| Provider | Model | Format | Accuracy | Correct/Scored | 95% CI | Errors | Empty | Truncated | Mean In | Mean Out | Mean Reasoning | Mean Cached | Median Latency | List cost / 1k calls | List cost / 1k correct | Billed (cache-affected) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Google | **Gemini 2.5 Flash**<br>`google/gemini-2.5-flash` | `JDOGO_AUTO` | = LEGIBLE_KEYS (same prompt) | — | — | — | — | — | — | — | — | — | — | — | — | — |
| Google | **Gemini 2.5 Flash**<br>`google/gemini-2.5-flash` | `JDOGO_LEGIBLE` | **53%** | 16/30 | 36–70% | 0 | 0 | 0 | 3,036 | 2 | 0 | 1,872 | 432 ms | $0.9168 | $1.7189 | $0.7710 |
| Google | **Gemini 2.5 Flash**<br>`google/gemini-2.5-flash` | `JDOGO_LEGIBLE_KEYS` | **67%** | 20/30 | 49–81% | 0 | 0 | 0 | 3,084 | 3 | 0 | 1,771 | 432 ms | $0.9319 | $1.3978 | $0.6807 |
| Google | **Gemini 2.5 Flash**<br>`google/gemini-2.5-flash` | `JDOGO_STANDARD` | **63%** | 19/30 | 46–78% | 0 | 0 | 0 | 3,581 | 3 | 0 | 2,180 | 446 ms | $1.0810 | $1.7068 | $0.7776 |
| Google | **Gemini 2.5 Flash**<br>`google/gemini-2.5-flash` | `JSON` | **63%** | 19/30 | 46–78% | 0 | 0 | 0 | 4,802 | 3 | 0 | 3,510 | 448 ms | $1.4471 | $2.2848 | $0.7886 |
| Google | **Gemini 2.5 Flash**<br>`google/gemini-2.5-flash` | `TOON` | **67%** | 20/30 | 49–81% | 0 | 0 | 0 | 4,188 | 3 | 0 | 2,623 | 449 ms | $1.2631 | $1.8946 | $0.8321 |
| OpenAI | **GPT-4o-mini**<br>`openai/gpt-4o-mini` | `JDOGO_AUTO` | = LEGIBLE_KEYS (same prompt) | — | — | — | — | — | — | — | — | — | — | — | — | — |
| OpenAI | **GPT-4o-mini**<br>`openai/gpt-4o-mini` | `JDOGO_LEGIBLE` | **40%** | 12/30 | 25–58% | 0 | 0 | 0 | 2,204 | 1 | 0 | 1,634 | 729 ms | $0.3314 | $0.8286 | $0.5222 |
| OpenAI | **GPT-4o-mini**<br>`openai/gpt-4o-mini` | `JDOGO_LEGIBLE_KEYS` | **50%** | 15/30 | 33–67% | 0 | 0 | 1 | 2,191 | 68 | 0 | 1,570 | 739 ms | $0.3697 | $0.7393 | $0.5038 |
| OpenAI | **GPT-4o-mini**<br>`openai/gpt-4o-mini` | `JDOGO_STANDARD` | **47%** | 14/30 | 30–64% | 0 | 0 | 0 | 2,632 | 2 | 0 | 1,958 | 640 ms | $0.3958 | $0.8481 | $0.5334 |
| OpenAI | **GPT-4o-mini**<br>`openai/gpt-4o-mini` | `JSON` | **50%** | 15/30 | 33–67% | 0 | 0 | 0 | 3,841 | 2 | 0 | 2,884 | 740 ms | $0.5771 | $1.1542 | $0.7216 |
| OpenAI | **GPT-4o-mini**<br>`openai/gpt-4o-mini` | `TOON` | **47%** | 14/30 | 30–64% | 0 | 0 | 0 | 3,229 | 2 | 0 | 2,325 | 834 ms | $0.4854 | $1.0402 | $0.6664 |
| Mistral AI | **Mistral Large 4**<br>`mistralai/mistral-large-4-0` | `JDOGO_AUTO` | = LEGIBLE_KEYS (same prompt) | — | — | — | — | — | — | — | — | — | — | — | — | — |
| Mistral AI | **Mistral Large 4**<br>`mistralai/mistral-large-4-0` | `JDOGO_LEGIBLE` | **73%** | 22/30 | 56–86% | 0 | 5 | 5 | 2,265 | 860 | 857 | 1,502 | 3093 ms | $3.3924 | $4.6260 | $3.4917 |
| Mistral AI | **Mistral Large 4**<br>`mistralai/mistral-large-4-0` | `JDOGO_LEGIBLE_KEYS` | **90%** | 27/30 | 74–97% | 0 | 3 | 3 | 2,242 | 603 | 599 | 1,417 | 3077 ms | $2.8365 | $3.1516 | $2.2140 |
| Mistral AI | **Mistral Large 4**<br>`mistralai/mistral-large-4-0` | `JDOGO_STANDARD` | **87%** | 26/30 | 70–95% | 0 | 4 | 4 | 2,654 | 660 | 656 | 1,809 | 3091 ms | $3.2441 | $3.7432 | $2.5409 |
| Mistral AI | **Mistral Large 4**<br>`mistralai/mistral-large-4-0` | `JSON` | **93%** | 28/30 | 79–98% | 0 | 2 | 2 | 3,813 | 624 | 620 | 2,526 | 3096 ms | $3.9796 | $4.2639 | $2.6691 |
| Mistral AI | **Mistral Large 4**<br>`mistralai/mistral-large-4-0` | `TOON` | **97%** | 29/30 | 83–99% | 0 | 1 | 1 | 3,241 | 469 | 464 | 2,219 | 3078 ms | $3.2532 | $3.3654 | $2.0291 |

## Paired Format Comparisons vs TOON (Exact McNemar Test)

> Evaluated across matched `(case, repeat)` pairs where both formats received scored responses.
> **b**: Format correct, TOON incorrect. **c**: Format incorrect, TOON correct.
> **Diff**: Accuracy(Format) - Accuracy(TOON) with 95% paired Wald CI.
> **p-value**: Exact two-sided binomial McNemar test ($H_0$: equal accuracy).

| Model | Comparison | Matched Pairs ($n$) | Format Acc | TOON Acc | Diff ($\hat{d}$) | 95% CI for Diff | Discordant ($b$ / $c$) | Exact McNemar $p$ | Significant? |
|---|---|---|---|---|---|---|---|---|---|
| `google/gemini-2.5-flash` | `JDOGO_LEGIBLE` vs `TOON` | 30 | 53.3% | 66.7% | -13.3% | [-25.5%, -1.2%] | b=0, c=4 | 0.1250 | No ($p \ge 0.05$) |
| `google/gemini-2.5-flash` | `JDOGO_LEGIBLE_KEYS` vs `TOON` | 30 | 66.7% | 66.7% | +0.0% | [-9.2%, +9.2%] | b=1, c=1 | 1.0000 | No ($p \ge 0.05$) |
| `openai/gpt-4o-mini` | `JDOGO_LEGIBLE` vs `TOON` | 30 | 40.0% | 46.7% | -6.7% | [-19.5%, +6.2%] | b=1, c=3 | 0.6250 | No ($p \ge 0.05$) |
| `openai/gpt-4o-mini` | `JDOGO_LEGIBLE_KEYS` vs `TOON` | 30 | 50.0% | 46.7% | +3.3% | [-3.1%, +9.8%] | b=1, c=0 | 1.0000 | No ($p \ge 0.05$) |
| `mistralai/mistral-large-4-0` | `JDOGO_LEGIBLE` vs `TOON` | 30 | 73.3% | 96.7% | -23.3% | [-41.1%, -5.6%] | b=1, c=8 | 0.0391 | **Yes** ($p < 0.05$) |
| `mistralai/mistral-large-4-0` | `JDOGO_LEGIBLE_KEYS` vs `TOON` | 30 | 90.0% | 96.7% | -6.7% | [-19.5%, +6.2%] | b=1, c=3 | 0.6250 | No ($p \ge 0.05$) |

## Incorrect and empty answers

| Model | Format | Case | Rep | Expected | Got (content) | Finish | Out tk |
|---|---|---|---|---|---|---|---|
| `google/gemini-2.5-flash` | `JSON` | nest_cnt_3plus_items | 1 | 29 | 24 | stop | 2 |
| `google/gemini-2.5-flash` | `JDOGO_LEGIBLE` | nest_cnt_3plus_items | 1 | 29 | 25 | stop | 2 |
| `google/gemini-2.5-flash` | `JDOGO_STANDARD` | nest_cnt_3plus_items | 1 | 29 | 25 | stop | 2 |
| `google/gemini-2.5-flash` | `TOON` | nest_cnt_3plus_items | 1 | 29 | 30 | stop | 2 |
| `google/gemini-2.5-flash` | `JDOGO_LEGIBLE_KEYS` | nest_cnt_3plus_items | 1 | 29 | 30 | stop | 2 |
| `google/gemini-2.5-flash` | `TOON` | sparse_cnt_click | 1 | 20 | 17 | stop | 2 |
| `google/gemini-2.5-flash` | `JDOGO_LEGIBLE` | sparse_cnt_click | 1 | 20 | 25 | stop | 2 |
| `google/gemini-2.5-flash` | `JSON` | sparse_cnt_click | 1 | 20 | 19 | stop | 2 |
| `google/gemini-2.5-flash` | `JSON` | sparse_null_country | 1 | 69 | 49 | stop | 2 |
| `google/gemini-2.5-flash` | `JDOGO_LEGIBLE_KEYS` | sparse_null_country | 1 | 69 | 29 | stop | 2 |
| `google/gemini-2.5-flash` | `JDOGO_STANDARD` | sparse_null_country | 1 | 69 | 39 | stop | 2 |
| `google/gemini-2.5-flash` | `JDOGO_LEGIBLE` | sparse_null_country | 1 | 69 | 39 | stop | 2 |
| `google/gemini-2.5-flash` | `TOON` | sparse_null_country | 1 | 69 | 50 | stop | 2 |
| `google/gemini-2.5-flash` | `JDOGO_STANDARD` | orders_not_null_notes | 1 | 60 | 50 | stop | 2 |
| `google/gemini-2.5-flash` | `JDOGO_LEGIBLE` | ledger_rev_11 | 1 | TX_100011 | 100011 | stop | 6 |
| `google/gemini-2.5-flash` | `JDOGO_LEGIBLE` | nest_rev_11 | 1 | ORD-5011 | 5011 | stop | 4 |
| `google/gemini-2.5-flash` | `JDOGO_LEGIBLE` | sparse_rev_EVT-900003 | 1 | EVT-900003 | 900003 | stop | 6 |
| `google/gemini-2.5-flash` | `JDOGO_LEGIBLE_KEYS` | sparse_sum_click | 1 | 26281 | 14521 | stop | 5 |
| `google/gemini-2.5-flash` | `TOON` | sparse_sum_click | 1 | 26281 | 9324 | stop | 4 |
| `google/gemini-2.5-flash` | `JSON` | sparse_sum_click | 1 | 26281 | 14207 | stop | 5 |
| `google/gemini-2.5-flash` | `JDOGO_STANDARD` | sparse_sum_click | 1 | 26281 | 1950 | stop | 4 |
| `google/gemini-2.5-flash` | `JDOGO_LEGIBLE` | sparse_sum_click | 1 | 26281 | 1950 | stop | 4 |
| `google/gemini-2.5-flash` | `JSON` | inv_sum_qty_electronics | 1 | 2300 | 2100 | stop | 4 |
| `google/gemini-2.5-flash` | `JDOGO_LEGIBLE` | inv_sum_qty_electronics | 1 | 2300 | 1980 | stop | 4 |
| `google/gemini-2.5-flash` | `JDOGO_STANDARD` | inv_sum_qty_electronics | 1 | 2300 | 1980 | stop | 4 |
| `google/gemini-2.5-flash` | `JDOGO_LEGIBLE_KEYS` | inv_sum_qty_electronics | 1 | 2300 | 1920 | stop | 4 |
| `google/gemini-2.5-flash` | `TOON` | inv_sum_qty_electronics | 1 | 2300 | 2100 | stop | 4 |
| `google/gemini-2.5-flash` | `JDOGO_STANDARD` | users_sum_id_analyst | 1 | 990 | 1080 | stop | 4 |
| `google/gemini-2.5-flash` | `JDOGO_LEGIBLE` | users_sum_id_analyst | 1 | 990 | 1020 | stop | 4 |
| `google/gemini-2.5-flash` | `JSON` | users_sum_id_analyst | 1 | 990 | 1080 | stop | 4 |
| `google/gemini-2.5-flash` | `JDOGO_LEGIBLE_KEYS` | users_sum_id_analyst | 1 | 990 | 2450 | stop | 4 |
| `google/gemini-2.5-flash` | `TOON` | users_sum_id_analyst | 1 | 990 | 1200 | stop | 4 |
| `google/gemini-2.5-flash` | `JDOGO_LEGIBLE_KEYS` | ledger_sum_audited | 1 | 103010.00 | 225012.5 | stop | 8 |
| `google/gemini-2.5-flash` | `TOON` | ledger_sum_audited | 1 | 103010.00 | 247012.5 | stop | 8 |
| `google/gemini-2.5-flash` | `JDOGO_LEGIBLE` | ledger_sum_audited | 1 | 103010.00 | 495025.0 | stop | 8 |
| `google/gemini-2.5-flash` | `JSON` | ledger_sum_audited | 1 | 103010.00 | 49502.5 | stop | 7 |
| `google/gemini-2.5-flash` | `JDOGO_STANDARD` | ledger_sum_audited | 1 | 103010.00 | 124500.5 | stop | 8 |
| `google/gemini-2.5-flash` | `JDOGO_LEGIBLE_KEYS` | ledger_two_ACC_1_settled | 1 | 4 | 6 | stop | 1 |
| `google/gemini-2.5-flash` | `JDOGO_LEGIBLE` | ledger_two_ACC_1_settled | 1 | 4 | 10 | stop | 2 |
| `google/gemini-2.5-flash` | `JSON` | ledger_two_ACC_1_settled | 1 | 4 | 5 | stop | 1 |
| `google/gemini-2.5-flash` | `JDOGO_STANDARD` | ledger_two_ACC_1_settled | 1 | 4 | 8 | stop | 1 |
| `google/gemini-2.5-flash` | `JDOGO_STANDARD` | nest_two_cancelled_london | 1 | 4 | 3 | stop | 1 |
| `google/gemini-2.5-flash` | `JDOGO_LEGIBLE` | nest_two_cancelled_london | 1 | 4 | 3 | stop | 1 |
| `google/gemini-2.5-flash` | `TOON` | nest_two_cancelled_london | 1 | 4 | 3 | stop | 1 |
| `google/gemini-2.5-flash` | `JDOGO_LEGIBLE_KEYS` | nest_two_cancelled_london | 1 | 4 | 5 | stop | 1 |
| `google/gemini-2.5-flash` | `JSON` | nest_two_cancelled_london | 1 | 4 | 3 | stop | 1 |
| `google/gemini-2.5-flash` | `JDOGO_STANDARD` | sparse_two_click_us | 1 | 2 | 4 | stop | 1 |
| `google/gemini-2.5-flash` | `JDOGO_LEGIBLE_KEYS` | sparse_two_click_us | 1 | 2 | 5 | stop | 1 |
| `google/gemini-2.5-flash` | `JSON` | sparse_two_click_us | 1 | 2 | 3 | stop | 1 |
| `google/gemini-2.5-flash` | `JDOGO_LEGIBLE` | sparse_two_click_us | 1 | 2 | 5 | stop | 1 |
| `google/gemini-2.5-flash` | `TOON` | sparse_two_click_us | 1 | 2 | 3 | stop | 1 |
| `google/gemini-2.5-flash` | `JDOGO_LEGIBLE_KEYS` | people_two_london_mgr | 1 | 2 | 3 | stop | 1 |
| `google/gemini-2.5-flash` | `JDOGO_STANDARD` | people_two_london_mgr | 1 | 2 | 4 | stop | 1 |
| `google/gemini-2.5-flash` | `JDOGO_LEGIBLE` | people_two_london_mgr | 1 | 2 | 4 | stop | 1 |
| `google/gemini-2.5-flash` | `TOON` | people_two_london_mgr | 1 | 2 | 3 | stop | 1 |
| `google/gemini-2.5-flash` | `JSON` | people_two_london_mgr | 1 | 2 | 3 | stop | 1 |
| `openai/gpt-4o-mini` | `JDOGO_LEGIBLE_KEYS` | nest_cnt_3plus_items | 1 | 29 | 22 | stop | 1 |
| `openai/gpt-4o-mini` | `TOON` | nest_cnt_3plus_items | 1 | 29 | 24 | stop | 1 |
| `openai/gpt-4o-mini` | `JDOGO_STANDARD` | nest_cnt_3plus_items | 1 | 29 | 24 | stop | 1 |
| `openai/gpt-4o-mini` | `JDOGO_LEGIBLE` | nest_cnt_3plus_items | 1 | 29 | 22 | stop | 1 |
| `openai/gpt-4o-mini` | `JSON` | nest_cnt_3plus_items | 1 | 29 | 22 | stop | 1 |
| `openai/gpt-4o-mini` | `JDOGO_LEGIBLE_KEYS` | sparse_cnt_click | 1 | 20 | 34 | stop | 1 |
| `openai/gpt-4o-mini` | `JDOGO_LEGIBLE` | sparse_cnt_click | 1 | 20 | 34 | stop | 1 |
| `openai/gpt-4o-mini` | `TOON` | sparse_cnt_click | 1 | 20 | 38 | stop | 1 |
| `openai/gpt-4o-mini` | `JSON` | sparse_cnt_click | 1 | 20 | 38 | stop | 1 |
| `openai/gpt-4o-mini` | `JDOGO_STANDARD` | sparse_cnt_click | 1 | 20 | 38 | stop | 1 |
| `openai/gpt-4o-mini` | `TOON` | users_cnt_engineering | 1 | 20 | 30 | stop | 1 |
| `openai/gpt-4o-mini` | `JDOGO_STANDARD` | users_cnt_engineering | 1 | 20 | 40 | stop | 1 |
| `openai/gpt-4o-mini` | `JDOGO_STANDARD` | ledger_cnt_audited | 1 | 20 | 50 | stop | 1 |
| `openai/gpt-4o-mini` | `JDOGO_LEGIBLE_KEYS` | ledger_cnt_audited | 1 | 20 | 25 | stop | 1 |
| `openai/gpt-4o-mini` | `JDOGO_LEGIBLE` | ledger_cnt_audited | 1 | 20 | 25 | stop | 1 |
| `openai/gpt-4o-mini` | `TOON` | ledger_cnt_audited | 1 | 20 | 33 | stop | 1 |
| `openai/gpt-4o-mini` | `JDOGO_STANDARD` | people_cnt_berlin | 1 | 15 | 20 | stop | 1 |
| `openai/gpt-4o-mini` | `JDOGO_LEGIBLE` | people_cnt_berlin | 1 | 15 | 14 | stop | 1 |
| `openai/gpt-4o-mini` | `TOON` | people_cnt_berlin | 1 | 15 | 18 | stop | 1 |
| `openai/gpt-4o-mini` | `JSON` | people_cnt_berlin | 1 | 15 | 20 | stop | 1 |
| `openai/gpt-4o-mini` | `JDOGO_LEGIBLE_KEYS` | people_cnt_berlin | 1 | 15 | 10 | stop | 1 |
| `openai/gpt-4o-mini` | `JDOGO_STANDARD` | sparse_null_country | 1 | 69 | 38 | stop | 1 |
| `openai/gpt-4o-mini` | `JDOGO_LEGIBLE` | sparse_null_country | 1 | 69 | 38 | stop | 1 |
| `openai/gpt-4o-mini` | `TOON` | sparse_null_country | 1 | 69 | 34 | stop | 1 |
| `openai/gpt-4o-mini` | `JDOGO_LEGIBLE_KEYS` | sparse_null_country | 1 | 69 | 38 | stop | 1 |
| `openai/gpt-4o-mini` | `JSON` | sparse_null_country | 1 | 69 | 34 | stop | 1 |
| `openai/gpt-4o-mini` | `JDOGO_STANDARD` | orders_not_null_notes | 1 | 60 | 40 | stop | 1 |
| `openai/gpt-4o-mini` | `JDOGO_LEGIBLE_KEYS` | orders_not_null_notes | 1 | 60 | 54 | stop | 1 |
| `openai/gpt-4o-mini` | `JDOGO_LEGIBLE` | orders_not_null_notes | 1 | 60 | 40 | stop | 1 |
| `openai/gpt-4o-mini` | `JSON` | orders_not_null_notes | 1 | 60 | 40 | stop | 1 |
| `openai/gpt-4o-mini` | `TOON` | orders_not_null_notes | 1 | 60 | 40 | stop | 1 |
| `openai/gpt-4o-mini` | `JDOGO_LEGIBLE` | ledger_rev_11 | 1 | TX_100011 | 100011 | stop | 2 |
| `openai/gpt-4o-mini` | `JDOGO_LEGIBLE` | nest_rev_11 | 1 | ORD-5011 | 5011 | stop | 2 |
| `openai/gpt-4o-mini` | `JDOGO_LEGIBLE` | sparse_rev_EVT-900003 | 1 | EVT-900003 | 900003 | stop | 2 |
| `openai/gpt-4o-mini` | `JSON` | orders_rev_14 | 1 | RETURNED | SHIPPED | stop | 3 |
| `openai/gpt-4o-mini` | `JDOGO_STANDARD` | nest_sum_sku1005 | 1 | 7 | 19 | stop | 1 |
| `openai/gpt-4o-mini` | `JDOGO_LEGIBLE_KEYS` | nest_sum_sku1005 | 1 | 7 | 38 | stop | 1 |
| `openai/gpt-4o-mini` | `TOON` | nest_sum_sku1005 | 1 | 7 | 22 | stop | 1 |
| `openai/gpt-4o-mini` | `JSON` | nest_sum_sku1005 | 1 | 7 | 12 | stop | 1 |
| `openai/gpt-4o-mini` | `JDOGO_LEGIBLE` | nest_sum_sku1005 | 1 | 7 | 19 | stop | 1 |
| `openai/gpt-4o-mini` | `JDOGO_LEGIBLE` | sparse_sum_click | 1 | 26281 | 20034 | stop | 2 |
| `openai/gpt-4o-mini` | `JDOGO_LEGIBLE_KEYS` | sparse_sum_click | 1 | 26281 | 18634 | stop | 2 |
| `openai/gpt-4o-mini` | `TOON` | sparse_sum_click | 1 | 26281 | 50080 | stop | 2 |
| `openai/gpt-4o-mini` | `JDOGO_STANDARD` | sparse_sum_click | 1 | 26281 | 18634 | stop | 2 |
| `openai/gpt-4o-mini` | `JSON` | sparse_sum_click | 1 | 26281 | 40056 | stop | 2 |
| `openai/gpt-4o-mini` | `JDOGO_LEGIBLE_KEYS` | inv_sum_qty_electronics | 1 | 2300 | 1,350 | stop | 3 |
| `openai/gpt-4o-mini` | `JDOGO_LEGIBLE` | inv_sum_qty_electronics | 1 | 2300 | 1,050 | stop | 3 |
| `openai/gpt-4o-mini` | `JDOGO_STANDARD` | inv_sum_qty_electronics | 1 | 2300 | 1,680 | stop | 3 |
| `openai/gpt-4o-mini` | `JSON` | inv_sum_qty_electronics | 1 | 2300 | 2100 | stop | 2 |
| `openai/gpt-4o-mini` | `TOON` | inv_sum_qty_electronics | 1 | 2300 | 1,500 | stop | 3 |
| `openai/gpt-4o-mini` | `JSON` | users_sum_id_analyst | 1 | 990 | 400 | stop | 1 |
| `openai/gpt-4o-mini` | `JDOGO_LEGIBLE` | users_sum_id_analyst | 1 | 990 | 2500 | stop | 2 |
| `openai/gpt-4o-mini` | `JDOGO_STANDARD` | users_sum_id_analyst | 1 | 990 | 400 | stop | 1 |
| `openai/gpt-4o-mini` | `TOON` | users_sum_id_analyst | 1 | 990 | 2500 | stop | 2 |
| `openai/gpt-4o-mini` | `JDOGO_LEGIBLE_KEYS` | users_sum_id_analyst | 1 | 990 | The sum of ids for all users with the role Analyst is  2 + 7 + 12 + 17 + 22 + 27 + 32 + 37 + 42 + 47 + 52 + 57 + 62 + 67 | length | 2,000 |
| `openai/gpt-4o-mini` | `JSON` | ledger_sum_audited | 1 | 103010.00 | 49500.0 | stop | 4 |
| `openai/gpt-4o-mini` | `JDOGO_STANDARD` | ledger_sum_audited | 1 | 103010.00 | 49500.0 | stop | 4 |
| `openai/gpt-4o-mini` | `JDOGO_LEGIBLE` | ledger_sum_audited | 1 | 103010.00 | 49500.0 | stop | 4 |
| `openai/gpt-4o-mini` | `JDOGO_LEGIBLE_KEYS` | ledger_sum_audited | 1 | 103010.00 | 49500.0 | stop | 4 |
| `openai/gpt-4o-mini` | `TOON` | ledger_sum_audited | 1 | 103010.00 | 49500.0 | stop | 4 |
| `openai/gpt-4o-mini` | `JDOGO_STANDARD` | ledger_two_ACC_1_settled | 1 | 4 | 6 | stop | 1 |
| `openai/gpt-4o-mini` | `JDOGO_LEGIBLE` | ledger_two_ACC_1_settled | 1 | 4 | 20 | stop | 1 |
| `openai/gpt-4o-mini` | `TOON` | ledger_two_ACC_1_settled | 1 | 4 | 3 | stop | 1 |
| `openai/gpt-4o-mini` | `JDOGO_LEGIBLE_KEYS` | ledger_two_ACC_1_settled | 1 | 4 | 10 | stop | 1 |
| `openai/gpt-4o-mini` | `JSON` | ledger_two_ACC_1_settled | 1 | 4 | 3 | stop | 1 |
| `openai/gpt-4o-mini` | `TOON` | nest_two_cancelled_london | 1 | 4 | 5 | stop | 1 |
| `openai/gpt-4o-mini` | `JDOGO_STANDARD` | nest_two_cancelled_london | 1 | 4 | 5 | stop | 1 |
| `openai/gpt-4o-mini` | `JDOGO_LEGIBLE` | nest_two_cancelled_london | 1 | 4 | 3 | stop | 1 |
| `openai/gpt-4o-mini` | `JDOGO_LEGIBLE_KEYS` | nest_two_cancelled_london | 1 | 4 | 5 | stop | 1 |
| `openai/gpt-4o-mini` | `JSON` | nest_two_cancelled_london | 1 | 4 | 3 | stop | 1 |
| `openai/gpt-4o-mini` | `JDOGO_LEGIBLE_KEYS` | sparse_two_click_us | 1 | 2 | 10 | stop | 1 |
| `openai/gpt-4o-mini` | `JDOGO_LEGIBLE` | sparse_two_click_us | 1 | 2 | 10 | stop | 1 |
| `openai/gpt-4o-mini` | `JSON` | sparse_two_click_us | 1 | 2 | 5 | stop | 1 |
| `openai/gpt-4o-mini` | `JDOGO_STANDARD` | sparse_two_click_us | 1 | 2 | 6 | stop | 1 |
| `openai/gpt-4o-mini` | `TOON` | sparse_two_click_us | 1 | 2 | 5 | stop | 1 |
| `openai/gpt-4o-mini` | `TOON` | people_two_london_mgr | 1 | 2 | 5 | stop | 1 |
| `openai/gpt-4o-mini` | `JSON` | people_two_london_mgr | 1 | 2 | 3 | stop | 1 |
| `openai/gpt-4o-mini` | `JDOGO_LEGIBLE_KEYS` | people_two_london_mgr | 1 | 2 | 5 | stop | 1 |
| `openai/gpt-4o-mini` | `JDOGO_LEGIBLE` | people_two_london_mgr | 1 | 2 | 3 | stop | 1 |
| `openai/gpt-4o-mini` | `JDOGO_STANDARD` | people_two_london_mgr | 1 | 2 | 5 | stop | 1 |
| `mistralai/mistral-large-4-0` | `JDOGO_STANDARD` | sparse_null_country | 1 | 69 | *(empty)* | length | 2,000 |
| `mistralai/mistral-large-4-0` | `JDOGO_LEGIBLE_KEYS` | sparse_null_country | 1 | 69 | *(empty)* | length | 2,000 |
| `mistralai/mistral-large-4-0` | `JDOGO_LEGIBLE` | sparse_null_country | 1 | 69 | *(empty)* | length | 2,000 |
| `mistralai/mistral-large-4-0` | `JSON` | orders_not_null_notes | 1 | 60 | *(empty)* | length | 2,000 |
| `mistralai/mistral-large-4-0` | `TOON` | orders_not_null_notes | 1 | 60 | *(empty)* | length | 2,000 |
| `mistralai/mistral-large-4-0` | `JDOGO_LEGIBLE` | ledger_rev_11 | 1 | TX_100011 | 100011 | stop | 113 |
| `mistralai/mistral-large-4-0` | `JDOGO_LEGIBLE` | nest_rev_11 | 1 | ORD-5011 | 5011 | stop | 64 |
| `mistralai/mistral-large-4-0` | `JDOGO_LEGIBLE` | sparse_rev_EVT-900003 | 1 | EVT-900003 | 900003 | stop | 224 |
| `mistralai/mistral-large-4-0` | `JDOGO_STANDARD` | sparse_sum_click | 1 | 26281 | *(empty)* | length | 2,000 |
| `mistralai/mistral-large-4-0` | `JDOGO_LEGIBLE_KEYS` | sparse_sum_click | 1 | 26281 | *(empty)* | length | 2,000 |
| `mistralai/mistral-large-4-0` | `JDOGO_LEGIBLE` | sparse_sum_click | 1 | 26281 | *(empty)* | length | 2,000 |
| `mistralai/mistral-large-4-0` | `JDOGO_LEGIBLE` | inv_sum_qty_electronics | 1 | 2300 | *(empty)* | length | 2,000 |
| `mistralai/mistral-large-4-0` | `JDOGO_STANDARD` | inv_sum_qty_electronics | 1 | 2300 | *(empty)* | length | 2,000 |
| `mistralai/mistral-large-4-0` | `JSON` | ledger_sum_audited | 1 | 103010.00 | *(empty)* | length | 2,000 |
| `mistralai/mistral-large-4-0` | `JDOGO_STANDARD` | ledger_sum_audited | 1 | 103010.00 | *(empty)* | length | 2,000 |
| `mistralai/mistral-large-4-0` | `JDOGO_LEGIBLE` | ledger_sum_audited | 1 | 103010.00 | *(empty)* | length | 2,000 |
| `mistralai/mistral-large-4-0` | `JDOGO_LEGIBLE` | sparse_two_click_us | 1 | 2 | *(empty)* | length | 2,000 |
| `mistralai/mistral-large-4-0` | `JDOGO_LEGIBLE_KEYS` | sparse_two_click_us | 1 | 2 | *(empty)* | length | 2,000 |

## API errors (excluded from accuracy)

None.

## Validation summary (checked against the JSONL logs)

Logs: `benchmarks/results/live_runs/live_validation_5per_type.jsonl` (540 records; prompts in `scripts/live_test_items_validation_run1.json`)
and `benchmarks/results/live_runs/live_validation_sparse_recheck.jsonl` (108 records; sparse items re-asked after adding the empty-cell sentence to the instruction).
All records: `max_tokens` 2000, prompt hashes match the item files, re-scoring matches, AUTO aliased to LEGIBLE_KEYS on 90/90.
TOON prompts come from the reference encoder `@toon-format/toon@4.4.0`. All formats use the same layout (instruction, data, then question).
30 items = 5 per question type; 1 repeat. Counts this small cannot show significant differences (no McNemar p < 0.05 anywhere).

| Model | Format | Correct /30 | Lookups /10 | Flat /18 | Nested+sparse /12 | Truncated | Mean in tokens | Mean reasoning | List $ / 1k correct |
|---|---|---|---|---|---|---|---|---|---|
| GPT-4o-mini | TOON | 14 | 10 | 9 | 5 | 0 | 3,229 | 0 | 1.040 |
| GPT-4o-mini | LEGIBLE_KEYS = AUTO | 15 | 10 | 10 | 5 | 1 | 2,191 | 0 | 0.739 |
| Gemini 2.5 Flash | TOON | 20 | 10 | 14 | 6 | 0 | 4,188 | 0 | 1.895 |
| Gemini 2.5 Flash | LEGIBLE_KEYS = AUTO | 20 | 10 | 13 | 7 | 0 | 3,084 | 0 | 1.398 |
| Mistral Large 4 | TOON | 29 | 10 | 17 | 12 | 1 | 3,241 | 464 | 3.365 |
| Mistral Large 4 | LEGIBLE_KEYS = AUTO | 27 | 10 | 18 | 9 | 3 | 2,242 | 599 | 3.152 |

Before/after on the 11 items shared with the previous short run (`live_20261122T051052Z-86e34e.jsonl`), Mistral LEGIBLE_KEYS:
correct 6 -> 11, truncated 5 -> 0, mean reasoning 1,359 -> 480 tokens, list cost per call 4.211 -> 2.436 (TOON on the same items: 10 -> 10, reasoning 775 -> 552).

Open issue: on wide sparse tables Mistral still over-reasons with LEGIBLE_KEYS (sparse recheck: 4/6 correct, 2 truncated, mean reasoning 1,066) while TOON's key: value list form gets 6/6 (541).

## Sparse fix: record lines for wide sparse tables (Mistral validation)

Change: when a list of objects has at least 8 distinct keys and fewer than half the cells filled (or has no table form),
LEGIBLE_KEYS / AUTO writes `@:` and then one `{field:value,...}` record per line, listing only the fields each record has,
instead of a CSV row full of empty cells. The decoder reads it back (`DocCodec.decode`, byte and stream entry points).
Instruction: "Data is a list of N records, one per line after '@:'. Each record lists only the fields it has…".
Only `sparse_events` changes (26 of 182 items); every other dataset keeps the same payload.

Log: `benchmarks/results/live_runs/live_validation_sparse_records.jsonl` (prompts in `scripts/live_test_items_sparse_records.json`).
Same 6 sparse items, max_tokens 2000, prompt hashes verified, AUTO aliased to LEGIBLE_KEYS.

| Mistral Large 4, 6 sparse items | Correct | Truncated | Mean reasoning | Mean input tokens | List $ / call ×1000 |
|---|---|---|---|---|---|
| TOON | 6 | 0 | 656 | 4,066 | 4.235 |
| AUTO before (sparse CSV) | 4 | 2 | 1,066 | 2,306 | 3.859 |
| **AUTO with record lines** | **5** | **1** | **660** | 3,406 | **3.781** |

- Reasoning now matches TOON (660 vs 656, was 1,066), and cost per call is 11% below TOON.
- The remaining miss is `sparse_null_country` (count records with no country): it still hit the 2,000-token cap. TOON needed 1,511 reasoning tokens for it, so this question is near the cap for every format.
- Input tokens: 16% fewer than TOON, about the same as minified JSON, and 48% more than the sparse CSV it replaces.
- GPT-4o-mini and Gemini (same run): 2/6 for both TOON and AUTO; no change in accuracy for either.
