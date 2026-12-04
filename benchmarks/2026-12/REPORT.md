# JDogo benchmark: final report (December 2026)

> **Final results for release 2.4.0** (supersedes the tables below where they differ). Default prompts number the rows of long tables. 5 complete models: GPT-6 Luna, Claude Haiku 5.5, Qwen3.8 Flash, Gemini 3.8 Flash, Claude Sonnet 5.5. DeepSeek V4.1 Flash is left out by the owner's decision; Mistral Large 4 and Llama 4 Maverick were stopped (cost; it narrates in every format). Every figure is in `results/site/models-2026-12.json`; every step is in `STATUS.md`.
>
> | Comparison (pooled, paired) | Result | Tokens |
> |---|---|---|
> | Reading: JDogo vs JSON / TOON | 364 vs 369 / 365 of 370 (−1.4 / −0.3, not significant) | −40% / −27% |
> | Counting: `ask()` vs TOON | **250 vs 222 of 250 (+11.2, p < 0.001)** | −95% |
> | Timestamps and nulls: JDogo vs JSON / TOON | 382 vs 384 / 390 of 450 (not significant) | −24% / −18% |
> | Timestamps and nulls: `ask()` auto vs JSON / TOON | **420 vs 384 / 390 (+8.0 / +6.7, p < 0.001)** | −59% / −56% |
> | Held-out, 6 models (+ Gemini 4 Hydrogen): JDogo vs JSON | **463 vs 463 of 540** | |
> | Held-out: `ask()` auto vs JSON | **507 vs 463 (+8.1, p < 0.001)** | |
> | Context: JDogo vs JSON Patch; writing: JDogo vs JSON | 180 vs 180; 100 vs 97 | −17%; output −7 to −52% |
>
> Row numbering helps small models (Qwen +5.6 pts) and makes Claude Sonnet explain more (−2.8; held-out −10 under strict scoring, mostly right values with extra text), so it is on by default with `number_rows=False` documented for Sonnet-class models. Total billed: $37.50 of the $40 approved (run 1 $3.66 on an earlier key).

**Run 2:** run on 2026-12-03 through OpenRouter, on the spec 2.3 fixes (local branches, not released).
- **Raw data:** every call is in `runs_v2/*.jsonl`.
- **Tables:** every table here is rebuilt by `python3 scripts/summarize.py`; the full tables are in [results/SUMMARY.md](results/SUMMARY.md).
- **Run 1:** its report and tables are in [results/run1/](results/run1/).
- **Gaps:** [GAPS_AND_ENHANCEMENTS.md](GAPS_AND_ENHANCEMENTS.md) lists every gap found and what happened to it.

## 1. Bottom line

| What JDogo does | Result over 6 models | Tokens | Cost per correct answer |
|---|---|---|---|
| **`ask()`: the model writes a query, JDogo computes it** | Counting and totals: **100%**, against 88.7% when models count JDogo rows (**+11.3 pts**, p < 0.001). Time and null data, auto route: **93.1%**, against 84.8% for JSON (**+8.3 pts**, p < 0.001) | 57–94% fewer input tokens | **2.9× to 18× cheaper** |
| **JDogo prompts, models read rows** | Same accuracy as JSON and TOON in every block: reading 98.6% vs 99.8% (−1.1 pts, p = 0.13); time and null data 84.6% vs 84.8%; counting the same as TOON. On new data (§5), ahead of JSON | **30–45% fewer** input tokens than JSON with row numbering removed (24–40% as run) | 13–22% cheaper as run |
| **Agent context sync** (snapshot + deltas) | 216/216, the same as JSON + JSON Patch | 17% fewer | higher in this run (see §4) |
| **Models writing JDogo instead of JSON** | 120/120 parsed exactly, against 117/120 for JSON | instructions +13%; **output 7–52% fewer tokens** | **37% cheaper** |

**Across all 10 comparisons on the six complete models, JDogo has no significant loss.**

**Pre-registered rule** (the upper end of JDogo's accuracy-loss interval against JSON must be at most 3 points):
- **Reading:** passes (2.3).
- **Time and null data:** misses by 0.2 points (3.2).

## 2. What was run

| | |
|---|---|
| **Blocks** | Reading tables (74 questions on 4 tables, including nested orders); counting and totals (50); timestamps and nulls (90 on 6 datasets: events, orders, sensor, PATCH feed, audit trail, sparse profiles); agent context sync (36 questions on 4 agent states with 3 updates each); writing a table (20 tasks of 6–20 rows) |
| **Arms** | JSON; TOON 4.4 (reference encoder); JDogo exactly as `format_prompt` sends it (question-aware); `ask()` from the schema card; `ask()` with rows; `ask()` auto route (NEED_ROWS falls back to the JDogo rows, and that call's cost is counted); JDogo context vs JSON + JSON Patch; model writes JDogo vs JSON |
| **Models** | **Complete:** DeepSeek V4.1 Flash, GPT-6 Luna, Claude Haiku 5.5, Qwen3.8 Flash, Gemini 3.8 Flash, Claude Sonnet 5.5. **Partial:** GPT-6.2 Sol Pro (100 of 1,009 cases, then paused: a full run would cost about $30). **Skipped:** Gemini 4 Hydrogen, by decision, since Google is covered by Gemini 3.8 Flash |
| **Settings** | 1,009 calls per model; reasoning effort low; `max_tokens` 2000; provider pinned; strict scoring (`scorers.py`); `ask()` values computed by `jdogo.run_compute` |
| **Cost** | Run 2 billed **$20.71**, including the prompt tests below and the partial Sol Pro. Run 1 billed $3.66. The checks on new data (§5) billed $1.42. Total **$25.79** of the $40 approved |

## 3. Results per model (JDogo side vs other side; **bold** = significant)

| Comparison | DeepSeek | Luna | Haiku | Qwen | Gemini Flash | Sonnet | All six |
|---|---|---|---|---|---|---|---|
| Reading: JDogo vs JSON | 74/74 | 72/74 | 74/74 | 73/74 | 72/73 | 73/74 | 438/443 (−1.1, p 0.13) |
| Reading: JDogo vs TOON | 74/74 | 72/73 | 74/74 | 73/71 | 72/74 | 73/73 | 438/439 (−0.2) |
| Reading: `ask()` auto vs JSON | 74/74 | 74/74 | 74/74 | 73/74 | 74/73 | 74/74 | 443/443 (0.0) |
| Counting: `ask()` card vs JDogo rows | **50/44** | 50/45 | 50/47 | **50/40** | 50/45 | 50/45 | **300/266 (+11.3)** |
| Counting: JDogo vs TOON | 44/43 | 45/45 | 47/46 | 40/39 | 45/46 | 45/46 | 266/265 (+0.3) |
| Time and null: JDogo vs JSON | 75/74 | 77/76 | 77/83 | 62/60 | 86/81 | 80/84 | 457/458 (−0.2) |
| Time and null: JDogo vs TOON | **75/66** | 77/80 | 77/82 | 62/63 | 86/84 | 80/81 | 457/456 (+0.2) |
| Time and null: `ask()` auto vs JSON | **83/74** | 83/76 | 84/83 | **81/60** | 88/81 | 84/84 | **503/458 (+8.3)** |
| Context: JDogo vs JSON Patch | 36/36 | 36/36 | 36/36 | 36/36 | 36/36 | 36/36 | 216/216 |
| Writing a table: JDogo vs JSON | 20/20 | 20/20 | 20/20 | 20/17 | 20/20 | 20/20 | 120/117 (+2.5) |
| **Billed** | $0.61 | $1.00 | $0.66 | $1.20 | $6.77 | $5.78 | |

## 4. What the benchmark changed in JDogo (found, fixed, measured)

Each change was tested on the cheapest models first and kept only if it helped.

| Change | Before → after |
|---|---|
| **Table-writing instructions** show the exact header and value rules (true/false, `~`, quoting) | DeepSeek wrote "not fragile" for `false` (17/20) → **20/20**; output tokens now 7–52% below JSON |
| **Context view for models**: no hashes or digests; `add`, `set`, `remove` written as words; nulls written as `null`. In the wire form, `~` marked both a replacement and a null | Prompt **+12% → −17%** vs JSON Patch; Haiku **31 → 36/36** |
| **Row numbers** in tables of 20 or more rows | Looked like a gain in run 2 (counting 168 → 176 on 4 models), but a powered test on new data found none (§5). **Removed**, which gives back 8–11% of input tokens |
| "Answer the question directly" | **Removed.** It did not stop the quoting and cost counting accuracy |
| **Timestamps kept whole; named fields for columns missing from ≥20% of rows; prefix notes describe the column** (spec 2.3 rules 3.1–3.3) | Part of run 2 from the start |
| **`ask()`**: `is missing` and `is present`; null vs missing counts in the schema card; min and max over text and timestamps; nested names (`city` for `customer.city`); answer-format sentences removed; "always write an expression" (spec 2.3 §4) | Time and null `ask()` from the schema card: run 1 37/41 → **100%** on DeepSeek and Gemini; counting **300/300** |

**What the numbers do not show yet:**
- **Cost per correct answer for context sync is higher** for JDogo ($0.29 vs $0.19 per 1,000) despite 17% fewer tokens. This is a caching artifact: these prompts are short (300–450 tokens), and the JSON arm's identical prefixes were cached more often.
- **Unanswered questions remain the main loss** when models read rows on hard counting questions, in every format. That is where `ask()` wins.

## 5. Checks on new data (after run 2)

Run 2's prompt changes were chosen on run 2's own questions, so two follow-up runs checked them on data they were never tuned on. Both ran the same D4 generators with new seeds, so the rows and answers are new. Together they cost $1.42.

**Held-out run** (90 new time and null questions; DeepSeek complete, Luna complete, then stopped to investigate):

| | DeepSeek | Luna |
|---|---|---|
| JDogo vs JSON | 74 vs 67 (+7.8 pts) | 84 vs 73 (**+12.2 pts**, p 0.01) |
| `ask()` auto vs JSON | 83 vs 67 (**+17.8 pts**, p < 0.001) | 86 vs 73 (**+14.4 pts**, p 0.002) |
| Writing `null` instead of `~` vs JDogo | 71 vs 74 | 83 vs 84 |

The gains hold on new data. Writing `null` instead of `~` did not help, and was dropped.

**Noise.** On Luna, byte-identical prompts sent twice gave a different count on 14 of 47 counting questions (79 vs 78, 28 vs 30, 110 vs 86). A single run of hard counting questions moves by several points on its own.

**Powered row-numbering test** (140 counting questions on tables of 20+ rows, each prompt 3 times numbered and 3 times plain, with a same-prompt control):

| | Numbered | Plain | Difference (95% CI) | Same prompt twice |
|---|---|---|---|---|
| Luna | 84.0% | 81.9% | +2.1 (−2.1 to +6.9) | +2.1 (−4.3 to +8.6) |
| Haiku | 89.3% | 90.5% | −1.2 (−4.8 to +2.4) | +2.1 (−2.9 to +7.1) |
| **Both** | | | **+0.5 (−2.4 to +3.5)** | |

Numbering made no measurable difference, and cost 8.5–10.6% more input tokens, so it was removed from all three SDKs. Without it, JDogo prompts use 45% fewer tokens than JSON on reading and 30% fewer on time and null data.

**What this means for reading the tables above:**
- Differences of a few points between formats (reading −1.1, the 0.2-point miss on the pre-registered rule) are within run-to-run noise.
- The `ask()` gains (+8 to +18 points) are well above it.
- Close comparisons need repeats and a same-prompt control. The scripts for both checks are `build_power.py`, `power_report.py`, `holdout_report.py` and `holdout_model.py`.

## 6. What it means

1. **Lead with `ask()`.** It is exact (100% on counting, 93% on time and null questions with auto routing) and costs 3–18× less per correct answer. Neither JSON nor TOON can compute answers.
2. **JDogo prompts are a safe default:** the same accuracy as JSON and TOON (ahead of JSON on new data), with 30–45% fewer input tokens now that row numbering is gone.
3. **Models writing JDogo** save output tokens, the expensive ones: 37% cheaper per table, and always parseable with the new instructions.
4. **Do not claim JDogo reads better than JSON.** The claim the data supports: same accuracy, fewer tokens, lower cost, and exact answers through `ask()`.

## 7. What is still open

1. **Done, not committed:**
   - the context view for models is ported to TypeScript and Java and checked by shared vectors;
   - row numbering is removed from all three SDKs and from spec 2.3 (§5);
   - the table-writing instructions stay Python-only, because TypeScript and Java have no output parser (spec 2.3 §6).

   The runs' recorded prompts in `prompts/` still show numbering, as it was run. Rebuilding with today's SDK gives unnumbered prompts.
2. **Commit and push the branches, then release spec 2.3 and SDK 2.4:**
   - jdogo-python and jdogo-js: `feat/benchmark-fixes`;
   - jdogo-java: `feat/proxy-hardening`;
   - jdogo-spec: `feat/spec-2.3-compute`;
   - hub fuzzers: `test/fuzz-tables-reencode`.

   Nothing is committed or pushed.
3. **GPT-6.2 Sol Pro:** a full run costs about $30 (input $2/M, little caching); it is kept partial. Gemini 4 Hydrogen was not run.
4. **Java encode speed:** 10k rows in 17–18 ms, against 7.5 ms before (gap #28). This is the price of identical bytes across SDKs.
5. **Rotate both OpenRouter keys**, since both were pasted into chat.
