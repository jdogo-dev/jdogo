# Gaps found and enhancements, in priority order

Everything here was found while building and running this benchmark, or in the test runs before it. Each item says where the problem is and how it was found.

**Priority:**
- **P0:** wrong data, or a broken promise.
- **P1:** an accuracy or cost loss that users would notice.
- **P2:** tooling and evidence.

## Format and SDKs

| # | Priority | Gap | Evidence | Fix |
|---|---|---|---|---|
| 1 | P0 | **Java lost columns when re-encoding decoded sparse tables.** `encode(decode(x))` dropped fields, because decoded rows share one schema object | `ReencodeDecodedTest` fails before the fix and passes after; speed unchanged | **Fixed** on jdogo-java branch `feat/proxy-hardening` (not pushed). Add a decode-then-re-encode mode to the hub fuzzers |
| 2 | P0 | **Java writes different bytes on tables longer than 64 rows.** It picks each column's form from the first 64 rows and drops a prefix that a later row breaks; Python and TypeScript use the prefix that fits every row | `offline/results.md`: sensor and order datasets are not byte-identical across SDKs, though every SDK reads every other's output | When the sample fails a later row, recompute that column from all rows (`DocCodec.java:1145`, and the same pattern for CONST, DICT, DELTA and TIME) |
| 3 | P1 | **Whole floats:** Java writes `42.0` where Python and TypeScript write `42`. Spec 5.2 allows both | Same benchmark, `order_lifecycle` | Spec 2.3: compact writers MUST use the integer form. This also saves a token per cell |
| 4 | P1 | **The fuzzers never byte-compare tables.** `is_byte_identical_candidate` leaves out every list of objects | Gaps 2 and 3 went undetected | Byte-compare tables, including ones longer than 64 rows, and add the 6 time and null datasets as fixed cases |

## `ask()` compute and schema card

| # | Priority | Gap | Evidence | Fix |
|---|---|---|---|---|
| 5 | P0 | **`is null` also matches absent fields**, so compute cannot count "set to null" separately from "not there" | `count where email is null` gives 133 on the PATCH feed, where the true count is 38 | Make `is null` match only real nulls, and add `is missing` and `is present`. Spec the difference |
| 6 | P1 | **The schema card reports absent fields as nulls.** `shipped_at (string, nulls: 65)` when those orders simply have no `shipped_at` | `prompts/` for `D_orders_*`, ASK_SCHEMA arm | Report `missing: N` and `nulls: N` separately |
| 7 | P1 | **No min or max over timestamps or strings.** `max(at)` fails with "Non-numeric value in max" | Probe during case building | Allow min and max on ISO timestamps and strings, compared as text, which is exact for canonical UTC |
| 8 | P1 | **No time arithmetic or windows** such as "hours between created_at and shipped_at" or "per hour" | The D4 time-difference questions can only be answered by reading rows | Add `duration(a, b)` and a time bucket for `group by` |

## Benchmark method (lessons from this run)

| # | Priority | Gap | Evidence | Fix |
|---|---|---|---|---|
| 9 | P0 | **The budget guard has to act per call.** Checking only when calls are queued let a model run past its budget | First run, fixed in `run.py` (`Spend`) | **Fixed.** The guard runs before every call, projects the model's final cost from what it has spent, and stops on a `runs/STOP` file |
| 10 | P1 | **Unpinned models spread calls across providers, so the prompt cache never hits.** DeepSeek V4.1 Flash has 33 endpoints | 76 calls over 14 providers with a 0% cache-hit rate | **Fixed.** `config/models.json` pins one provider per model, the cheapest with cache pricing |
| 11 | P1 | **Reasoning models run out of output tokens.** At `max_tokens` 800 with effort "low", DeepSeek V4.1 Flash spent every token reasoning on 49 of 141 calls and answered nothing | `finish_reason: length`, `reasoning_tokens: 800` | **Fixed.** Now 2000, and answers cut off by the limit are retried, not scored. Record `finish_reason` in every published table |
| 11b | P1 | **The answer-format sentence fights the compute prompt.** The questions end with "Respond with only the number", which models obeyed over "Answer with the expression only", so 38 correct counts were scored as "no expression". The original E1 removed that sentence; the rebuild had not | GPT-6 Luna ASK_ROWS 12/50; the replies were bare numbers | **Fixed.** `build_cases.py` removes the sentence for ASK arms, and `run.py` redoes any call whose prompt hash changed (141 per model). The same conflict exists for real users of `ask()`: strip answer-format sentences in `format_compute_prompt` itself |
| 11c | P1 | **The schema card gives the answer away.** It lists `nulls: N` per column, so models answer null-count questions straight from the card instead of writing an expression (`D_orders_1` answered "30") | GPT-6 Luna D4 ASK_SCHEMA | Expected behaviour, but `ask()` treats it as unparseable and falls back to rows (a second paid call). Accept a bare number when the question is a plain count the card answers, or say in the prompt that the card's counts may be used |
| 12 | P1 | **Published models retire.** Gemini 2.5 Flash is no longer on OpenRouter, so its arms can never be rerun | OpenRouter model list, 2026-12-03 | Keep versioned run logs (this folder), and date every published number by model and run |
| 13 | P2 | **Old evidence is built from hard-coded numbers and git-ignored logs** (`build_studio_evidence.py:547`, `.gitignore:17`) | Codex review, confirmed | Build the site's numbers from `runs/*.jsonl` here, and commit the logs to the hub's `evidence/` |

## Proxy and product (from the 2.4 work)

| # | Priority | Gap | Status |
|---|---|---|---|
| 14 | P0 | The MCP proxy had no limits on frame size, waiting calls or rewrite work; cancelled calls stayed pending; duplicate keys collapsed silently | **Fixed** on `feat/proxy-hardening` (11 tests, not pushed) |
| 15 | P1 | Receipts did not say why a format was rejected or when the result is still over budget | **Fixed** on the same branch |
| 16 | P1 | The MCP proxy is Java only | 2.4 plan, track C: port to TypeScript |
| 17 | P2 | The Python SDK takes 5–47 ms on these datasets, against 0.3–2 ms for C `json` | Optional C or Rust speedups, or keep Python for correctness and point heavy users to Java or TypeScript |

## Found by the model runs

| # | Priority | Gap | Evidence | Fix |
|---|---|---|---|---|
| 18 | P1 | **On timestamp and null data, reasoning models run out of tokens more often on JDogo prompts.** When they do answer, JDogo is the most accurate (95.5%, against 95.2% for TOON and 94.3% for JSON). The main cause is counting in sparse columns: a missing field is an empty cell, so the model has to count comma positions. A second cause: Claude Haiku 5.5 sometimes narrated the prefix instruction ("I added the `2026-11-01T` prefix…") instead of answering | D4, 4 models: no answer within 2,000 tokens JDogo 68, JSON 45, TOON 47. Null vs absent counts alone: 26 / 15 / 17. Time windows are about equal (5 / 4 / 5) | Prompt mode: write sparse columns as key form (`@:` record lines) or mark missing cells explicitly; don't hoist prefixes on timestamp columns; phrase the instruction as a description, not a task. Rerun D4 |
| 19 | P2 | **The budget projection made from the first (uncached, largest) calls is a worst case.** It stopped Gemini 3.8 Flash and Gemini 4 Hydrogen after 46 calls | `runs/console.log` | Set each budget at or above the no-cache worst case, or project from cache-warm calls only |
| 20 | P2 | **The cheaper Gemini endpoints listed on OpenRouter ($0.375/M) were not used.** Pinning to Google AI Studio billed the $0.75/M tier | Billed cost matches 0.75/3.75 exactly | Look into OpenRouter's service-tier parameter before the next run |

| 21 | P1 | **ask() on nested data:** models write leaf names (`city`, `zip`, `name`) where compute needs `customer.city` | All 11 E1 ask() failures (nested orders) | Resolve a leaf name when it is unique; list full dotted paths in the schema card |
| 22 | P1 | **Reasoning output dominates the bill.** On D4, JDogo prompts were 37% smaller than JSON, but drew 24% more output tokens (762 against 616 per call) | `results/summary.json` | Publish cost per correct answer, not input tokens. Prompt fixes in #18 should reduce reasoning length |
| 23 | P2 | **An expired key produced 1,000+ logged 401s** before the run was stopped by hand | `runs/*.jsonl` errors | Stop the whole run on the first 401 or 402; check the key's expiry and credit (`/api/v1/key`) before starting |

## Not finished

GPT-6.2 Sol Pro, the two Gemini models and Claude Sonnet 5.5 are partial or missing because the key expired. Their logs are kept. A run with a new key fills them in (REPORT.md, section 7).

## Status after the fixes for run 2 (2026-12-03, local branches, not pushed)

| # | Gap | Status | Where |
|---|---|---|---|
| 1 | Java re-encode lost columns on sparse tables | **Fixed and tested.** The hub fuzzer gained a decode-then-re-encode mode | jdogo-java `feat/proxy-hardening`; hub `test/fuzz-tables-reencode` |
| 2 | Java chose column forms from 64 rows | **Fixed.** Every row decides (spec 2.3 rule 2.1); 10k-row Java encode went from 7.5 to 11.5 ms | jdogo-java |
| 3 | Whole floats `42.0` vs `42` | **Fixed.** Integer form required (rule 1.1); `-0` is written `0` (rule 1.2) | jdogo-java |
| 3b | **New, found while fixing 2 and 3:** 19 of 206 shared cases gave different compact bytes in Java | **Fixed in all three SDKs.** One number spelling, ECMAScript style (rule 1.3); `\b` and `\f` escapes (rule 1.4); the collapse guard added to Python and TypeScript compact (rule 2.2); constant nested objects (rule 2.3). Java, Python and TypeScript now write identical bytes on every shared case (TypeScript: the 154 it can represent exactly) | all SDKs; spec 2.3 |
| 4 | Fuzzers never byte-compared tables | **Fixed.** Every JS-exact value is byte-compared, tables included | hub |
| 5 | `ask()`: `is null` mixes null and missing | **Fixed without breaking 2.1.** `is null` keeps meaning "no value"; new `is missing` and `is present`; explicit null is `is null and is present` (rule 4.1) | all SDKs; spec 2.3 |
| 6 | Schema card counted missing as null | **Fixed.** `nulls: N` and `missing: M` are separate, and timestamp columns show a range (rule 4.4) | all SDKs |
| 7 | No min/max over text or timestamps | **Fixed** (rule 4.2) | all SDKs |
| 8 | No duration or time-bucket arithmetic | **Deferred, on the evidence.** Run 1 answered every time-difference question by reading (11–12 of 12 per format), so there is no measured need yet | — |
| 11b | Answer-format sentence fights the compute prompt | **Fixed in the SDK.** `format_compute_prompt` and `format_routing_prompt` remove it (rule 4.5) | all SDKs |
| 11c | Schema card gives null counts away | **Mitigated.** The instruction now asks for an expression even when the card shows the number (rule 4.6) | all SDKs |
| 18 | Models count empty cells badly; timestamp prefixes; "add" wording | **Fixed.** Timestamps stay whole; `@:` named fields when a column is missing in at least 20% of rows; descriptive wording (rules 3.1–3.3). To be measured by run 2 | all SDKs |
| 21 | ask() nested leaf names | **Fixed.** A unique leaf resolves (`city` to `customer.city`); an ambiguous one is an error (rule 4.3) | all SDKs |
| 9, 10, 11, 23 | Runner: guard per call, provider pinning, token cap, expired key | **Fixed.** Also a key check before the first call | `scripts/run.py` |
| 19 | Projection from uncached first calls | **Mitigated.** Budgets set at or near the no-cache worst case | `config/models.json` |
| 20 | Cheaper Gemini tier unused | **Open.** OpenRouter's service-tier parameter is not verified | — |
| 22 | Reasoning output dominates the bill | **Reported.** Cost per correct answer is now the headline column in every table | `scripts/summarize.py` |
| 24 | **New:** the benchmark built JDogo prompts with a placeholder question, so the question-aware encoder was never exercised | **Fixed.** JDogo prompts are built per question, exactly as `format_prompt` sends them | `scripts/build_cases.py` |
| 25 | **New:** the context wire format puts a 64-character hash in every block header, which a model never needs; run 2's context prompts are 12% larger than JSON + JSON Patch | **Open.** Offer a model view without hashes and digests | jdogo context |
| 16 | MCP proxy is Java only | **Open.** Planned 2.4 work (TypeScript port), not a gap fix | — |
| 17 | Python SDK speed | **Open.** Unchanged | — |
| 26 | **New, found by the fuzzer once tables were byte-compared:** Java's memoized-schema shortcut (`SCHEMA_CACHE`, keyed by column names) reused column forms from an earlier table, so its output depended on what it had encoded before; a compiled schema also skipped the inline-form comparison | **Fixed.** `encode()` no longer uses the shortcut (spec 2.3 rule 2.4). `compile()` remains for callers who reuse a schema on purpose | jdogo-java |
| 27 | **New:** Python counted an emoji as one symbol where Java and TypeScript count two UTF-16 units, which changed a dictionary choice; ditto marks on whole floats differed in TypeScript | **Fixed** (spec 2.3 rule 2.5) | Python, Java |
| 28 | **New, a cost of the fixes above:** Java encode of 10k rows went from about 7.5 ms to 17–18 ms. Every row now decides, there is no schema cache, and Java 17 checks for shortest number digits; Python takes 130–270 ms for the same work | **Open, a trade-off made on purpose:** identical bytes over speed. Next: profile `buildFields` and the Java 17 digit check; offer an explicit `compile()` fast path for streaming | jdogo-java |

## Found and fixed during run 2 (models tested cheapest first)

| # | Gap | Status |
|---|---|---|
| 29 | Table-writing instructions gave no value rules or header, so a model wrote "not fragile" for false and reasoned longer | **Fixed** in `JDogoOutputParser` (Python): exact header plus value rules. 20/20, and fewer output tokens than JSON |
| 30 | In the context wire form, `~` marks both a replacement and a null; a model read `~eta=~` as "unchanged" | **Fixed** for models: `format_for_model()` writes `add`, `set` and `remove` as words, nulls as `null`, and drops hashes. Haiku 31 to 36/36; prompt 17% smaller than JSON Patch |
| 31 | Models miscount rows in long tables | **Improved:** rows are numbered in tables of 20 or more rows (prompt only). Counting 168 to 176, time and null 285 to 293 on 4 models |
| 32 | With rows numbered, Claude Haiku 5.5 quoted the row before answering | **Fixed** by the wording "answers should not quote rows": 69 to 74/74 |
| 33 | "Answer the question directly" | **Tried and removed:** no gain on quoting, and it hurt counting |
| 34 | Gemini on OpenRouter returned no cached tokens; GPT-6.2 Sol Pro cached only 29%, so a full run costs about $30 | **Open:** check direct provider caching, or the batch tiers |
| 35 | Items 29–32 are in Python only | **Open:** port to TypeScript and Java, with shared test cases, before release |
