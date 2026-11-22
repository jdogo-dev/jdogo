# JDogo 2.1 — Live OpenRouter Multi-Model Empirical Benchmark Report

> **Scientific Classification**: `MEASURED_LIVE`
> Raw per-call log: `benchmarks/results/live_runs/live_20261122T024917Z-08b49c.jsonl` (run ids: 20261122T024917Z-08b49c).
> Accuracy = correct / scored calls. API errors (after retries) are excluded from the denominator and
> counted in *Errors*; empty answers are scored as incorrect and counted in *Empty*. Only the visible
> answer (`message.content`) is scored, never reasoning text. List cost = tokens × list price (cache-free).
> Billed cost includes prompt caching discounts when billed by OpenRouter.

> **Warning**: the smallest cell has only 10 scored calls. The 95% Wilson intervals below are wide;
> do not read differences between formats as significant unless their intervals separate.

## Results per model and format

| Provider | Model | Format | Accuracy | Correct/Scored | 95% CI | Errors | Empty | Mean In | Mean Out | Mean Reasoning | Mean Cached | Median Latency | List cost / 1k calls | List cost / 1k correct | Billed (cache-affected) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| OpenAI | **GPT-4o-mini**<br>`openai/gpt-4o-mini` | `JDOGO_AUTO` | **100%** | 10/10 | 72–100% | 0 | 0 | 1,466 | 2 | 0 | — | 724 ms | $0.2207 | $0.2207 | $0.1199 |
| OpenAI | **GPT-4o-mini**<br>`openai/gpt-4o-mini` | `JDOGO_LEGIBLE` | **100%** | 10/10 | 72–100% | 0 | 0 | 1,466 | 2 | 0 | — | 790 ms | $0.2207 | $0.2207 | $0.1401 |
| OpenAI | **GPT-4o-mini**<br>`openai/gpt-4o-mini` | `JDOGO_STANDARD` | **100%** | 10/10 | 72–100% | 0 | 0 | 1,910 | 2 | 0 | — | 632 ms | $0.2875 | $0.2875 | $0.1915 |
| OpenAI | **GPT-4o-mini**<br>`openai/gpt-4o-mini` | `JSON` | **100%** | 10/10 | 72–100% | 0 | 0 | 3,240 | 2 | 0 | — | 617 ms | $0.4868 | $0.4868 | $0.2987 |
| OpenAI | **GPT-4o-mini**<br>`openai/gpt-4o-mini` | `TOON` | **100%** | 10/10 | 72–100% | 0 | 0 | 2,052 | 2 | 0 | — | 752 ms | $0.3086 | $0.3086 | $0.1896 |
| Mistral AI | **Mistral Large 4**<br>`mistralai/mistral-large-4-0` | `JDOGO_AUTO` | **100%** | 10/10 | 72–100% | 0 | 0 | 1,508 | 228 | 223 | — | 2328 ms | $1.5336 | $1.5336 | $0.9437 |
| Mistral AI | **Mistral Large 4**<br>`mistralai/mistral-large-4-0` | `JDOGO_LEGIBLE` | **100%** | 10/10 | 72–100% | 0 | 0 | 1,508 | 278 | 273 | — | 2328 ms | $1.6388 | $1.6388 | $0.8616 |
| Mistral AI | **Mistral Large 4**<br>`mistralai/mistral-large-4-0` | `JDOGO_STANDARD` | **100%** | 10/10 | 72–100% | 0 | 0 | 1,902 | 172 | 167 | — | 2080 ms | $1.6925 | $1.6925 | $0.8373 |
| Mistral AI | **Mistral Large 4**<br>`mistralai/mistral-large-4-0` | `JSON` | **100%** | 10/10 | 72–100% | 0 | 0 | 3,227 | 146 | 141 | — | 2228 ms | $2.5663 | $2.5663 | $1.2110 |
| Mistral AI | **Mistral Large 4**<br>`mistralai/mistral-large-4-0` | `TOON` | **100%** | 10/10 | 72–100% | 0 | 0 | 2,040 | 172 | 167 | — | 2828 ms | $1.7893 | $1.7893 | $0.9483 |

## Paired Format Comparisons vs TOON (Exact McNemar Test)

> Evaluated across matched `(case, repeat)` pairs where both formats received scored responses.
> **b**: Format correct, TOON incorrect. **c**: Format incorrect, TOON correct.
> **Diff**: Accuracy(Format) - Accuracy(TOON) with 95% paired Wald CI.
> **p-value**: Exact two-sided binomial McNemar test ($H_0$: equal accuracy).

| Model | Comparison | Matched Pairs ($n$) | Format Acc | TOON Acc | Diff ($\hat{d}$) | 95% CI for Diff | Discordant ($b$ / $c$) | Exact McNemar $p$ | Significant? |
|---|---|---|---|---|---|---|---|---|---|
| `openai/gpt-4o-mini` | `JDOGO_LEGIBLE` vs `TOON` | 10 | 100.0% | 100.0% | +0.0% | [+0.0%, +0.0%] | b=0, c=0 | 1.0000 | No ($p \ge 0.05$) |
| `mistralai/mistral-large-4-0` | `JDOGO_LEGIBLE` vs `TOON` | 10 | 100.0% | 100.0% | +0.0% | [+0.0%, +0.0%] | b=0, c=0 | 1.0000 | No ($p \ge 0.05$) |

## Incorrect and empty answers

None.

## API errors (excluded from accuracy)

None.
