# JDogo 2.1 — Live OpenRouter Multi-Model Empirical Benchmark Report

> **Scientific Classification**: `MEASURED_LIVE`
> Raw per-call log: `benchmarks/results/live_runs/live_commit_vs_now_mistral.jsonl` (run ids: 20261122T141824Z-7cb788).
> Accuracy = correct / scored calls. API errors (after retries) are excluded from the denominator and
> counted in *Errors*; empty answers are scored as incorrect and counted in *Empty*. Only the visible
> answer (`message.content`) is scored, never reasoning text. List cost = tokens × list price (cache-free).
> Billed cost includes prompt caching discounts when billed by OpenRouter.

## Results per model and format

| Provider | Model | Format | Accuracy | Correct/Scored | 95% CI | Errors | Empty | Truncated | Mean In | Mean Out | Mean Reasoning | Mean Cached | Median Latency | List cost / 1k calls | List cost / 1k correct | Billed (cache-affected) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Mistral AI | **Mistral Large 4**<br>`mistralai/mistral-large-4-0` | `AUTO_COMMIT_05f7ffa` | **77%** | 23/30 | 59–88% | 0 | 7 | 7 | 2,230 | 1,062 | 1,058 | 0 | 3094 ms | $3.7912 | $4.9450 | $5.1969 |
| Mistral AI | **Mistral Large 4**<br>`mistralai/mistral-large-4-0` | `AUTO_NOW` | **93%** | 28/30 | 79–98% | 0 | 2 | 2 | 2,465 | 568 | 563 | 1,673 | 3092 ms | $2.9177 | $3.1262 | $2.1393 |

## Incorrect and empty answers

| Model | Format | Case | Rep | Expected | Got (content) | Finish | Out tk |
|---|---|---|---|---|---|---|---|
| `mistralai/mistral-large-4-0` | `AUTO_COMMIT_05f7ffa` | nest_cnt_3plus_items | 1 | 29 | *(empty)* | length | 2,000 |
| `mistralai/mistral-large-4-0` | `AUTO_COMMIT_05f7ffa` | sparse_cnt_click | 1 | 20 | *(empty)* | length | 2,000 |
| `mistralai/mistral-large-4-0` | `AUTO_COMMIT_05f7ffa` | sparse_null_country | 1 | 69 | *(empty)* | length | 2,000 |
| `mistralai/mistral-large-4-0` | `AUTO_COMMIT_05f7ffa` | people_null_city | 1 | 0 | *(empty)* | length | 2,000 |
| `mistralai/mistral-large-4-0` | `AUTO_NOW` | orders_not_null_notes | 1 | 60 | *(empty)* | length | 2,000 |
| `mistralai/mistral-large-4-0` | `AUTO_COMMIT_05f7ffa` | sparse_sum_click | 1 | 26281 | *(empty)* | length | 2,000 |
| `mistralai/mistral-large-4-0` | `AUTO_COMMIT_05f7ffa` | inv_sum_qty_electronics | 1 | 2300 | *(empty)* | length | 2,000 |
| `mistralai/mistral-large-4-0` | `AUTO_COMMIT_05f7ffa` | users_sum_id_analyst | 1 | 990 | *(empty)* | length | 2,000 |
| `mistralai/mistral-large-4-0` | `AUTO_NOW` | ledger_sum_audited | 1 | 103010.00 | *(empty)* | length | 2,000 |

## API errors (excluded from accuracy)

None.

## Validation summary: commit 05f7ffa vs current working tree (checked against the JSONL)

Prompts: `scripts/live_test_items_commit_vs_now.json`, Mistral AUTO prompts produced by the 05f7ffa build (scratch worktree) and by the current build,
for the 30 validation items (5 per question type, includes all 6 sparse items). 60 records, prompt hashes verified, max_tokens 2000, 1 repeat.

| Slice | Version | Correct | Truncated | Mean input | Mean reasoning | List $ / 1k correct |
|---|---|---|---|---|---|---|
| Flat (18) | commit | 15 | 3 | 1,978 | 1,041 | 4.293 |
| Flat (18) | now | **16** | **2** | 1,994 | **539** | **2.854** |
| Nested (6) | commit | 5 | 1 | 2,932 | 697 | 4.231 |
| Nested (6) | now | **6** | **0** | 2,938 | **576** | **3.277** |
| Sparse (6) | commit | 3 | 3 | 2,288 | 1,471 | 9.395 |
| Sparse (6) | now | **6** | **0** | 3,406 | **622** | **3.702** |
| **All (30)** | commit | 23 | 7 | 2,230 | 1,058 | 4.945 |
| **All (30)** | now | **28** | **2** | 2,465 | **563** | **3.126 (−37%)** |

Discordant items: 7 correct only now, 2 correct only at the commit (exact McNemar p = 0.18, not significant at this size).
All 9 discordant items are 2,000-token truncations on the losing side, so most of the gain is less over-reasoning.
On flat and nested items the two prompts differ only in layout (question after the data) and the row count in the instruction; this run cannot separate those two effects.

## Update: hybrid rows replace record lines for sparse tables
Flat and nested prompts are byte-identical to the run above; only `sparse_events` changed. See `LIVE_SPARSE_THREE_WAY_MISTRAL.md`:
on all 26 sparse items Mistral scored 19/26 at the commit, 25/26 with record lines and 26/26 with hybrid rows (0 truncations, lowest cost per correct answer).
