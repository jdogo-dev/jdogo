# Agent tasks, run 4: plan and pass criteria (fixed before the paid run)

Written 2026-12-06 13:25 UTC, after the free mock run and before any paid model call of run 4. The results are
published whatever they show.

## Question

When an agent solves tasks with MCP tools, which format of the tool results gives the same answers for the least
cost: JSON as the server sends it, minified JSON, TOON, or JDogo?

## Arms

| Arm | What the model reads |
|---|---|
| `direct` | the tool result as the server sends it |
| `minjson` | the same JSON without whitespace |
| `toon` | TOON 4.4.0 (`@toon-format/toon`, the reference encoder), after the note "The following data is formatted in TOON format." |
| `proxy` | JDogo through `@jdogo/mcp-proxy`: the verbatim build (every value in full), jdogo-js `0ca46a8` plus the local readable-mode changes |

`minjson` and `toon` get the proxy's treatment (`format_helper.mjs`): blocks of 400 characters or more, the proxy's
own detection (JSON, Python literals, up to three lines then JSON), a rewrite only when it has fewer o200k tokens,
and for TOON a decode back to the same value, or the block passes unchanged.

## Runs

24 tasks (`agent.py tasks`) x 4 arms x 3 models (Claude Haiku 5.5, GPT-6 Luna, Qwen3.8 Flash, each pinned to one
provider) x 3 repeats = 864 task runs. Temperature 0, at most 8 steps. The order of the arms rotates per task and
repeat. Hard cap $1.30 (runs 1-3 cost $0.67 of the $2 approved). If the cap stops the run early, only complete
pairs are compared.

## Mock run (free, deterministic: tool output does not depend on the model)

Tool-output tokens over the 24 scripted tasks: direct 178,767; minjson 128,312 (-28.2%); toon 114,435 (-36.0%);
proxy 89,850 (-49.7%). JDogo is smallest on 20 of the 21 tasks where a format applied.

## Pass criteria (JDogo against each other arm, paired by model, task and repeat)

1. **Accuracy (non-inferiority):** the lower end of the 95% interval of the paired difference in tasks solved
   (strict scoring: the last line "ANSWER: <expected>") is -3 points or better. Same rule as December.
2. **Cost:** JDogo is called cheaper than an arm only when the whole 95% bootstrap interval of the billed-cost
   difference (2,000 resamples of pairs, seed 1) is below zero. Otherwise: no significant difference.
3. **Subgroup, fixed now:** the 16 tasks whose JSON tool output is 5,000 tokens or more in the mock run:
   fetch_audit_opened, fetch_first_event, fetch_order, fetch_profile_login, fetch_sensor_at, fetch_sensor_max,
   fs_audit_closer, fs_audit_notes, fs_first_logout, fs_order_customer, fs_patch_user, fs_profile_city,
   sqlite_audit_account, sqlite_order_lookup, sqlite_patch_address, sqlite_profile_company. Criteria 1 and 2 are
   reported for all 24 tasks and for this subgroup.
4. **Also reported:** prompt tokens, tool-output tokens, cost per solved task, per model and per task, every
   error, and the transcripts of every task one arm solved and another did not.

`analyze.py` computes all of it.
