# JDogo vs reference TOON — token comparison (offline)

> Measured 2026-11-22. No API calls. Tokenizer: o200k (`jtokkit` 1.1.0, the GPT-4o family).
> TOON = the reference encoder `@toon-format/toon@4.4.0`; every output decodes back to the input with the reference decoder.
> JDogo = `DocCodec.encodeLegibleKeys` (what AUTO ships). Every output decodes back to the input with `DocCodec.decode` (numbers compared by value).
> Datasets: the five flat datasets of `scripts/live_test_items.json` and the four shapes of `NestedSparseTokenBenchmark` (seed 20261122).

## Why this file exists
The in-repo `jdogo-toon-adapter` (removed in 2.1.0) was not a faithful TOON baseline. The "TOON (adapter)" column below records what it produced:

| Dataset | Adapter problem (checked with the reference decoder) |
|---|---|
| sparse_events, optional_users | header taken from the first row; fields missing from that row are **silently dropped** (does not decode to the input) |
| nested_orders | nested objects written as Java `Map.toString()` (`{customer_id=CUST_126, …}`); not valid TOON |
| config_tree | does not decode to the input |
| flat orders | invalid escape `\,` inside quoted strings; writes `5.0` where TOON writes `5` |
| flat inventory, people | writes `15.0` / quotes `"New York"` where the reference does not; decodes correctly but is 0–6% larger |
| flat users, ledger | byte-identical to the reference |

The Java benchmarks now use JToon 2.0.9 instead. On the four nested shapes, the regenerated `NESTED_SPARSE_TOKENS.md` gives the same TOON token counts as the reference column here (5,221, 4,113, 3,370 and 370).
`scripts/toon_reference_prompts.mjs` rewrites the TOON prompts in the live benchmark files with the reference encoder.

## Data tokens (payload only)

| Dataset | JSON | TOON (reference) | TOON (adapter) | JDogo LEGIBLE_KEYS | JDogo vs TOON |
|---|---:|---:|---:|---:|---:|
| flat users | 3,022 | 1,834 | 1,834 | 1,335 | −27.2% |
| flat ledger | 3,394 | 2,186 | 2,186 | 2,083 | −4.7% |
| flat people | 3,571 | 2,204 | 2,204 | 1,666 | −24.4% |
| flat orders | 4,471 | 3,190 | 3,378 | 3,047 | −4.5% |
| flat inventory | 2,682 | 1,496 | 1,576 | 1,097 | −26.7% |
| **flat total** | 17,140 | 10,910 | 11,178 | 9,228 | **−15.4%** |
| nested_orders | 5,042 | 5,221 | 4,360 (invalid) | 2,643 | −49.4% |
| sparse_events | 3,515 | 4,113 | 1,692 (lossy) | 2,183 | −46.9% |
| optional_users | 2,546 | 3,370 | 1,438 (lossy) | 1,350 | −59.9% |
| config_tree | 364 | 370 | 365 (lossy) | 225 | −39.2% |
| **nested/sparse total** | 11,467 | 13,074 | — | 6,401 | **−51.0%** |

On nested and sparse data, reference TOON falls back to its indented list form and is larger than minified JSON.
JDogo's instruction line costs more than TOON's on these shapes (nested_orders +70 tokens, config_tree +95, the others +23, against TOON's 10); with instructions the nested/sparse total is −49.6%.

## Full prompts, 130 live items (instruction + question + data)

| Format | Tokens | vs TOON (reference) |
|---|---:|---:|
| JSON | 448,569 | +55.8% |
| TOON (reference) | 287,889 | — |
| JDOGO_STANDARD | 277,827 | −3.5% |
| JDOGO_LEGIBLE (strips keys; loses accuracy) | 200,295 | −30.4% |
| **JDOGO_LEGIBLE_KEYS / AUTO** | 247,251 | **−14.1%** |

| Dataset | LEGIBLE_KEYS vs TOON |
|---|---:|
| users | −25.3% |
| ledger | −4.1% (code-like `ACC_` values kept verbatim for accuracy) |
| people | −22.9% |
| orders | −3.9% (UUID keys dominate) |
| inventory | −23.9% |

## What can be claimed
- Flat uniform tables: about 14–15% fewer tokens than TOON with identifiers kept intact (accuracy parity still to be confirmed live with these prompts).
- Nested, sparse and optional-field data: about 50% fewer tokens than TOON, and fewer than JSON. Not yet validated live for accuracy.
- Earlier live results that compare against "TOON" used the adapter. Users and ledger are unaffected (identical text); for orders, inventory and people the adapter TOON was 0–6% larger than real TOON.

## CSV and Markdown baselines (full prompts, 26 questions per dataset)

> Added 2026-11-22. Same items file (`scripts/live_test_items.json`, now with `CSV`, `MARKDOWN` and `JDOGO_DENSE` prompts); o200k tokens of the whole prompt (instruction + data + question), summed over a dataset's 26 questions. CSV and Markdown carry no instruction; they exist only for flat data.

| Dataset | JSON | TOON | JDogo AUTO table | JDogo dense | CSV | Markdown |
|---|---:|---:|---:|---:|---:|---:|
| users | 79,191 | 48,563 | **36,395** | 36,395 | 42,999 | 51,189 |
| ledger | 88,880 | 57,758 | 55,522 | 55,522 | **54,794** | 58,252 |
| people | 93,465 | 58,183 | **46,365** | 46,365 | 53,139 | 59,119 |
| orders | 117,006 | 83,986 | 80,840 | 80,840 | **79,306** | 82,816 |
| inventory | 70,365 | 39,789 | **30,403** | 30,403 | 37,345 | 41,895 |
| nested_orders | 137,087 | 139,999 | **74,245** | 74,245 | — | — |
| sparse_events | 87,783 | 102,733 | 65,163 | 56,011 | **55,023** | 60,353 |

- JDogo beats plain CSV where it hoists something (users, people, inventory: 13–19% smaller) and loses to it by its instruction where there is nothing to hoist (ledger, orders: 1–2% larger). `OptimizationOptions.plainCsv(true)` closes that gap by sending such tables as plain CSV; it is off until a live run confirms accuracy.
- On sparse data plain CSV is 16% smaller than the `@:` hybrid rows AUTO ships, but live runs settle it for the hybrid rows: DeepSeek V4.1 Flash scored hybrid 25/26, plain CSV 18/26, dense JDogo 15/26 (`LIVE_CRITICAL_NESTED_SPARSE.md`), and Mistral Large 4 earlier 100% vs 73%. Per correct answer the hybrid rows were the cheapest.
- Markdown tables are larger than CSV everywhere; they are not a serious contender on tokens.
