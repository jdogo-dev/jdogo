# Round 4: held-out screening on Gemini Hydrogen via Antigravity (started 2026-12-08)

agy (`gemini-4-hydrogen-medium`), all 11 arms, 20 held-out tasks, RC pin rc-faa8981acc1c (67e0344), cap $80 at list
price. Costs are list-price estimates (agy reports tokens, not a bill).

Harness change for this round: agy long prompts. Prompts over 100k characters (the raw/TOON/GCF/JDogo full-table
hand-offs) now go on stdin as one stream-json message (`--input-format stream-json -p=` with
`{"event":"user","message":{...}}`). agy cuts a single stdin message at about 191 KB and tells the model; the runner
refuses prompts over 185,000 bytes so a truncated prompt is never benchmarked. The largest hand-off is about 151k.

Smoke test (4 runs, kept): RC and raw_json both correct on fin_sum_travel and handoff_sum; the raw hand-off prompt
(54,534 tokens) arrived whole. RC $0.042 / $0.034, raw_json $0.350 / $0.288.

Stopped by the $80 list-price cap at 19:15 with 129 of 220 runs done. The 20-poll task cost $56 of it on its own:
raw_json $11.44, toon $7.75, gcf $7.67, jdogo_3_0 $6.40, handle arms $2.80–3.11. Resume with a higher `--budget-usd`;
finished runs are skipped.

## Result (finished 22:5x, 220 runs, $91.77 list price, 210/220 correct)

Resumed at 21:55 with a $100 cap; no harness faults, mcp_config.json empty after every run.

| Arm | Correct | Cost | Per correct | Per correct without the 20-poll task | Codex per correct |
|---|---:|---:|---:|---:|---:|
| **jdogo_4_0_rc** | 19/20 | $4.17 | **$0.219** | **$0.073** | $0.047 |
| json_query_delta | 19/20 | $4.25 | $0.223 | $0.076 | $0.054 |
| json_unified_delta | 19/20 | $4.28 | $0.225 | $0.082 | $0.048 |
| jdogo_no_delta | 19/20 | $4.40 | $0.232 | $0.074 | $0.051 |
| json_unified | 18/20 | $4.47 | $0.248 | $0.083 | $0.055 |
| fair_json_query | 18/20 | $4.59 | $0.255 | $0.082 | $0.066 |
| jdogo_no_lazy | 19/20 | $7.91 | $0.416 | $0.264 | $0.083 |
| jdogo_3_0 | 20/20 | $12.19 | $0.609 | $0.305 | $0.100 |
| gcf | 20/20 | $13.28 | $0.664 | $0.295 | $0.076 |
| toon | 19/20 | $13.87 | $0.730 | $0.340 | $0.074 |
| raw_json | 20/20 | $18.38 | $0.919 | $0.365 | $0.091 |

Codex column: round 2, with the three RC arms from round 2c (same pin, 67e0344).

- The RC is the cheapest arm on Gemini, ahead of json_unified_delta by 3% overall and 11% without the poll task.
  On Codex they tie. Small margins, one run per task.
- Handle arms cost 3–4× less than full-table arms on Gemini (about 2× on Codex). The 20-poll task alone: raw_json
  $11.44, toon $7.75, gcf $7.67, jdogo_3_0 $6.40, handle arms $2.80–3.11.
- Full-table arms are the most accurate on Gemini (jdogo_3_0, gcf, raw_json 20/20): the handle arms all miss
  shop_out_of_stock (the wording problem), and the full-table arms re-read the data.
- Kept versions decide the poll task again: fair_json_query and json_unified (no versions) are the only misses there.
- handoff_sum: jdogo_3_0 and jdogo_no_lazy were right on Gemini, so the full-JDogo-table hand-off failures are
  Codex-only so far (3/3 on Codex, 0/2 on Gemini).
- toon missed nested_country (one run).
- RC tool errors (2) and jdogo_no_delta (2): two query forms 67e0344 does not parse yet,
  `group by status where … with count` (where before with) and `group by action, result with count()` (two columns).
