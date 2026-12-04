# Benchmark completion log (2026-12-03)

Every step is logged here as it finishes. Spend is the OpenRouter key's usage (run 1 used an earlier key, $3.66).

**Limit:** this key's usage stays at or below $40. It was $22.14 when this log started.

| # | Step | Result | Key usage after |
|---|---|---|---|
| 0 | Start | Cases rebuilt on the final SDK (row numbering removed): 214 JDogo and 50 ask()-with-rows prompts changed per model. The run 2 numbered cases are kept in `cases_run2_numbered/`. The held-out set is rebuilt with 3 arms; the variant runs are kept in `cases_holdout_variants/` | $22.14 |
| 1 | Final-SDK re-run, cheap models | DeepSeek, Luna, Haiku and Qwen had already answered every unnumbered prompt during the run 2 tuning (same prompt hashes): nothing to call, $0 | $22.14 |
| 1b | Hub fuzzers | SDK sources synced into the scratch hub clone (TS built, Java installed); 6 fuzzers started | – |
| 2 | Final-SDK re-run, Sonnet (264 calls) | Reading 72 vs JSON 74 (−2.7, p 0.5, −51% tokens); counting 49 vs TOON 46 (numbered run 2: 45); time and null 83 vs JSON 84 (numbered: 80; −38% tokens); no significant losses | $23.82 |
| 3 | Hub fuzzers on the final SDKs | All 6 pass with no problems: codecs (1,000 cases), codecs with time columns (600), context, streams, typed, malformed (no crashes or slow inputs) | free |
| 4 | Final-SDK re-run, Gemini 3.8 Flash (264 calls) | Reading 74 vs JSON 73 (−37% tokens); counting 47 vs TOON 46 (numbered: 45); time and null 82 vs JSON 81 (numbered: 86, within noise); ask() auto 88 vs 81. No significant losses. **Step A complete:** 6 models on the final SDK | ≈ $25.36 |
| 5 | Held-out on the final SDK: DeepSeek, Luna done; Haiku stopped at 77 calls | **Stopped to investigate.** DeepSeek did worse without numbering (held-out 68 vs 74 numbered; run 2 D4 70 vs 75) | ≈ $25.6 |
| 5a | Investigation: numbered vs plain, all paired JDogo answers per model | DeepSeek **+4.9 pts** with numbering (p 0.004, 304 pairs) and Qwen **+5.6** (p 0.01); Luna +0.7, Haiku 0, Gemini Flash 0, Sonnet −2.8 (p 0.11). The whole effect is on counting questions: DeepSeek +14 of 174, Qwen +11 of 127; other questions ±1. DeepSeek's misses are all no-answers (output budget used up); numbering cuts them (37 vs 52). The powered test (Luna, Haiku) missed this because those two models don't benefit | – |
| 6 | DeepSeek excluded by your decision | `exclude: true` in `config/models.json`; summarize.py leaves it out of every result, and its logs stay on disk. Replacement: **Mistral Large 4** (`mistralai/mistral-large-4-0`, $0.70/M in, pinned to Mistral): a famous flagship from a vendor not yet covered. Projected $1.85 for run 2 and $0.52 for held-out | ≈ $25.6 |
| 7 | Mistral Large 4 stopped (your decision: too expensive) | 164 calls, $0.79, which projects to about $4.90 for a full run (≈1,000 output tokens a call, little caching). Excluded from results, logs kept. Replacement: **Llama 4 Maverick** (`meta-llama/llama-4-maverick`, $0.35/M in, pinned to Parasail with caching). A 3-call smoke test passed ($0.0017) | ≈ $26.4 |
| 8 | Llama 4 Maverick stopped after 366 calls ($0.38) | It ignores "Respond with only …" and explains at length in every format (JSON reading 22/48, time and null 0/6 under strict scoring), so its results say nothing about formats. Excluded from results | ≈ $26.8 |

## Status at step 8: 5 complete models (Luna, Haiku, Qwen, Gemini 3.8 Flash, Sonnet)

Pooled and paired. "Numbered" is run 2 as published; "final SDK" has row numbering removed.

| Comparison | Numbered | Final SDK | Tokens, numbered → final |
|---|---|---|---|
| Reading: JDogo vs TOON | 364 vs 365 (−0.3) | 360 vs 365 (−1.4, p 0.27) | −27% → −32% |
| Reading: JDogo vs JSON | 364 vs 369 (−1.4, p 0.13) | 360 vs 369 (**−2.4, p 0.01**) | −41% → −45% |
| Counting: JDogo vs TOON | 222 vs 222 | 223 vs 222 | −12% → −23% |
| Time and null: JDogo vs TOON | 382 vs 390 (−1.8) | 380 vs 390 (−2.2, p 0.22) | −19% → −25% |
| Time and null: JDogo vs JSON | 382 vs 384 (−0.4) | 380 vs 384 (−0.9) | −24% → −30% |
| `ask()` card vs TOON, counting | | 250 vs 222 (**+11.2**, p < 0.001) | −95% |
| `ask()` auto vs TOON, time and null | | 420 vs 390 (**+6.7**, p < 0.001) | −58% |
| `ask()` auto vs JSON, time and null | | 420 vs 384 (**+8.0**, p < 0.001) | −61% |
| Context: JDogo vs JSON Patch | | 180 vs 180 | −17% |
| Writing a table: JDogo vs JSON | | 100 vs 97 | +13% instructions, fewer output tokens |

**Direction:** removing numbering saved 4–11 more points of tokens but cost accuracy. Reading slipped to a significant −2.4 against JSON (Haiku 74 → 71, Qwen 73 → 70), and Qwen loses 5.6 points on counting questions. Recommendation: restore numbering.
| 9 | Row numbering is now an **option, off by default** (`number_rows` / `numberRows`) in Python, TypeScript and Java. Spec 2.3 rule 3.4 is opt-in. A new shared vector, `table_25_rows_numbered`, is checked in all three SDKs; Java now runs the grounding vectors too (new `GroundingVectorsTest`). Suites: Python 134, TS all, Java 299, all passing | Default prompts keep the best token numbers; small models can turn numbering on | ≈ $26.8 |
| 10 | **Committed locally (nothing pushed):** jdogo-spec `feat/spec-2.3-compute` c06757f; jdogo-python `feat/benchmark-fixes` 471b3c5; jdogo-js `feat/benchmark-fixes` dce6dfb; jdogo-java `feat/proxy-hardening` 76ba08b; hub `test/fuzz-tables-reencode` ef34f09 (scratch clone, fuzzer files only). Each SDK's `spec` submodule points to c06757f. Key scan: clean | – | – |
| 11 | Held-out, Haiku (final SDK) | JSON 86, JDogo 81 (−5.6 pts, p 0.06; run 2 was −2), ask() auto 86. **Stopped to investigate.** JDogo lost 5 questions and won 0. Three were no-answers (output budget used up) on distinct and nested null counts; one was off by one (78 vs 79); one misread `email=~` as a new value. All are hard counting questions, where ask() is the recommended path (86 = JSON) | ≈ $27 |
| 12 | Held-out, Qwen (final SDK, numbering off) | JSON 61, JDogo 51 (**−11.1 pts, p 0.006**; run 2 numbered was +2), ask() auto 80 (+21.1). **Stopped to investigate**, with Gemini Flash at 123 calls. All 11 JDogo losses are answers that never came: Qwen used up its output budget counting. That is the effect numbering prevents: +5.6 pts for Qwen across 214 pairs, all on counting questions | ≈ $28.5 |
| 13 | **Row numbering on by default again** (your "do the best"): `number_rows` / `numberRows` default to true in all 3 SDKs, and you can turn it off. Spec rule 3.4 updated; grounding vectors regenerated, plus a new "numbering off" vector. Suites: Python 134, TS all, Java 299, all passing. Rebuilt cases are byte-identical to run 2's numbered prompts, so run 2's published results stand with no new calls | – | ≈ $28.5 |
| 14 | **Release prep:** spec 2.3.0 committed (2cf4729); SDKs at 2.4.0 with changelogs and spec pin 2cf4729; suites all pass. **Pushed, PRs opened:** jdogo-spec#11, jdogo-python#18, jdogo-js#17, jdogo-java#29. Nothing merged, tagged or published | – | – |
| 15 | Held-out with numbering: Haiku, Qwen | Haiku: JSON 86, JDogo 81 (−5.6, not significant; same as without numbering), ask() 85. Qwen: JSON 61, JDogo **57** (−4.4, not significant; was **51** without numbering), ask() **82 (+23.3)** | ≈ $28.7 |
| 16 | Held-out, Gemini 3.8 Flash | JSON 80, JDogo **85** (+5.6), ask() 86 (+6.7); same +5 lead as run 2 | ≈ $30.0 |
| 17 | Held-out, Sonnet: **stopped to investigate** | JSON 85, JDogo 76 (−10.0, p 0.01; run 2 −4), ask() 81. With numbered rows Sonnet explains its answers and cites row numbers, which strict scoring marks wrong. Scoring only the final line gives JDogo 84 vs JSON 90. Sonnet is the one model better without numbering. **Decision:** keep numbering on by default (5-model held-out pooled: JDogo 383 vs JSON 385, −0.4 pts), and document `number_rows=False` for Sonnet-class models, with ask() for counts | – |
| 18 | Held-out, Gemini 4 Hydrogen (new model, held-out only) | JSON 78, JDogo 80 (+2.2), ask() **87 (+10.0, p 0.04)**. **Held-out complete:** Luna, Haiku, Qwen, Gemini Flash, Sonnet, Hydrogen | ≈ $34.2 |
| 19 | **Website** | December section, held-out and models-used tables, 2.4.0 release notes. Built in the pinned Node 22 image and checked in the browser (desktop and phone). PR jdogo-dev/jdogo-website#6, not merged; merging deploys | – |
| 20 | **Final** | Key usage ≈ $34; total with run 1 $37.50 of $40. Release PRs: jdogo-spec#11, jdogo-python#18, jdogo-js#17, jdogo-java#29 (CI green), jdogo-website#6. Waiting on your go for merge, tag and publish | – |
| 21 | **Release:** spec v2.3.0 released. PRs merged: jdogo-spec#11, jdogo-python#18, jdogo-js#17, jdogo-java#29, plus jdogo-java#30 (README 2.4.0). **Python 2.4.0 on PyPI and TypeScript 2.4.0 on npm**, both installed and checked. Java publishing to Maven Central. Hub PR jdogo-dev/jdogo#41 open | – | – |
| 22 | **Java 2.4.0 on Maven Central** (checked on repo1). Hub PR jdogo-dev/jdogo#41 merged after full CI, including fuzzing and install-from-packages. Hub **v2.4.0** tagged; its release workflow builds the jars and the ghcr image | – | – |
| 23 | Website PR #6 merged **with a failing check (my mistake)**: the merge command did not stop on the CI failure. Cause: an accessibility contrast failure on the small lines of the new tables. Nothing was deployed (only Jenkins deploys). Fix in PR #7; it merges only if CI passes | – | – |
| 24 | **GitHub Actions blocked by billing** ("recent account payments have failed or your spending limit needs to be increased"): the hub main CI (artifacts and fuzzing jobs) and website PR #8 did not start. The hub commit passed the same jobs as PR #41. The website dark-mode contrast fix (#8) was measured locally: ≥ 4.79:1 dark, ≥ 5.44:1 light. Hub v2.4.0 release assets were published before the block | – | – |
| 25 | Website PR #8 merged without CI at your request (a7fbc13). Website `main` now holds 2.4.0, the December benchmark and both contrast fixes. Ready for the Jenkins `jdogo-website` job | – | – |
| 26 | Jenkins website build 25 (a7fbc13): axe flagged the muted verdict text on highlighted rows (dark). Fix PR #9 verified locally with the same axe rules (0 issues; a control with the old colour gives 16). Merged without CI at your request | – | – |
| 27 | **Deployed.** jdogo.dev serves release 4d14f24b47d1-26 (2.4.0, December benchmark) and api.jdogo.dev serves f34b7b973d99-6 (hub 2.4.0). Jenkins live checks ran 3 s after the switch, during the container swap (503s); re-run afterwards: **all 30 live checks pass** | – | – |
| 28 | Jenkins verify stage now waits for pages to serve and retries the live checks (PR jdogo-website#10). Tested locally: happy path passes, failure path exits 1 | – | – |
| 29 | PR jdogo-website#10 (Jenkins verify wait) merged at your request | – | – |
| 30 | Benchmarks page redesign (jdogo-website#11) merged at your request; needs a Jenkins jdogo-website run to go live | – | – |
