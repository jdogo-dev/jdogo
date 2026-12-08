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
