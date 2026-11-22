# JDogo 2.1 — Live OpenRouter Multi-Model Empirical Benchmark Report

> **Scientific Classification**: `MEASURED_LIVE`
> Raw per-call log: `benchmarks/results/live_runs/live_2per_type_all_models.jsonl` (run ids: 20261122T153051Z-b490d4).
> Accuracy = correct / scored calls. API errors (after retries) are excluded from the denominator and
> counted in *Errors*; empty answers are scored as incorrect and counted in *Empty*. Only the visible
> answer (`message.content`) is scored, never reasoning text. List cost = tokens × list price (cache-free).
> Billed cost includes prompt caching discounts when billed by OpenRouter.

> **Warning**: the smallest cell has only 12 scored calls. The 95% Wilson intervals below are wide;
> do not read differences between formats as significant unless their intervals separate.

## Results per model and format

| Provider | Model | Format | Accuracy | Correct/Scored | 95% CI | Errors | Empty | Truncated | Mean In | Mean Out | Mean Reasoning | Mean Cached | Median Latency | List cost / 1k calls | List cost / 1k correct | Billed (cache-affected) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Google | **Gemini 2.5 Flash**<br>`google/gemini-2.5-flash` | `AUTO_COMMIT_05f7ffa` | **67%** | 8/12 | 39–86% | 0 | 0 | 0 | 2,848 | 2 | 0 | 0 | 522 ms | $0.8594 | $1.2891 | $1.2891 |
| Google | **Gemini 2.5 Flash**<br>`google/gemini-2.5-flash` | `JDOGO_AUTO` | = LEGIBLE_KEYS (same prompt) | — | — | — | — | — | — | — | — | — | — | — | — | — |
| Google | **Gemini 2.5 Flash**<br>`google/gemini-2.5-flash` | `JDOGO_LEGIBLE` | **58%** | 7/12 | 32–81% | 0 | 0 | 0 | 2,509 | 2 | 0 | 510 | 431 ms | $0.7576 | $1.2987 | $1.0626 |
| Google | **Gemini 2.5 Flash**<br>`google/gemini-2.5-flash` | `JDOGO_LEGIBLE_KEYS` | **58%** | 7/12 | 32–81% | 0 | 0 | 0 | 2,925 | 2 | 0 | 511 | 452 ms | $0.8825 | $1.5129 | $1.2764 |
| Google | **Gemini 2.5 Flash**<br>`google/gemini-2.5-flash` | `JDOGO_STANDARD` | **50%** | 6/12 | 25–75% | 0 | 0 | 0 | 3,230 | 2 | 0 | 936 | 498 ms | $0.9737 | $1.9474 | $1.4420 |
| Google | **Gemini 2.5 Flash**<br>`google/gemini-2.5-flash` | `JSON` | **58%** | 7/12 | 32–81% | 0 | 0 | 0 | 4,515 | 2 | 0 | 1,703 | 492 ms | $1.3594 | $2.3304 | $1.5420 |
| Google | **Gemini 2.5 Flash**<br>`google/gemini-2.5-flash` | `TOON` | **67%** | 8/12 | 39–86% | 0 | 0 | 0 | 3,501 | 2 | 0 | 936 | 460 ms | $1.0550 | $1.5826 | $1.2034 |
| OpenAI | **GPT-4o-mini**<br>`openai/gpt-4o-mini` | `AUTO_COMMIT_05f7ffa` | **50%** | 6/12 | 25–75% | 0 | 0 | 0 | 2,008 | 2 | 0 | 0 | 738 ms | $0.3025 | $0.6050 | $0.6050 |
| OpenAI | **GPT-4o-mini**<br>`openai/gpt-4o-mini` | `JDOGO_AUTO` | = LEGIBLE_KEYS (same prompt) | — | — | — | — | — | — | — | — | — | — | — | — | — |
| OpenAI | **GPT-4o-mini**<br>`openai/gpt-4o-mini` | `JDOGO_LEGIBLE` | **42%** | 5/12 | 19–68% | 0 | 0 | 0 | 1,812 | 1 | 0 | 491 | 740 ms | $0.2725 | $0.6540 | $0.5657 |
| OpenAI | **GPT-4o-mini**<br>`openai/gpt-4o-mini` | `JDOGO_LEGIBLE_KEYS` | **42%** | 5/12 | 19–68% | 0 | 0 | 1 | 2,073 | 169 | 0 | 608 | 844 ms | $0.4123 | $0.9894 | $0.8800 |
| OpenAI | **GPT-4o-mini**<br>`openai/gpt-4o-mini` | `JDOGO_STANDARD` | **42%** | 5/12 | 19–68% | 0 | 0 | 0 | 2,343 | 1 | 0 | 843 | 740 ms | $0.3522 | $0.8452 | $0.6935 |
| OpenAI | **GPT-4o-mini**<br>`openai/gpt-4o-mini` | `JSON` | **33%** | 4/12 | 14–61% | 0 | 0 | 0 | 3,605 | 1 | 0 | 1,387 | 739 ms | $0.5416 | $1.6247 | $1.3127 |
| OpenAI | **GPT-4o-mini**<br>`openai/gpt-4o-mini` | `TOON` | **42%** | 5/12 | 19–68% | 0 | 0 | 0 | 2,633 | 1 | 0 | 672 | 778 ms | $0.3957 | $0.9498 | $0.8288 |
| Anthropic | **Claude Haiku 5.5**<br>`anthropic/claude-haiku-5.5` | `AUTO_COMMIT_05f7ffa` | **100%** | 12/12 | 76–100% | 0 | 0 | 0 | 2,852 | 285 | 281 | 0 | 1254 ms | $0.4279 | $0.4279 | $0.4279 |
| Anthropic | **Claude Haiku 5.5**<br>`anthropic/claude-haiku-5.5` | `JDOGO_AUTO` | = LEGIBLE_KEYS (same prompt) | — | — | — | — | — | — | — | — | — | — | — | — | — |
| Anthropic | **Claude Haiku 5.5**<br>`anthropic/claude-haiku-5.5` | `JDOGO_LEGIBLE` | **100%** | 12/12 | 76–100% | 0 | 0 | 0 | 2,559 | 402 | 397 | 0 | 1685 ms | $0.4567 | $0.4567 | $0.4567 |
| Anthropic | **Claude Haiku 5.5**<br>`anthropic/claude-haiku-5.5` | `JDOGO_LEGIBLE_KEYS` | **100%** | 12/12 | 76–100% | 0 | 0 | 0 | 2,914 | 334 | 330 | 0 | 1707 ms | $0.4587 | $0.4587 | $0.4587 |
| Anthropic | **Claude Haiku 5.5**<br>`anthropic/claude-haiku-5.5` | `JDOGO_STANDARD` | **92%** | 11/12 | 65–99% | 0 | 0 | 0 | 3,356 | 359 | 355 | 0 | 1320 ms | $0.5152 | $0.5621 | $0.5621 |
| Anthropic | **Claude Haiku 5.5**<br>`anthropic/claude-haiku-5.5` | `JSON` | **100%** | 12/12 | 76–100% | 0 | 0 | 0 | 5,548 | 261 | 257 | 0 | 1338 ms | $0.6855 | $0.6855 | $0.6855 |
| Anthropic | **Claude Haiku 5.5**<br>`anthropic/claude-haiku-5.5` | `TOON` | **100%** | 12/12 | 76–100% | 0 | 0 | 0 | 3,540 | 280 | 276 | 0 | 1700 ms | $0.4940 | $0.4940 | $0.4940 |
| OpenAI | **GPT-6.2 Sol**<br>`openai/gpt-6.2-sol` | `AUTO_COMMIT_05f7ffa` | **100%** | 12/12 | 76–100% | 0 | 0 | 0 | 2,006 | 19 | 13 | 0 | 1556 ms | $4.2005 | $4.2005 | $5.2023 |
| OpenAI | **GPT-6.2 Sol**<br>`openai/gpt-6.2-sol` | `JDOGO_AUTO` | = LEGIBLE_KEYS (same prompt) | — | — | — | — | — | — | — | — | — | — | — | — | — |
| OpenAI | **GPT-6.2 Sol**<br>`openai/gpt-6.2-sol` | `JDOGO_LEGIBLE` | **100%** | 12/12 | 76–100% | 0 | 0 | 0 | 1,811 | 19 | 13 | 0 | 1491 ms | $3.8115 | $3.8115 | $4.7156 |
| OpenAI | **GPT-6.2 Sol**<br>`openai/gpt-6.2-sol` | `JDOGO_LEGIBLE_KEYS` | **100%** | 12/12 | 76–100% | 0 | 0 | 0 | 2,072 | 21 | 15 | 0 | 1760 ms | $4.3533 | $4.3533 | $5.3879 |
| OpenAI | **GPT-6.2 Sol**<br>`openai/gpt-6.2-sol` | `JDOGO_STANDARD` | **100%** | 12/12 | 76–100% | 0 | 0 | 0 | 2,342 | 18 | 13 | 0 | 1582 ms | $4.8660 | $4.8660 | $6.0356 |
| OpenAI | **GPT-6.2 Sol**<br>`openai/gpt-6.2-sol` | `JSON` | **100%** | 12/12 | 76–100% | 0 | 0 | 0 | 3,604 | 20 | 14 | 0 | 1715 ms | $7.4080 | $7.4080 | $9.2087 |
| OpenAI | **GPT-6.2 Sol**<br>`openai/gpt-6.2-sol` | `TOON` | **100%** | 12/12 | 76–100% | 0 | 0 | 0 | 2,632 | 25 | 20 | 0 | 1456 ms | $5.5140 | $5.5140 | $6.8285 |
| Google | **Gemini 4 Carbon**<br>`google/gemini-4-carbon` | `AUTO_COMMIT_05f7ffa` | **100%** | 12/12 | 76–100% | 0 | 0 | 0 | 2,793 | 442 | 436 | 0 | 4595 ms | $10.0065 | $10.0065 | $10.0065 |
| Google | **Gemini 4 Carbon**<br>`google/gemini-4-carbon` | `JDOGO_AUTO` | = LEGIBLE_KEYS (same prompt) | — | — | — | — | — | — | — | — | — | — | — | — | — |
| Google | **Gemini 4 Carbon**<br>`google/gemini-4-carbon` | `JDOGO_LEGIBLE` | **100%** | 12/12 | 76–100% | 0 | 0 | 0 | 2,482 | 543 | 537 | 0 | 4351 ms | $10.3930 | $10.3930 | $10.3930 |
| Google | **Gemini 4 Carbon**<br>`google/gemini-4-carbon` | `JDOGO_LEGIBLE_KEYS` | **100%** | 12/12 | 76–100% | 0 | 0 | 0 | 2,870 | 345 | 339 | 0 | 4089 ms | $9.1892 | $9.1892 | $9.1892 |
| Google | **Gemini 4 Carbon**<br>`google/gemini-4-carbon` | `JDOGO_STANDARD` | **100%** | 12/12 | 76–100% | 0 | 0 | 0 | 3,154 | 429 | 423 | 0 | 4526 ms | $10.5987 | $10.5987 | $10.5987 |
| Google | **Gemini 4 Carbon**<br>`google/gemini-4-carbon` | `JSON` | **100%** | 12/12 | 76–100% | 0 | 0 | 0 | 4,433 | 434 | 428 | 0 | 5512 ms | $13.2058 | $13.2058 | $13.2058 |
| Google | **Gemini 4 Carbon**<br>`google/gemini-4-carbon` | `TOON` | **100%** | 12/12 | 76–100% | 0 | 0 | 0 | 3,437 | 373 | 367 | 0 | 4939 ms | $10.6068 | $10.6068 | $10.6068 |
| DeepSeek | **DeepSeek V4.1 Flash**<br>`deepseek/deepseek-v4.1-flash` | `AUTO_COMMIT_05f7ffa` | **92%** | 11/12 | 65–99% | 0 | 1 | 1 | 2,179 | 532 | 400 | 0 | 2252 ms | $0.2154 | $0.2350 | $0.6959 |
| DeepSeek | **DeepSeek V4.1 Flash**<br>`deepseek/deepseek-v4.1-flash` | `JDOGO_AUTO` | = LEGIBLE_KEYS (same prompt) | — | — | — | — | — | — | — | — | — | — | — | — | — |
| DeepSeek | **DeepSeek V4.1 Flash**<br>`deepseek/deepseek-v4.1-flash` | `JDOGO_LEGIBLE` | **83%** | 10/12 | 55–95% | 0 | 2 | 2 | 1,990 | 854 | 852 | 149 | 2918 ms | $0.2703 | $0.3244 | $0.7688 |
| DeepSeek | **DeepSeek V4.1 Flash**<br>`deepseek/deepseek-v4.1-flash` | `JDOGO_LEGIBLE_KEYS` | **100%** | 12/12 | 76–100% | 0 | 0 | 0 | 2,236 | 422 | 419 | 0 | 1866 ms | $0.1962 | $0.1962 | $0.6037 |
| DeepSeek | **DeepSeek V4.1 Flash**<br>`deepseek/deepseek-v4.1-flash` | `JDOGO_STANDARD` | **92%** | 11/12 | 65–99% | 0 | 1 | 1 | 2,551 | 486 | 483 | 256 | 1556 ms | $0.2247 | $0.2451 | $0.6299 |
| DeepSeek | **DeepSeek V4.1 Flash**<br>`deepseek/deepseek-v4.1-flash` | `JSON` | **100%** | 12/12 | 76–100% | 0 | 0 | 0 | 3,801 | 256 | 253 | 469 | 1385 ms | $0.2413 | $0.2413 | $0.7421 |
| DeepSeek | **DeepSeek V4.1 Flash**<br>`deepseek/deepseek-v4.1-flash` | `TOON` | **100%** | 12/12 | 76–100% | 0 | 0 | 0 | 2,766 | 374 | 371 | 0 | 1248 ms | $0.2132 | $0.2132 | $0.7199 |
| Z.ai (GLM) | **GLM 5.3 Flash**<br>`z-ai/glm-5.3-flash` | `AUTO_COMMIT_05f7ffa` | **83%** | 10/12 | 55–95% | 0 | 2 | 2 | 2,161 | 557 | 554 | 0 | 2070 ms | $0.1310 | $0.1572 | $0.6323 |
| Z.ai (GLM) | **GLM 5.3 Flash**<br>`z-ai/glm-5.3-flash` | `JDOGO_AUTO` | = LEGIBLE_KEYS (same prompt) | — | — | — | — | — | — | — | — | — | — | — | — | — |
| Z.ai (GLM) | **GLM 5.3 Flash**<br>`z-ai/glm-5.3-flash` | `JDOGO_LEGIBLE` | **83%** | 10/12 | 55–95% | 0 | 0 | 0 | 1,939 | 540 | 536 | 0 | 3074 ms | $0.1208 | $0.1449 | $0.5392 |
| Z.ai (GLM) | **GLM 5.3 Flash**<br>`z-ai/glm-5.3-flash` | `JDOGO_LEGIBLE_KEYS` | **100%** | 12/12 | 76–100% | 0 | 0 | 0 | 2,225 | 374 | 371 | 0 | 2000 ms | $0.1189 | $0.1189 | $0.4943 |
| Z.ai (GLM) | **GLM 5.3 Flash**<br>`z-ai/glm-5.3-flash` | `JDOGO_STANDARD` | **92%** | 11/12 | 65–99% | 0 | 1 | 1 | 2,497 | 465 | 462 | 0 | 2032 ms | $0.1371 | $0.1495 | $0.6027 |
| Z.ai (GLM) | **GLM 5.3 Flash**<br>`z-ai/glm-5.3-flash` | `JSON` | **100%** | 12/12 | 76–100% | 0 | 0 | 0 | 3,752 | 413 | 410 | 0 | 3062 ms | $0.1831 | $0.1831 | $0.7416 |
| Z.ai (GLM) | **GLM 5.3 Flash**<br>`z-ai/glm-5.3-flash` | `TOON` | **100%** | 12/12 | 76–100% | 0 | 0 | 0 | 2,790 | 419 | 412 | 0 | 2068 ms | $0.1451 | $0.1451 | $0.5285 |
| Qwen | **Qwen3.8 Flash**<br>`qwen/qwen3.8-flash` | `AUTO_COMMIT_05f7ffa` | **92%** | 11/12 | 65–99% | 0 | 1 | 1 | 2,782 | 632 | 628 | 0 | 3096 ms | $0.7143 | $0.7792 | $0.7792 |
| Qwen | **Qwen3.8 Flash**<br>`qwen/qwen3.8-flash` | `JDOGO_AUTO` | = LEGIBLE_KEYS (same prompt) | — | — | — | — | — | — | — | — | — | — | — | — | — |
| Qwen | **Qwen3.8 Flash**<br>`qwen/qwen3.8-flash` | `JDOGO_LEGIBLE` | **92%** | 11/12 | 65–99% | 0 | 1 | 1 | 2,480 | 805 | 801 | 149 | 3098 ms | $0.7506 | $0.8188 | $0.7970 |
| Qwen | **Qwen3.8 Flash**<br>`qwen/qwen3.8-flash` | `JDOGO_LEGIBLE_KEYS` | **83%** | 10/12 | 55–95% | 0 | 2 | 2 | 2,846 | 541 | 537 | 0 | 3100 ms | $0.6811 | $0.8173 | $0.8173 |
| Qwen | **Qwen3.8 Flash**<br>`qwen/qwen3.8-flash` | `JDOGO_STANDARD` | **83%** | 10/12 | 55–95% | 0 | 2 | 2 | 3,117 | 557 | 554 | 0 | 3075 ms | $0.7295 | $0.8754 | $0.8754 |
| Qwen | **Qwen3.8 Flash**<br>`qwen/qwen3.8-flash` | `JSON` | **100%** | 12/12 | 76–100% | 0 | 0 | 0 | 4,365 | 362 | 358 | 448 | 3094 ms | $0.8250 | $0.8250 | $0.7650 |
| Qwen | **Qwen3.8 Flash**<br>`qwen/qwen3.8-flash` | `TOON` | **100%** | 12/12 | 76–100% | 0 | 0 | 0 | 3,421 | 428 | 423 | 597 | 3093 ms | $0.7143 | $0.7143 | $0.6343 |
| Mistral AI | **Mistral Large 4**<br>`mistralai/mistral-large-4-0` | `AUTO_COMMIT_05f7ffa` | **75%** | 9/12 | 47–91% | 0 | 3 | 3 | 2,045 | 1,046 | 1,042 | 0 | 3092 ms | $3.6271 | $4.8361 | $4.9827 |
| Mistral AI | **Mistral Large 4**<br>`mistralai/mistral-large-4-0` | `JDOGO_AUTO` | = LEGIBLE_KEYS (same prompt) | — | — | — | — | — | — | — | — | — | — | — | — | — |
| Mistral AI | **Mistral Large 4**<br>`mistralai/mistral-large-4-0` | `JDOGO_LEGIBLE` | **75%** | 9/12 | 47–91% | 0 | 3 | 3 | 1,853 | 919 | 916 | 213 | 3093 ms | $3.2269 | $4.3026 | $4.2973 |
| Mistral AI | **Mistral Large 4**<br>`mistralai/mistral-large-4-0` | `JDOGO_LEGIBLE_KEYS` | **83%** | 10/12 | 55–95% | 0 | 2 | 2 | 2,083 | 700 | 696 | 256 | 3074 ms | $2.9273 | $3.5128 | $3.3918 |
| Mistral AI | **Mistral Large 4**<br>`mistralai/mistral-large-4-0` | `JDOGO_STANDARD` | **83%** | 10/12 | 55–95% | 0 | 2 | 2 | 2,338 | 649 | 645 | 299 | 3096 ms | $2.9984 | $3.5981 | $3.5544 |
| Mistral AI | **Mistral Large 4**<br>`mistralai/mistral-large-4-0` | `JSON` | **92%** | 11/12 | 65–99% | 0 | 1 | 1 | 3,581 | 699 | 695 | 469 | 3160 ms | $3.9750 | $4.3364 | $4.0688 |
| Mistral AI | **Mistral Large 4**<br>`mistralai/mistral-large-4-0` | `TOON` | **92%** | 11/12 | 65–99% | 0 | 1 | 1 | 2,622 | 493 | 489 | 128 | 3095 ms | $2.8698 | $3.1307 | $3.2913 |
| xAI (Grok) | **Grok 4.5**<br>`x-ai/grok-4.5` | `AUTO_COMMIT_05f7ffa` | **100%** | 12/12 | 76–100% | 0 | 0 | 0 | 2,257 | 926 | 924 | 128 | 3095 ms | $10.0670 | $10.0670 | $9.8494 |
| xAI (Grok) | **Grok 4.5**<br>`x-ai/grok-4.5` | `JDOGO_AUTO` | = LEGIBLE_KEYS (same prompt) | — | — | — | — | — | — | — | — | — | — | — | — | — |
| xAI (Grok) | **Grok 4.5**<br>`x-ai/grok-4.5` | `JDOGO_LEGIBLE` | **92%** | 11/12 | 65–99% | 0 | 0 | 0 | 2,059 | 1,053 | 1,052 | 128 | 3094 ms | $10.4352 | $11.3838 | $11.1464 |
| xAI (Grok) | **Grok 4.5**<br>`x-ai/grok-4.5` | `JDOGO_LEGIBLE_KEYS` | **100%** | 12/12 | 76–100% | 0 | 0 | 0 | 2,338 | 700 | 698 | 256 | 3092 ms | $8.8725 | $8.8725 | $8.4373 |
| xAI (Grok) | **Grok 4.5**<br>`x-ai/grok-4.5` | `JDOGO_STANDARD` | **100%** | 12/12 | 76–100% | 0 | 0 | 0 | 2,610 | 883 | 882 | 128 | 3094 ms | $10.5180 | $10.5180 | $10.3004 |
| xAI (Grok) | **Grok 4.5**<br>`x-ai/grok-4.5` | `JSON` | **100%** | 12/12 | 76–100% | 0 | 0 | 0 | 4,359 | 407 | 406 | 128 | 3094 ms | $11.1595 | $11.1595 | $10.9419 |
| xAI (Grok) | **Grok 4.5**<br>`x-ai/grok-4.5` | `TOON` | **100%** | 12/12 | 76–100% | 0 | 0 | 0 | 2,956 | 465 | 464 | 128 | 3030 ms | $8.7050 | $8.7050 | $8.4874 |
| Moonshot AI | **Kimi K3.1 Pro**<br>`moonshotai/kimi-k3.1-pro` | `AUTO_COMMIT_05f7ffa` | **100%** | 12/12 | 76–100% | 0 | 0 | 0 | 2,112 | 212 | 200 | 32 | 1468 ms | $2.3942 | $2.3942 | $5.8860 |
| Moonshot AI | **Kimi K3.1 Pro**<br>`moonshotai/kimi-k3.1-pro` | `JDOGO_AUTO` | = LEGIBLE_KEYS (same prompt) | — | — | — | — | — | — | — | — | — | — | — | — | — |
| Moonshot AI | **Kimi K3.1 Pro**<br>`moonshotai/kimi-k3.1-pro` | `JDOGO_LEGIBLE` | **100%** | 12/12 | 76–100% | 0 | 0 | 0 | 1,930 | 325 | 313 | 149 | 1824 ms | $3.3454 | $3.3454 | $6.7705 |
| Moonshot AI | **Kimi K3.1 Pro**<br>`moonshotai/kimi-k3.1-pro` | `JDOGO_LEGIBLE_KEYS` | **100%** | 12/12 | 76–100% | 0 | 0 | 0 | 2,157 | 231 | 218 | 133 | 1862 ms | $2.5736 | $2.5736 | $5.9981 |
| Moonshot AI | **Kimi K3.1 Pro**<br>`moonshotai/kimi-k3.1-pro` | `JDOGO_STANDARD` | **100%** | 12/12 | 76–100% | 0 | 0 | 0 | 2,453 | 314 | 302 | 27 | 1835 ms | $3.3786 | $3.3786 | $6.7664 |
| Moonshot AI | **Kimi K3.1 Pro**<br>`moonshotai/kimi-k3.1-pro` | `JSON` | **100%** | 12/12 | 76–100% | 0 | 0 | 0 | 3,698 | 204 | 192 | 325 | 1556 ms | $2.7159 | $2.7159 | $7.4132 |
| Moonshot AI | **Kimi K3.1 Pro**<br>`moonshotai/kimi-k3.1-pro` | `TOON` | **100%** | 12/12 | 76–100% | 0 | 0 | 0 | 2,720 | 221 | 208 | 32 | 1936 ms | $2.6212 | $2.6212 | $6.3775 |
| Meta | **Llama 4 Maverick**<br>`meta-llama/llama-4-maverick` | `AUTO_COMMIT_05f7ffa` | **75%** | 9/12 | 47–91% | 0 | 0 | 1 | 2,022 | 485 | 0 | 0 | 3092 ms | $1.1933 | $1.5910 | $1.5910 |
| Meta | **Llama 4 Maverick**<br>`meta-llama/llama-4-maverick` | `JDOGO_AUTO` | = LEGIBLE_KEYS (same prompt) | — | — | — | — | — | — | — | — | — | — | — | — | — |
| Meta | **Llama 4 Maverick**<br>`meta-llama/llama-4-maverick` | `JDOGO_LEGIBLE` | **67%** | 8/12 | 39–86% | 0 | 0 | 0 | 1,827 | 450 | 0 | 0 | 3092 ms | $1.0893 | $1.6339 | $1.6339 |
| Meta | **Llama 4 Maverick**<br>`meta-llama/llama-4-maverick` | `JDOGO_LEGIBLE_KEYS` | **92%** | 11/12 | 65–99% | 0 | 0 | 0 | 2,087 | 308 | 0 | 0 | 2908 ms | $1.0381 | $1.1324 | $1.1324 |
| Meta | **Llama 4 Maverick**<br>`meta-llama/llama-4-maverick` | `JDOGO_STANDARD` | **75%** | 9/12 | 47–91% | 0 | 0 | 0 | 2,358 | 316 | 0 | 0 | 3080 ms | $1.1410 | $1.5214 | $1.5214 |
| Meta | **Llama 4 Maverick**<br>`meta-llama/llama-4-maverick` | `JSON` | **75%** | 9/12 | 47–91% | 0 | 0 | 1 | 3,613 | 312 | 0 | 0 | 1492 ms | $1.5764 | $2.1019 | $2.1019 |
| Meta | **Llama 4 Maverick**<br>`meta-llama/llama-4-maverick` | `TOON` | **92%** | 11/12 | 65–99% | 0 | 0 | 0 | 2,643 | 231 | 0 | 0 | 1558 ms | $1.1562 | $1.2613 | $1.2613 |

## Paired Format Comparisons vs TOON (Exact McNemar Test)

> Evaluated across matched `(case, repeat)` pairs where both formats received scored responses.
> **b**: Format correct, TOON incorrect. **c**: Format incorrect, TOON correct.
> **Diff**: Accuracy(Format) - Accuracy(TOON) with 95% paired Wald CI.
> **p-value**: Exact two-sided binomial McNemar test ($H_0$: equal accuracy).

| Model | Comparison | Matched Pairs ($n$) | Format Acc | TOON Acc | Diff ($\hat{d}$) | 95% CI for Diff | Discordant ($b$ / $c$) | Exact McNemar $p$ | Significant? |
|---|---|---|---|---|---|---|---|---|---|
| `google/gemini-2.5-flash` | `JDOGO_LEGIBLE` vs `TOON` | 12 | 58.3% | 66.7% | -8.3% | [-24.0%, +7.3%] | b=0, c=1 | 1.0000 | No ($p \ge 0.05$) |
| `google/gemini-2.5-flash` | `JDOGO_LEGIBLE_KEYS` vs `TOON` | 12 | 58.3% | 66.7% | -8.3% | [-24.0%, +7.3%] | b=0, c=1 | 1.0000 | No ($p \ge 0.05$) |
| `openai/gpt-4o-mini` | `JDOGO_LEGIBLE` vs `TOON` | 12 | 41.7% | 41.7% | +0.0% | [+0.0%, +0.0%] | b=0, c=0 | 1.0000 | No ($p \ge 0.05$) |
| `openai/gpt-4o-mini` | `JDOGO_LEGIBLE_KEYS` vs `TOON` | 12 | 41.7% | 41.7% | +0.0% | [+0.0%, +0.0%] | b=0, c=0 | 1.0000 | No ($p \ge 0.05$) |
| `anthropic/claude-haiku-5.5` | `JDOGO_LEGIBLE` vs `TOON` | 12 | 100.0% | 100.0% | +0.0% | [+0.0%, +0.0%] | b=0, c=0 | 1.0000 | No ($p \ge 0.05$) |
| `anthropic/claude-haiku-5.5` | `JDOGO_LEGIBLE_KEYS` vs `TOON` | 12 | 100.0% | 100.0% | +0.0% | [+0.0%, +0.0%] | b=0, c=0 | 1.0000 | No ($p \ge 0.05$) |
| `openai/gpt-6.2-sol` | `JDOGO_LEGIBLE` vs `TOON` | 12 | 100.0% | 100.0% | +0.0% | [+0.0%, +0.0%] | b=0, c=0 | 1.0000 | No ($p \ge 0.05$) |
| `openai/gpt-6.2-sol` | `JDOGO_LEGIBLE_KEYS` vs `TOON` | 12 | 100.0% | 100.0% | +0.0% | [+0.0%, +0.0%] | b=0, c=0 | 1.0000 | No ($p \ge 0.05$) |
| `google/gemini-4-carbon` | `JDOGO_LEGIBLE` vs `TOON` | 12 | 100.0% | 100.0% | +0.0% | [+0.0%, +0.0%] | b=0, c=0 | 1.0000 | No ($p \ge 0.05$) |
| `google/gemini-4-carbon` | `JDOGO_LEGIBLE_KEYS` vs `TOON` | 12 | 100.0% | 100.0% | +0.0% | [+0.0%, +0.0%] | b=0, c=0 | 1.0000 | No ($p \ge 0.05$) |
| `deepseek/deepseek-v4.1-flash` | `JDOGO_LEGIBLE` vs `TOON` | 12 | 83.3% | 100.0% | -16.7% | [-37.8%, +4.4%] | b=0, c=2 | 0.5000 | No ($p \ge 0.05$) |
| `deepseek/deepseek-v4.1-flash` | `JDOGO_LEGIBLE_KEYS` vs `TOON` | 12 | 100.0% | 100.0% | +0.0% | [+0.0%, +0.0%] | b=0, c=0 | 1.0000 | No ($p \ge 0.05$) |
| `z-ai/glm-5.3-flash` | `JDOGO_LEGIBLE` vs `TOON` | 12 | 83.3% | 100.0% | -16.7% | [-37.8%, +4.4%] | b=0, c=2 | 0.5000 | No ($p \ge 0.05$) |
| `z-ai/glm-5.3-flash` | `JDOGO_LEGIBLE_KEYS` vs `TOON` | 12 | 100.0% | 100.0% | +0.0% | [+0.0%, +0.0%] | b=0, c=0 | 1.0000 | No ($p \ge 0.05$) |
| `qwen/qwen3.8-flash` | `JDOGO_LEGIBLE` vs `TOON` | 12 | 91.7% | 100.0% | -8.3% | [-24.0%, +7.3%] | b=0, c=1 | 1.0000 | No ($p \ge 0.05$) |
| `qwen/qwen3.8-flash` | `JDOGO_LEGIBLE_KEYS` vs `TOON` | 12 | 83.3% | 100.0% | -16.7% | [-37.8%, +4.4%] | b=0, c=2 | 0.5000 | No ($p \ge 0.05$) |
| `mistralai/mistral-large-4-0` | `JDOGO_LEGIBLE` vs `TOON` | 12 | 75.0% | 91.7% | -16.7% | [-47.9%, +14.6%] | b=1, c=3 | 0.6250 | No ($p \ge 0.05$) |
| `mistralai/mistral-large-4-0` | `JDOGO_LEGIBLE_KEYS` vs `TOON` | 12 | 83.3% | 91.7% | -8.3% | [-24.0%, +7.3%] | b=0, c=1 | 1.0000 | No ($p \ge 0.05$) |
| `x-ai/grok-4.5` | `JDOGO_LEGIBLE` vs `TOON` | 12 | 91.7% | 100.0% | -8.3% | [-24.0%, +7.3%] | b=0, c=1 | 1.0000 | No ($p \ge 0.05$) |
| `x-ai/grok-4.5` | `JDOGO_LEGIBLE_KEYS` vs `TOON` | 12 | 100.0% | 100.0% | +0.0% | [+0.0%, +0.0%] | b=0, c=0 | 1.0000 | No ($p \ge 0.05$) |
| `moonshotai/kimi-k3.1-pro` | `JDOGO_LEGIBLE` vs `TOON` | 12 | 100.0% | 100.0% | +0.0% | [+0.0%, +0.0%] | b=0, c=0 | 1.0000 | No ($p \ge 0.05$) |
| `moonshotai/kimi-k3.1-pro` | `JDOGO_LEGIBLE_KEYS` vs `TOON` | 12 | 100.0% | 100.0% | +0.0% | [+0.0%, +0.0%] | b=0, c=0 | 1.0000 | No ($p \ge 0.05$) |
| `meta-llama/llama-4-maverick` | `JDOGO_LEGIBLE` vs `TOON` | 12 | 66.7% | 91.7% | -25.0% | [-49.5%, -0.5%] | b=0, c=3 | 0.2500 | No ($p \ge 0.05$) |
| `meta-llama/llama-4-maverick` | `JDOGO_LEGIBLE_KEYS` vs `TOON` | 12 | 91.7% | 91.7% | +0.0% | [+0.0%, +0.0%] | b=0, c=0 | 1.0000 | No ($p \ge 0.05$) |

## Incorrect and empty answers

| Model | Format | Case | Rep | Expected | Got (content) | Finish | Out tk |
|---|---|---|---|---|---|---|---|
| `google/gemini-2.5-flash` | `AUTO_COMMIT_05f7ffa` | inv_cnt_electronics | 1 | 20 | 40 | stop | 2 |
| `google/gemini-2.5-flash` | `JSON` | nest_cnt_3plus_items | 1 | 29 | 23 | stop | 2 |
| `google/gemini-2.5-flash` | `AUTO_COMMIT_05f7ffa` | nest_cnt_3plus_items | 1 | 29 | 25 | stop | 2 |
| `google/gemini-2.5-flash` | `JDOGO_LEGIBLE_KEYS` | nest_cnt_3plus_items | 1 | 29 | 30 | stop | 2 |
| `google/gemini-2.5-flash` | `JDOGO_STANDARD` | nest_cnt_3plus_items | 1 | 29 | 25 | stop | 2 |
| `google/gemini-2.5-flash` | `JDOGO_LEGIBLE` | nest_cnt_3plus_items | 1 | 29 | 25 | stop | 2 |
| `google/gemini-2.5-flash` | `TOON` | nest_cnt_3plus_items | 1 | 29 | 30 | stop | 2 |
| `google/gemini-2.5-flash` | `AUTO_COMMIT_05f7ffa` | sparse_sum_click | 1 | 26281 | 21681 | stop | 5 |
| `google/gemini-2.5-flash` | `JSON` | sparse_sum_click | 1 | 26281 | 14527 | stop | 5 |
| `google/gemini-2.5-flash` | `JDOGO_LEGIBLE` | sparse_sum_click | 1 | 26281 | 1950 | stop | 4 |
| `google/gemini-2.5-flash` | `JDOGO_STANDARD` | sparse_sum_click | 1 | 26281 | 1950 | stop | 4 |
| `google/gemini-2.5-flash` | `TOON` | sparse_sum_click | 1 | 26281 | 9324 | stop | 4 |
| `google/gemini-2.5-flash` | `JDOGO_LEGIBLE_KEYS` | sparse_sum_click | 1 | 26281 | 17573 | stop | 5 |
| `google/gemini-2.5-flash` | `JDOGO_STANDARD` | users_sum_id_analyst | 1 | 990 | 1080 | stop | 4 |
| `google/gemini-2.5-flash` | `JSON` | users_sum_id_analyst | 1 | 990 | 1080 | stop | 4 |
| `google/gemini-2.5-flash` | `JDOGO_LEGIBLE_KEYS` | users_sum_id_analyst | 1 | 990 | 2450 | stop | 4 |
| `google/gemini-2.5-flash` | `AUTO_COMMIT_05f7ffa` | users_sum_id_analyst | 1 | 990 | 1275 | stop | 4 |
| `google/gemini-2.5-flash` | `TOON` | users_sum_id_analyst | 1 | 990 | 1200 | stop | 4 |
| `google/gemini-2.5-flash` | `JDOGO_LEGIBLE` | users_sum_id_analyst | 1 | 990 | 1020 | stop | 4 |
| `google/gemini-2.5-flash` | `JDOGO_LEGIBLE_KEYS` | ledger_two_ACC_1_settled | 1 | 4 | 6 | stop | 1 |
| `google/gemini-2.5-flash` | `JDOGO_STANDARD` | ledger_two_ACC_1_settled | 1 | 4 | 8 | stop | 1 |
| `google/gemini-2.5-flash` | `JDOGO_LEGIBLE` | ledger_two_ACC_1_settled | 1 | 4 | 10 | stop | 2 |
| `google/gemini-2.5-flash` | `JSON` | ledger_two_ACC_1_settled | 1 | 4 | 5 | stop | 1 |
| `google/gemini-2.5-flash` | `JSON` | people_two_london_mgr | 1 | 2 | 3 | stop | 1 |
| `google/gemini-2.5-flash` | `JDOGO_LEGIBLE` | people_two_london_mgr | 1 | 2 | 4 | stop | 1 |
| `google/gemini-2.5-flash` | `JDOGO_STANDARD` | people_two_london_mgr | 1 | 2 | 4 | stop | 1 |
| `google/gemini-2.5-flash` | `JDOGO_LEGIBLE_KEYS` | people_two_london_mgr | 1 | 2 | 3 | stop | 1 |
| `google/gemini-2.5-flash` | `TOON` | people_two_london_mgr | 1 | 2 | 3 | stop | 1 |
| `google/gemini-2.5-flash` | `JDOGO_STANDARD` | orders_not_null_notes | 1 | 60 | 50 | stop | 2 |
| `openai/gpt-4o-mini` | `JSON` | orders_rev_14 | 1 | RETURNED | SHIPPED | stop | 3 |
| `openai/gpt-4o-mini` | `JDOGO_LEGIBLE_KEYS` | inv_cnt_electronics | 1 | 20 | 40 | stop | 1 |
| `openai/gpt-4o-mini` | `JDOGO_LEGIBLE` | inv_cnt_electronics | 1 | 20 | 30 | stop | 1 |
| `openai/gpt-4o-mini` | `TOON` | inv_cnt_electronics | 1 | 20 | 42 | stop | 1 |
| `openai/gpt-4o-mini` | `AUTO_COMMIT_05f7ffa` | inv_cnt_electronics | 1 | 20 | 30 | stop | 1 |
| `openai/gpt-4o-mini` | `JDOGO_STANDARD` | inv_cnt_electronics | 1 | 20 | 42 | stop | 1 |
| `openai/gpt-4o-mini` | `JSON` | inv_cnt_electronics | 1 | 20 | 40 | stop | 1 |
| `openai/gpt-4o-mini` | `JDOGO_LEGIBLE_KEYS` | nest_cnt_3plus_items | 1 | 29 | 22 | stop | 1 |
| `openai/gpt-4o-mini` | `JSON` | nest_cnt_3plus_items | 1 | 29 | 22 | stop | 1 |
| `openai/gpt-4o-mini` | `AUTO_COMMIT_05f7ffa` | nest_cnt_3plus_items | 1 | 29 | 18 | stop | 1 |
| `openai/gpt-4o-mini` | `TOON` | nest_cnt_3plus_items | 1 | 29 | 24 | stop | 1 |
| `openai/gpt-4o-mini` | `JDOGO_STANDARD` | nest_cnt_3plus_items | 1 | 29 | 24 | stop | 1 |
| `openai/gpt-4o-mini` | `JDOGO_LEGIBLE` | nest_cnt_3plus_items | 1 | 29 | 26 | stop | 1 |
| `openai/gpt-4o-mini` | `JDOGO_LEGIBLE_KEYS` | sparse_sum_click | 1 | 26281 | The total duration_ms of events with type click is 32,000. | stop | 15 |
| `openai/gpt-4o-mini` | `JDOGO_STANDARD` | sparse_sum_click | 1 | 26281 | 20234 | stop | 2 |
| `openai/gpt-4o-mini` | `JSON` | sparse_sum_click | 1 | 26281 | 40080 | stop | 2 |
| `openai/gpt-4o-mini` | `AUTO_COMMIT_05f7ffa` | sparse_sum_click | 1 | 26281 | 18680 | stop | 2 |
| `openai/gpt-4o-mini` | `JDOGO_LEGIBLE` | sparse_sum_click | 1 | 26281 | 20280 | stop | 2 |
| `openai/gpt-4o-mini` | `TOON` | sparse_sum_click | 1 | 26281 | 100,000 | stop | 3 |
| `openai/gpt-4o-mini` | `TOON` | users_sum_id_analyst | 1 | 990 | 2500 | stop | 2 |
| `openai/gpt-4o-mini` | `AUTO_COMMIT_05f7ffa` | users_sum_id_analyst | 1 | 990 | The sum of ids for all users with the role Analyst is 246. | stop | 15 |
| `openai/gpt-4o-mini` | `JSON` | users_sum_id_analyst | 1 | 990 | 400 | stop | 1 |
| `openai/gpt-4o-mini` | `JDOGO_STANDARD` | users_sum_id_analyst | 1 | 990 | 400 | stop | 1 |
| `openai/gpt-4o-mini` | `JDOGO_LEGIBLE` | users_sum_id_analyst | 1 | 990 | 2500 | stop | 2 |
| `openai/gpt-4o-mini` | `JDOGO_LEGIBLE_KEYS` | users_sum_id_analyst | 1 | 990 | The sum of ids for all users with the role Analyst is  2 + 7 + 12 + 17 + 22 + 27 + 32 + 37 + 42 + 47 + 52 + 57 + 62 + 67 | length | 2,000 |
| `openai/gpt-4o-mini` | `JDOGO_STANDARD` | ledger_two_ACC_1_settled | 1 | 4 | 10 | stop | 1 |
| `openai/gpt-4o-mini` | `JSON` | ledger_two_ACC_1_settled | 1 | 4 | 3 | stop | 1 |
| `openai/gpt-4o-mini` | `TOON` | ledger_two_ACC_1_settled | 1 | 4 | 3 | stop | 1 |
| `openai/gpt-4o-mini` | `JDOGO_LEGIBLE` | ledger_two_ACC_1_settled | 1 | 4 | 20 | stop | 1 |
| `openai/gpt-4o-mini` | `JDOGO_LEGIBLE_KEYS` | ledger_two_ACC_1_settled | 1 | 4 | 10 | stop | 1 |
| `openai/gpt-4o-mini` | `AUTO_COMMIT_05f7ffa` | ledger_two_ACC_1_settled | 1 | 4 | 10 | stop | 1 |
| `openai/gpt-4o-mini` | `JDOGO_LEGIBLE_KEYS` | people_two_london_mgr | 1 | 2 | 3 | stop | 1 |
| `openai/gpt-4o-mini` | `JDOGO_LEGIBLE` | people_two_london_mgr | 1 | 2 | 3 | stop | 1 |
| `openai/gpt-4o-mini` | `JSON` | people_two_london_mgr | 1 | 2 | 3 | stop | 1 |
| `openai/gpt-4o-mini` | `JDOGO_STANDARD` | people_two_london_mgr | 1 | 2 | 5 | stop | 1 |
| `openai/gpt-4o-mini` | `TOON` | people_two_london_mgr | 1 | 2 | 5 | stop | 1 |
| `openai/gpt-4o-mini` | `JDOGO_STANDARD` | orders_not_null_notes | 1 | 60 | 40 | stop | 1 |
| `openai/gpt-4o-mini` | `JDOGO_LEGIBLE_KEYS` | orders_not_null_notes | 1 | 60 | 54 | stop | 1 |
| `openai/gpt-4o-mini` | `JSON` | orders_not_null_notes | 1 | 60 | 42 | stop | 1 |
| `openai/gpt-4o-mini` | `JDOGO_LEGIBLE` | orders_not_null_notes | 1 | 60 | 40 | stop | 1 |
| `openai/gpt-4o-mini` | `AUTO_COMMIT_05f7ffa` | orders_not_null_notes | 1 | 60 | 34 | stop | 1 |
| `openai/gpt-4o-mini` | `TOON` | orders_not_null_notes | 1 | 60 | 40 | stop | 1 |
| `anthropic/claude-haiku-5.5` | `JDOGO_STANDARD` | sparse_sum_click | 1 | 26281 | 21398 | stop | 1,400 |
| `deepseek/deepseek-v4.1-flash` | `AUTO_COMMIT_05f7ffa` | sparse_sum_click | 1 | 26281 | *(empty)* | length | 2,000 |
| `deepseek/deepseek-v4.1-flash` | `JDOGO_STANDARD` | sparse_sum_click | 1 | 26281 | *(empty)* | length | 2,000 |
| `deepseek/deepseek-v4.1-flash` | `JDOGO_LEGIBLE` | sparse_sum_click | 1 | 26281 | *(empty)* | length | 2,000 |
| `deepseek/deepseek-v4.1-flash` | `JDOGO_LEGIBLE` | orders_not_null_notes | 1 | 60 | *(empty)* | length | 2,000 |
| `z-ai/glm-5.3-flash` | `AUTO_COMMIT_05f7ffa` | nest_cnt_3plus_items | 1 | 29 | *(empty)* | length | 2,000 |
| `z-ai/glm-5.3-flash` | `JDOGO_STANDARD` | sparse_sum_click | 1 | 26281 | *(empty)* | length | 2,000 |
| `z-ai/glm-5.3-flash` | `JDOGO_LEGIBLE` | sparse_sum_click | 1 | 26281 | 5887 | stop | 981 |
| `z-ai/glm-5.3-flash` | `JDOGO_LEGIBLE` | people_two_london_mgr | 1 | 2 | 3 | stop | 356 |
| `z-ai/glm-5.3-flash` | `AUTO_COMMIT_05f7ffa` | orders_not_null_notes | 1 | 60 | *(empty)* | length | 2,000 |
| `qwen/qwen3.8-flash` | `JDOGO_STANDARD` | nest_cnt_3plus_items | 1 | 29 | *(empty)* | length | 2,000 |
| `qwen/qwen3.8-flash` | `JDOGO_LEGIBLE_KEYS` | nest_cnt_3plus_items | 1 | 29 | *(empty)* | length | 2,000 |
| `qwen/qwen3.8-flash` | `AUTO_COMMIT_05f7ffa` | sparse_sum_click | 1 | 26281 | *(empty)* | length | 2,000 |
| `qwen/qwen3.8-flash` | `JDOGO_LEGIBLE_KEYS` | sparse_sum_click | 1 | 26281 | *(empty)* | length | 2,000 |
| `qwen/qwen3.8-flash` | `JDOGO_LEGIBLE` | sparse_sum_click | 1 | 26281 | *(empty)* | length | 2,000 |
| `qwen/qwen3.8-flash` | `JDOGO_STANDARD` | sparse_sum_click | 1 | 26281 | *(empty)* | length | 2,000 |
| `mistralai/mistral-large-4-0` | `JDOGO_LEGIBLE` | inv_cnt_electronics | 1 | 20 | *(empty)* | length | 2,000 |
| `mistralai/mistral-large-4-0` | `JDOGO_STANDARD` | inv_cnt_electronics | 1 | 20 | *(empty)* | length | 2,000 |
| `mistralai/mistral-large-4-0` | `AUTO_COMMIT_05f7ffa` | nest_cnt_3plus_items | 1 | 29 | *(empty)* | length | 2,000 |
| `mistralai/mistral-large-4-0` | `JDOGO_STANDARD` | sparse_sum_click | 1 | 26281 | *(empty)* | length | 2,000 |
| `mistralai/mistral-large-4-0` | `JDOGO_LEGIBLE` | sparse_sum_click | 1 | 26281 | *(empty)* | length | 2,000 |
| `mistralai/mistral-large-4-0` | `JDOGO_LEGIBLE_KEYS` | sparse_sum_click | 1 | 26281 | *(empty)* | length | 2,000 |
| `mistralai/mistral-large-4-0` | `AUTO_COMMIT_05f7ffa` | sparse_sum_click | 1 | 26281 | *(empty)* | length | 2,000 |
| `mistralai/mistral-large-4-0` | `JDOGO_LEGIBLE` | users_sum_id_analyst | 1 | 990 | *(empty)* | length | 2,000 |
| `mistralai/mistral-large-4-0` | `AUTO_COMMIT_05f7ffa` | people_two_london_mgr | 1 | 2 | *(empty)* | length | 2,000 |
| `mistralai/mistral-large-4-0` | `TOON` | orders_not_null_notes | 1 | 60 | *(empty)* | length | 2,000 |
| `mistralai/mistral-large-4-0` | `JDOGO_LEGIBLE_KEYS` | orders_not_null_notes | 1 | 60 | *(empty)* | length | 2,000 |
| `mistralai/mistral-large-4-0` | `JSON` | orders_not_null_notes | 1 | 60 | *(empty)* | length | 2,000 |
| `x-ai/grok-4.5` | `JDOGO_LEGIBLE` | orders_not_null_notes | 1 | 60 | 47 | stop | 2,623 |
| `meta-llama/llama-4-maverick` | `JDOGO_LEGIBLE` | orders_rev_14 | 1 | RETURNED | To solve this problem, we need to find the order for customer `CUST_24` where `order_id` ends with `'0014'`, and then de | stop | 257 |
| `meta-llama/llama-4-maverick` | `AUTO_COMMIT_05f7ffa` | nest_cnt_3plus_items | 1 | 29 | To solve this problem, we need to count the number of orders that have 3 or more line items.  1. **Read the data**: The  | length | 2,000 |
| `meta-llama/llama-4-maverick` | `JDOGO_LEGIBLE` | nest_cnt_3plus_items | 1 | 29 | To solve this problem, we need to count the number of orders that have 3 or more line items.  Let's analyze the given da | stop | 350 |
| `meta-llama/llama-4-maverick` | `JDOGO_STANDARD` | nest_cnt_3plus_items | 1 | 29 | To solve this problem, we need to count the number of orders that have 3 or more line items.  Let's analyze the given da | stop | 367 |
| `meta-llama/llama-4-maverick` | `JDOGO_STANDARD` | sparse_sum_click | 1 | 26281 | To find the total `duration_ms` of events with type `click`, we need to sum up the `duration_ms` values for all rows whe | stop | 763 |
| `meta-llama/llama-4-maverick` | `JDOGO_LEGIBLE` | sparse_sum_click | 1 | 26281 | To find the total `duration_ms` of events with type `click`, we need to sum up the `duration_ms` values for all rows whe | stop | 767 |
| `meta-llama/llama-4-maverick` | `AUTO_COMMIT_05f7ffa` | sparse_sum_click | 1 | 26281 | To solve this problem, we need to sum up the `duration_ms` of all events with `type` equal to 'click' and where `duratio | stop | 823 |
| `meta-llama/llama-4-maverick` | `JSON` | users_sum_id_analyst | 1 | 990 | To find the sum of ids for all users with the role 'Analyst', we need to filter the data for users with the role 'Analys | length | 2,000 |
| `meta-llama/llama-4-maverick` | `JSON` | people_two_london_mgr | 1 | 2 | 7 | stop | 2 |
| `meta-llama/llama-4-maverick` | `JDOGO_LEGIBLE` | orders_not_null_notes | 1 | 60 | To solve this problem, we need to count the number of rows in the given data where the 'notes' column is not null.  The  | stop | 264 |
| `meta-llama/llama-4-maverick` | `JDOGO_STANDARD` | orders_not_null_notes | 1 | 60 | 40 | stop | 2 |
| `meta-llama/llama-4-maverick` | `JSON` | orders_not_null_notes | 1 | 60 | 40 | stop | 2 |
| `meta-llama/llama-4-maverick` | `TOON` | orders_not_null_notes | 1 | 60 | 40 | stop | 2 |
| `meta-llama/llama-4-maverick` | `JDOGO_LEGIBLE_KEYS` | orders_not_null_notes | 1 | 60 | 40 | stop | 2 |
| `meta-llama/llama-4-maverick` | `AUTO_COMMIT_05f7ffa` | orders_not_null_notes | 1 | 60 | To solve this problem, we need to count the number of rows in the given CSV data where the 'notes' column is not null.   | stop | 140 |

## API errors (excluded from accuracy)

None.

## Validated summary (added 2026-11-22)

Run: 12 items (2 per question type, all 7 datasets) × 12 models × 7 formats = 1,008 records, max_tokens 2000, 1 repeat.
Every record's `prompt_sha256` matches `scripts/live_test_items_2per_type_all_models.json`. No HTTP errors. 29 calls came back empty
because they hit the token limit (Mistral 14, Qwen 8, DeepSeek 4, GLM 3).
JDOGO_AUTO is the same prompt as JDOGO_LEGIBLE_KEYS, so it is logged as an alias of that call, not as a separate sample.

| Format | Correct | Truncated | Mean input | Mean reasoning | $/1k correct |
|---|---:|---:|---:|---:|---:|
| JSON | 127/144 | 2 | 4,073 | 251 | 4.146 |
| TOON (reference) | **131/144** | 1 | 2,972 | 253 | 3.159 |
| JDOGO_STANDARD | 121/144 | 6 | 2,696 | 343 | 3.613 |
| JDOGO_LEGIBLE | 119/144 | 6 | 2,104 | 451 | 3.522 |
| **JDOGO_AUTO now** (= LEGIBLE_KEYS) | 127/144 | 5 | 2,402 | 302 | **2.996** |
| AUTO at commit 05f7ffa | 124/144 | 8 | 2,339 | 373 | 3.304 |

| AUTO now vs | Models won / lost / tied | Items only AUTO got / only the other got | McNemar p | Input | $/correct |
|---|---|---|---:|---:|---:|
| AUTO at commit | 4 / 3 / 5 | 8 / 5 | 0.58 | +2.7% | −9.3% |
| TOON | 0 / 3 / 9 | 0 / 4 | 0.13 | −19.2% | −5.2% |
| JSON | 2 / 2 / 8 | 3 / 3 | 1.00 | −41.0% | −27.7% |

Three of TOON's four extra wins are AUTO calls that hit the 2,000-token limit (Qwen on nested and sparse, Mistral on sparse).
The fourth is Gemini 2.5 Flash on a two-condition ledger count. Correct answers by dataset (AUTO / commit / TOON / JSON):
users 22/22/22/21, ledger 22/23/23/22, people 22/23/22/21, orders 21/21/21/20, inventory 23/22/23/23,
nested 9/7/10/10, sparse 8/6/10/10.
No difference here is statistically significant at this sample size.
