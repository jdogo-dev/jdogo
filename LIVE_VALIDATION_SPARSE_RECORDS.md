# JDogo 2.1 — Live OpenRouter Multi-Model Empirical Benchmark Report

> **Scientific Classification**: `MEASURED_LIVE`
> Raw per-call log: `benchmarks/results/live_runs/live_validation_sparse_records.jsonl` (run ids: 20261122T135535Z-67a006).
> Accuracy = correct / scored calls. API errors (after retries) are excluded from the denominator and
> counted in *Errors*; empty answers are scored as incorrect and counted in *Empty*. Only the visible
> answer (`message.content`) is scored, never reasoning text. List cost = tokens × list price (cache-free).
> Billed cost includes prompt caching discounts when billed by OpenRouter.

> **Warning**: the smallest cell has only 6 scored calls. The 95% Wilson intervals below are wide;
> do not read differences between formats as significant unless their intervals separate.

## Results per model and format

| Provider | Model | Format | Accuracy | Correct/Scored | 95% CI | Errors | Empty | Truncated | Mean In | Mean Out | Mean Reasoning | Mean Cached | Median Latency | List cost / 1k calls | List cost / 1k correct | Billed (cache-affected) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Google | **Gemini 2.5 Flash**<br>`google/gemini-2.5-flash` | `JDOGO_AUTO` | = LEGIBLE_KEYS (same prompt) | — | — | — | — | — | — | — | — | — | — | — | — | — |
| Google | **Gemini 2.5 Flash**<br>`google/gemini-2.5-flash` | `JDOGO_LEGIBLE` | **17%** | 1/6 | 3–56% | 0 | 0 | 0 | 2,673 | 3 | 0 | 1,701 | 432 ms | $0.8087 | $4.8520 | $2.0967 |
| Google | **Gemini 2.5 Flash**<br>`google/gemini-2.5-flash` | `JDOGO_LEGIBLE_KEYS` | **33%** | 2/6 | 10–70% | 0 | 0 | 0 | 4,502 | 3 | 0 | 2,725 | 432 ms | $1.3590 | $4.0771 | $1.8696 |
| Google | **Gemini 2.5 Flash**<br>`google/gemini-2.5-flash` | `JDOGO_STANDARD` | **50%** | 3/6 | 19–81% | 0 | 0 | 0 | 2,970 | 3 | 0 | 1,702 | 431 ms | $0.8990 | $1.7980 | $0.8791 |
| Google | **Gemini 2.5 Flash**<br>`google/gemini-2.5-flash` | `JSON` | **33%** | 2/6 | 10–70% | 0 | 0 | 0 | 4,259 | 3 | 0 | 3,407 | 483 ms | $1.2861 | $3.8584 | $1.0990 |
| Google | **Gemini 2.5 Flash**<br>`google/gemini-2.5-flash` | `TOON` | **33%** | 2/6 | 10–70% | 0 | 0 | 0 | 4,964 | 3 | 0 | 3,408 | 463 ms | $1.4972 | $4.4916 | $1.7316 |
| OpenAI | **GPT-4o-mini**<br>`openai/gpt-4o-mini` | `JDOGO_AUTO` | = LEGIBLE_KEYS (same prompt) | — | — | — | — | — | — | — | — | — | — | — | — | — |
| OpenAI | **GPT-4o-mini**<br>`openai/gpt-4o-mini` | `JDOGO_LEGIBLE` | **17%** | 1/6 | 3–56% | 0 | 0 | 0 | 1,848 | 1 | 0 | 1,493 | 628 ms | $0.2781 | $1.6683 | $0.9963 |
| OpenAI | **GPT-4o-mini**<br>`openai/gpt-4o-mini` | `JDOGO_LEGIBLE_KEYS` | **33%** | 2/6 | 10–70% | 0 | 0 | 0 | 3,245 | 2 | 0 | 2,667 | 788 ms | $0.4879 | $1.4637 | $0.8637 |
| OpenAI | **GPT-4o-mini**<br>`openai/gpt-4o-mini` | `JDOGO_STANDARD` | **33%** | 2/6 | 10–70% | 0 | 0 | 0 | 2,144 | 2 | 0 | 1,707 | 638 ms | $0.3227 | $0.9682 | $0.5843 |
| OpenAI | **GPT-4o-mini**<br>`openai/gpt-4o-mini` | `JSON` | **33%** | 2/6 | 10–70% | 0 | 0 | 0 | 3,383 | 2 | 0 | 2,773 | 722 ms | $0.5086 | $1.5258 | $0.9018 |
| OpenAI | **GPT-4o-mini**<br>`openai/gpt-4o-mini` | `TOON` | **33%** | 2/6 | 10–70% | 0 | 0 | 0 | 3,958 | 2 | 0 | 2,560 | 961 ms | $0.5949 | $1.7848 | $1.2088 |
| Mistral AI | **Mistral Large 4**<br>`mistralai/mistral-large-4-0` | `JDOGO_AUTO` | = LEGIBLE_KEYS (same prompt) | — | — | — | — | — | — | — | — | — | — | — | — | — |
| Mistral AI | **Mistral Large 4**<br>`mistralai/mistral-large-4-0` | `JDOGO_LEGIBLE` | **33%** | 2/6 | 10–70% | 0 | 3 | 3 | 1,994 | 1,208 | 1,206 | 1,280 | 6530 ms | $3.9333 | $11.7999 | $9.8145 |
| Mistral AI | **Mistral Large 4**<br>`mistralai/mistral-large-4-0` | `JDOGO_LEGIBLE_KEYS` | **83%** | 5/6 | 44–97% | 0 | 1 | 1 | 3,406 | 665 | 660 | 2,560 | 3146 ms | $3.7807 | $4.5368 | $2.6773 |
| Mistral AI | **Mistral Large 4**<br>`mistralai/mistral-large-4-0` | `JDOGO_STANDARD` | **67%** | 4/6 | 30–90% | 0 | 2 | 2 | 2,292 | 1,040 | 1,037 | 1,707 | 3086 ms | $3.7891 | $5.6837 | $4.1964 |
| Mistral AI | **Mistral Large 4**<br>`mistralai/mistral-large-4-0` | `JSON` | **100%** | 6/6 | 61–100% | 0 | 0 | 0 | 3,392 | 540 | 536 | 2,560 | 3181 ms | $3.5091 | $3.5091 | $1.9929 |
| Mistral AI | **Mistral Large 4**<br>`mistralai/mistral-large-4-0` | `TOON` | **100%** | 6/6 | 61–100% | 0 | 0 | 0 | 4,066 | 661 | 656 | 2,987 | 3198 ms | $4.2353 | $4.2353 | $2.4604 |

## Paired Format Comparisons vs TOON (Exact McNemar Test)

> Evaluated across matched `(case, repeat)` pairs where both formats received scored responses.
> **b**: Format correct, TOON incorrect. **c**: Format incorrect, TOON correct.
> **Diff**: Accuracy(Format) - Accuracy(TOON) with 95% paired Wald CI.
> **p-value**: Exact two-sided binomial McNemar test ($H_0$: equal accuracy).

| Model | Comparison | Matched Pairs ($n$) | Format Acc | TOON Acc | Diff ($\hat{d}$) | 95% CI for Diff | Discordant ($b$ / $c$) | Exact McNemar $p$ | Significant? |
|---|---|---|---|---|---|---|---|---|---|
| `google/gemini-2.5-flash` | `JDOGO_LEGIBLE` vs `TOON` | 6 | 16.7% | 33.3% | -16.7% | [-46.5%, +13.2%] | b=0, c=1 | 1.0000 | No ($p \ge 0.05$) |
| `google/gemini-2.5-flash` | `JDOGO_LEGIBLE_KEYS` vs `TOON` | 6 | 33.3% | 33.3% | +0.0% | [+0.0%, +0.0%] | b=0, c=0 | 1.0000 | No ($p \ge 0.05$) |
| `openai/gpt-4o-mini` | `JDOGO_LEGIBLE` vs `TOON` | 6 | 16.7% | 33.3% | -16.7% | [-46.5%, +13.2%] | b=0, c=1 | 1.0000 | No ($p \ge 0.05$) |
| `openai/gpt-4o-mini` | `JDOGO_LEGIBLE_KEYS` vs `TOON` | 6 | 33.3% | 33.3% | +0.0% | [+0.0%, +0.0%] | b=0, c=0 | 1.0000 | No ($p \ge 0.05$) |
| `mistralai/mistral-large-4-0` | `JDOGO_LEGIBLE` vs `TOON` | 6 | 33.3% | 100.0% | -66.7% | [-100.0%, -28.9%] | b=0, c=4 | 0.1250 | No ($p \ge 0.05$) |
| `mistralai/mistral-large-4-0` | `JDOGO_LEGIBLE_KEYS` vs `TOON` | 6 | 83.3% | 100.0% | -16.7% | [-46.5%, +13.2%] | b=0, c=1 | 1.0000 | No ($p \ge 0.05$) |

## Incorrect and empty answers

| Model | Format | Case | Rep | Expected | Got (content) | Finish | Out tk |
|---|---|---|---|---|---|---|---|
| `google/gemini-2.5-flash` | `JDOGO_LEGIBLE` | sparse_rev_EVT-900003 | 1 | EVT-900003 | 900003 | stop | 6 |
| `google/gemini-2.5-flash` | `JDOGO_LEGIBLE_KEYS` | sparse_cnt_click | 1 | 20 | 17 | stop | 2 |
| `google/gemini-2.5-flash` | `JDOGO_LEGIBLE` | sparse_cnt_click | 1 | 20 | 25 | stop | 2 |
| `google/gemini-2.5-flash` | `TOON` | sparse_cnt_click | 1 | 20 | 17 | stop | 2 |
| `google/gemini-2.5-flash` | `JSON` | sparse_cnt_click | 1 | 20 | 19 | stop | 2 |
| `google/gemini-2.5-flash` | `JSON` | sparse_sum_click | 1 | 26281 | 14527 | stop | 5 |
| `google/gemini-2.5-flash` | `JDOGO_LEGIBLE_KEYS` | sparse_sum_click | 1 | 26281 | 12624 | stop | 5 |
| `google/gemini-2.5-flash` | `JDOGO_STANDARD` | sparse_sum_click | 1 | 26281 | 1950 | stop | 4 |
| `google/gemini-2.5-flash` | `TOON` | sparse_sum_click | 1 | 26281 | 9324 | stop | 4 |
| `google/gemini-2.5-flash` | `JDOGO_LEGIBLE` | sparse_sum_click | 1 | 26281 | 1950 | stop | 4 |
| `google/gemini-2.5-flash` | `JSON` | sparse_two_click_us | 1 | 2 | 3 | stop | 1 |
| `google/gemini-2.5-flash` | `TOON` | sparse_two_click_us | 1 | 2 | 3 | stop | 1 |
| `google/gemini-2.5-flash` | `JDOGO_LEGIBLE_KEYS` | sparse_two_click_us | 1 | 2 | 3 | stop | 1 |
| `google/gemini-2.5-flash` | `JDOGO_LEGIBLE` | sparse_two_click_us | 1 | 2 | 5 | stop | 1 |
| `google/gemini-2.5-flash` | `JDOGO_STANDARD` | sparse_two_click_us | 1 | 2 | 4 | stop | 1 |
| `google/gemini-2.5-flash` | `JSON` | sparse_null_country | 1 | 69 | 49 | stop | 2 |
| `google/gemini-2.5-flash` | `JDOGO_STANDARD` | sparse_null_country | 1 | 69 | 39 | stop | 2 |
| `google/gemini-2.5-flash` | `TOON` | sparse_null_country | 1 | 69 | 50 | stop | 2 |
| `google/gemini-2.5-flash` | `JDOGO_LEGIBLE` | sparse_null_country | 1 | 69 | 39 | stop | 2 |
| `google/gemini-2.5-flash` | `JDOGO_LEGIBLE_KEYS` | sparse_null_country | 1 | 69 | 39 | stop | 2 |
| `openai/gpt-4o-mini` | `JDOGO_LEGIBLE` | sparse_rev_EVT-900003 | 1 | EVT-900003 | 900003 | stop | 2 |
| `openai/gpt-4o-mini` | `TOON` | sparse_cnt_click | 1 | 20 | 38 | stop | 1 |
| `openai/gpt-4o-mini` | `JSON` | sparse_cnt_click | 1 | 20 | 38 | stop | 1 |
| `openai/gpt-4o-mini` | `JDOGO_LEGIBLE` | sparse_cnt_click | 1 | 20 | 38 | stop | 1 |
| `openai/gpt-4o-mini` | `JDOGO_STANDARD` | sparse_cnt_click | 1 | 20 | 38 | stop | 1 |
| `openai/gpt-4o-mini` | `JDOGO_LEGIBLE_KEYS` | sparse_cnt_click | 1 | 20 | 34 | stop | 1 |
| `openai/gpt-4o-mini` | `JSON` | sparse_sum_click | 1 | 26281 | 40093 | stop | 2 |
| `openai/gpt-4o-mini` | `JDOGO_LEGIBLE_KEYS` | sparse_sum_click | 1 | 26281 | 40061 | stop | 2 |
| `openai/gpt-4o-mini` | `JDOGO_STANDARD` | sparse_sum_click | 1 | 26281 | 18634 | stop | 2 |
| `openai/gpt-4o-mini` | `TOON` | sparse_sum_click | 1 | 26281 | 104,000 | stop | 3 |
| `openai/gpt-4o-mini` | `JDOGO_LEGIBLE` | sparse_sum_click | 1 | 26281 | 20280 | stop | 2 |
| `openai/gpt-4o-mini` | `JDOGO_LEGIBLE_KEYS` | sparse_two_click_us | 1 | 2 | 6 | stop | 1 |
| `openai/gpt-4o-mini` | `TOON` | sparse_two_click_us | 1 | 2 | 5 | stop | 1 |
| `openai/gpt-4o-mini` | `JDOGO_LEGIBLE` | sparse_two_click_us | 1 | 2 | 10 | stop | 1 |
| `openai/gpt-4o-mini` | `JSON` | sparse_two_click_us | 1 | 2 | 5 | stop | 1 |
| `openai/gpt-4o-mini` | `JDOGO_STANDARD` | sparse_two_click_us | 1 | 2 | 6 | stop | 1 |
| `openai/gpt-4o-mini` | `TOON` | sparse_null_country | 1 | 69 | 34 | stop | 1 |
| `openai/gpt-4o-mini` | `JDOGO_LEGIBLE_KEYS` | sparse_null_country | 1 | 69 | 34 | stop | 1 |
| `openai/gpt-4o-mini` | `JSON` | sparse_null_country | 1 | 69 | 34 | stop | 1 |
| `openai/gpt-4o-mini` | `JDOGO_LEGIBLE` | sparse_null_country | 1 | 69 | 38 | stop | 1 |
| `openai/gpt-4o-mini` | `JDOGO_STANDARD` | sparse_null_country | 1 | 69 | 38 | stop | 1 |
| `mistralai/mistral-large-4-0` | `JDOGO_LEGIBLE` | sparse_rev_EVT-900003 | 1 | EVT-900003 | 900003 | stop | 190 |
| `mistralai/mistral-large-4-0` | `JDOGO_LEGIBLE` | sparse_sum_click | 1 | 26281 | *(empty)* | length | 2,000 |
| `mistralai/mistral-large-4-0` | `JDOGO_STANDARD` | sparse_sum_click | 1 | 26281 | *(empty)* | length | 2,000 |
| `mistralai/mistral-large-4-0` | `JDOGO_LEGIBLE` | sparse_two_click_us | 1 | 2 | *(empty)* | length | 2,000 |
| `mistralai/mistral-large-4-0` | `JDOGO_LEGIBLE_KEYS` | sparse_null_country | 1 | 69 | *(empty)* | length | 2,000 |
| `mistralai/mistral-large-4-0` | `JDOGO_LEGIBLE` | sparse_null_country | 1 | 69 | *(empty)* | length | 2,000 |
| `mistralai/mistral-large-4-0` | `JDOGO_STANDARD` | sparse_null_country | 1 | 69 | *(empty)* | length | 2,000 |

## API errors (excluded from accuracy)

None.
