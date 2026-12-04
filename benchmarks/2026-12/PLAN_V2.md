# Benchmark run 2: what it tests

Run 1 tested reading, counting, and timestamp and null data. Run 2 tests every JDogo feature a model or another service touches.

It runs on the spec 2.3 fixes, which are local branches and not released yet:
- in jdogo-python and jdogo-js, `feat/benchmark-fixes`;
- in jdogo-java, `feat/proxy-hardening` (all Java changes);
- in jdogo-spec, `feat/spec-2.3-compute`.

## Coverage

| JDogo feature | How it is tested | Arms | Paid? |
|---|---|---|---|
| Lossless encoding, cross-SDK bytes | Spec fixtures (209 encoder cases, 198 compute cases); hub fuzzers (codecs, time columns, streams, typed, malformed, context); new: tables byte-compared, decode-then-re-encode | Java, Python, TypeScript | free |
| Size: tokens, bytes, gzip | 200 cases, 60 payloads, 6 time and null datasets (`offline/`) | JSON, TOON 4.4, JDogo, JDogo + time columns | free |
| Speed | 10k-row encode and decode per SDK | Java, Python, TypeScript | free |
| Prompt format (reading) | 74 questions on 4 tables (flat, nested orders, ledger, inventory) | JSON, TOON, JDogo (as `format_prompt` sends it, question-aware), ask() auto | paid |
| `ask()`: exact counting | 50 counting and total questions on 7 tables | ask() from schema card, ask() with rows, JDogo rows, TOON rows | paid |
| Timestamps and nulls | 90 questions on 6 datasets (events, orders, sensor, PATCH feed, audit trail, sparse profiles) | JSON, TOON, JDogo (new layout), ask() auto, ask() from schema card | paid |
| `ask()` auto routing (the shipped path) | Every reading and D4 question. The model writes an expression or NEED_ROWS; NEED_ROWS falls back to the JDogo rows, and that call's cost is counted | ask() auto | paid |
| Agent context sync | 36 questions on 4 agent states, each with 3 updates | JDogo context (snapshot + deltas) vs JSON state + JSON Patch | paid |
| Output generation | 20 tasks: turn prose into a table of 6 to 20 rows | Model writes JDogo (parsed by `JDogoOutputParser`) vs writes JSON | paid |
| MCP proxy | Recorded tool results through the proxy: tokens saved, lossless (`scripts/measure_mcp_proxy.py` in the hub) | proxy on and off | free |

## Run settings

**Per model:**
- 1,009 calls and about 3.5M input tokens (o200k).
- Reasoning effort is "low", `max_tokens` is 2000, and the provider is pinned so caching can hit.

**Models:**
- **Cheap:** DeepSeek V4.1 Flash, GPT-6 Luna, Claude Haiku 5.5, Qwen3.8 Flash.
- **Expensive:** Gemini 3.8 Flash, Gemini 4 Hydrogen, GPT-6.2 Sol Pro, Claude Sonnet 5.5.

**Cost:**
- **Projected:** $23.5 with caching, $42.4 if nothing is cached.
- **Cap:** $36.30, the approved $40 minus run 1's $3.66. It is checked before every call.
- **Budgets:** each model has one. A model whose projected cost goes over its budget stops early, and the report shows it as partial.

**Safety:**
- **Key check:** before the first call.
- **Stop:** the whole run stops on the first 401 or 402.
- **Retries:** an answer cut off at 2,000 tokens is retried once at most.
- **Logs:** every call is logged with prompt hash, parameters, answer, score, tokens, cached tokens, billed cost and provider.

## How results are read

`results/SUMMARY.md` is built by `scripts/summarize.py`. It contains:

1. **A scorecard:** one line per feature, with:
   - JDogo accuracy against the alternative;
   - the paired difference, with a 95% interval and McNemar p;
   - a plain verdict: better, worse, or no significant difference;
   - the input-token difference;
   - cost per correct answer.
2. **Tables per block:**
   - correct;
   - no answer, which means the model used its whole output budget;
   - accuracy when answered;
   - average prompt and output tokens;
   - cached input share;
   - cost per correct answer.
3. **Timestamp and null results by question type,** and why ask() and table-writing answers failed.
4. **Per model.**

`results/playground_cases.json` holds every case with its prompts (by hash), token counts and every model's answer, for the playground.

## Pre-registered rules (fixed before run 2)

- **Pooled numbers use only models that answered every case.**
- **Accuracy rule:** JDogo passes a block if the upper end of its accuracy-loss interval against JSON is at most 3 points.
- **Cost:** cost per correct answer is the headline cost figure; token savings alone are not.
- **No silent drops:** an answer that never came counts as wrong, and is shown separately.
