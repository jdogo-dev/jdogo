# JDogo 2.1 — Live OpenRouter Multi-Model Empirical Benchmark Report

> **Scientific Classification**: `MEASURED_LIVE`
> Raw per-call log: `benchmarks/results/live_runs/live_validation_sparse_recheck.jsonl` (run ids: 20261122T071415Z-49343a).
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
| Google | **Gemini 2.5 Flash**<br>`google/gemini-2.5-flash` | `JDOGO_LEGIBLE` | **17%** | 1/6 | 3–56% | 0 | 0 | 0 | 2,673 | 3 | 0 | 1,701 | 422 ms | $0.8087 | $4.8520 | $2.0967 |
| Google | **Gemini 2.5 Flash**<br>`google/gemini-2.5-flash` | `JDOGO_LEGIBLE_KEYS` | **50%** | 3/6 | 19–81% | 0 | 0 | 0 | 2,988 | 3 | 0 | 1,702 | 482 ms | $0.9048 | $1.8097 | $0.8908 |
| Google | **Gemini 2.5 Flash**<br>`google/gemini-2.5-flash` | `JDOGO_STANDARD` | **50%** | 3/6 | 19–81% | 0 | 0 | 0 | 2,970 | 3 | 0 | 1,361 | 524 ms | $0.8994 | $1.7989 | $1.0637 |
| Google | **Gemini 2.5 Flash**<br>`google/gemini-2.5-flash` | `JSON` | **33%** | 2/6 | 10–70% | 0 | 0 | 0 | 4,259 | 3 | 0 | 2,725 | 441 ms | $1.2861 | $3.8584 | $1.6509 |
| Google | **Gemini 2.5 Flash**<br>`google/gemini-2.5-flash` | `TOON` | **33%** | 2/6 | 10–70% | 0 | 0 | 0 | 4,964 | 3 | 0 | 3,408 | 478 ms | $1.4972 | $4.4916 | $1.7316 |
| OpenAI | **GPT-4o-mini**<br>`openai/gpt-4o-mini` | `JDOGO_AUTO` | = LEGIBLE_KEYS (same prompt) | — | — | — | — | — | — | — | — | — | — | — | — | — |
| OpenAI | **GPT-4o-mini**<br>`openai/gpt-4o-mini` | `JDOGO_LEGIBLE` | **17%** | 1/6 | 3–56% | 0 | 0 | 0 | 1,848 | 1 | 0 | 1,493 | 636 ms | $0.2781 | $1.6683 | $0.9963 |
| OpenAI | **GPT-4o-mini**<br>`openai/gpt-4o-mini` | `JDOGO_LEGIBLE_KEYS` | **33%** | 2/6 | 10–70% | 0 | 0 | 0 | 2,161 | 2 | 0 | 1,707 | 648 ms | $0.3253 | $0.9759 | $0.5919 |
| OpenAI | **GPT-4o-mini**<br>`openai/gpt-4o-mini` | `JDOGO_STANDARD` | **33%** | 2/6 | 10–70% | 0 | 0 | 0 | 2,144 | 2 | 0 | 1,707 | 640 ms | $0.3227 | $0.9682 | $0.5843 |
| OpenAI | **GPT-4o-mini**<br>`openai/gpt-4o-mini` | `JSON` | **33%** | 2/6 | 10–70% | 0 | 0 | 0 | 3,383 | 2 | 0 | 2,773 | 740 ms | $0.5086 | $1.5258 | $0.9018 |
| OpenAI | **GPT-4o-mini**<br>`openai/gpt-4o-mini` | `TOON` | **33%** | 2/6 | 10–70% | 0 | 0 | 0 | 3,958 | 2 | 0 | 2,560 | 940 ms | $0.5948 | $1.7846 | $1.2086 |
| Mistral AI | **Mistral Large 4**<br>`mistralai/mistral-large-4-0` | `JDOGO_AUTO` | = LEGIBLE_KEYS (same prompt) | — | — | — | — | — | — | — | — | — | — | — | — | — |
| Mistral AI | **Mistral Large 4**<br>`mistralai/mistral-large-4-0` | `JDOGO_LEGIBLE` | **33%** | 2/6 | 10–70% | 0 | 3 | 3 | 1,994 | 1,199 | 1,196 | 1,280 | 3094 ms | $3.9137 | $11.7411 | $9.8161 |
| Mistral AI | **Mistral Large 4**<br>`mistralai/mistral-large-4-0` | `JDOGO_LEGIBLE_KEYS` | **67%** | 4/6 | 30–90% | 0 | 2 | 2 | 2,306 | 1,069 | 1,066 | 1,707 | 3082 ms | $3.8591 | $5.7886 | $4.4473 |
| Mistral AI | **Mistral Large 4**<br>`mistralai/mistral-large-4-0` | `JDOGO_STANDARD` | **67%** | 4/6 | 30–90% | 0 | 2 | 2 | 2,292 | 1,117 | 1,113 | 1,707 | 3094 ms | $3.9491 | $5.9236 | $4.3108 |
| Mistral AI | **Mistral Large 4**<br>`mistralai/mistral-large-4-0` | `JSON` | **100%** | 6/6 | 61–100% | 0 | 0 | 0 | 3,392 | 663 | 658 | 2,560 | 3138 ms | $3.7660 | $3.7660 | $2.3298 |
| Mistral AI | **Mistral Large 4**<br>`mistralai/mistral-large-4-0` | `TOON` | **100%** | 6/6 | 61–100% | 0 | 0 | 0 | 4,066 | 546 | 541 | 2,987 | 3118 ms | $3.9924 | $3.9924 | $2.1770 |

## Paired Format Comparisons vs TOON (Exact McNemar Test)

> Evaluated across matched `(case, repeat)` pairs where both formats received scored responses.
> **b**: Format correct, TOON incorrect. **c**: Format incorrect, TOON correct.
> **Diff**: Accuracy(Format) - Accuracy(TOON) with 95% paired Wald CI.
> **p-value**: Exact two-sided binomial McNemar test ($H_0$: equal accuracy).

| Model | Comparison | Matched Pairs ($n$) | Format Acc | TOON Acc | Diff ($\hat{d}$) | 95% CI for Diff | Discordant ($b$ / $c$) | Exact McNemar $p$ | Significant? |
|---|---|---|---|---|---|---|---|---|---|
| `google/gemini-2.5-flash` | `JDOGO_LEGIBLE` vs `TOON` | 6 | 16.7% | 33.3% | -16.7% | [-46.5%, +13.2%] | b=0, c=1 | 1.0000 | No ($p \ge 0.05$) |
| `google/gemini-2.5-flash` | `JDOGO_LEGIBLE_KEYS` vs `TOON` | 6 | 50.0% | 33.3% | +16.7% | [-13.2%, +46.5%] | b=1, c=0 | 1.0000 | No ($p \ge 0.05$) |
| `openai/gpt-4o-mini` | `JDOGO_LEGIBLE` vs `TOON` | 6 | 16.7% | 33.3% | -16.7% | [-46.5%, +13.2%] | b=0, c=1 | 1.0000 | No ($p \ge 0.05$) |
| `openai/gpt-4o-mini` | `JDOGO_LEGIBLE_KEYS` vs `TOON` | 6 | 33.3% | 33.3% | +0.0% | [+0.0%, +0.0%] | b=0, c=0 | 1.0000 | No ($p \ge 0.05$) |
| `mistralai/mistral-large-4-0` | `JDOGO_LEGIBLE` vs `TOON` | 6 | 33.3% | 100.0% | -66.7% | [-100.0%, -28.9%] | b=0, c=4 | 0.1250 | No ($p \ge 0.05$) |
| `mistralai/mistral-large-4-0` | `JDOGO_LEGIBLE_KEYS` vs `TOON` | 6 | 66.7% | 100.0% | -33.3% | [-71.1%, +4.4%] | b=0, c=2 | 0.5000 | No ($p \ge 0.05$) |

## Incorrect and empty answers

| Model | Format | Case | Rep | Expected | Got (content) | Finish | Out tk |
|---|---|---|---|---|---|---|---|
| `google/gemini-2.5-flash` | `JSON` | sparse_cnt_click | 1 | 20 | 19 | stop | 2 |
| `google/gemini-2.5-flash` | `JDOGO_LEGIBLE` | sparse_cnt_click | 1 | 20 | 25 | stop | 2 |
| `google/gemini-2.5-flash` | `TOON` | sparse_cnt_click | 1 | 20 | 17 | stop | 2 |
| `google/gemini-2.5-flash` | `JDOGO_STANDARD` | sparse_null_country | 1 | 69 | 39 | stop | 2 |
| `google/gemini-2.5-flash` | `TOON` | sparse_null_country | 1 | 69 | 50 | stop | 2 |
| `google/gemini-2.5-flash` | `JDOGO_LEGIBLE` | sparse_null_country | 1 | 69 | 39 | stop | 2 |
| `google/gemini-2.5-flash` | `JSON` | sparse_null_country | 1 | 69 | 49 | stop | 2 |
| `google/gemini-2.5-flash` | `JDOGO_LEGIBLE_KEYS` | sparse_null_country | 1 | 69 | 39 | stop | 2 |
| `google/gemini-2.5-flash` | `JDOGO_LEGIBLE` | sparse_rev_EVT-900003 | 1 | EVT-900003 | 900003 | stop | 6 |
| `google/gemini-2.5-flash` | `JSON` | sparse_sum_click | 1 | 26281 | 14207 | stop | 5 |
| `google/gemini-2.5-flash` | `TOON` | sparse_sum_click | 1 | 26281 | 9324 | stop | 4 |
| `google/gemini-2.5-flash` | `JDOGO_LEGIBLE_KEYS` | sparse_sum_click | 1 | 26281 | 17744 | stop | 5 |
| `google/gemini-2.5-flash` | `JDOGO_LEGIBLE` | sparse_sum_click | 1 | 26281 | 1950 | stop | 4 |
| `google/gemini-2.5-flash` | `JDOGO_STANDARD` | sparse_sum_click | 1 | 26281 | 20002 | stop | 5 |
| `google/gemini-2.5-flash` | `JSON` | sparse_two_click_us | 1 | 2 | 3 | stop | 1 |
| `google/gemini-2.5-flash` | `JDOGO_STANDARD` | sparse_two_click_us | 1 | 2 | 4 | stop | 1 |
| `google/gemini-2.5-flash` | `TOON` | sparse_two_click_us | 1 | 2 | 3 | stop | 1 |
| `google/gemini-2.5-flash` | `JDOGO_LEGIBLE` | sparse_two_click_us | 1 | 2 | 5 | stop | 1 |
| `google/gemini-2.5-flash` | `JDOGO_LEGIBLE_KEYS` | sparse_two_click_us | 1 | 2 | 4 | stop | 1 |
| `openai/gpt-4o-mini` | `JSON` | sparse_cnt_click | 1 | 20 | 38 | stop | 1 |
| `openai/gpt-4o-mini` | `JDOGO_LEGIBLE_KEYS` | sparse_cnt_click | 1 | 20 | 34 | stop | 1 |
| `openai/gpt-4o-mini` | `JDOGO_STANDARD` | sparse_cnt_click | 1 | 20 | 38 | stop | 1 |
| `openai/gpt-4o-mini` | `JDOGO_LEGIBLE` | sparse_cnt_click | 1 | 20 | 34 | stop | 1 |
| `openai/gpt-4o-mini` | `TOON` | sparse_cnt_click | 1 | 20 | 38 | stop | 1 |
| `openai/gpt-4o-mini` | `TOON` | sparse_null_country | 1 | 69 | 34 | stop | 1 |
| `openai/gpt-4o-mini` | `JSON` | sparse_null_country | 1 | 69 | 34 | stop | 1 |
| `openai/gpt-4o-mini` | `JDOGO_STANDARD` | sparse_null_country | 1 | 69 | 38 | stop | 1 |
| `openai/gpt-4o-mini` | `JDOGO_LEGIBLE` | sparse_null_country | 1 | 69 | 38 | stop | 1 |
| `openai/gpt-4o-mini` | `JDOGO_LEGIBLE_KEYS` | sparse_null_country | 1 | 69 | 38 | stop | 1 |
| `openai/gpt-4o-mini` | `JDOGO_LEGIBLE` | sparse_rev_EVT-900003 | 1 | EVT-900003 | 900003 | stop | 2 |
| `openai/gpt-4o-mini` | `JDOGO_LEGIBLE_KEYS` | sparse_sum_click | 1 | 26281 | 18634 | stop | 2 |
| `openai/gpt-4o-mini` | `TOON` | sparse_sum_click | 1 | 26281 | 50080 | stop | 2 |
| `openai/gpt-4o-mini` | `JDOGO_LEGIBLE` | sparse_sum_click | 1 | 26281 | 20280 | stop | 2 |
| `openai/gpt-4o-mini` | `JSON` | sparse_sum_click | 1 | 26281 | 40056 | stop | 2 |
| `openai/gpt-4o-mini` | `JDOGO_STANDARD` | sparse_sum_click | 1 | 26281 | 20280 | stop | 2 |
| `openai/gpt-4o-mini` | `TOON` | sparse_two_click_us | 1 | 2 | 6 | stop | 1 |
| `openai/gpt-4o-mini` | `JDOGO_LEGIBLE_KEYS` | sparse_two_click_us | 1 | 2 | 10 | stop | 1 |
| `openai/gpt-4o-mini` | `JSON` | sparse_two_click_us | 1 | 2 | 5 | stop | 1 |
| `openai/gpt-4o-mini` | `JDOGO_LEGIBLE` | sparse_two_click_us | 1 | 2 | 10 | stop | 1 |
| `openai/gpt-4o-mini` | `JDOGO_STANDARD` | sparse_two_click_us | 1 | 2 | 6 | stop | 1 |
| `mistralai/mistral-large-4-0` | `JDOGO_LEGIBLE` | sparse_null_country | 1 | 69 | *(empty)* | length | 2,000 |
| `mistralai/mistral-large-4-0` | `JDOGO_LEGIBLE_KEYS` | sparse_null_country | 1 | 69 | *(empty)* | length | 2,000 |
| `mistralai/mistral-large-4-0` | `JDOGO_STANDARD` | sparse_null_country | 1 | 69 | *(empty)* | length | 2,000 |
| `mistralai/mistral-large-4-0` | `JDOGO_LEGIBLE` | sparse_rev_EVT-900003 | 1 | EVT-900003 | 900003 | stop | 191 |
| `mistralai/mistral-large-4-0` | `JDOGO_LEGIBLE_KEYS` | sparse_sum_click | 1 | 26281 | *(empty)* | length | 2,000 |
| `mistralai/mistral-large-4-0` | `JDOGO_STANDARD` | sparse_sum_click | 1 | 26281 | *(empty)* | length | 2,000 |
| `mistralai/mistral-large-4-0` | `JDOGO_LEGIBLE` | sparse_sum_click | 1 | 26281 | *(empty)* | length | 2,000 |
| `mistralai/mistral-large-4-0` | `JDOGO_LEGIBLE` | sparse_two_click_us | 1 | 2 | *(empty)* | length | 2,000 |

## API errors (excluded from accuracy)

None.
