# Fix round: nested output, guessable benchmark, plain CSV, instruction wording

> 2026-11-23. About 1,060 live OpenRouter calls for about $0.34, 0 errors. Models: DeepSeek V4.1 Flash (cheap, reasons through the rows) and GPT-4o-mini (cheap, answers directly). Mistral was dropped on cost.
> Logs: `benchmarks/results/live_runs/v3_nested_*.jsonl`, `v3_flat_*.jsonl`, `v3_instr_ab_*.jsonl`. Items: `scripts/live_test_items_v3.json` (new, see issue 2).
> Paired tests: exact McNemar on correctness, sign test on output tokens, both on the same questions and repeats.

## Summary

| Issue | Decision | Evidence |
|---|---|---|
| 1. Reasoning model writes ~50% more output on JDogo nested tables | **Fixed and shipped:** the instruction lists each row's cells in order | DeepSeek: output −16% vs the old AUTO (lower in 37/51 pairs, p = 0.002), same input, 51/52 correct; cheapest per correct answer |
| 2. Flat benchmark questions were guessable | **Fixed:** new item set v3 | No answer covers more than 19% of a dataset's questions (was 35% on `users`); a test enforces at most 20% |
| 3. `plainCsv(true)` on flat tables | **Stays off** | Same accuracy, but DeepSeek wrote 41% more output with no instruction, so it cost more per correct answer |
| 4. Abstract `col$S` / `col^P` instruction | **Fixed and shipped:** the note names the column | DeepSeek on `users3`: output −32% (lower in 28/35 pairs, p = 0.001), 48/48 correct |
| 4b. Same idea for constant columns | **Rejected:** kept the generic `'col=V'` line | Naming the constant raised output 11% on `inventory3` (p = 0.19, no gain) |

All changes are in Java (`JDogoAI.instructionFor`) and both SDK ports (`instruction_for`, `instructionFor`). They are byte-identical on the regenerated `conformance_encode_vectors.json`.

## 1. Nested tables: three candidates, DeepSeek V4.1 Flash, 26 questions × 2 repeats

| Format | Correct | Mean input | Mean output | Truncated | $ per 1k correct |
|---|---:|---:|---:|---:|---:|
| JSON | 52/52 | 5,682 | 353 | 0 | 0.355 |
| JDogo AUTO (old instruction) | 50/52 | 3,122 | 493 | 2 | 0.265 |
| **Row guide (now AUTO)** | **51/52** | **3,113** | **414** | 1 | **0.243** |
| Labelled list items (`sku=… qty=…`) | 50/52 | 3,845 | 418 | 2 | 0.287 |
| Separate child table | 51/52 | 3,813 | 378 | 1 | 0.271 |

- Output change against the old AUTO: row guide −16% (p = 0.002), labelled items −15% (p = 0.001), child table −23% (p = 0.007).
- The row guide is the only candidate that adds no input tokens, so it wins on cost.
- Accuracy against JSON: 51 vs 52, not significant.
- GPT-4o-mini: 13/26 for every variant, the same as JSON, at about half JSON's cost per correct answer.

The instruction now reads:
> Data is a table of 60 rows, one per line after the '@' header line. Each row's cells, in order: order_id, status, customer_id, name, city, zip, items. items is a list in [ ] with one entry per ';'; each entry is sku,qty,price.

The old instruction said:
> 'col{a,b}': the object's fields a, b fill that many cells in the row. 'col[]{a,b}': a list in [ ], items separated by ';', each item's a, b separated by ','.

## 2. New flat benchmark (v3)

`LiveTestItemGeneratorV3` writes three new flat datasets (`ledger3`, `users3`, `inventory3`, 60 rows each) with random, uneven values, and 16 questions per dataset:
- 4 point lookups and 4 reverse lookups;
- 4 single-condition counts and 4 two-condition counts, chosen so their answers are distinct (two-condition answers are 1–9).

There are no whole-table sums (non-reasoning models cannot do them in any format) and no "how many are null" questions whose answer is always 0. It also carries the 26 v2 `nested_orders` questions with the nested variants. `LiveTestItemGeneratorV3Test` fails if one answer covers more than 20% of a dataset.

Results (old AUTO instruction; the new one only changes `users3`):

| Dataset | Model | JSON | TOON | JDogo AUTO | Plain CSV |
|---|---|---:|---:|---:|---:|
| ledger3 | DeepSeek | 16/16, $0.161 | 16/16, $0.143 | 16/16, **$0.128** | 16/16, $0.151 |
| users3 | DeepSeek | 16/16, $0.143 | 16/16, $0.114 | 16/16, $0.118 | 16/16, **$0.103** |
| inventory3 | DeepSeek | 16/16, $0.171 | 16/16, $0.142 | 16/16, **$0.124** | 16/16, $0.129 |
| ledger3 | GPT-4o-mini | 9/16 | 9/16 | **10/16** | 10/16 |
| users3 | GPT-4o-mini | 8/16 | 11/16 | **13/16** | 13/16 |
| inventory3 | GPT-4o-mini | 10/16 | 11/16 | 10/16 | 10/16 |

Dollar figures are per 1k correct answers.

- The v3 questions now separate formats on the non-reasoning model. On `users3`, AUTO beat JSON 5–0 (p = 0.06).
- On `users3`, plain CSV was cheaper for DeepSeek than the old AUTO. The traces showed why: the model spent about 100 tokens puzzling over `email$@corp.example`. Issue 4 fixes that: the new AUTO writes 32% less output there (see the A/B below).

## 3. Plain CSV for tables with no JDogo features

`ledger3` is such a table, so its CSV prompt is exactly what `plainCsv(true)` sends.
- DeepSeek: 16/16 for both, but 415 output tokens with no instruction against 295 with one, so $0.151 vs $0.128 per 1k correct.
- GPT-4o-mini: 10/16 for both, $0.314 vs $0.321.

The 27-token instruction pays for itself on reasoning models, so **`plainCsv` stays off by default**.

## 4. Naming the affix and constant columns (A/B against the old instruction)

DeepSeek, three repeats; GPT-4o-mini, one. Old means the instruction before this round.

| Dataset | Change | Output, old → new (paired) | Sign test | Correct |
|---|---|---|---|---|
| users3 | "Header 'email$@corp.example' is column email: add '@corp.example' after each value." | 15,201 → 10,339 tokens (−32%) | new lower in 28/35, **p = 0.001** | 48/48 both |
| inventory3 | "Header 'warehouse=WH-NORTH': every row has warehouse WH-NORTH, …" | 20,334 → 22,517 tokens (+11%) | new lower in 19/48, p = 0.19 (no gain) | 48/48 both |

- **Shipped:** concrete notes for prefix and suffix columns.
- **Constant columns:** back to the generic `'col=V' means every row has value V; that column is not repeated in the rows.`, so `inventory`-style prompts are identical to before.
- **GPT-4o-mini:** 13/16 vs 14/16 and 9/16 vs 10/16, one question apart in each case; no evidence of an accuracy change.

## What changed in the code
- `JDogoAI.instructionFor` now parses the header (`parseHeader`, `describe`). For nested headers it writes the cells in row order and one sentence per list or optional object. Each prefix or suffix column gets a named note. Constant columns keep the generic line. An unparseable header falls back to the short generic instruction.
- The Python and TypeScript `instruction_for` / `instructionFor` were ported to match exactly, and the vectors were regenerated.
- `LiveTestItemGeneratorV3` and its test were added.
- `scripts/live_benchmark_openrouter.py` now accepts per-model prompt maps under any format key (used to keep the old AUTO as `JDOGO_AUTO_PREV` for the A/B).
- `scripts/live_test_items.json` (v2) was regenerated: its AUTO and LEGIBLE_KEYS prompts carry the new instructions for nested and affix datasets. Earlier logs keep their own prompt hashes.

## Still open
- Single-question differences on GPT-4o-mini are within noise. A larger v3 run (more seeds) would tighten the flat-table accuracy numbers.
- Real customer data has still not been tested.
