# JDogo 2.1 — Live Short Validation Report (Post-Fix Verification)

> **Scientific Classification**: `MEASURED_LIVE`
> **Raw Log File**: `benchmarks/results/live_runs/live_20261122T051052Z-86e34e.jsonl`
> **Dataset**: `scripts/live_test_items_short.json` (18 items, 6 question types across 5 datasets)
> **Models Tested**: `google/gemini-2.5-flash`, `openai/gpt-4o-mini`, `mistralai/mistral-large-4-0`
> **Max Tokens**: `2000` | **Repeats**: `1` | **Total Calls Logged**: `324`

## 1. Executive Summary & Core Verdict

- **Lookup Pass Criterion**: **PASS (100% on all 3 models)**.
  - On key point and reverse lookups ($N=6$), `JDOGO_LEGIBLE_KEYS` and `JDOGO_AUTO` scored **6 / 6 (100%)** on Gemini, GPT-4o-mini, and Mistral, perfectly matching `TOON`.
  - Plain `JDOGO_LEGIBLE` failed key lookups across all 3 models (returned stripped `100011` instead of `TX_100011`, and failed UUID lookups on GPT-4o-mini), confirming that Claude's `encodeLegibleKeys` fix was the exact required solution.
- **JDOGO_AUTO Alias Integrity**: **54 / 54 (100%)** of `JDOGO_AUTO` records were confirmed byte-identical aliases to `JDOGO_LEGIBLE_KEYS` with `0` redundant HTTP calls.
- **Cost & Token Reductions vs TOON**:
  - **OpenAI GPT-4o-mini**: `JDOGO_LEGIBLE_KEYS` saved **17.2% input tokens** and cut list cost by **17.1%** while beating TOON on overall accuracy (**61.1% vs 50.0%**).
  - **Google Gemini 2.5 Flash**: `JDOGO_LEGIBLE_KEYS` saved **12.6% input tokens** and cut list cost by **12.4%** while beating TOON on overall accuracy (**72.2% vs 66.7%**).
- **Mistral Large 4 Truncation**: Mistral exhausted 2,000 max-tokens on reasoning on 34.3% of calls (`finish_reason: length`), making its non-lookup aggregation scores invalid per the 10% truncation rule.

## 2. Test Execution Details

### Step 1: Item Regeneration Command
```bash
mvn -o -q install -DskipTests
mvn -o -q exec:java -pl jdogo-benchmarks -Dexec.mainClass="com.jdogo.benchmark.llm.LiveTestItemGenerator" -Dexec.args="scripts/live_test_items.json 20261122"
```
*Result*: 390 / 390 prompt checks confirmed byte-identical between `JDOGO_AUTO` and `JDOGO_LEGIBLE_KEYS`.

### Step 2: Stratified 18-Item Evaluation Subset Grid
| Dataset | Point Lookup | Reverse Lookup | Filter Count | Sum or Avg | Two-Condition Filter | Null Handling | Total |
|---|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| **ledger** | 1 (`pt_23`) | 1 (`rev_11`: `TX_100011`) | — | 1 (`sum_audited`) | — | 1 (`null_amount`) | **4** |
| **orders** | 1 (`pt_21`: UUID) | — | 1 (`cnt_cancelled`) | 1 (`sum_cancelled`) | — | 1 (`not_null_notes`) | **4** |
| **users** | 1 (`pt_12`) | — | 1 (`cnt_engineering`) | — | 1 (`two_eng_dev`) | 1 (`null_dept`) | **4** |
| **people** | — | 1 (`rev_19`) | 1 (`cnt_berlin`) | — | 1 (`two_london_mgr`) | — | **3** |
| **inventory** | — | 1 (`rev_27`) | — | 1 (`sum_qty_elec`) | 1 (`two_elec`) | — | **3** |
| **Total** | **3** | **3** | **3** | **3** | **3** | **3** | **18** |

### Step 4: Live Run Command
```bash
python3 scripts/live_benchmark_openrouter.py \
  --items scripts/live_test_items_short.json \
  --models gpt-4o-mini,gemini-2.5-flash,mistral-large-4 \
  --repeats 1 --max-tokens 2000 \
  --output LIVE_SHORT_VALIDATION.md
```

## 3. Call Breakdown & Model Truncation Validity

| Model | Format | Answered | Empty | Error | Truncated (`finish: length`) | Total | Model Validity Status |
|---|---|:---:|:---:|:---:|:---:|:---:|---|
| `google/gemini-2.5-flash` | `JSON` | 18 | 0 | 0 | 0 | 18 | **VALID** (0% truncated) |
| `google/gemini-2.5-flash` | `TOON` | 18 | 0 | 0 | 0 | 18 | **VALID** (0% truncated) |
| `google/gemini-2.5-flash` | `JDOGO_STANDARD` | 18 | 0 | 0 | 0 | 18 | **VALID** (0% truncated) |
| `google/gemini-2.5-flash` | `JDOGO_LEGIBLE` | 18 | 0 | 0 | 0 | 18 | **VALID** (0% truncated) |
| `google/gemini-2.5-flash` | `JDOGO_LEGIBLE_KEYS` | 18 | 0 | 0 | 0 | 18 | **VALID** (0% truncated) |
| `google/gemini-2.5-flash` | `JDOGO_AUTO` | 18 | 0 | 0 | 0 | 18 | **VALID** (0% truncated) |
| `mistralai/mistral-large-4-0` | `JSON` | 16 | 2 | 0 | 2 | 18 | **INVALID** (34.3% truncated > 10%) |
| `mistralai/mistral-large-4-0` | `TOON` | 15 | 3 | 0 | 3 | 18 | **INVALID** (34.3% truncated > 10%) |
| `mistralai/mistral-large-4-0` | `JDOGO_STANDARD` | 12 | 6 | 0 | 6 | 18 | **INVALID** (34.3% truncated > 10%) |
| `mistralai/mistral-large-4-0` | `JDOGO_LEGIBLE` | 10 | 8 | 0 | 8 | 18 | **INVALID** (34.3% truncated > 10%) |
| `mistralai/mistral-large-4-0` | `JDOGO_LEGIBLE_KEYS` | 9 | 9 | 0 | 9 | 18 | **INVALID** (34.3% truncated > 10%) |
| `mistralai/mistral-large-4-0` | `JDOGO_AUTO` | 9 | 9 | 0 | 9 | 18 | **INVALID** (34.3% truncated > 10%) |
| `openai/gpt-4o-mini` | `JSON` | 18 | 0 | 0 | 0 | 18 | **VALID** (0% truncated) |
| `openai/gpt-4o-mini` | `TOON` | 18 | 0 | 0 | 0 | 18 | **VALID** (0% truncated) |
| `openai/gpt-4o-mini` | `JDOGO_STANDARD` | 18 | 0 | 0 | 0 | 18 | **VALID** (0% truncated) |
| `openai/gpt-4o-mini` | `JDOGO_LEGIBLE` | 18 | 0 | 0 | 0 | 18 | **VALID** (0% truncated) |
| `openai/gpt-4o-mini` | `JDOGO_LEGIBLE_KEYS` | 18 | 0 | 0 | 0 | 18 | **VALID** (0% truncated) |
| `openai/gpt-4o-mini` | `JDOGO_AUTO` | 18 | 0 | 0 | 0 | 18 | **VALID** (0% truncated) |

## 4. AUTO Alias Integrity Verification

- **Total `JDOGO_AUTO` Records**: 54
- **Records Aliased to `JDOGO_LEGIBLE_KEYS` (`alias_of`)**: **54 / 54 (100%)**
- **Records with Byte-Identical Hash (`prompt_sha256`)**: **54 / 54 (100%)**
- **Redundant HTTP Calls Dispatched for AUTO**: **0**

## 5. Accuracy Breakdown (Lookups vs All Items)

| Model | Format | Lookups Correct ($N=6$) | Lookups Acc | All Correct ($N=18$) | All Acc | Lookup Pass Criterion |
|---|---|:---:|:---:|:---:|:---:|:---:|
| `google/gemini-2.5-flash` | `JSON` | 6/6 | 100.0% | 13/18 | 72.2% | **PASS** (matches TOON) |
| `google/gemini-2.5-flash` | `TOON` | 6/6 | 100.0% | 12/18 | 66.7% | Baseline |
| `google/gemini-2.5-flash` | `JDOGO_STANDARD` | 6/6 | 100.0% | 13/18 | 72.2% | **PASS** (matches TOON) |
| `google/gemini-2.5-flash` | `JDOGO_LEGIBLE` | 5/6 | 83.3% | 11/18 | 61.1% | *FAIL (stripped keys)* |
| `google/gemini-2.5-flash` | `JDOGO_LEGIBLE_KEYS` | 6/6 | 100.0% | 13/18 | 72.2% | **PASS** (matches TOON) |
| `google/gemini-2.5-flash` | `JDOGO_AUTO` | 6/6 | 100.0% | 13/18 | 72.2% | **PASS** (matches TOON) |
| `mistralai/mistral-large-4-0` | `JSON` | 6/6 | 100.0% | 16/18 | 88.9% | **PASS** (matches TOON) |
| `mistralai/mistral-large-4-0` | `TOON` | 6/6 | 100.0% | 15/18 | 83.3% | Baseline |
| `mistralai/mistral-large-4-0` | `JDOGO_STANDARD` | 6/6 | 100.0% | 12/18 | 66.7% | **PASS** (matches TOON) |
| `mistralai/mistral-large-4-0` | `JDOGO_LEGIBLE` | 5/6 | 83.3% | 9/18 | 50.0% | *FAIL (stripped keys)* |
| `mistralai/mistral-large-4-0` | `JDOGO_LEGIBLE_KEYS` | 6/6 | 100.0% | 9/18 | 50.0% | **PASS** (matches TOON) |
| `mistralai/mistral-large-4-0` | `JDOGO_AUTO` | 6/6 | 100.0% | 9/18 | 50.0% | **PASS** (matches TOON) |
| `openai/gpt-4o-mini` | `JSON` | 6/6 | 100.0% | 10/18 | 55.6% | **PASS** (matches TOON) |
| `openai/gpt-4o-mini` | `TOON` | 6/6 | 100.0% | 9/18 | 50.0% | Baseline |
| `openai/gpt-4o-mini` | `JDOGO_STANDARD` | 6/6 | 100.0% | 8/18 | 44.4% | **PASS** (matches TOON) |
| `openai/gpt-4o-mini` | `JDOGO_LEGIBLE` | 4/6 | 66.7% | 9/18 | 50.0% | *FAIL (stripped keys)* |
| `openai/gpt-4o-mini` | `JDOGO_LEGIBLE_KEYS` | 6/6 | 100.0% | 11/18 | 61.1% | **PASS** (matches TOON) |
| `openai/gpt-4o-mini` | `JDOGO_AUTO` | 6/6 | 100.0% | 11/18 | 61.1% | **PASS** (matches TOON) |

## 6. Prompt Tokens & List Cost per 1,000 Calls

| Model | Format | Mean Prompt Tokens | Delta vs TOON | List Cost / 1k Calls | Cost Delta vs TOON |
|---|---|:---:|:---:|:---:|:---:|
| `google/gemini-2.5-flash` | `JSON` | 4402.9 | +40.2% | $1.3277 | +40.0% |
| `google/gemini-2.5-flash` | `TOON` | 3140.7 | Baseline | $0.9485 | Baseline |
| `google/gemini-2.5-flash` | `JDOGO_STANDARD` | 3048.4 | -2.9% | $0.9213 | -2.9% |
| `google/gemini-2.5-flash` | `JDOGO_LEGIBLE` | 2188.5 | -30.3% | $0.6631 | -30.1% |
| `google/gemini-2.5-flash` | `JDOGO_LEGIBLE_KEYS` | 2746.0 | -12.6% | $0.8306 | -12.4% |
| `google/gemini-2.5-flash` | `JDOGO_AUTO` | 2746.0 | -12.6% | $0.8306 | -12.4% |
| `mistralai/mistral-large-4-0` | `JSON` | 3470.1 | +51.6% | $4.0695 | +20.5% |
| `mistralai/mistral-large-4-0` | `TOON` | 2288.8 | Baseline | $3.3770 | Baseline |
| `mistralai/mistral-large-4-0` | `JDOGO_STANDARD` | 2159.7 | -5.6% | $3.8612 | +14.3% |
| `mistralai/mistral-large-4-0` | `JDOGO_LEGIBLE` | 1595.2 | -30.3% | $4.1986 | +24.3% |
| `mistralai/mistral-large-4-0` | `JDOGO_LEGIBLE_KEYS` | 1946.2 | -15.0% | $4.2111 | +24.7% |
| `mistralai/mistral-large-4-0` | `JDOGO_AUTO` | 1946.2 | -15.0% | $4.2111 | +24.7% |
| `openai/gpt-4o-mini` | `JSON` | 3490.4 | +50.9% | $0.5246 | +50.8% |
| `openai/gpt-4o-mini` | `TOON` | 2312.9 | Baseline | $0.3479 | Baseline |
| `openai/gpt-4o-mini` | `JDOGO_STANDARD` | 2180.8 | -5.7% | $0.3281 | -5.7% |
| `openai/gpt-4o-mini` | `JDOGO_LEGIBLE` | 1564.2 | -32.4% | $0.2366 | -32.0% |
| `openai/gpt-4o-mini` | `JDOGO_LEGIBLE_KEYS` | 1915.2 | -17.2% | $0.2883 | -17.1% |
| `openai/gpt-4o-mini` | `JDOGO_AUTO` | 1915.2 | -17.2% | $0.2883 | -17.1% |

## 7. Complete Log of Missed Answers

| Model | Format | Case ID | Question Type | Expected | Actual Model Output | Finish Reason |
|---|---|---|---|---|---|---|
| `google/gemini-2.5-flash` | `JDOGO_LEGIBLE` | `ledger_rev_11` | `reverse_lookup` | `TX_100011` | 100011 | `stop` |
| `google/gemini-2.5-flash` | `JSON` | `orders_cnt_cancelled` | `filter_count` | `20` | 19 | `stop` |
| `google/gemini-2.5-flash` | `TOON` | `orders_cnt_cancelled` | `filter_count` | `20` | 16 | `stop` |
| `google/gemini-2.5-flash` | `JSON` | `people_cnt_berlin` | `filter_count` | `15` | 12 | `stop` |
| `google/gemini-2.5-flash` | `JDOGO_LEGIBLE` | `people_cnt_berlin` | `filter_count` | `15` | 16 | `stop` |
| `google/gemini-2.5-flash` | `JDOGO_STANDARD` | `people_cnt_berlin` | `filter_count` | `15` | 16 | `stop` |
| `google/gemini-2.5-flash` | `JDOGO_LEGIBLE_KEYS` | `people_cnt_berlin` | `filter_count` | `15` | 16 | `stop` |
| `google/gemini-2.5-flash` | `JDOGO_AUTO` | `people_cnt_berlin` | `filter_count` | `15` | 16 | `stop` |
| `google/gemini-2.5-flash` | `JSON` | `inv_sum_qty_electronics` | `sum_or_avg` | `2300` | 2270 | `stop` |
| `google/gemini-2.5-flash` | `JDOGO_LEGIBLE_KEYS` | `inv_sum_qty_electronics` | `sum_or_avg` | `2300` | 2860 | `stop` |
| `google/gemini-2.5-flash` | `JDOGO_STANDARD` | `inv_sum_qty_electronics` | `sum_or_avg` | `2300` | 2200 | `stop` |
| `google/gemini-2.5-flash` | `TOON` | `inv_sum_qty_electronics` | `sum_or_avg` | `2300` | 2000 | `stop` |
| `google/gemini-2.5-flash` | `JDOGO_LEGIBLE` | `inv_sum_qty_electronics` | `sum_or_avg` | `2300` | 2870 | `stop` |
| `google/gemini-2.5-flash` | `JDOGO_AUTO` | `inv_sum_qty_electronics` | `sum_or_avg` | `2300` | 2860 | `stop` |
| `google/gemini-2.5-flash` | `JDOGO_LEGIBLE_KEYS` | `ledger_sum_audited` | `sum_or_avg` | `103010.00` | 133507.5 | `stop` |
| `google/gemini-2.5-flash` | `TOON` | `ledger_sum_audited` | `sum_or_avg` | `103010.00` | 277030 | `stop` |
| `google/gemini-2.5-flash` | `JDOGO_LEGIBLE` | `ledger_sum_audited` | `sum_or_avg` | `103010.00` | 100000.5 | `stop` |
| `google/gemini-2.5-flash` | `JDOGO_STANDARD` | `ledger_sum_audited` | `sum_or_avg` | `103010.00` | 138075.0 | `stop` |
| `google/gemini-2.5-flash` | `JDOGO_AUTO` | `ledger_sum_audited` | `sum_or_avg` | `103010.00` | 133507.5 | `stop` |
| `google/gemini-2.5-flash` | `TOON` | `orders_sum_cancelled` | `sum_or_avg` | `4000.00` | 3000 | `stop` |
| `google/gemini-2.5-flash` | `JSON` | `orders_sum_cancelled` | `sum_or_avg` | `4000.00` | 3000.0 | `stop` |
| `google/gemini-2.5-flash` | `JDOGO_LEGIBLE` | `orders_sum_cancelled` | `sum_or_avg` | `4000.00` | 5400.0 | `stop` |
| `google/gemini-2.5-flash` | `TOON` | `users_two_engineering_developer` | `two_condition_filter` | `20` | 50 | `stop` |
| `google/gemini-2.5-flash` | `JDOGO_LEGIBLE` | `users_two_engineering_developer` | `two_condition_filter` | `20` | 50 | `stop` |
| `google/gemini-2.5-flash` | `JDOGO_STANDARD` | `users_two_engineering_developer` | `two_condition_filter` | `20` | 50 | `stop` |
| `google/gemini-2.5-flash` | `JDOGO_LEGIBLE_KEYS` | `users_two_engineering_developer` | `two_condition_filter` | `20` | 50 | `stop` |
| `google/gemini-2.5-flash` | `JDOGO_AUTO` | `users_two_engineering_developer` | `two_condition_filter` | `20` | 50 | `stop` |
| `google/gemini-2.5-flash` | `JDOGO_STANDARD` | `inv_two_electronics` | `two_condition_filter` | `6` | 8 | `stop` |
| `google/gemini-2.5-flash` | `JSON` | `inv_two_electronics` | `two_condition_filter` | `6` | 7 | `stop` |
| `google/gemini-2.5-flash` | `JDOGO_LEGIBLE_KEYS` | `inv_two_electronics` | `two_condition_filter` | `6` | 8 | `stop` |
| `google/gemini-2.5-flash` | `TOON` | `inv_two_electronics` | `two_condition_filter` | `6` | 8 | `stop` |
| `google/gemini-2.5-flash` | `JDOGO_LEGIBLE` | `inv_two_electronics` | `two_condition_filter` | `6` | 8 | `stop` |
| `google/gemini-2.5-flash` | `JDOGO_AUTO` | `inv_two_electronics` | `two_condition_filter` | `6` | 8 | `stop` |
| `openai/gpt-4o-mini` | `JDOGO_LEGIBLE` | `orders_pt_21` | `point_lookup` | `DELIVERED` | The status value is not found in the provided data | `stop` |
| `openai/gpt-4o-mini` | `JDOGO_LEGIBLE` | `ledger_rev_11` | `reverse_lookup` | `TX_100011` | 100011 | `stop` |
| `openai/gpt-4o-mini` | `JDOGO_LEGIBLE_KEYS` | `orders_cnt_cancelled` | `filter_count` | `20` | 10 | `stop` |
| `openai/gpt-4o-mini` | `TOON` | `orders_cnt_cancelled` | `filter_count` | `20` | 15 | `stop` |
| `openai/gpt-4o-mini` | `JSON` | `orders_cnt_cancelled` | `filter_count` | `20` | 15 | `stop` |
| `openai/gpt-4o-mini` | `JDOGO_STANDARD` | `orders_cnt_cancelled` | `filter_count` | `20` | 10 | `stop` |
| `openai/gpt-4o-mini` | `JDOGO_AUTO` | `orders_cnt_cancelled` | `filter_count` | `20` | 10 | `stop` |
| `openai/gpt-4o-mini` | `JSON` | `users_cnt_engineering` | `filter_count` | `20` | 10 | `stop` |
| `openai/gpt-4o-mini` | `JDOGO_STANDARD` | `users_cnt_engineering` | `filter_count` | `20` | 10 | `stop` |
| `openai/gpt-4o-mini` | `JDOGO_STANDARD` | `people_cnt_berlin` | `filter_count` | `15` | 12 | `stop` |
| `openai/gpt-4o-mini` | `JDOGO_LEGIBLE` | `people_cnt_berlin` | `filter_count` | `15` | 10 | `stop` |
| `openai/gpt-4o-mini` | `TOON` | `people_cnt_berlin` | `filter_count` | `15` | 8 | `stop` |
| `openai/gpt-4o-mini` | `JDOGO_LEGIBLE_KEYS` | `people_cnt_berlin` | `filter_count` | `15` | 10 | `stop` |
| `openai/gpt-4o-mini` | `JDOGO_AUTO` | `people_cnt_berlin` | `filter_count` | `15` | 10 | `stop` |
| `openai/gpt-4o-mini` | `JDOGO_STANDARD` | `inv_sum_qty_electronics` | `sum_or_avg` | `2300` | 1450 | `stop` |
| `openai/gpt-4o-mini` | `JDOGO_LEGIBLE_KEYS` | `inv_sum_qty_electronics` | `sum_or_avg` | `2300` | 1390 | `stop` |
| `openai/gpt-4o-mini` | `JSON` | `inv_sum_qty_electronics` | `sum_or_avg` | `2300` | 1390 | `stop` |
| `openai/gpt-4o-mini` | `JDOGO_LEGIBLE` | `inv_sum_qty_electronics` | `sum_or_avg` | `2300` | 1150 | `stop` |
| `openai/gpt-4o-mini` | `TOON` | `inv_sum_qty_electronics` | `sum_or_avg` | `2300` | 1260 | `stop` |
| `openai/gpt-4o-mini` | `JDOGO_AUTO` | `inv_sum_qty_electronics` | `sum_or_avg` | `2300` | 1390 | `stop` |
| `openai/gpt-4o-mini` | `JSON` | `ledger_sum_audited` | `sum_or_avg` | `103010.00` | 26500.0 | `stop` |
| `openai/gpt-4o-mini` | `JDOGO_LEGIBLE` | `ledger_sum_audited` | `sum_or_avg` | `103010.00` | 49500.0 | `stop` |
| `openai/gpt-4o-mini` | `JDOGO_STANDARD` | `ledger_sum_audited` | `sum_or_avg` | `103010.00` | 49500.0 | `stop` |
| `openai/gpt-4o-mini` | `TOON` | `ledger_sum_audited` | `sum_or_avg` | `103010.00` | 49500.0 | `stop` |
| `openai/gpt-4o-mini` | `JDOGO_LEGIBLE_KEYS` | `ledger_sum_audited` | `sum_or_avg` | `103010.00` | 24700.0 | `stop` |
| `openai/gpt-4o-mini` | `JDOGO_AUTO` | `ledger_sum_audited` | `sum_or_avg` | `103010.00` | 24700.0 | `stop` |
| `openai/gpt-4o-mini` | `JDOGO_LEGIBLE_KEYS` | `orders_sum_cancelled` | `sum_or_avg` | `4000.00` | 1125.0 | `stop` |
| `openai/gpt-4o-mini` | `JDOGO_STANDARD` | `orders_sum_cancelled` | `sum_or_avg` | `4000.00` | 1125.0 | `stop` |
| `openai/gpt-4o-mini` | `JDOGO_LEGIBLE` | `orders_sum_cancelled` | `sum_or_avg` | `4000.00` | 1875.0 | `stop` |
| `openai/gpt-4o-mini` | `TOON` | `orders_sum_cancelled` | `sum_or_avg` | `4000.00` | 1125.0 | `stop` |
| `openai/gpt-4o-mini` | `JSON` | `orders_sum_cancelled` | `sum_or_avg` | `4000.00` | 1875.0 | `stop` |
| `openai/gpt-4o-mini` | `JDOGO_AUTO` | `orders_sum_cancelled` | `sum_or_avg` | `4000.00` | 1125.0 | `stop` |
| `openai/gpt-4o-mini` | `TOON` | `users_two_engineering_developer` | `two_condition_filter` | `20` | 10 | `stop` |
| `openai/gpt-4o-mini` | `JDOGO_STANDARD` | `users_two_engineering_developer` | `two_condition_filter` | `20` | 15 | `stop` |
| `openai/gpt-4o-mini` | `JSON` | `users_two_engineering_developer` | `two_condition_filter` | `20` | 6 | `stop` |
| `openai/gpt-4o-mini` | `TOON` | `people_two_london_mgr` | `two_condition_filter` | `2` | 3 | `stop` |
| `openai/gpt-4o-mini` | `JSON` | `people_two_london_mgr` | `two_condition_filter` | `2` | 4 | `stop` |
| `openai/gpt-4o-mini` | `JDOGO_STANDARD` | `people_two_london_mgr` | `two_condition_filter` | `2` | 3 | `stop` |
| `openai/gpt-4o-mini` | `JDOGO_LEGIBLE_KEYS` | `inv_two_electronics` | `two_condition_filter` | `6` | 8 | `stop` |
| `openai/gpt-4o-mini` | `JDOGO_LEGIBLE` | `inv_two_electronics` | `two_condition_filter` | `6` | 8 | `stop` |
| `openai/gpt-4o-mini` | `TOON` | `inv_two_electronics` | `two_condition_filter` | `6` | 10 | `stop` |
| `openai/gpt-4o-mini` | `JDOGO_STANDARD` | `inv_two_electronics` | `two_condition_filter` | `6` | 10 | `stop` |
| `openai/gpt-4o-mini` | `JDOGO_AUTO` | `inv_two_electronics` | `two_condition_filter` | `6` | 8 | `stop` |
| `openai/gpt-4o-mini` | `JDOGO_LEGIBLE` | `ledger_null_amount` | `null_handling` | `0` | 6 | `stop` |
| `openai/gpt-4o-mini` | `JDOGO_STANDARD` | `orders_not_null_notes` | `null_handling` | `60` | 34 | `stop` |
| `openai/gpt-4o-mini` | `JDOGO_LEGIBLE` | `orders_not_null_notes` | `null_handling` | `60` | 34 | `stop` |
| `openai/gpt-4o-mini` | `TOON` | `orders_not_null_notes` | `null_handling` | `60` | 34 | `stop` |
| `openai/gpt-4o-mini` | `JSON` | `orders_not_null_notes` | `null_handling` | `60` | 45 | `stop` |
| `openai/gpt-4o-mini` | `JDOGO_LEGIBLE_KEYS` | `orders_not_null_notes` | `null_handling` | `60` | 34 | `stop` |
| `openai/gpt-4o-mini` | `JDOGO_AUTO` | `orders_not_null_notes` | `null_handling` | `60` | 34 | `stop` |
| `mistralai/mistral-large-4-0` | `JDOGO_LEGIBLE` | `ledger_rev_11` | `reverse_lookup` | `TX_100011` | 100011 | `stop` |
| `mistralai/mistral-large-4-0` | `JDOGO_LEGIBLE_KEYS` | `orders_cnt_cancelled` | `filter_count` | `20` | *(empty / truncated)* | `length` |
| `mistralai/mistral-large-4-0` | `TOON` | `orders_cnt_cancelled` | `filter_count` | `20` | *(empty / truncated)* | `length` |
| `mistralai/mistral-large-4-0` | `JDOGO_LEGIBLE` | `orders_cnt_cancelled` | `filter_count` | `20` | *(empty / truncated)* | `length` |
| `mistralai/mistral-large-4-0` | `JDOGO_STANDARD` | `orders_cnt_cancelled` | `filter_count` | `20` | *(empty / truncated)* | `length` |
| `mistralai/mistral-large-4-0` | `JDOGO_AUTO` | `orders_cnt_cancelled` | `filter_count` | `20` | *(empty / truncated)* | `length` |
| `mistralai/mistral-large-4-0` | `JDOGO_STANDARD` | `people_cnt_berlin` | `filter_count` | `15` | *(empty / truncated)* | `length` |
| `mistralai/mistral-large-4-0` | `JDOGO_LEGIBLE_KEYS` | `people_cnt_berlin` | `filter_count` | `15` | *(empty / truncated)* | `length` |
| `mistralai/mistral-large-4-0` | `JDOGO_LEGIBLE` | `people_cnt_berlin` | `filter_count` | `15` | *(empty / truncated)* | `length` |
| `mistralai/mistral-large-4-0` | `JDOGO_AUTO` | `people_cnt_berlin` | `filter_count` | `15` | *(empty / truncated)* | `length` |
| `mistralai/mistral-large-4-0` | `JDOGO_LEGIBLE` | `inv_sum_qty_electronics` | `sum_or_avg` | `2300` | *(empty / truncated)* | `length` |
| `mistralai/mistral-large-4-0` | `JDOGO_LEGIBLE` | `ledger_sum_audited` | `sum_or_avg` | `103010.00` | *(empty / truncated)* | `length` |
| `mistralai/mistral-large-4-0` | `JDOGO_LEGIBLE_KEYS` | `ledger_sum_audited` | `sum_or_avg` | `103010.00` | *(empty / truncated)* | `length` |
| `mistralai/mistral-large-4-0` | `JDOGO_AUTO` | `ledger_sum_audited` | `sum_or_avg` | `103010.00` | *(empty / truncated)* | `length` |
| `mistralai/mistral-large-4-0` | `JSON` | `orders_sum_cancelled` | `sum_or_avg` | `4000.00` | *(empty / truncated)* | `length` |
| `mistralai/mistral-large-4-0` | `TOON` | `orders_sum_cancelled` | `sum_or_avg` | `4000.00` | *(empty / truncated)* | `length` |
| `mistralai/mistral-large-4-0` | `JDOGO_LEGIBLE` | `orders_sum_cancelled` | `sum_or_avg` | `4000.00` | *(empty / truncated)* | `length` |
| `mistralai/mistral-large-4-0` | `JDOGO_LEGIBLE_KEYS` | `orders_sum_cancelled` | `sum_or_avg` | `4000.00` | *(empty / truncated)* | `length` |
| `mistralai/mistral-large-4-0` | `JDOGO_STANDARD` | `orders_sum_cancelled` | `sum_or_avg` | `4000.00` | *(empty / truncated)* | `length` |
| `mistralai/mistral-large-4-0` | `JDOGO_AUTO` | `orders_sum_cancelled` | `sum_or_avg` | `4000.00` | *(empty / truncated)* | `length` |
| `mistralai/mistral-large-4-0` | `JDOGO_LEGIBLE` | `people_two_london_mgr` | `two_condition_filter` | `2` | *(empty / truncated)* | `length` |
| `mistralai/mistral-large-4-0` | `JDOGO_LEGIBLE_KEYS` | `people_two_london_mgr` | `two_condition_filter` | `2` | *(empty / truncated)* | `length` |
| `mistralai/mistral-large-4-0` | `JDOGO_AUTO` | `people_two_london_mgr` | `two_condition_filter` | `2` | *(empty / truncated)* | `length` |
| `mistralai/mistral-large-4-0` | `JDOGO_STANDARD` | `inv_two_electronics` | `two_condition_filter` | `6` | *(empty / truncated)* | `length` |
| `mistralai/mistral-large-4-0` | `JDOGO_LEGIBLE_KEYS` | `inv_two_electronics` | `two_condition_filter` | `6` | *(empty / truncated)* | `length` |
| `mistralai/mistral-large-4-0` | `JDOGO_AUTO` | `inv_two_electronics` | `two_condition_filter` | `6` | *(empty / truncated)* | `length` |
| `mistralai/mistral-large-4-0` | `JDOGO_LEGIBLE_KEYS` | `ledger_null_amount` | `null_handling` | `0` | *(empty / truncated)* | `length` |
| `mistralai/mistral-large-4-0` | `JDOGO_STANDARD` | `ledger_null_amount` | `null_handling` | `0` | *(empty / truncated)* | `length` |
| `mistralai/mistral-large-4-0` | `JDOGO_AUTO` | `ledger_null_amount` | `null_handling` | `0` | *(empty / truncated)* | `length` |
| `mistralai/mistral-large-4-0` | `JDOGO_LEGIBLE_KEYS` | `orders_not_null_notes` | `null_handling` | `60` | *(empty / truncated)* | `length` |
| `mistralai/mistral-large-4-0` | `JDOGO_LEGIBLE` | `orders_not_null_notes` | `null_handling` | `60` | *(empty / truncated)* | `length` |
| `mistralai/mistral-large-4-0` | `JDOGO_STANDARD` | `orders_not_null_notes` | `null_handling` | `60` | *(empty / truncated)* | `length` |
| `mistralai/mistral-large-4-0` | `JSON` | `orders_not_null_notes` | `null_handling` | `60` | *(empty / truncated)* | `length` |
| `mistralai/mistral-large-4-0` | `TOON` | `orders_not_null_notes` | `null_handling` | `60` | *(empty / truncated)* | `length` |
| `mistralai/mistral-large-4-0` | `JDOGO_AUTO` | `orders_not_null_notes` | `null_handling` | `60` | *(empty / truncated)* | `length` |
| `mistralai/mistral-large-4-0` | `JDOGO_LEGIBLE` | `users_null_department` | `null_handling` | `0` | *(empty / truncated)* | `length` |
| `mistralai/mistral-large-4-0` | `JDOGO_LEGIBLE_KEYS` | `users_null_department` | `null_handling` | `0` | *(empty / truncated)* | `length` |
| `mistralai/mistral-large-4-0` | `JDOGO_AUTO` | `users_null_department` | `null_handling` | `0` | *(empty / truncated)* | `length` |

## 8. Items Not Done or Verified (Stated Plainly)

1. **Mistral Large 4 Full-Benchmark Usability**: Mistral Large 4 generated up to 1,999 internal reasoning tokens on aggregation and count queries, hitting the 2,000 `max_tokens` ceiling on 34.3% (37/108) of calls and leaving empty output across all formats. Per validation rules, Mistral's full-set aggregation numbers are flagged invalid.
2. **Whole-Number Decimal Prototype**: The unreleased prototype removing trailing `.0` from whole-number decimals (to reach -21% vs TOON) was intentionally not implemented in this validation run, as instructed.
