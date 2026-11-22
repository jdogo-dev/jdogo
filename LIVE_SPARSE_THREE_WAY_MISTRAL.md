# JDogo 2.1 — Live OpenRouter Multi-Model Empirical Benchmark Report

> **Scientific Classification**: `MEASURED_LIVE`
> Raw per-call log: `benchmarks/results/live_runs/live_sparse_three_way_mistral.jsonl` (run ids: 20261122T144250Z-6121dd).
> Accuracy = correct / scored calls. API errors (after retries) are excluded from the denominator and
> counted in *Errors*; empty answers are scored as incorrect and counted in *Empty*. Only the visible
> answer (`message.content`) is scored, never reasoning text. List cost = tokens × list price (cache-free).
> Billed cost includes prompt caching discounts when billed by OpenRouter.

> **Warning**: the smallest cell has only 26 scored calls. The 95% Wilson intervals below are wide;
> do not read differences between formats as significant unless their intervals separate.

## Results per model and format

| Provider | Model | Format | Accuracy | Correct/Scored | 95% CI | Errors | Empty | Truncated | Mean In | Mean Out | Mean Reasoning | Mean Cached | Median Latency | List cost / 1k calls | List cost / 1k correct | Billed (cache-affected) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Mistral AI | **Mistral Large 4**<br>`mistralai/mistral-large-4-0` | `AUTO_COMMIT_05f7ffa` | **73%** | 19/26 | 54–86% | 0 | 7 | 7 | 2,287 | 1,101 | 1,097 | 0 | 3094 ms | $3.9141 | $5.3562 | $5.5207 |
| Mistral AI | **Mistral Large 4**<br>`mistralai/mistral-large-4-0` | `AUTO_HYBRID` | **100%** | 26/26 | 87–100% | 0 | 0 | 0 | 2,511 | 547 | 542 | 1,969 | 3095 ms | $2.9060 | $2.9060 | $1.7626 |
| Mistral AI | **Mistral Large 4**<br>`mistralai/mistral-large-4-0` | `AUTO_RECORD_LINES` | **96%** | 25/26 | 81–99% | 0 | 1 | 1 | 3,406 | 600 | 595 | 2,954 | 3130 ms | $3.6448 | $3.7906 | $1.9230 |

## Incorrect and empty answers

| Model | Format | Case | Rep | Expected | Got (content) | Finish | Out tk |
|---|---|---|---|---|---|---|---|
| `mistralai/mistral-large-4-0` | `AUTO_COMMIT_05f7ffa` | sparse_sum_view | 1 | 20507 | *(empty)* | length | 2,000 |
| `mistralai/mistral-large-4-0` | `AUTO_COMMIT_05f7ffa` | sparse_sum_purchase | 1 | 1954 | *(empty)* | length | 2,000 |
| `mistralai/mistral-large-4-0` | `AUTO_COMMIT_05f7ffa` | sparse_sum_error | 1 | 11100 | *(empty)* | length | 2,000 |
| `mistralai/mistral-large-4-0` | `AUTO_COMMIT_05f7ffa` | sparse_two_view_jp | 1 | 1 | *(empty)* | length | 2,000 |
| `mistralai/mistral-large-4-0` | `AUTO_COMMIT_05f7ffa` | sparse_two_error_de | 1 | 2 | *(empty)* | length | 2,000 |
| `mistralai/mistral-large-4-0` | `AUTO_COMMIT_05f7ffa` | sparse_null_device | 1 | 80 | *(empty)* | length | 2,000 |
| `mistralai/mistral-large-4-0` | `AUTO_RECORD_LINES` | sparse_null_device | 1 | 80 | *(empty)* | length | 2,000 |
| `mistralai/mistral-large-4-0` | `AUTO_COMMIT_05f7ffa` | sparse_null_country | 1 | 69 | *(empty)* | length | 2,000 |

## API errors (excluded from accuracy)

None.

## Validation summary (checked against the JSONL)

All 26 `sparse_events` items, Mistral Large 4, 1 repeat, max_tokens 2000, 78 records, prompt hashes verified, no errors.
Prompts in `scripts/live_test_items_sparse_three_way.json`: AUTO from commit 05f7ffa (sparse CSV), record lines (`@:` + `{k:v}` per line), hybrid rows (`@:event_id,type` + `name=value`).

| Version | Correct /26 | Truncated | Mean input tokens | Mean reasoning | List $ / 1k correct |
|---|---|---|---|---|---|
| Commit 05f7ffa (sparse CSV) | 19 | 7 | 2,287 | 1,097 | 5.356 |
| Record lines | 25 | 1 | 3,406 | 595 | 3.791 |
| **Hybrid rows** | **26** | **0** | 2,511 | **542** | **2.906** |

- Hybrid vs commit: 7 items correct only with hybrid, 0 only with the commit (exact McNemar p = 0.016).
- Hybrid vs record lines: 1 vs 0 (p = 1.0); same accuracy, 26% fewer input tokens, 23% cheaper per correct answer.
- Gains are in aggregation questions: sum 1→4 of 4, two-condition 2→4 of 4, null handling 1→3 of 3. Lookups and counts were 5/5 in every version.
