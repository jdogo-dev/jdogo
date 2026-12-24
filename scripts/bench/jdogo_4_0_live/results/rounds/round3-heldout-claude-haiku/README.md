# Round 3: held-out screening on Claude Haiku (started 2026-12-08, paused)

Claude Code (`claude -p --model haiku`), all 11 arms, RC pin rc-faa8981acc1c (67e0344). Paused at the user's request after
the harness fix below; 2 valid runs so far.

Harness bug found: Claude Code saves an MCP result over 25,000 tokens to a file, and the benchmark turns off Claude's
built-in file tools, so full-table arms (raw_json, jdogo_3_0, gcf) got a path instead of the data and asked for
permission. `MAX_MCP_OUTPUT_TOKENS` is now 400000 in the runner's environment (Codex and agy unaffected). The 11 records
made before the fix are in `excluded_runs.jsonl` with the reason.

After the fix: raw_json fin_sum_travel correct (62003.94, $0.41, 19 tool calls, the model paged the inline table);
gcf answered 44013.56 (the same date-filter miss several arms made). Full-table arms will cost more on Claude than the
$25 first estimate.

Paused again at 17:40 (user switched to Gemini) after 10 valid runs, all on fin_sum_travel. Finding so far: Haiku often
passes `limit` to list_transactions (200 or 1,000 of 1,500 rows) and answers from that page; 44013.56 is exactly the
sum over the first 1,000 rows. Codex always called it with no arguments. That is a model behaviour and hits every arm.
Design idea for the RC, not changed mid-run: when limit/offset were passed, say in the handle that the result looks paged.
Resume with the same command; finished runs are skipped.

## Result (finished 2026-12-09 ~04:10): 231 runs, 164 correct, $25.21

Resumed at 23:15 on 2026-12-08 with all 21 tasks (incl. shop_out_of_stock_v2). No harness or quota faults.
Table on the 20 original tasks, with the headroom arm from `../round6-headroom/` (same model, same tasks):

| Arm | Correct | Cost | Per correct | Without the 20-poll task |
|---|---:|---:|---:|---:|
| json_unified_delta | 18/20 | $1.02 | **$0.057** | $0.046 |
| jdogo_no_delta | 17/20 | $1.01 | $0.059 | $0.048 |
| json_query_delta | 16/20 | $1.06 | $0.066 | $0.054 |
| fair_json_query | 15/20 | $1.47 | $0.098 | $0.081 |
| **jdogo_4_0_rc** | 15/20 | $1.66 | $0.111 | $0.102 |
| json_unified | 14/20 | $1.64 | $0.117 | $0.094 |
| jdogo_no_lazy | 16/20 | $2.30 | $0.144 | $0.139 |
| gcf | 11/20 | $2.92 | $0.265 | $0.230 |
| jdogo_3_0 | 11/20 | $3.25 | $0.296 | $0.262 |
| toon | 11/20 | $3.30 | $0.300 | $0.267 |
| headroom | 10/20 | $4.53 | $0.453 | $0.434 |
| raw_json | 9/20 | $4.46 | $0.495 | $0.389 |

shop_out_of_stock_v2: 12/12 correct (all arms incl. headroom).

- Handle arms beat full-table arms by 3–9× on cost and are far more accurate on Haiku (14–18/20 against 9–11/20).
- The RC is fifth. Its five misses: two where Haiku passed `limit: 200` and the handle held that page only
  (fin_sum_travel, fin_disputed_accounts); one where Haiku guessed a value (`result = "failed"`, the data says
  "failure"), got 0 matches and answered 0 (sec_users_from_ip); recover_stock_count (answered 2, expected 3) and
  shop_out_of_stock (wording). jdogo_no_delta, the same engine without delta sync, did not hit the page problem in
  its runs (it called without a limit), which is model variance, not a difference between the two.
- jdogo_no_lazy had 43 tool errors: with lazy handles off, jdogo_ctx is still offered, and Haiku invented handle
  names ("ctx_transactions", "data", a tool-use id).

RC design ideas from this round, not changed: (1) when the source call passed limit/offset, say in the handle that
it is a page and how to get the rest; (2) when a where filter matches 0 rows on a value not present in the column,
return the column's known values; (3) do not offer jdogo_ctx when lazy handles are off.
