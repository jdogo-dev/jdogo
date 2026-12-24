# Round 2c: RC query-tool fixes, re-screened on Codex (2026-12-08)

Only the three RC arms, on the same 20 held-out tasks as round 2, Codex (gpt-6.1-terra), one run per task, 60 runs, $3.31.
The other eight arms are not re-run: their round-2 records (`../round2-heldout/`) are the baseline. Same harness and the
same prompts, so the comparison holds; a different day can shift provider caching a little.

RC pin: `vendor/jdogo-rc-faa8981acc1c/`, jdogo-js commit 67e0344 (branch feat/jdogo-4.0-adaptive-engine), rebuilt from a
clean worktree with Node 20, `npm test` passing. Fixes against the round-2 pin (rc-63fc80503845):

- group-by ties return the leaders, the tied groups and their scores instead of an error, and are never marked verified
- `count distinct(col)` documented; `count_distinct(col)` and `count(distinct col)` accepted
- word-order forms accepted: `<agg> [where …] group by <col>`, `group by <col> where …` (defaults to count),
  `<agg> by <col>`, `count()` same as `count`
- non-numeric values ("N/A", "12,5") skipped by avg/sum/min/max/median, reported as `skipped_non_numeric`
- the row key prefers sku/id/code/key columns over `name`

Before the run, the exact jdogo_ctx calls that failed in round 2 were replayed against the pin (no model): all pass.
One reporting bug remains: on `avg(value) where sensor = "S-07"`, `skipped_non_numeric` is 53, the string count of the
whole table; for the S-07 rows it should be 3. The value (26.82) is right.

## Result

| Arm | Correct | Cost | Per correct | Tool calls | Tool errors |
|---|---:|---:|---:|---:|---:|
| **jdogo_4_0_rc, 67e0344** | 19/20 | $0.900 | **$0.0474** | 99 | 0 |
| json_unified_delta (round 2) | 19/20 | $0.903 | $0.0475 | 92 | 0 |
| jdogo_no_delta, 67e0344 | 18/20 | $0.926 | $0.0514 | 88 | 0 |
| jdogo_4_0_rc, round 2 | 19/20 | $0.986 | $0.0519 | 134 | 7 |
| jdogo_no_delta, round 2 | 19/20 | $1.010 | $0.0531 | 142 | 5 |
| json_query_delta (round 2) | 19/20 | $1.018 | $0.0536 | 82 | 0 |
| jdogo_no_lazy, round 2 | 18/20 | $1.387 | $0.0770 | 74 | 0 |
| jdogo_no_lazy, 67e0344 | 18/20 | $1.486 | $0.0826 | 67 | 0 |

The fixes did what they were for: tool errors 7 → 0, tool calls 134 → 99, cost 9% lower. The RC now ties
json_unified_delta; with one run per task a $0.0001 gap is noise either way. It is not a win, it is parity.

The 20-poll task is 68% of the RC's cost ($0.616 of $0.900). Its tool output is small (1,002 tokens, against 30,865 for
json_unified_delta), but 21 CLI turns resend the conversation, 6.0M prompt tokens, mostly cached. That cost is the CLI's,
not the proxy's. Without it (19 tasks): RC $0.284, json_unified_delta $0.307, json_query_delta $0.282.

## Failures

- shop_out_of_stock, all three arms: same as round 2. The final question does not say to re-check; to be reworded.
- recover_stock_count, jdogo_no_delta (answered 2, expected 3): passed in round 2 and on the full RC here. Repeat it.
- handoff_sum, jdogo_no_lazy (22831.59, expected 23190.22): a full JDogo-encoded table summed in-context. Every
  full JDogo-table hand-off has now failed (jdogo_3_0 and jdogo_no_lazy in round 2, jdogo_no_lazy here: 3/3), while raw
  JSON, TOON and GCF summed the same table correctly. Small n; the next round should repeat this task.

Update after round 4 (Gemini Hydrogen): jdogo_3_0 and jdogo_no_lazy summed the same hand-off correctly on Gemini, so
the 3/3 failure above is Codex-specific so far.

## Also kept

- `../round2b-rc-fixes/`: 36 valid runs on the earlier pin rc-584923892b45 (commit f62c3eb), stopped at the Codex usage
  limit; 14 quota-failed records in its `excluded_runs.jsonl`. That pin had a tie bug (a tied `top 5` returned only the
  groups tied at the cut-off and dropped the top 3, marked verified), fixed in be8f36a. Not used for the comparison.
- Pins rc-584923892b45 (f62c3eb) and rc-3bac10015989 (be8f36a) stay in `vendor/` for reproduction.
