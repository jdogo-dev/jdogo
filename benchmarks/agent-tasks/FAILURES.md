# Where JDogo failed (all agent runs, analysed 2026-12-07)

All answers were graded again with the current scorer, and the failed runs were compared with the other formats on
the same model, task and repeat. Reproduce the counts from the `runs-*` records with `agent.grade`.

## Failures per run

| Run | JSON | minified JSON | TOON | JDogo | JDogo failed where another format passed |
|---|---|---|---|---|---|
| Run 4 (proxy minimum 400, before the fix) | 3/216 | 9/216 | 4/216 | 9/215 | 8 |
| SQLite rerun (minimum 2,000) | 3/72 | 0/72 | 3/72 | 2/72 | 2 |
| Run 6 (OpenRouter, 3 models) | 4/360 | 7/360 | 7/360 | **11/360** | 11 |
| CLI run (Claude, Codex, Antigravity) | 1/144 | 2/144 | 2/144 | **0/144** | 0 |

The frontier models in their own CLIs never failed with JDogo. All the JDogo failures since the minimum-size fix are
in run 6:

- 10 are from Qwen3.8 Flash;
- 1 is from GPT-6 Luna, which refused to call the fetch tool, so no data was read. Luna did the same once in TOON
  and twice in minified JSON.

## Run 6, Qwen3.8 Flash: the 10 failures

| Cause | Runs | Converted by JDogo? |
|---|---|---|
| Hit the step limit (8 steps then) | 7 | 4 not converted, 3 converted |
| Hit the output-token limit (4,000 per step) | 3 | all 3 converted |

- **Not converted (4 runs):** the proxy passed the same text as the JSON arm, so Qwen read exactly what it read with
  JSON. These are noise in Qwen's tool loop: JSON lost 3 runs the same way.
- **Converted (6 runs):** this is where the format had an effect. The failure rate on converted results was:
  - minified JSON: 2 of 51 (4%);
  - TOON: 4 of 52 (8%);
  - JDogo: 6 of 53 (11%).

## The cause: Qwen writes much more after reading JDogo

Output tokens on the 43 tasks where all three alternative formats were converted, paired by task and repeat:

| Model | JSON | minified JSON | TOON | JDogo | JDogo vs JSON |
|---|---|---|---|---|---|
| Qwen3.8 Flash | 15,488 | 18,221 | 21,916 | **25,309** | **+63%** |
| Claude Haiku 5.5 | 7,997 | 7,773 | 7,484 | 8,763 | +10% |
| GPT-6 Luna | 3,013 | 3,289 | 2,591 | 3,114 | +3% |
| Antigravity (Gemini, CLI run) | 70,258 | 74,405 | 57,874 | 46,812 | -33% |
| Codex (CLI run) | 3,965 | 4,078 | 4,376 | 4,039 | +2% |
| Claude Sonnet (CLI run) | 5,102 | 5,043 | 5,684 | 5,152 | +1% |

The extra output is where Qwen runs out of steps and tokens. It is concentrated in four tasks (Qwen output tokens,
summed over the repeats):

| Task | Data shape | JSON | TOON | JDogo |
|---|---|---|---|---|
| `fetch_first_event` | flat event log, fetched page | 1,829 | 3,233 | 6,364 |
| `fs_audit_closer` | rows with a nested history list | 1,269 | 1,443 | 4,319 |
| `fs_profile_city` | sparse rows (fixed columns, then `name=value`) | 758 | 958 | 2,924 |
| `fs_audit_notes` | rows with a nested history list | 1,268 | 1,035 | 2,207 |

On two other tasks, JDogo made Qwen write less than JSON did: `fetch_sensor_max` (1,888 against 3,902) and
`sqlite_patch_address`.

## Rerun with transcripts (2026-12-07, Qwen3.8 Flash)

- **Setup:** the 4 tasks above, in 4 formats with 5 repeats: 80 runs, $0.098. The limits were the current 12 steps and
  4,000 output tokens, and Qwen's reasoning text was saved this time. Records: `runs-qwen-diag/`; transcripts:
  `~/.cache/jdogo-cli-bench/qwen-diag/`.
- **Accuracy:** all 80 runs solved.
- **Cost:** JDogo cost the most, $0.033 against $0.020-0.023 for the other formats.

| Task | Format | Output tokens | Reasoning tokens | Tool calls |
|---|---|---|---|---|
| `fetch_first_event` | JSON | 389 | 197 | 1.0 |
| | minified JSON | 312 | 148 | 1.0 |
| | TOON | 631 | 436 | 1.4 |
| | **JDogo** | **1,992** | **1,599** | **3.2** |
| `fs_audit_notes` | JSON / TOON / JDogo | 203 / 206 / 448 | 59 / 51 / 253 | 1.0 each |
| `fs_audit_closer` | JSON / TOON / JDogo | 287 / 262 / 371 | 127 / 118 / 182 | 1.0 each |
| `fs_profile_city` | JSON / TOON / JDogo | 157 / 207 / 214 | 58 / 99 / 90 | about 1 each |

### Fetch: Qwen doubts the table is complete, then re-fetches

This is the main cost. In all 5 JDogo runs Qwen read the table correctly and found the answer (`login`, the first
row) in its first reasoning step. Then it doubted the table was the whole result:

- "The data appears truncated at 200 rows?"
- "The first fetch showed a CSV summary of the data (a simplified representation)"

Two things set it off:

1. **The row count can't be checked by eye.** The instruction says 200 rows, and Qwen cannot count 200 lines to
   confirm that nothing is missing. It doubts the same way with TOON's `[200]` (5 of 5 runs), but re-fetched only
   in 2 of them.
2. **The server's text clashes with what follows.** The fetch server's own line says "here is the raw content", and
   a table follows instead of JSON.

The re-fetches make it worse. Qwen asks for the next page with `start_index` set to about the length of the text it
received (9,000 characters). The server counts that in the original JSON, which is 5 times longer, so Qwen gets a
slice from the middle of the raw JSON. It then fetches raw pages to reconcile the two (up to 5 calls).

### Files: reading the nested lists and sparse rows is not the problem

- The reasoning shows Qwen reading JDogo correctly. It counts the notes in a `[...;...]` history list entry by entry
  ("1. ...,close,staff_09,~ - no note ... 3. ...,reject,staff_18,checked - yes") and reads `~` as null.
- It writes somewhat more than with JSON (+80 to +190 reasoning tokens) because it walks the list in its reasoning.
  It reached no limit and made no extra calls.
- The run-6 step-limit failures on these tasks did not recur with 12 steps.

### Proposed fix

Say in the instruction that the table is complete, so a model does not go looking for the rest. For example:
"Data is a CSV table of all 200 rows (the complete result; nothing was left out): ...". That is about 8 more tokens
per result. To validate it before porting it to the three SDKs: about 10 runs of `fetch_first_event` with the
changed proxy, about $0.03.

### Test of the fix (2026-12-07)

The instruction now opens with "Data is a CSV table of all 200 rows (the complete result; nothing was left out): ...".
It is now in TypeScript, Java and Python, with every fixture regenerated, and costs 10 tokens per result. It was tested on Qwen3.8 Flash,
`fetch_first_event`, JDogo only, 10 runs, $0.020. Records: `runs-qwen-diag2/`.

| `fetch_first_event`, Qwen | Runs | Solved | Output tokens | Reasoning tokens | Tool calls | Re-fetched | Cost per run |
|---|---|---|---|---|---|---|---|
| JSON (rerun above) | 5 | 5 | 389 | 197 | 1.0 | 0 of 5 | $0.00185 |
| TOON (rerun above) | 5 | 5 | 631 | 436 | 1.4 | 2 of 5 | $0.00207 |
| JDogo before | 5 | 5 | 1,992 | 1,599 | 3.2 | 5 of 5 | $0.00457 |
| **JDogo with the wording** | 10 | 10 | **1,032** | **791** | **1.9** | **6 of 10** | **$0.00196** |

- **Gain:** JDogo's cost per run fell 57%, to between JSON's and TOON's.
- **What is left:** Qwen still says "only ~175 rows appear?". It cannot count the lines by eye, even while it quotes
  "nothing was left out". It then fetches again in 6 of 10 runs, against 2 of 5 with TOON.
- **Next idea, not tested:** a visible end mark after the last row (for example "(end: 200 rows)"), so the end of the
  data can be seen, not only stated. It changes the text after the data, so it needs a decision on the proxy's text
  rules.

### Validation on the frontier CLIs (2026-12-07)

The changed proxy (path names, outer-first notes, completeness wording) was rerun in the CLI benchmark: Claude Sonnet
and Codex, 2 repeats, 4 formats. Records: `runs-cli-v2/`; compare with `compare_cli_runs.py runs-cli runs-cli-v2`.
Antigravity had no credits left, so its 8 usable runs are left out.

- **Accuracy:** 42 of 42 in every format, before and after.
- **Tool output:** JDogo is still 46% smaller than JSON and 23% smaller than TOON.
- **Total input, JDogo against TOON:** -1.2% before, +4.6% after. The change did not cause this. Split by whether the
  proxy converted the result:

| Claude Sonnet | Converted (JDogo text differs) | Passed through (JDogo arm saw the JSON text) |
|---|---|---|
| Before, vs TOON | +4.7% | -15.6% |
| After, vs TOON | +4.7% | +12.2% |

  On converted results nothing moved. The swing is in the fetch tasks, where the proxy passed the pages unchanged, so
  the JDogo arm read the same bytes as JSON. There Claude fetched 2 or 3 pages at random in every arm. Each extra
  turn costs about 25,000 input tokens of the CLI's own prompt, which drowns the format's effect. Before, that noise
  happened to favour JDogo.
- **Verdict:** the changes neither helped nor hurt frontier models, and the earlier -12.5% against JSON was partly
  that noise. Their gain is for small models (Qwen, above).

## What is known and what is not

- **Known:**
  - Small and mid-size models spend more output working through JDogo's nested lists (`[a,b;c,d]`) and sparse
    rows (`name=value`). On those shapes TOON costs Qwen less extra than JDogo does.
  - Frontier models show no such cost.
  - No run, in any model, was traced to a value read wrongly.
- **Not known (before the rerun above, kept for the record):** what Qwen writes in that extra output. It could be re-transcribing rows, decoding the lists step by
  step, or second-guessing the instruction. The run-6 transcripts were lost when the machine rebooted (they were in
  temporary storage).
- **To find out:** rerun those 4 tasks with Qwen, in 4 formats with 5 repeats each. That is 80 runs, about $0.14 at
  run 6's prices, with transcripts saved to durable storage. The answer decides the fix:
  - re-transcribing: a shorter or more explicit instruction;
  - list decoding: one entry per line inside nested lists;
  - second-guessing: an example row in the instruction.
