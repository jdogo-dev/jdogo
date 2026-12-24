# Round 8: Claude Haiku, the 7 handle arms, with the no-tool-call check (2026-12-09)

Pin `vendor/jdogo-rc-81568bc5f596` (jdogo-js 84a5de1) for the three JDogo arms. 21 held-out tasks x 7 arms = 147
scored runs, 1 run per task; 5 more attempts made no tool call and were excluded and re-run (`excluded_runs.jsonl`,
$0.10). Total $11.48 of a $13 cap. No harness, quota or crash faults.

| Arm | Correct (20 original tasks) | Cost | Per correct | Without the 20-poll task | Round 3 (no check, older RC pin) |
|---|---:|---:|---:|---:|---:|
| jdogo_no_delta | 18/20 | $0.89 | **$0.049** | $0.041 | 17/20, $0.059 |
| fair_json_query | 16/20 | $1.07 | $0.067 | $0.054 | 15/20, $0.098 |
| json_unified | 15/20 | $1.08 | $0.072 | $0.057 | 14/20, $0.117 |
| **jdogo_4_0_rc** | **17/20** | $1.52 | $0.089 | $0.080 | 15/20, $0.111 |
| json_unified_delta | 15/20 | $1.49 | $0.100 | $0.083 | 18/20, $0.057 |
| json_query_delta | 16/20 | $1.60 | $0.100 | $0.090 | 16/20, $0.066 |
| jdogo_no_lazy | 12/20 | $3.16 | $0.263 | $0.263 | 16/20, $0.144 |

shop_out_of_stock_v2: 7/7 correct.

## Reading it
- **Run-to-run noise on Haiku is large.** With one run per task, the same arm moved by up to 4 tasks between
  rounds (json_unified_delta 18 → 15, jdogo_no_lazy 16 → 12). Ranking differences of 1–2 tasks are not meaningful;
  repeats (3 per task) would be needed for a ranking claim.
- **The JDogo engine is strong on Haiku:** jdogo_no_delta is the cheapest and most accurate arm, and the RC is
  second on accuracy. The RC costs more than jdogo_no_delta here mostly on single-call tasks (fin_disputed_accounts
  $0.134 vs $0.025, fin_top_category, handoff_sum, nested_country), which is Haiku taking extra steps, not delta.
- **RC misses (3):** fin_sum_travel (all 3 attempts made no tool call; flagged), shop_out_of_stock (wording, every arm),
  and sec_users_from_ip — Haiku called `list_auth_events {limit:200, offset:0}`; the handle carried the page note
  ("holds only that page…"), Haiku ignored it, used the value hint correctly (`"failed"` → `"failure"`), and
  answered 11 from the 200-row page. The query result itself says `total_rows: 200` with no page marker.

## RC idea from this round (not changed)
Repeat the page warning in every `jdogo_ctx` query result on a paged handle (e.g. `"partial": true,
"source_args": "limit=200, offset=0"`), since the model reads the query result when it answers, not the handle text
from an earlier step.
