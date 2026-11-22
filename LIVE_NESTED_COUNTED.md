# JDogo 2.1 — Live OpenRouter Multi-Model Empirical Benchmark Report

> **Scientific Classification**: `MEASURED_LIVE`
> Raw per-call log: `benchmarks/results/live_runs/live_nested_counted.jsonl` (run ids: 20261122T170903Z-3d470c).
> Accuracy = correct / scored calls. API errors (after retries) are excluded from the denominator and
> counted in *Errors*; empty answers are scored as incorrect and counted in *Empty*. Only the visible
> answer (`message.content`) is scored, never reasoning text. List cost = tokens × list price (cache-free).
> Billed cost includes prompt caching discounts when billed by OpenRouter.

## Results per model and format

| Provider | Model | Format | Accuracy | Correct/Scored | 95% CI | Errors | Empty | Truncated | Mean In | Mean Out | Mean Reasoning | Mean Cached | Median Latency | List cost / 1k calls | List cost / 1k correct | Billed (cache-affected) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Google | **Gemini 2.5 Flash**<br>`google/gemini-2.5-flash` | `AUTO_COUNTED` | **65%** | 34/52 | 52–77% | 0 | 0 | 0 | 4,277 | 2 | 0 | 4,009 | 468 ms | $1.2890 | $1.9714 | $0.3157 |
| Google | **Gemini 2.5 Flash**<br>`google/gemini-2.5-flash` | `AUTO_UNCOUNTED` | **63%** | 33/52 | 50–75% | 0 | 0 | 0 | 4,148 | 2 | 0 | 4,009 | 434 ms | $1.2502 | $1.9700 | $0.2641 |
| Google | **Gemini 2.5 Flash**<br>`google/gemini-2.5-flash` | `TOON` | **69%** | 36/52 | 56–80% | 0 | 0 | 0 | 6,852 | 2 | 0 | 6,018 | 441 ms | $2.0614 | $2.9775 | $0.6305 |
| OpenAI | **GPT-4o-mini**<br>`openai/gpt-4o-mini` | `AUTO_COUNTED` | **46%** | 24/52 | 33–59% | 0 | 0 | 0 | 2,992 | 2 | 0 | 2,887 | 782 ms | $0.4497 | $0.9743 | $0.5051 |
| OpenAI | **GPT-4o-mini**<br>`openai/gpt-4o-mini` | `AUTO_UNCOUNTED` | **50%** | 26/52 | 37–63% | 0 | 0 | 0 | 2,863 | 2 | 0 | 2,708 | 720 ms | $0.4303 | $0.8607 | $0.4545 |
| OpenAI | **GPT-4o-mini**<br>`openai/gpt-4o-mini` | `TOON` | **50%** | 26/52 | 37–63% | 0 | 0 | 0 | 5,392 | 2 | 0 | 5,068 | 638 ms | $0.8097 | $1.6194 | $0.8591 |
| DeepSeek | **DeepSeek V4.1 Flash**<br>`deepseek/deepseek-v4.1-flash` | `AUTO_COUNTED` | **100%** | 52/52 | 93–100% | 0 | 0 | 0 | 3,191 | 472 | 451 | 2,126 | 1662 ms | $0.2540 | $0.2540 | $0.4813 |
| DeepSeek | **DeepSeek V4.1 Flash**<br>`deepseek/deepseek-v4.1-flash` | `AUTO_UNCOUNTED` | **96%** | 50/52 | 87–99% | 0 | 2 | 2 | 3,122 | 474 | 461 | 2,100 | 1738 ms | $0.2509 | $0.2610 | $0.4460 |
| DeepSeek | **DeepSeek V4.1 Flash**<br>`deepseek/deepseek-v4.1-flash` | `TOON` | **100%** | 52/52 | 93–100% | 0 | 0 | 0 | 5,649 | 403 | 377 | 4,002 | 1967 ms | $0.3630 | $0.3630 | $0.5359 |
| Z.ai (GLM) | **GLM 5.3 Flash**<br>`z-ai/glm-5.3-flash` | `AUTO_COUNTED` | **94%** | 49/52 | 84–98% | 0 | 1 | 1 | 3,112 | 592 | 571 | 806 | 3067 ms | $0.1719 | $0.1824 | $0.5440 |
| Z.ai (GLM) | **GLM 5.3 Flash**<br>`z-ai/glm-5.3-flash` | `AUTO_UNCOUNTED` | **100%** | 52/52 | 93–100% | 0 | 0 | 0 | 2,983 | 568 | 547 | 911 | 3064 ms | $0.1648 | $0.1648 | $0.4747 |
| Z.ai (GLM) | **GLM 5.3 Flash**<br>`z-ai/glm-5.3-flash` | `TOON` | **98%** | 51/52 | 90–100% | 0 | 0 | 0 | 5,512 | 637 | 580 | 1,865 | 3080 ms | $0.2715 | $0.2768 | $0.7425 |
| Qwen | **Qwen3.8 Flash**<br>`qwen/qwen3.8-flash` | `AUTO_COUNTED` | **96%** | 50/52 | 87–99% | 0 | 2 | 2 | 4,124 | 647 | 642 | 3,948 | 3095 ms | $0.9226 | $0.9596 | $0.4093 |
| Qwen | **Qwen3.8 Flash**<br>`qwen/qwen3.8-flash` | `AUTO_UNCOUNTED` | **98%** | 51/52 | 90–100% | 0 | 1 | 1 | 3,995 | 647 | 642 | 3,426 | 3094 ms | $0.9034 | $0.9211 | $0.4530 |
| Qwen | **Qwen3.8 Flash**<br>`qwen/qwen3.8-flash` | `TOON` | **94%** | 49/52 | 84–98% | 0 | 3 | 3 | 6,645 | 616 | 611 | 6,026 | 3122 ms | $1.2862 | $1.3649 | $0.5080 |
| Mistral AI | **Mistral Large 4**<br>`mistralai/mistral-large-4-0` | `AUTO_COUNTED` | **100%** | 52/52 | 93–100% | 0 | 0 | 0 | 3,007 | 487 | 483 | 2,511 | 3095 ms | $3.1282 | $3.1282 | $1.6125 |
| Mistral AI | **Mistral Large 4**<br>`mistralai/mistral-large-4-0` | `AUTO_UNCOUNTED` | **100%** | 52/52 | 93–100% | 0 | 0 | 0 | 2,938 | 489 | 484 | 2,511 | 3097 ms | $3.0827 | $3.0827 | $1.5609 |
| Mistral AI | **Mistral Large 4**<br>`mistralai/mistral-large-4-0` | `TOON` | **100%** | 52/52 | 93–100% | 0 | 0 | 0 | 5,473 | 458 | 453 | 5,022 | 3196 ms | $4.7929 | $4.7929 | $1.6959 |

## Incorrect and empty answers

| Model | Format | Case | Rep | Expected | Got (content) | Finish | Out tk |
|---|---|---|---|---|---|---|---|
| `google/gemini-2.5-flash` | `TOON` | nest_cnt_shipped | 1 | 17 | 16 | stop | 2 |
| `google/gemini-2.5-flash` | `AUTO_COUNTED` | nest_cnt_shipped | 1 | 17 | 16 | stop | 2 |
| `google/gemini-2.5-flash` | `TOON` | nest_cnt_delivered | 1 | 16 | 19 | stop | 2 |
| `google/gemini-2.5-flash` | `AUTO_COUNTED` | nest_cnt_delivered | 1 | 16 | 17 | stop | 2 |
| `google/gemini-2.5-flash` | `AUTO_UNCOUNTED` | nest_cnt_delivered | 1 | 16 | 17 | stop | 2 |
| `google/gemini-2.5-flash` | `AUTO_UNCOUNTED` | nest_cnt_pending | 1 | 14 | 13 | stop | 2 |
| `google/gemini-2.5-flash` | `TOON` | nest_cnt_pending | 1 | 14 | 13 | stop | 2 |
| `google/gemini-2.5-flash` | `AUTO_UNCOUNTED` | nest_cnt_cancelled | 1 | 13 | 14 | stop | 2 |
| `google/gemini-2.5-flash` | `AUTO_COUNTED` | nest_cnt_cancelled | 1 | 13 | 14 | stop | 2 |
| `google/gemini-2.5-flash` | `TOON` | nest_cnt_3plus_items | 1 | 29 | 30 | stop | 2 |
| `google/gemini-2.5-flash` | `AUTO_UNCOUNTED` | nest_cnt_3plus_items | 1 | 29 | 30 | stop | 2 |
| `google/gemini-2.5-flash` | `AUTO_COUNTED` | nest_cnt_3plus_items | 1 | 29 | 30 | stop | 2 |
| `google/gemini-2.5-flash` | `TOON` | nest_sum_sku1012 | 1 | 14 | 10 | stop | 2 |
| `google/gemini-2.5-flash` | `AUTO_UNCOUNTED` | nest_sum_sku1012 | 1 | 14 | 20 | stop | 2 |
| `google/gemini-2.5-flash` | `AUTO_COUNTED` | nest_sum_sku1012 | 1 | 14 | 20 | stop | 2 |
| `google/gemini-2.5-flash` | `AUTO_COUNTED` | nest_sum_sku1033 | 1 | 13 | 23 | stop | 2 |
| `google/gemini-2.5-flash` | `TOON` | nest_sum_sku1033 | 1 | 13 | 14 | stop | 2 |
| `google/gemini-2.5-flash` | `AUTO_UNCOUNTED` | nest_sum_sku1033 | 1 | 13 | 19 | stop | 2 |
| `google/gemini-2.5-flash` | `AUTO_UNCOUNTED` | nest_two_delivered_berlin | 1 | 3 | 4 | stop | 1 |
| `google/gemini-2.5-flash` | `AUTO_COUNTED` | nest_two_delivered_berlin | 1 | 3 | 4 | stop | 1 |
| `google/gemini-2.5-flash` | `AUTO_COUNTED` | nest_two_shipped_tokyo | 1 | 3 | 5 | stop | 1 |
| `google/gemini-2.5-flash` | `AUTO_UNCOUNTED` | nest_two_shipped_tokyo | 1 | 3 | 4 | stop | 1 |
| `google/gemini-2.5-flash` | `AUTO_COUNTED` | nest_two_pending_paris | 1 | 8 | 10 | stop | 2 |
| `google/gemini-2.5-flash` | `AUTO_UNCOUNTED` | nest_two_pending_paris | 1 | 8 | 9 | stop | 1 |
| `google/gemini-2.5-flash` | `TOON` | nest_two_pending_paris | 1 | 8 | 7 | stop | 1 |
| `google/gemini-2.5-flash` | `TOON` | nest_two_cancelled_london | 1 | 4 | 3 | stop | 1 |
| `google/gemini-2.5-flash` | `AUTO_UNCOUNTED` | nest_two_cancelled_london | 1 | 4 | 5 | stop | 1 |
| `google/gemini-2.5-flash` | `AUTO_COUNTED` | nest_cnt_shipped | 2 | 17 | 16 | stop | 2 |
| `google/gemini-2.5-flash` | `TOON` | nest_cnt_shipped | 2 | 17 | 16 | stop | 2 |
| `google/gemini-2.5-flash` | `AUTO_COUNTED` | nest_cnt_delivered | 2 | 16 | 17 | stop | 2 |
| `google/gemini-2.5-flash` | `TOON` | nest_cnt_delivered | 2 | 16 | 19 | stop | 2 |
| `google/gemini-2.5-flash` | `AUTO_UNCOUNTED` | nest_cnt_delivered | 2 | 16 | 18 | stop | 2 |
| `google/gemini-2.5-flash` | `TOON` | nest_cnt_pending | 2 | 14 | 13 | stop | 2 |
| `google/gemini-2.5-flash` | `AUTO_UNCOUNTED` | nest_cnt_pending | 2 | 14 | 13 | stop | 2 |
| `google/gemini-2.5-flash` | `AUTO_COUNTED` | nest_cnt_cancelled | 2 | 13 | 14 | stop | 2 |
| `google/gemini-2.5-flash` | `AUTO_UNCOUNTED` | nest_cnt_cancelled | 2 | 13 | 14 | stop | 2 |
| `google/gemini-2.5-flash` | `AUTO_COUNTED` | nest_cnt_3plus_items | 2 | 29 | 30 | stop | 2 |
| `google/gemini-2.5-flash` | `TOON` | nest_cnt_3plus_items | 2 | 29 | 30 | stop | 2 |
| `google/gemini-2.5-flash` | `AUTO_UNCOUNTED` | nest_cnt_3plus_items | 2 | 29 | 30 | stop | 2 |
| `google/gemini-2.5-flash` | `AUTO_COUNTED` | nest_sum_sku1012 | 2 | 14 | 20 | stop | 2 |
| `google/gemini-2.5-flash` | `TOON` | nest_sum_sku1012 | 2 | 14 | 10 | stop | 2 |
| `google/gemini-2.5-flash` | `AUTO_UNCOUNTED` | nest_sum_sku1012 | 2 | 14 | 20 | stop | 2 |
| `google/gemini-2.5-flash` | `AUTO_COUNTED` | nest_sum_sku1033 | 2 | 13 | 23 | stop | 2 |
| `google/gemini-2.5-flash` | `AUTO_UNCOUNTED` | nest_sum_sku1033 | 2 | 13 | 19 | stop | 2 |
| `google/gemini-2.5-flash` | `TOON` | nest_sum_sku1033 | 2 | 13 | 14 | stop | 2 |
| `google/gemini-2.5-flash` | `AUTO_UNCOUNTED` | nest_two_delivered_berlin | 2 | 3 | 4 | stop | 1 |
| `google/gemini-2.5-flash` | `AUTO_COUNTED` | nest_two_delivered_berlin | 2 | 3 | 4 | stop | 1 |
| `google/gemini-2.5-flash` | `AUTO_COUNTED` | nest_two_shipped_tokyo | 2 | 3 | 5 | stop | 1 |
| `google/gemini-2.5-flash` | `AUTO_UNCOUNTED` | nest_two_shipped_tokyo | 2 | 3 | 4 | stop | 1 |
| `google/gemini-2.5-flash` | `AUTO_UNCOUNTED` | nest_two_pending_paris | 2 | 8 | 9 | stop | 1 |
| `google/gemini-2.5-flash` | `AUTO_COUNTED` | nest_two_pending_paris | 2 | 8 | 10 | stop | 2 |
| `google/gemini-2.5-flash` | `TOON` | nest_two_pending_paris | 2 | 8 | 7 | stop | 1 |
| `google/gemini-2.5-flash` | `TOON` | nest_two_cancelled_london | 2 | 4 | 3 | stop | 1 |
| `openai/gpt-4o-mini` | `AUTO_COUNTED` | nest_pt_58 | 1 | Paris | Madrid | stop | 1 |
| `openai/gpt-4o-mini` | `AUTO_COUNTED` | nest_cnt_shipped | 1 | 17 | 20 | stop | 1 |
| `openai/gpt-4o-mini` | `TOON` | nest_cnt_shipped | 1 | 17 | 20 | stop | 1 |
| `openai/gpt-4o-mini` | `AUTO_UNCOUNTED` | nest_cnt_shipped | 1 | 17 | 20 | stop | 1 |
| `openai/gpt-4o-mini` | `TOON` | nest_cnt_delivered | 1 | 16 | 24 | stop | 1 |
| `openai/gpt-4o-mini` | `AUTO_UNCOUNTED` | nest_cnt_delivered | 1 | 16 | 24 | stop | 1 |
| `openai/gpt-4o-mini` | `AUTO_COUNTED` | nest_cnt_delivered | 1 | 16 | 24 | stop | 1 |
| `openai/gpt-4o-mini` | `TOON` | nest_cnt_pending | 1 | 14 | 20 | stop | 1 |
| `openai/gpt-4o-mini` | `AUTO_UNCOUNTED` | nest_cnt_pending | 1 | 14 | 15 | stop | 1 |
| `openai/gpt-4o-mini` | `AUTO_COUNTED` | nest_cnt_pending | 1 | 14 | 15 | stop | 1 |
| `openai/gpt-4o-mini` | `TOON` | nest_cnt_cancelled | 1 | 13 | 20 | stop | 1 |
| `openai/gpt-4o-mini` | `AUTO_UNCOUNTED` | nest_cnt_cancelled | 1 | 13 | 20 | stop | 1 |
| `openai/gpt-4o-mini` | `AUTO_COUNTED` | nest_cnt_cancelled | 1 | 13 | 20 | stop | 1 |
| `openai/gpt-4o-mini` | `AUTO_COUNTED` | nest_cnt_3plus_items | 1 | 29 | 24 | stop | 1 |
| `openai/gpt-4o-mini` | `AUTO_UNCOUNTED` | nest_cnt_3plus_items | 1 | 29 | 22 | stop | 1 |
| `openai/gpt-4o-mini` | `TOON` | nest_cnt_3plus_items | 1 | 29 | 24 | stop | 1 |
| `openai/gpt-4o-mini` | `AUTO_COUNTED` | nest_sum_sku1005 | 1 | 7 | 38 | stop | 1 |
| `openai/gpt-4o-mini` | `AUTO_UNCOUNTED` | nest_sum_sku1005 | 1 | 7 | 38 | stop | 1 |
| `openai/gpt-4o-mini` | `TOON` | nest_sum_sku1005 | 1 | 7 | 22 | stop | 1 |
| `openai/gpt-4o-mini` | `AUTO_COUNTED` | nest_sum_sku1012 | 1 | 14 | 22 | stop | 1 |
| `openai/gpt-4o-mini` | `AUTO_UNCOUNTED` | nest_sum_sku1012 | 1 | 14 | 34 | stop | 1 |
| `openai/gpt-4o-mini` | `TOON` | nest_sum_sku1012 | 1 | 14 | 38 | stop | 1 |
| `openai/gpt-4o-mini` | `AUTO_UNCOUNTED` | nest_sum_sku1020 | 1 | 10 | 22 | stop | 1 |
| `openai/gpt-4o-mini` | `AUTO_COUNTED` | nest_sum_sku1020 | 1 | 10 | 19 | stop | 1 |
| `openai/gpt-4o-mini` | `TOON` | nest_sum_sku1020 | 1 | 10 | 12 | stop | 1 |
| `openai/gpt-4o-mini` | `TOON` | nest_sum_sku1033 | 1 | 13 | 22 | stop | 1 |
| `openai/gpt-4o-mini` | `AUTO_UNCOUNTED` | nest_sum_sku1033 | 1 | 13 | 38 | stop | 1 |
| `openai/gpt-4o-mini` | `AUTO_COUNTED` | nest_sum_sku1033 | 1 | 13 | 22 | stop | 1 |
| `openai/gpt-4o-mini` | `AUTO_COUNTED` | nest_two_delivered_berlin | 1 | 3 | 10 | stop | 1 |
| `openai/gpt-4o-mini` | `AUTO_UNCOUNTED` | nest_two_delivered_berlin | 1 | 3 | 10 | stop | 1 |
| `openai/gpt-4o-mini` | `TOON` | nest_two_delivered_berlin | 1 | 3 | 8 | stop | 1 |
| `openai/gpt-4o-mini` | `AUTO_UNCOUNTED` | nest_two_shipped_tokyo | 1 | 3 | 10 | stop | 1 |
| `openai/gpt-4o-mini` | `TOON` | nest_two_shipped_tokyo | 1 | 3 | 8 | stop | 1 |
| `openai/gpt-4o-mini` | `AUTO_COUNTED` | nest_two_shipped_tokyo | 1 | 3 | 10 | stop | 1 |
| `openai/gpt-4o-mini` | `AUTO_COUNTED` | nest_two_pending_paris | 1 | 8 | 11 | stop | 1 |
| `openai/gpt-4o-mini` | `TOON` | nest_two_pending_paris | 1 | 8 | 14 | stop | 1 |
| `openai/gpt-4o-mini` | `AUTO_UNCOUNTED` | nest_two_pending_paris | 1 | 8 | 14 | stop | 1 |
| `openai/gpt-4o-mini` | `AUTO_UNCOUNTED` | nest_two_cancelled_london | 1 | 4 | 6 | stop | 1 |
| `openai/gpt-4o-mini` | `TOON` | nest_two_cancelled_london | 1 | 4 | 5 | stop | 1 |
| `openai/gpt-4o-mini` | `AUTO_COUNTED` | nest_two_cancelled_london | 1 | 4 | 6 | stop | 1 |
| `openai/gpt-4o-mini` | `AUTO_COUNTED` | nest_pt_58 | 2 | Paris | Madrid | stop | 1 |
| `openai/gpt-4o-mini` | `TOON` | nest_cnt_shipped | 2 | 17 | 20 | stop | 1 |
| `openai/gpt-4o-mini` | `AUTO_COUNTED` | nest_cnt_shipped | 2 | 17 | 20 | stop | 1 |
| `openai/gpt-4o-mini` | `AUTO_UNCOUNTED` | nest_cnt_shipped | 2 | 17 | 22 | stop | 1 |
| `openai/gpt-4o-mini` | `TOON` | nest_cnt_delivered | 2 | 16 | 24 | stop | 1 |
| `openai/gpt-4o-mini` | `AUTO_COUNTED` | nest_cnt_delivered | 2 | 16 | 24 | stop | 1 |
| `openai/gpt-4o-mini` | `AUTO_UNCOUNTED` | nest_cnt_delivered | 2 | 16 | 24 | stop | 1 |
| `openai/gpt-4o-mini` | `AUTO_UNCOUNTED` | nest_cnt_pending | 2 | 14 | 15 | stop | 1 |
| `openai/gpt-4o-mini` | `AUTO_COUNTED` | nest_cnt_pending | 2 | 14 | 15 | stop | 1 |
| `openai/gpt-4o-mini` | `TOON` | nest_cnt_pending | 2 | 14 | 20 | stop | 1 |
| `openai/gpt-4o-mini` | `AUTO_COUNTED` | nest_cnt_cancelled | 2 | 13 | 20 | stop | 1 |
| `openai/gpt-4o-mini` | `TOON` | nest_cnt_cancelled | 2 | 13 | 20 | stop | 1 |
| `openai/gpt-4o-mini` | `AUTO_UNCOUNTED` | nest_cnt_cancelled | 2 | 13 | 20 | stop | 1 |
| `openai/gpt-4o-mini` | `AUTO_COUNTED` | nest_cnt_3plus_items | 2 | 29 | 24 | stop | 1 |
| `openai/gpt-4o-mini` | `TOON` | nest_cnt_3plus_items | 2 | 29 | 34 | stop | 1 |
| `openai/gpt-4o-mini` | `AUTO_UNCOUNTED` | nest_cnt_3plus_items | 2 | 29 | 22 | stop | 1 |
| `openai/gpt-4o-mini` | `AUTO_COUNTED` | nest_sum_sku1005 | 2 | 7 | 38 | stop | 1 |
| `openai/gpt-4o-mini` | `TOON` | nest_sum_sku1005 | 2 | 7 | 22 | stop | 1 |
| `openai/gpt-4o-mini` | `AUTO_UNCOUNTED` | nest_sum_sku1005 | 2 | 7 | 38 | stop | 1 |
| `openai/gpt-4o-mini` | `TOON` | nest_sum_sku1012 | 2 | 14 | 30 | stop | 1 |
| `openai/gpt-4o-mini` | `AUTO_COUNTED` | nest_sum_sku1012 | 2 | 14 | 34 | stop | 1 |
| `openai/gpt-4o-mini` | `AUTO_UNCOUNTED` | nest_sum_sku1012 | 2 | 14 | 34 | stop | 1 |
| `openai/gpt-4o-mini` | `AUTO_UNCOUNTED` | nest_sum_sku1020 | 2 | 10 | 19 | stop | 1 |
| `openai/gpt-4o-mini` | `AUTO_COUNTED` | nest_sum_sku1020 | 2 | 10 | 15 | stop | 1 |
| `openai/gpt-4o-mini` | `TOON` | nest_sum_sku1020 | 2 | 10 | 12 | stop | 1 |
| `openai/gpt-4o-mini` | `AUTO_UNCOUNTED` | nest_sum_sku1033 | 2 | 13 | 38 | stop | 1 |
| `openai/gpt-4o-mini` | `AUTO_COUNTED` | nest_sum_sku1033 | 2 | 13 | 22 | stop | 1 |
| `openai/gpt-4o-mini` | `TOON` | nest_sum_sku1033 | 2 | 13 | 22 | stop | 1 |
| `openai/gpt-4o-mini` | `AUTO_UNCOUNTED` | nest_two_delivered_berlin | 2 | 3 | 10 | stop | 1 |
| `openai/gpt-4o-mini` | `TOON` | nest_two_delivered_berlin | 2 | 3 | 8 | stop | 1 |
| `openai/gpt-4o-mini` | `AUTO_COUNTED` | nest_two_delivered_berlin | 2 | 3 | 10 | stop | 1 |
| `openai/gpt-4o-mini` | `TOON` | nest_two_shipped_tokyo | 2 | 3 | 10 | stop | 1 |
| `openai/gpt-4o-mini` | `AUTO_COUNTED` | nest_two_shipped_tokyo | 2 | 3 | 10 | stop | 1 |
| `openai/gpt-4o-mini` | `AUTO_UNCOUNTED` | nest_two_shipped_tokyo | 2 | 3 | 10 | stop | 1 |
| `openai/gpt-4o-mini` | `TOON` | nest_two_pending_paris | 2 | 8 | 14 | stop | 1 |
| `openai/gpt-4o-mini` | `AUTO_UNCOUNTED` | nest_two_pending_paris | 2 | 8 | 14 | stop | 1 |
| `openai/gpt-4o-mini` | `AUTO_COUNTED` | nest_two_pending_paris | 2 | 8 | 14 | stop | 1 |
| `openai/gpt-4o-mini` | `TOON` | nest_two_cancelled_london | 2 | 4 | 5 | stop | 1 |
| `openai/gpt-4o-mini` | `AUTO_COUNTED` | nest_two_cancelled_london | 2 | 4 | 6 | stop | 1 |
| `openai/gpt-4o-mini` | `AUTO_UNCOUNTED` | nest_two_cancelled_london | 2 | 4 | 6 | stop | 1 |
| `deepseek/deepseek-v4.1-flash` | `AUTO_UNCOUNTED` | nest_cnt_3plus_items | 1 | 29 | *(empty)* | length | 2,000 |
| `deepseek/deepseek-v4.1-flash` | `AUTO_UNCOUNTED` | nest_cnt_3plus_items | 2 | 29 | *(empty)* | length | 2,000 |
| `z-ai/glm-5.3-flash` | `AUTO_COUNTED` | nest_sum_sku1020 | 1 | 10 | **12** | stop | 981 |
| `z-ai/glm-5.3-flash` | `AUTO_COUNTED` | nest_two_shipped_tokyo | 1 | 3 | *(empty)* | length | 2,000 |
| `z-ai/glm-5.3-flash` | `AUTO_COUNTED` | nest_sum_sku1012 | 2 | 14 | 20 | stop | 979 |
| `z-ai/glm-5.3-flash` | `TOON` | nest_sum_sku1020 | 2 | 10 | 20 | stop | 979 |
| `qwen/qwen3.8-flash` | `AUTO_COUNTED` | nest_sum_sku1005 | 1 | 7 | *(empty)* | length | 2,000 |
| `qwen/qwen3.8-flash` | `TOON` | nest_sum_sku1020 | 1 | 10 | *(empty)* | length | 2,000 |
| `qwen/qwen3.8-flash` | `AUTO_COUNTED` | nest_sum_sku1033 | 1 | 13 | *(empty)* | length | 2,000 |
| `qwen/qwen3.8-flash` | `AUTO_UNCOUNTED` | nest_cnt_3plus_items | 2 | 29 | *(empty)* | length | 2,000 |
| `qwen/qwen3.8-flash` | `TOON` | nest_sum_sku1020 | 2 | 10 | *(empty)* | length | 2,000 |
| `qwen/qwen3.8-flash` | `TOON` | nest_sum_sku1033 | 2 | 13 | *(empty)* | length | 2,000 |

## API errors (excluded from accuracy)

None.

## Validated summary and decision (added 2026-11-22)

Question: does writing each nested list with its item count (`3[a;b;c]`, like TOON's `items[3]`) fix the
truncations seen in LIVE_2PER_TYPE_ALL_MODELS.md? Run: all 26 nested_orders items × 6 models × 3 formats × 2 repeats = 936 calls,
max_tokens 2000. Every prompt hash matches `scripts/live_test_items_nested_counted.json`. No HTTP errors.

| Format | Correct | Truncated | Mean input | $/1k correct |
|---|---:|---:|---:|---:|
| TOON (reference) | 266/312 | 3 | 5,920 | 1.874 |
| AUTO without counts (current) | 264/312 | 3 | 3,341 | **1.198** |
| AUTO with counts | 261/312 | 3 | 3,450 | 1.238 |

Correct answers by question type (TOON / without counts / with counts): point 60/60/58, reverse 60/60/60, filter count 42/39/42,
sum 32/36/32, two-condition 36/33/33, null 36/36/36.

AUTO with counts vs AUTO without counts: 6 items only the counted form got right, 9 only the uncounted form got right (McNemar p = 0.61).
The counts fixed the question they target: "3 or more line items" went from 3 truncations to 3 correct answers (DeepSeek ×2, Qwen ×1).
They cost 4 answers on per-SKU quantity sums (GLM ×2, Qwen ×2), probably because the count sits next to the qty numbers.

**Decision: reverted.** Counts are not better overall and cost 3% more input on nested data. AUTO without counts matches TOON on
nested data here (264 vs 266, 3 truncations each) with 44% fewer input tokens. The 2-per-type run showed AUTO trailing TOON on
nested data (9 vs 10 of 12) because of single samples; with 26 items × 2 repeats the gap is 2 of 312.
