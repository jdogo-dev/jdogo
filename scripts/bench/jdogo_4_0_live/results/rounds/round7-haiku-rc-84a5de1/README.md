# Round 7: Haiku re-check of the RC on jdogo-js 84a5de1 (2026-12-09)

Pin `vendor/jdogo-rc-81568bc5f596` = jdogo-js 84a5de1 (paged-call note, 0-match value hints, jdogo_ctx hidden when
lazy handles are off). Arm jdogo_4_0_rc only, Claude Haiku, 21 held-out tasks, 1 run each. Cost $1.42.

## Replay without a model (before the live run)
- `list_transactions {limit:200, offset:0}`: the handle now ends with "upstream call used limit=200, offset=0; this
  handle holds only that page — call list_transactions without limit/offset if you need the full dataset."
- `count distinct(user) where ... result = "failed"`: value 0 plus `hint.result.available_values = ["failure","success"]`.
- jdogo_no_lazy: tools/list is `["list_transactions"]` only.

## Live result
| | Correct (20 original tasks) | Cost | Per correct |
|---|---:|---:|---:|
| RC, round 3 (pin faa8981acc1c) | 15/20 | $1.66 | $0.111 |
| RC, this round (84a5de1) | 14/20 | $1.39 | $0.099 |
| same, leaving out the 4 runs with no tool call | 14/16 | $1.28 | $0.091 |
| json_unified_delta, round 3 | 18/20 | $1.02 | $0.057 |

The three round-3 RC misses that the fixes target are all correct now: fin_sum_travel and fin_disputed_accounts
(Haiku called without a limit this time, so the page note was not exercised live), and sec_users_from_ip (Haiku
queried `"failed"`, got the hint, re-queried `"failure"` and answered right — the hint worked live).

Other misses: shop_out_of_stock (wording, all handle arms miss it), recover_stock_count (Haiku answered from its
summary after the reset; every RC answer it was given was right), and 4 runs where Haiku made **no tool call** and
said it had only coding tools (fin_avg_pending_usd, sec_top_failed_ip, small_flag, small_sev1).

## The no-tool runs are not the build
Round 3 had 0 such runs in 231. Checks:
- tools/list the RC sent is byte-identical to round 3 (331 tokens); Claude Code is unchanged (2.1.197, installed 2026-12-06).
- `round7b-haiku-rc-notool-recheck`: the 4 tasks x2 on 84a5de1: 4/8 again with no tool call.
- `round7c-haiku-notool-control`: the 4 tasks x2 on the **old** pin faa8981acc1c for the RC and for json_unified_delta:
  9/16 with no tool call, on both arms.

So today Haiku often answers the first turn without looking at its MCP tools, whatever the arm or build. This round
cannot be compared one-to-one with round 3; a fair Haiku comparison needs all arms re-run in the same session, and
only after the no-tool behaviour is understood (a system-prompt nudge, or a harness check that fails a run whose
first turn calls no tool, would remove it).

## Harness fix found here
Run folders were keyed by model|arm|task|repeat without the round, so this round reused and wiped round 3's RC run
folders under `~/.cache/jdogo-live-bench/runs/` (round 3's raw_runs.jsonl records are intact; only those per-run
tool logs are gone). The key now includes the round name.

## Harness check added after this round: re-run runs with no tool call
`run_live_benchmark.py` now re-runs a run in which the agent called no tool at all (hand-off tasks exempt, since their
data is in the prompt), up to `NO_TOOL_ATTEMPTS` (default 3) attempts. Each skipped attempt goes to
`excluded_runs.jsonl` with `excluded_reason`; its cost still counts toward `--budget-usd`; each attempt has its own
run folder. If the last attempt still calls no tool, it is kept in raw_runs.jsonl, scored as a miss and flagged
`no_tool_call: true`. Every record carries `attempt`.

Test (`round7d-haiku-notool-check-test`, the 4 tasks, RC on 84a5de1, $0.22): fin_avg_pending_usd right first time;
sec_top_failed_ip and small_flag skipped once, then right on attempt 2; small_sev1 skipped all 3 attempts (its
prompt, "How many open incidents have severity sev1?", names no tool, and Haiku says it has no incident tool).
Earlier rounds were run without this check; for a fair Haiku comparison, re-run all arms with it.
