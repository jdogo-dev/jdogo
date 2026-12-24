# JDogo adaptive MCP proxy: live agent benchmark

Built 2026-12-08 22:44 from `results/raw_runs.jsonl` (220 runs). Every figure below is computed from that file by `report.py`.

Agents are the local CLIs on the user's own accounts (Claude Code, Codex, Gemini CLI), each answering through one MCP server. Multi-turn tasks resume the same CLI session, so earlier turns are re-sent and billed. One MCP stack per run stays alive across the CLI's invocations, as in an interactive session.

**Cost source per model:** gemini-hydrogen: tokens x list price (results/prices.json)

Input tokens include each CLI's own system prompt and tool definitions, re-sent every agent turn; they are large and the same in every arm. Tool-output tokens are what the MCP layer sent, counted with o200k_base (an estimate for Claude and Gemini).

### All runs

| Group | Arm | Runs | Correct | Input tokens | Output tokens | Tool-output tokens (o200k) | Cost USD | Avg agent turns | Avg tool calls | Avg latency s | Cost per correct task | vs raw_json | vs fair_json_query |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| all | raw_json | 20 | 20 (100%) | 68,363,451 | 630,094 | 1,237,422 | $18.3785 | 8.3 | 2.2 | 64 | $0.9189 | — | +260.5% |
| all | fair_json_query | 20 | 18 (90%) | 9,423,411 | 104,013 | 35,370 | $4.5888 | 8.0 | 4.7 | 27 | $0.2549 | -72.3% | — |
| all | toon | 20 | 19 (95%) | 36,482,536 | 462,673 | 836,403 | $13.8653 | 7.5 | 2.2 | 57 | $0.7298 | -20.6% | +186.3% |
| all | jdogo_3_0 | 20 | 20 (100%) | 35,817,740 | 456,779 | 774,955 | $12.1864 | 6.6 | 2.2 | 59 | $0.6093 | -33.7% | +139.0% |
| all | jdogo_4_0_rc | 20 | 19 (95%) | 9,176,606 | 101,823 | 24,889 | $4.1677 | 7.2 | 5.3 | 28 | $0.2194 | -76.1% | -14.0% |
| all | gcf | 20 | 20 (100%) | 35,899,562 | 418,231 | 822,288 | $13.2759 | 7.5 | 2.2 | 57 | $0.6638 | -27.8% | +160.4% |
| all | json_query_delta | 20 | 19 (95%) | 9,017,553 | 114,560 | 35,858 | $4.2455 | 7.5 | 4.5 | 28 | $0.2234 | -75.7% | -12.3% |
| all | json_unified | 20 | 18 (90%) | 9,617,492 | 129,209 | 40,651 | $4.4686 | 7.1 | 4.9 | 28 | $0.2483 | -73.0% | -2.6% |
| all | json_unified_delta | 20 | 19 (95%) | 9,126,605 | 114,766 | 43,750 | $4.2805 | 7.6 | 5.3 | 27 | $0.2253 | -75.5% | -11.6% |
| all | jdogo_no_delta | 20 | 19 (95%) | 9,430,819 | 86,454 | 21,669 | $4.4022 | 7.3 | 5.5 | 41 | $0.2317 | -74.8% | -9.1% |
| all | jdogo_no_lazy | 20 | 19 (95%) | 14,860,004 | 358,504 | 621,205 | $7.9076 | 7.0 | 2.4 | 56 | $0.4162 | -54.7% | +63.3% |

### By model

| Group | Arm | Runs | Correct | Input tokens | Output tokens | Tool-output tokens (o200k) | Cost USD | Avg agent turns | Avg tool calls | Avg latency s | Cost per correct task | vs raw_json | vs fair_json_query |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| gemini-hydrogen | raw_json | 20 | 20 (100%) | 68,363,451 | 630,094 | 1,237,422 | $18.3785 | 8.3 | 2.2 | 64 | $0.9189 | — | +260.5% |
| gemini-hydrogen | fair_json_query | 20 | 18 (90%) | 9,423,411 | 104,013 | 35,370 | $4.5888 | 8.0 | 4.7 | 27 | $0.2549 | -72.3% | — |
| gemini-hydrogen | toon | 20 | 19 (95%) | 36,482,536 | 462,673 | 836,403 | $13.8653 | 7.5 | 2.2 | 57 | $0.7298 | -20.6% | +186.3% |
| gemini-hydrogen | jdogo_3_0 | 20 | 20 (100%) | 35,817,740 | 456,779 | 774,955 | $12.1864 | 6.6 | 2.2 | 59 | $0.6093 | -33.7% | +139.0% |
| gemini-hydrogen | jdogo_4_0_rc | 20 | 19 (95%) | 9,176,606 | 101,823 | 24,889 | $4.1677 | 7.2 | 5.3 | 28 | $0.2194 | -76.1% | -14.0% |
| gemini-hydrogen | gcf | 20 | 20 (100%) | 35,899,562 | 418,231 | 822,288 | $13.2759 | 7.5 | 2.2 | 57 | $0.6638 | -27.8% | +160.4% |
| gemini-hydrogen | json_query_delta | 20 | 19 (95%) | 9,017,553 | 114,560 | 35,858 | $4.2455 | 7.5 | 4.5 | 28 | $0.2234 | -75.7% | -12.3% |
| gemini-hydrogen | json_unified | 20 | 18 (90%) | 9,617,492 | 129,209 | 40,651 | $4.4686 | 7.1 | 4.9 | 28 | $0.2483 | -73.0% | -2.6% |
| gemini-hydrogen | json_unified_delta | 20 | 19 (95%) | 9,126,605 | 114,766 | 43,750 | $4.2805 | 7.6 | 5.3 | 27 | $0.2253 | -75.5% | -11.6% |
| gemini-hydrogen | jdogo_no_delta | 20 | 19 (95%) | 9,430,819 | 86,454 | 21,669 | $4.4022 | 7.3 | 5.5 | 41 | $0.2317 | -74.8% | -9.1% |
| gemini-hydrogen | jdogo_no_lazy | 20 | 19 (95%) | 14,860,004 | 358,504 | 621,205 | $7.9076 | 7.0 | 2.4 | 56 | $0.4162 | -54.7% | +63.3% |

### By workload and task

| Group | Arm | Runs | Correct | Input tokens | Output tokens | Tool-output tokens (o200k) | Cost USD | Avg agent turns | Avg tool calls | Avg latency s | Cost per correct task | vs raw_json | vs fair_json_query |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| h_auth / sec_top_failed_ip | raw_json | 1 | 1 (100%) | 266,538 | 29,504 | 100,053 | $0.4605 | 8.0 | 1.0 | 67 | $0.4605 | — | +895.3% |
| h_auth / sec_top_failed_ip | fair_json_query | 1 | 1 (100%) | 62,321 | 1,478 | 369 | $0.0463 | 7.0 | 4.0 | 16 | $0.0463 | -90.0% | — |
| h_auth / sec_top_failed_ip | toon | 1 | 1 (100%) | 320,578 | 41,094 | 74,053 | $0.5306 | 8.0 | 1.0 | 87 | $0.5306 | +15.2% | +1046.9% |
| h_auth / sec_top_failed_ip | jdogo_3_0 | 1 | 1 (100%) | 443,737 | 27,339 | 66,106 | $0.4292 | 8.0 | 1.0 | 69 | $0.4292 | -6.8% | +827.6% |
| h_auth / sec_top_failed_ip | jdogo_4_0_rc | 1 | 1 (100%) | 95,756 | 1,975 | 4,069 | $0.0625 | 11.0 | 10.0 | 27 | $0.0625 | -86.4% | +35.1% |
| h_auth / sec_top_failed_ip | gcf | 1 | 1 (100%) | 322,781 | 17,914 | 72,059 | $0.3507 | 8.0 | 1.0 | 53 | $0.3507 | -23.8% | +658.0% |
| h_auth / sec_top_failed_ip | json_query_delta | 1 | 1 (100%) | 62,307 | 1,537 | 369 | $0.0468 | 7.0 | 4.0 | 18 | $0.0468 | -89.8% | +1.1% |
| h_auth / sec_top_failed_ip | json_unified | 1 | 1 (100%) | 62,015 | 1,368 | 369 | $0.0454 | 6.0 | 4.0 | 17 | $0.0454 | -90.2% | -2.0% |
| h_auth / sec_top_failed_ip | json_unified_delta | 1 | 1 (100%) | 62,134 | 1,440 | 459 | $0.0461 | 6.0 | 4.0 | 16 | $0.0461 | -90.0% | -0.4% |
| h_auth / sec_top_failed_ip | jdogo_no_delta | 1 | 1 (100%) | 66,349 | 1,717 | 3,303 | $0.0511 | 7.0 | 5.0 | 19 | $0.0511 | -88.9% | +10.5% |
| h_auth / sec_top_failed_ip | jdogo_no_lazy | 1 | 1 (100%) | 399,596 | 10,353 | 66,106 | $0.1901 | 4.0 | 1.0 | 129 | $0.1901 | -58.7% | +310.9% |
| h_auth / sec_users_from_ip | raw_json | 1 | 1 (100%) | 252,629 | 18,017 | 100,053 | $0.3700 | 8.0 | 1.0 | 41 | $0.3700 | — | +675.6% |
| h_auth / sec_users_from_ip | fair_json_query | 1 | 1 (100%) | 63,630 | 1,510 | 1,348 | $0.0477 | 8.0 | 5.0 | 14 | $0.0477 | -87.1% | — |
| h_auth / sec_users_from_ip | toon | 1 | 1 (100%) | 318,168 | 36,811 | 74,053 | $0.4989 | 8.0 | 1.0 | 80 | $0.4989 | +34.8% | +945.7% |
| h_auth / sec_users_from_ip | jdogo_3_0 | 1 | 1 (100%) | 206,566 | 17,550 | 66,106 | $0.3328 | 6.0 | 1.0 | 45 | $0.3328 | -10.1% | +597.5% |
| h_auth / sec_users_from_ip | jdogo_4_0_rc | 1 | 1 (100%) | 66,022 | 2,153 | 1,644 | $0.0538 | 10.0 | 8.0 | 19 | $0.0538 | -85.5% | +12.7% |
| h_auth / sec_users_from_ip | gcf | 1 | 1 (100%) | 305,285 | 24,402 | 72,059 | $0.3969 | 8.0 | 1.0 | 62 | $0.3969 | +7.3% | +732.0% |
| h_auth / sec_users_from_ip | json_query_delta | 1 | 1 (100%) | 63,939 | 1,948 | 1,342 | $0.0520 | 8.0 | 5.0 | 16 | $0.0520 | -85.9% | +9.0% |
| h_auth / sec_users_from_ip | json_unified | 1 | 1 (100%) | 76,300 | 2,016 | 5,304 | $0.0550 | 8.0 | 6.0 | 17 | $0.0550 | -85.1% | +15.4% |
| h_auth / sec_users_from_ip | json_unified_delta | 1 | 1 (100%) | 89,691 | 2,716 | 6,357 | $0.0663 | 8.0 | 6.0 | 20 | $0.0663 | -82.1% | +39.0% |
| h_auth / sec_users_from_ip | jdogo_no_delta | 1 | 1 (100%) | 89,316 | 2,273 | 6,021 | $0.0647 | 9.0 | 9.0 | 22 | $0.0647 | -82.5% | +35.7% |
| h_auth / sec_users_from_ip | jdogo_no_lazy | 1 | 1 (100%) | 325,830 | 25,155 | 66,106 | $0.4004 | 9.0 | 1.0 | 58 | $0.4004 | +8.2% | +739.3% |
| h_fin / fin_avg_pending_usd | raw_json | 1 | 1 (100%) | 181,929 | 20,399 | 70,170 | $0.3211 | 7.0 | 1.0 | 68 | $0.3211 | — | +706.9% |
| h_fin / fin_avg_pending_usd | fair_json_query | 1 | 1 (100%) | 49,215 | 1,178 | 274 | $0.0398 | 6.0 | 3.0 | 15 | $0.0398 | -87.6% | — |
| h_fin / fin_avg_pending_usd | toon | 1 | 1 (100%) | 265,707 | 17,963 | 45,946 | $0.2966 | 7.0 | 1.0 | 61 | $0.2966 | -7.6% | +645.3% |
| h_fin / fin_avg_pending_usd | jdogo_3_0 | 1 | 1 (100%) | 269,799 | 19,490 | 44,480 | $0.3028 | 6.0 | 1.0 | 50 | $0.3028 | -5.7% | +661.0% |
| h_fin / fin_avg_pending_usd | jdogo_4_0_rc | 1 | 1 (100%) | 49,828 | 1,400 | 651 | $0.0412 | 6.0 | 4.0 | 16 | $0.0412 | -87.2% | +3.4% |
| h_fin / fin_avg_pending_usd | gcf | 1 | 1 (100%) | 178,186 | 16,426 | 46,168 | $0.2690 | 5.0 | 1.0 | 53 | $0.2690 | -16.2% | +575.9% |
| h_fin / fin_avg_pending_usd | json_query_delta | 1 | 1 (100%) | 48,992 | 1,340 | 223 | $0.0408 | 6.0 | 3.0 | 14 | $0.0408 | -87.3% | +2.6% |
| h_fin / fin_avg_pending_usd | json_unified | 1 | 1 (100%) | 48,820 | 1,129 | 223 | $0.0391 | 5.0 | 3.0 | 13 | $0.0391 | -87.8% | -1.6% |
| h_fin / fin_avg_pending_usd | json_unified_delta | 1 | 1 (100%) | 48,968 | 1,189 | 274 | $0.0398 | 5.0 | 3.0 | 14 | $0.0398 | -87.6% | -0.0% |
| h_fin / fin_avg_pending_usd | jdogo_no_delta | 1 | 1 (100%) | 61,253 | 1,048 | 651 | $0.0420 | 6.0 | 4.0 | 15 | $0.0420 | -86.9% | +5.7% |
| h_fin / fin_avg_pending_usd | jdogo_no_lazy | 1 | 1 (100%) | 250,733 | 20,409 | 44,480 | $0.3079 | 7.0 | 1.0 | 52 | $0.3079 | -4.1% | +673.6% |
| h_fin / fin_disputed_accounts | raw_json | 1 | 1 (100%) | 305,634 | 14,687 | 70,170 | $0.2943 | 7.0 | 1.0 | 45 | $0.2943 | — | +631.6% |
| h_fin / fin_disputed_accounts | fair_json_query | 1 | 1 (100%) | 49,283 | 1,236 | 273 | $0.0402 | 6.0 | 3.0 | 13 | $0.0402 | -86.3% | — |
| h_fin / fin_disputed_accounts | toon | 1 | 1 (100%) | 231,410 | 14,812 | 45,946 | $0.2597 | 7.0 | 1.0 | 44 | $0.2597 | -11.8% | +545.4% |
| h_fin / fin_disputed_accounts | jdogo_3_0 | 1 | 1 (100%) | 316,240 | 14,505 | 44,480 | $0.2677 | 6.0 | 1.0 | 56 | $0.2677 | -9.0% | +565.4% |
| h_fin / fin_disputed_accounts | jdogo_4_0_rc | 1 | 1 (100%) | 62,977 | 1,320 | 845 | $0.0460 | 6.0 | 4.0 | 20 | $0.0460 | -84.4% | +14.3% |
| h_fin / fin_disputed_accounts | gcf | 1 | 1 (100%) | 247,894 | 15,976 | 46,168 | $0.2736 | 6.0 | 1.0 | 49 | $0.2736 | -7.0% | +580.1% |
| h_fin / fin_disputed_accounts | json_query_delta | 1 | 1 (100%) | 49,607 | 1,140 | 273 | $0.0396 | 7.0 | 3.0 | 13 | $0.0396 | -86.5% | -1.5% |
| h_fin / fin_disputed_accounts | json_unified | 1 | 1 (100%) | 48,891 | 1,051 | 273 | $0.0386 | 5.0 | 3.0 | 13 | $0.0386 | -86.9% | -3.9% |
| h_fin / fin_disputed_accounts | json_unified_delta | 1 | 1 (100%) | 48,892 | 1,134 | 273 | $0.0393 | 5.0 | 3.0 | 14 | $0.0393 | -86.7% | -2.4% |
| h_fin / fin_disputed_accounts | jdogo_no_delta | 1 | 1 (100%) | 49,176 | 958 | 477 | $0.0384 | 5.0 | 3.0 | 15 | $0.0384 | -87.0% | -4.5% |
| h_fin / fin_disputed_accounts | jdogo_no_lazy | 1 | 1 (100%) | 168,422 | 22,038 | 44,480 | $0.3135 | 8.0 | 1.0 | 58 | $0.3135 | +6.5% | +679.2% |
| h_fin / fin_sum_travel | raw_json | 1 | 1 (100%) | 246,048 | 22,636 | 70,170 | $0.3498 | 7.0 | 1.0 | 59 | $0.3498 | — | +537.5% |
| h_fin / fin_sum_travel | fair_json_query | 1 | 1 (100%) | 64,459 | 2,360 | 696 | $0.0549 | 9.0 | 5.0 | 18 | $0.0549 | -84.3% | — |
| h_fin / fin_sum_travel | toon | 1 | 1 (100%) | 181,930 | 30,330 | 45,946 | $0.3741 | 5.0 | 1.0 | 62 | $0.3741 | +6.9% | +581.8% |
| h_fin / fin_sum_travel | jdogo_3_0 | 1 | 1 (100%) | 212,702 | 30,114 | 44,480 | $0.3728 | 7.0 | 1.0 | 67 | $0.3728 | +6.6% | +579.4% |
| h_fin / fin_sum_travel | jdogo_4_0_rc | 1 | 1 (100%) | 49,643 | 1,600 | 542 | $0.0424 | 5.0 | 3.0 | 15 | $0.0424 | -87.9% | -22.7% |
| h_fin / fin_sum_travel | gcf | 1 | 1 (100%) | 265,657 | 32,535 | 46,168 | $0.4036 | 6.0 | 1.0 | 79 | $0.4036 | +15.4% | +635.6% |
| h_fin / fin_sum_travel | json_query_delta | 1 | 1 (100%) | 63,247 | 2,237 | 257 | $0.0528 | 8.0 | 5.0 | 22 | $0.0528 | -84.9% | -3.7% |
| h_fin / fin_sum_travel | json_unified | 1 | 1 (100%) | 62,878 | 2,279 | 238 | $0.0528 | 6.0 | 4.0 | 17 | $0.0528 | -84.9% | -3.7% |
| h_fin / fin_sum_travel | json_unified_delta | 1 | 1 (100%) | 64,413 | 2,358 | 696 | $0.0548 | 8.0 | 5.0 | 23 | $0.0548 | -84.3% | -0.2% |
| h_fin / fin_sum_travel | jdogo_no_delta | 1 | 1 (100%) | 63,527 | 1,594 | 743 | $0.0470 | 6.0 | 4.0 | 19 | $0.0470 | -86.6% | -14.4% |
| h_fin / fin_sum_travel | jdogo_no_lazy | 1 | 1 (100%) | 273,675 | 31,950 | 44,480 | $0.4012 | 8.0 | 1.0 | 78 | $0.4012 | +14.7% | +631.2% |
| h_fin / fin_top_category | raw_json | 1 | 1 (100%) | 246,902 | 93,636 | 70,170 | $0.8828 | 7.0 | 1.0 | 166 | $0.8828 | — | +1501.2% |
| h_fin / fin_top_category | fair_json_query | 1 | 1 (100%) | 62,952 | 2,587 | 359 | $0.0551 | 8.0 | 5.0 | 19 | $0.0551 | -93.8% | — |
| h_fin / fin_top_category | toon | 1 | 1 (100%) | 292,764 | 37,850 | 45,946 | $0.4480 | 6.0 | 1.0 | 90 | $0.4480 | -49.3% | +712.6% |
| h_fin / fin_top_category | jdogo_3_0 | 1 | 1 (100%) | 344,423 | 78,409 | 44,480 | $0.7546 | 6.0 | 1.0 | 148 | $0.7546 | -14.5% | +1268.7% |
| h_fin / fin_top_category | jdogo_4_0_rc | 1 | 1 (100%) | 63,385 | 1,715 | 949 | $0.0498 | 7.0 | 5.0 | 17 | $0.0498 | -94.4% | -9.7% |
| h_fin / fin_top_category | gcf | 1 | 1 (100%) | 264,748 | 48,891 | 46,168 | $0.5248 | 7.0 | 1.0 | 98 | $0.5248 | -40.5% | +852.0% |
| h_fin / fin_top_category | json_query_delta | 1 | 1 (100%) | 76,975 | 2,657 | 448 | $0.0603 | 7.0 | 4.0 | 23 | $0.0603 | -93.2% | +9.3% |
| h_fin / fin_top_category | json_unified | 1 | 1 (100%) | 76,356 | 2,157 | 482 | $0.0564 | 8.0 | 6.0 | 17 | $0.0564 | -93.6% | +2.3% |
| h_fin / fin_top_category | json_unified_delta | 1 | 1 (100%) | 62,310 | 2,367 | 359 | $0.0525 | 7.0 | 5.0 | 17 | $0.0525 | -94.1% | -4.8% |
| h_fin / fin_top_category | jdogo_no_delta | 1 | 1 (100%) | 64,581 | 2,175 | 1,117 | $0.0527 | 8.0 | 6.0 | 19 | $0.0527 | -94.0% | -4.3% |
| h_fin / fin_top_category | jdogo_no_lazy | 1 | 1 (100%) | 269,359 | 42,046 | 44,480 | $0.4959 | 7.0 | 1.0 | 93 | $0.4959 | -43.8% | +799.5% |
| h_flags / small_flag | raw_json | 1 | 1 (100%) | 35,266 | 568 | 123 | $0.0298 | 2.0 | 1.0 | 9 | $0.0298 | — | +0.9% |
| h_flags / small_flag | fair_json_query | 1 | 1 (100%) | 35,298 | 530 | 123 | $0.0296 | 2.0 | 1.0 | 10 | $0.0296 | -0.9% | — |
| h_flags / small_flag | toon | 1 | 1 (100%) | 35,209 | 420 | 123 | $0.0287 | 2.0 | 1.0 | 11 | $0.0287 | -3.9% | -3.0% |
| h_flags / small_flag | jdogo_3_0 | 1 | 1 (100%) | 35,335 | 602 | 123 | $0.0301 | 2.0 | 1.0 | 10 | $0.0301 | +1.0% | +2.0% |
| h_flags / small_flag | jdogo_4_0_rc | 1 | 1 (100%) | 35,315 | 614 | 123 | $0.0302 | 2.0 | 1.0 | 10 | $0.0302 | +1.3% | +2.2% |
| h_flags / small_flag | gcf | 1 | 1 (100%) | 35,316 | 672 | 75 | $0.0306 | 2.0 | 1.0 | 13 | $0.0306 | +2.6% | +3.5% |
| h_flags / small_flag | json_query_delta | 1 | 1 (100%) | 35,367 | 650 | 123 | $0.0305 | 2.0 | 1.0 | 9 | $0.0305 | +2.3% | +3.2% |
| h_flags / small_flag | json_unified | 1 | 1 (100%) | 36,016 | 563 | 123 | $0.0304 | 3.0 | 1.0 | 9 | $0.0304 | +1.8% | +2.7% |
| h_flags / small_flag | json_unified_delta | 1 | 1 (100%) | 35,251 | 454 | 123 | $0.0290 | 2.0 | 1.0 | 10 | $0.0290 | -2.9% | -2.0% |
| h_flags / small_flag | jdogo_no_delta | 1 | 1 (100%) | 35,416 | 674 | 123 | $0.0307 | 2.0 | 1.0 | 11 | $0.0307 | +3.0% | +4.0% |
| h_flags / small_flag | jdogo_no_lazy | 1 | 1 (100%) | 35,253 | 454 | 123 | $0.0290 | 2.0 | 1.0 | 11 | $0.0290 | -2.9% | -2.0% |
| h_incidents / small_sev1 | raw_json | 1 | 1 (100%) | 35,355 | 931 | 183 | $0.0327 | 2.0 | 1.0 | 12 | $0.0327 | — | -0.5% |
| h_incidents / small_sev1 | fair_json_query | 1 | 1 (100%) | 35,423 | 947 | 183 | $0.0328 | 2.0 | 1.0 | 10 | $0.0328 | +0.5% | — |
| h_incidents / small_sev1 | toon | 1 | 1 (100%) | 35,329 | 883 | 183 | $0.0323 | 2.0 | 1.0 | 10 | $0.0323 | -1.2% | -1.7% |
| h_incidents / small_sev1 | jdogo_3_0 | 1 | 1 (100%) | 35,327 | 881 | 183 | $0.0323 | 2.0 | 1.0 | 14 | $0.0323 | -1.2% | -1.7% |
| h_incidents / small_sev1 | jdogo_4_0_rc | 1 | 1 (100%) | 35,220 | 749 | 183 | $0.0312 | 2.0 | 1.0 | 10 | $0.0312 | -4.5% | -5.0% |
| h_incidents / small_sev1 | gcf | 1 | 1 (100%) | 35,156 | 799 | 124 | $0.0315 | 2.0 | 1.0 | 9 | $0.0315 | -3.6% | -4.1% |
| h_incidents / small_sev1 | json_query_delta | 1 | 1 (100%) | 35,272 | 695 | 183 | $0.0308 | 2.0 | 1.0 | 10 | $0.0308 | -5.7% | -6.2% |
| h_incidents / small_sev1 | json_unified | 1 | 1 (100%) | 36,118 | 890 | 183 | $0.0329 | 3.0 | 1.0 | 9 | $0.0329 | +0.8% | +0.3% |
| h_incidents / small_sev1 | json_unified_delta | 1 | 1 (100%) | 36,083 | 934 | 183 | $0.0333 | 3.0 | 1.0 | 11 | $0.0333 | +1.8% | +1.3% |
| h_incidents / small_sev1 | jdogo_no_delta | 1 | 1 (100%) | 35,283 | 942 | 183 | $0.0327 | 2.0 | 1.0 | 11 | $0.0327 | +0.1% | -0.4% |
| h_incidents / small_sev1 | jdogo_no_lazy | 1 | 1 (100%) | 35,248 | 817 | 183 | $0.0317 | 2.0 | 1.0 | 11 | $0.0317 | -2.9% | -3.3% |
| h_longpoll / longpoll_changes | raw_json | 1 | 1 (100%) | 62,681,767 | 172,405 | 174,327 | $11.4353 | 43.0 | 21.0 | 262 | $11.4353 | — | n/a |
| h_longpoll / longpoll_changes | fair_json_query | 1 | 0 (0%) | 7,473,133 | 47,847 | 3,155 | $3.1145 | 26.0 | 23.0 | 162 | no correct run | n/a | — |
| h_longpoll / longpoll_changes | toon | 1 | 1 (100%) | 31,277,534 | 57,363 | 114,726 | $7.7526 | 22.0 | 21.0 | 172 | $7.7526 | -32.2% | n/a |
| h_longpoll / longpoll_changes | jdogo_3_0 | 1 | 1 (100%) | 30,686,487 | 70,116 | 110,186 | $6.3999 | 22.0 | 21.0 | 207 | $6.3999 | -44.0% | n/a |
| h_longpoll / longpoll_changes | jdogo_4_0_rc | 1 | 1 (100%) | 7,270,861 | 59,676 | 992 | $2.8493 | 24.0 | 22.0 | 171 | $2.8493 | -75.1% | n/a |
| h_longpoll / longpoll_changes | gcf | 1 | 1 (100%) | 30,634,254 | 74,299 | 110,522 | $7.6701 | 22.0 | 21.0 | 201 | $7.6701 | -32.9% | n/a |
| h_longpoll / longpoll_changes | json_query_delta | 1 | 1 (100%) | 7,223,096 | 64,181 | 1,093 | $2.8742 | 22.0 | 21.0 | 159 | $2.8742 | -74.9% | n/a |
| h_longpoll / longpoll_changes | json_unified | 1 | 0 (0%) | 7,613,424 | 68,911 | 3,278 | $2.9793 | 24.0 | 22.0 | 170 | no correct run | n/a | n/a |
| h_longpoll / longpoll_changes | json_unified_delta | 1 | 1 (100%) | 7,180,553 | 54,670 | 1,409 | $2.7976 | 31.0 | 29.0 | 149 | $2.7976 | -75.5% | n/a |
| h_longpoll / longpoll_changes | jdogo_no_delta | 1 | 1 (100%) | 7,460,099 | 45,248 | 2,704 | $3.0678 | 23.0 | 21.0 | 145 | $3.0678 | -73.2% | n/a |
| h_longpoll / longpoll_changes | jdogo_no_lazy | 1 | 1 (100%) | 10,214,818 | 53,985 | 6,108 | $3.1619 | 22.0 | 21.0 | 157 | $3.1619 | -72.3% | n/a |
| h_nested / nested_country | raw_json | 1 | 1 (100%) | 154,575 | 9,813 | 24,332 | $0.1569 | 4.0 | 1.0 | 35 | $0.1569 | — | +11.5% |
| h_nested / nested_country | fair_json_query | 1 | 1 (100%) | 108,828 | 9,635 | 8,513 | $0.1407 | 10.0 | 5.0 | 33 | $0.1407 | -10.3% | — |
| h_nested / nested_country | toon | 1 | 0 (0%) | 137,158 | 13,456 | 25,463 | $0.2127 | 9.0 | 1.0 | 40 | no correct run | n/a | n/a |
| h_nested / nested_country | jdogo_3_0 | 1 | 1 (100%) | 100,115 | 7,288 | 13,269 | $0.1178 | 5.0 | 1.0 | 32 | $0.1178 | -24.9% | -16.3% |
| h_nested / nested_country | jdogo_4_0_rc | 1 | 1 (100%) | 49,093 | 897 | 497 | $0.0379 | 5.0 | 3.0 | 14 | $0.0379 | -75.9% | -73.1% |
| h_nested / nested_country | gcf | 1 | 1 (100%) | 134,318 | 10,527 | 23,427 | $0.1883 | 8.0 | 1.0 | 36 | $0.1883 | +20.0% | +33.8% |
| h_nested / nested_country | json_query_delta | 1 | 1 (100%) | 121,815 | 9,036 | 14,103 | $0.1268 | 13.0 | 9.0 | 36 | $0.1268 | -19.2% | -9.9% |
| h_nested / nested_country | json_unified | 1 | 1 (100%) | 68,817 | 7,343 | 6,433 | $0.0975 | 7.0 | 6.0 | 25 | $0.0975 | -37.9% | -30.7% |
| h_nested / nested_country | json_unified_delta | 1 | 1 (100%) | 101,900 | 8,582 | 8,513 | $0.1211 | 9.0 | 5.0 | 31 | $0.1211 | -22.8% | -13.9% |
| h_nested / nested_country | jdogo_no_delta | 1 | 1 (100%) | 62,600 | 1,034 | 720 | $0.0581 | 6.0 | 4.0 | 17 | $0.0581 | -63.0% | -58.7% |
| h_nested / nested_country | jdogo_no_lazy | 1 | 1 (100%) | 143,626 | 8,525 | 13,269 | $0.1353 | 5.0 | 1.0 | 32 | $0.1353 | -13.8% | -3.9% |
| h_nested / nested_sku_qty | raw_json | 1 | 1 (100%) | 140,390 | 20,707 | 24,332 | $0.2334 | 5.0 | 1.0 | 47 | $0.2334 | — | +34.9% |
| h_nested / nested_sku_qty | fair_json_query | 1 | 1 (100%) | 114,580 | 13,219 | 16,383 | $0.1730 | 11.0 | 4.0 | 37 | $0.1730 | -25.9% | — |
| h_nested / nested_sku_qty | toon | 1 | 1 (100%) | 141,756 | 19,526 | 25,463 | $0.2565 | 7.0 | 1.0 | 48 | $0.2565 | +9.9% | +48.2% |
| h_nested / nested_sku_qty | jdogo_3_0 | 1 | 1 (100%) | 114,836 | 12,102 | 13,269 | $0.1583 | 4.0 | 1.0 | 42 | $0.1583 | -32.2% | -8.5% |
| h_nested / nested_sku_qty | jdogo_4_0_rc | 1 | 1 (100%) | 102,630 | 4,251 | 10,161 | $0.0905 | 7.0 | 4.0 | 31 | $0.0905 | -61.3% | -47.7% |
| h_nested / nested_sku_qty | gcf | 1 | 1 (100%) | 134,807 | 15,177 | 23,427 | $0.2224 | 8.0 | 1.0 | 43 | $0.2224 | -4.7% | +28.5% |
| h_nested / nested_sku_qty | json_query_delta | 1 | 1 (100%) | 110,003 | 6,631 | 14,283 | $0.1187 | 11.0 | 4.0 | 33 | $0.1187 | -49.2% | -31.4% |
| h_nested / nested_sku_qty | json_unified | 1 | 1 (100%) | 176,616 | 19,097 | 19,061 | $0.2287 | 9.0 | 5.0 | 56 | $0.2287 | -2.0% | +32.2% |
| h_nested / nested_sku_qty | json_unified_delta | 1 | 1 (100%) | 111,508 | 14,044 | 16,403 | $0.1781 | 10.0 | 5.0 | 46 | $0.1781 | -23.7% | +2.9% |
| h_nested / nested_sku_qty | jdogo_no_delta | 1 | 1 (100%) | 77,689 | 4,493 | 1,335 | $0.0725 | 15.0 | 13.0 | 26 | $0.0725 | -68.9% | -58.1% |
| h_nested / nested_sku_qty | jdogo_no_lazy | 1 | 1 (100%) | 100,384 | 15,814 | 13,269 | $0.1818 | 6.0 | 1.0 | 41 | $0.1818 | -22.1% | +5.1% |
| h_orders / handoff_sum | raw_json | 1 | 1 (100%) | 330,637 | 17,997 | 0 | $0.2878 | 1.0 | 0.0 | 46 | $0.2878 | — | +796.6% |
| h_orders / handoff_sum | fair_json_query | 1 | 1 (100%) | 36,424 | 777 | 19 | $0.0321 | 2.0 | 1.0 | 11 | $0.0321 | -88.8% | — |
| h_orders / handoff_sum | toon | 1 | 1 (100%) | 199,441 | 15,555 | 0 | $0.2330 | 1.0 | 0.0 | 36 | $0.2330 | -19.0% | +625.9% |
| h_orders / handoff_sum | jdogo_3_0 | 1 | 1 (100%) | 260,572 | 17,571 | 0 | $0.2553 | 1.0 | 0.0 | 39 | $0.2553 | -11.3% | +695.3% |
| h_orders / handoff_sum | jdogo_4_0_rc | 1 | 1 (100%) | 36,837 | 978 | 174 | $0.0341 | 2.0 | 1.0 | 10 | $0.0341 | -88.1% | +6.3% |
| h_orders / handoff_sum | gcf | 1 | 1 (100%) | 259,953 | 18,931 | 0 | $0.2650 | 1.0 | 0.0 | 44 | $0.2650 | -7.9% | +725.6% |
| h_orders / handoff_sum | json_query_delta | 1 | 1 (100%) | 36,388 | 733 | 19 | $0.0317 | 2.0 | 1.0 | 11 | $0.0317 | -89.0% | -1.1% |
| h_orders / handoff_sum | json_unified | 1 | 1 (100%) | 36,970 | 1,038 | 19 | $0.0345 | 3.0 | 1.0 | 14 | $0.0345 | -88.0% | +7.5% |
| h_orders / handoff_sum | json_unified_delta | 1 | 1 (100%) | 36,632 | 869 | 19 | $0.0330 | 2.0 | 1.0 | 11 | $0.0330 | -88.5% | +2.7% |
| h_orders / handoff_sum | jdogo_no_delta | 1 | 1 (100%) | 36,681 | 742 | 174 | $0.0322 | 2.0 | 1.0 | 9 | $0.0322 | -88.8% | +0.3% |
| h_orders / handoff_sum | jdogo_no_lazy | 1 | 1 (100%) | 325,311 | 2,690 | 208 | $0.1503 | 4.0 | 2.0 | 21 | $0.1503 | -47.8% | +368.3% |
| h_pods / k8s_billing_failing | raw_json | 1 | 1 (100%) | 304,814 | 18,047 | 132,527 | $0.4145 | 12.0 | 1.0 | 52 | $0.4145 | — | +662.1% |
| h_pods / k8s_billing_failing | fair_json_query | 1 | 1 (100%) | 49,138 | 1,220 | 309 | $0.0544 | 6.0 | 3.0 | 14 | $0.0544 | -86.9% | — |
| h_pods / k8s_billing_failing | toon | 1 | 1 (100%) | 357,140 | 15,851 | 83,111 | $0.3481 | 12.0 | 1.0 | 53 | $0.3481 | -16.0% | +540.0% |
| h_pods / k8s_billing_failing | jdogo_3_0 | 1 | 1 (100%) | 314,761 | 14,108 | 80,963 | $0.3211 | 11.0 | 1.0 | 68 | $0.3211 | -22.5% | +490.2% |
| h_pods / k8s_billing_failing | jdogo_4_0_rc | 1 | 1 (100%) | 74,098 | 1,151 | 478 | $0.0480 | 6.0 | 5.0 | 16 | $0.0480 | -88.4% | -11.8% |
| h_pods / k8s_billing_failing | gcf | 1 | 1 (100%) | 349,952 | 11,720 | 83,178 | $0.3125 | 13.0 | 1.0 | 50 | $0.3125 | -24.6% | +474.4% |
| h_pods / k8s_billing_failing | json_query_delta | 1 | 1 (100%) | 61,126 | 1,553 | 309 | $0.0465 | 5.0 | 3.0 | 18 | $0.0465 | -88.8% | -14.6% |
| h_pods / k8s_billing_failing | json_unified | 1 | 1 (100%) | 61,807 | 1,512 | 309 | $0.0468 | 6.0 | 3.0 | 21 | $0.0468 | -88.7% | -14.0% |
| h_pods / k8s_billing_failing | json_unified_delta | 1 | 1 (100%) | 49,220 | 1,306 | 309 | $0.0408 | 5.0 | 3.0 | 15 | $0.0408 | -90.2% | -25.0% |
| h_pods / k8s_billing_failing | jdogo_no_delta | 1 | 1 (100%) | 62,315 | 1,011 | 455 | $0.0429 | 6.0 | 4.0 | 17 | $0.0429 | -89.7% | -21.2% |
| h_pods / k8s_billing_failing | jdogo_no_lazy | 1 | 1 (100%) | 195,775 | 6,272 | 80,963 | $0.1189 | 3.0 | 1.0 | 71 | $0.1189 | -71.3% | +118.5% |
| h_pods / k8s_most_restarts | raw_json | 1 | 1 (100%) | 275,680 | 11,524 | 132,527 | $0.3607 | 12.0 | 1.0 | 42 | $0.3607 | — | +890.6% |
| h_pods / k8s_most_restarts | fair_json_query | 1 | 1 (100%) | 49,257 | 762 | 214 | $0.0364 | 5.0 | 2.0 | 15 | $0.0364 | -89.9% | — |
| h_pods / k8s_most_restarts | toon | 1 | 1 (100%) | 206,784 | 16,230 | 83,111 | $0.3361 | 9.0 | 1.0 | 46 | $0.3361 | -6.8% | +823.1% |
| h_pods / k8s_most_restarts | jdogo_3_0 | 1 | 1 (100%) | 206,434 | 15,897 | 80,963 | $0.3244 | 9.0 | 1.0 | 52 | $0.3244 | -10.0% | +791.1% |
| h_pods / k8s_most_restarts | jdogo_4_0_rc | 1 | 1 (100%) | 48,656 | 698 | 235 | $0.0357 | 4.0 | 2.0 | 16 | $0.0357 | -90.1% | -2.0% |
| h_pods / k8s_most_restarts | gcf | 1 | 1 (100%) | 328,462 | 16,322 | 83,178 | $0.3387 | 12.0 | 1.0 | 50 | $0.3387 | -6.1% | +830.1% |
| h_pods / k8s_most_restarts | json_query_delta | 1 | 1 (100%) | 48,916 | 994 | 214 | $0.0381 | 5.0 | 2.0 | 13 | $0.0381 | -89.4% | +4.5% |
| h_pods / k8s_most_restarts | json_unified | 1 | 1 (100%) | 48,855 | 809 | 214 | $0.0366 | 4.0 | 2.0 | 12 | $0.0366 | -89.9% | +0.4% |
| h_pods / k8s_most_restarts | json_unified_delta | 1 | 1 (100%) | 48,974 | 859 | 214 | $0.0370 | 4.0 | 2.0 | 13 | $0.0370 | -89.7% | +1.6% |
| h_pods / k8s_most_restarts | jdogo_no_delta | 1 | 1 (100%) | 60,582 | 864 | 235 | $0.0409 | 4.0 | 2.0 | 15 | $0.0409 | -88.7% | +12.3% |
| h_pods / k8s_most_restarts | jdogo_no_lazy | 1 | 1 (100%) | 338,607 | 19,105 | 80,963 | $0.3606 | 13.0 | 1.0 | 56 | $0.3606 | -0.0% | +890.5% |
| h_pods / k8s_oom_namespace | raw_json | 1 | 1 (100%) | 276,307 | 11,187 | 132,527 | $0.3578 | 12.0 | 1.0 | 40 | $0.3578 | — | +807.4% |
| h_pods / k8s_oom_namespace | fair_json_query | 1 | 1 (100%) | 49,299 | 1,138 | 311 | $0.0394 | 5.0 | 2.0 | 15 | $0.0394 | -89.0% | — |
| h_pods / k8s_oom_namespace | toon | 1 | 1 (100%) | 207,680 | 11,851 | 83,111 | $0.3021 | 9.0 | 1.0 | 36 | $0.3021 | -15.6% | +666.2% |
| h_pods / k8s_oom_namespace | jdogo_3_0 | 1 | 1 (100%) | 208,071 | 11,339 | 80,963 | $0.2909 | 9.0 | 1.0 | 40 | $0.2909 | -18.7% | +637.8% |
| h_pods / k8s_oom_namespace | jdogo_4_0_rc | 1 | 1 (100%) | 62,537 | 1,428 | 502 | $0.0463 | 6.0 | 4.0 | 17 | $0.0463 | -87.0% | +17.5% |
| h_pods / k8s_oom_namespace | gcf | 1 | 1 (100%) | 238,746 | 12,849 | 83,178 | $0.3122 | 9.0 | 1.0 | 50 | $0.3122 | -12.7% | +691.9% |
| h_pods / k8s_oom_namespace | json_query_delta | 1 | 1 (100%) | 49,153 | 1,093 | 311 | $0.0390 | 5.0 | 2.0 | 13 | $0.0390 | -89.1% | -1.0% |
| h_pods / k8s_oom_namespace | json_unified | 1 | 1 (100%) | 48,798 | 944 | 311 | $0.0377 | 4.0 | 2.0 | 13 | $0.0377 | -89.5% | -4.5% |
| h_pods / k8s_oom_namespace | json_unified_delta | 1 | 1 (100%) | 48,941 | 941 | 311 | $0.0377 | 4.0 | 2.0 | 13 | $0.0377 | -89.5% | -4.3% |
| h_pods / k8s_oom_namespace | jdogo_no_delta | 1 | 1 (100%) | 62,182 | 1,075 | 498 | $0.0435 | 6.0 | 4.0 | 17 | $0.0435 | -87.9% | +10.2% |
| h_pods / k8s_oom_namespace | jdogo_no_lazy | 1 | 1 (100%) | 329,952 | 13,246 | 80,963 | $0.3196 | 12.0 | 1.0 | 44 | $0.3196 | -10.7% | +710.6% |
| h_sensors / adv_malformed_avg | raw_json | 1 | 1 (100%) | 83,640 | 11,248 | 9,131 | $0.1648 | 4.0 | 1.0 | 29 | $0.1648 | — | +228.9% |
| h_sensors / adv_malformed_avg | fair_json_query | 1 | 1 (100%) | 65,863 | 1,802 | 1,138 | $0.0501 | 9.0 | 4.0 | 15 | $0.0501 | -69.6% | — |
| h_sensors / adv_malformed_avg | toon | 1 | 1 (100%) | 65,912 | 10,615 | 5,527 | $0.1195 | 2.0 | 1.0 | 26 | $0.1195 | -27.5% | +138.6% |
| h_sensors / adv_malformed_avg | jdogo_3_0 | 1 | 1 (100%) | 63,294 | 10,088 | 4,769 | $0.1134 | 2.0 | 1.0 | 29 | $0.1134 | -31.2% | +126.3% |
| h_sensors / adv_malformed_avg | jdogo_4_0_rc | 1 | 1 (100%) | 98,028 | 5,056 | 1,111 | $0.0856 | 9.0 | 7.0 | 30 | $0.0856 | -48.1% | +70.9% |
| h_sensors / adv_malformed_avg | gcf | 1 | 1 (100%) | 64,554 | 16,834 | 5,931 | $0.1649 | 2.0 | 1.0 | 38 | $0.1649 | +0.1% | +229.2% |
| h_sensors / adv_malformed_avg | json_query_delta | 1 | 1 (100%) | 64,102 | 1,924 | 1,154 | $0.0518 | 10.0 | 5.0 | 18 | $0.0518 | -68.6% | +3.4% |
| h_sensors / adv_malformed_avg | json_unified | 1 | 1 (100%) | 79,885 | 2,607 | 2,211 | $0.0630 | 9.0 | 7.0 | 22 | $0.0630 | -61.8% | +25.7% |
| h_sensors / adv_malformed_avg | json_unified_delta | 1 | 1 (100%) | 89,065 | 5,733 | 6,552 | $0.0892 | 11.0 | 9.0 | 28 | $0.0892 | -45.9% | +78.1% |
| h_sensors / adv_malformed_avg | jdogo_no_delta | 1 | 1 (100%) | 80,017 | 2,477 | 802 | $0.0595 | 7.0 | 5.0 | 27 | $0.0595 | -63.9% | +18.7% |
| h_sensors / adv_malformed_avg | jdogo_no_lazy | 1 | 1 (100%) | 64,309 | 9,485 | 4,769 | $0.1093 | 3.0 | 1.0 | 35 | $0.1093 | -33.7% | +118.2% |
| h_shop / recover_stock_count | raw_json | 1 | 1 (100%) | 983,616 | 53,937 | 53,072 | $0.8129 | 10.0 | 4.0 | 112 | $0.8129 | — | +253.2% |
| h_shop / recover_stock_count | fair_json_query | 1 | 1 (100%) | 397,975 | 5,892 | 676 | $0.2301 | 14.0 | 9.0 | 53 | $0.2301 | -71.7% | — |
| h_shop / recover_stock_count | toon | 1 | 1 (100%) | 862,049 | 43,608 | 34,928 | $0.6901 | 16.0 | 4.0 | 92 | $0.6901 | -15.1% | +199.9% |
| h_shop / recover_stock_count | jdogo_3_0 | 1 | 1 (100%) | 748,559 | 41,408 | 33,464 | $0.6486 | 11.0 | 4.0 | 93 | $0.6486 | -20.2% | +181.8% |
| h_shop / recover_stock_count | jdogo_4_0_rc | 1 | 1 (100%) | 364,185 | 6,102 | 489 | $0.2222 | 12.0 | 8.0 | 49 | $0.2222 | -72.7% | -3.5% |
| h_shop / recover_stock_count | gcf | 1 | 1 (100%) | 733,163 | 33,647 | 33,620 | $0.5915 | 11.0 | 4.0 | 80 | $0.5915 | -27.2% | +157.0% |
| h_shop / recover_stock_count | json_query_delta | 1 | 1 (100%) | 351,513 | 6,150 | 449 | $0.2346 | 13.0 | 8.0 | 49 | $0.2346 | -71.1% | +2.0% |
| h_shop / recover_stock_count | json_unified | 1 | 1 (100%) | 352,424 | 5,133 | 660 | $0.2108 | 12.0 | 8.0 | 46 | $0.2108 | -74.1% | -8.4% |
| h_shop / recover_stock_count | json_unified_delta | 1 | 1 (100%) | 364,621 | 6,227 | 449 | $0.2229 | 12.0 | 8.0 | 49 | $0.2229 | -72.6% | -3.1% |
| h_shop / recover_stock_count | jdogo_no_delta | 1 | 1 (100%) | 395,952 | 7,682 | 857 | $0.2447 | 13.0 | 9.0 | 348 | $0.2447 | -69.9% | +6.3% |
| h_shop / recover_stock_count | jdogo_no_lazy | 1 | 1 (100%) | 514,925 | 28,950 | 8,586 | $0.4459 | 10.0 | 5.0 | 62 | $0.4459 | -45.1% | +93.8% |
| h_shop / shop_cheapest_audio | raw_json | 1 | 1 (100%) | 76,485 | 5,686 | 13,268 | $0.0983 | 3.0 | 1.0 | 20 | $0.0983 | — | +112.6% |
| h_shop / shop_cheapest_audio | fair_json_query | 1 | 1 (100%) | 63,127 | 1,430 | 298 | $0.0462 | 8.0 | 3.0 | 13 | $0.0462 | -53.0% | — |
| h_shop / shop_cheapest_audio | toon | 1 | 1 (100%) | 74,269 | 4,087 | 8,732 | $0.0825 | 3.0 | 1.0 | 18 | $0.0825 | -16.1% | +78.4% |
| h_shop / shop_cheapest_audio | jdogo_3_0 | 1 | 1 (100%) | 74,069 | 5,200 | 8,366 | $0.0904 | 3.0 | 1.0 | 20 | $0.0904 | -8.0% | +95.5% |
| h_shop / shop_cheapest_audio | jdogo_4_0_rc | 1 | 1 (100%) | 62,337 | 1,388 | 461 | $0.0459 | 7.0 | 5.0 | 19 | $0.0459 | -53.3% | -0.7% |
| h_shop / shop_cheapest_audio | gcf | 1 | 1 (100%) | 73,623 | 7,955 | 8,405 | $0.1108 | 3.0 | 1.0 | 31 | $0.1108 | +12.7% | +139.5% |
| h_shop / shop_cheapest_audio | json_query_delta | 1 | 1 (100%) | 49,476 | 1,330 | 250 | $0.0410 | 6.0 | 2.0 | 14 | $0.0410 | -58.3% | -11.3% |
| h_shop / shop_cheapest_audio | json_unified | 1 | 1 (100%) | 61,461 | 1,218 | 215 | $0.0438 | 5.0 | 3.0 | 16 | $0.0438 | -55.4% | -5.3% |
| h_shop / shop_cheapest_audio | json_unified_delta | 1 | 1 (100%) | 61,440 | 1,047 | 215 | $0.0424 | 5.0 | 3.0 | 15 | $0.0424 | -56.9% | -8.3% |
| h_shop / shop_cheapest_audio | jdogo_no_delta | 1 | 1 (100%) | 73,985 | 1,591 | 296 | $0.0508 | 5.0 | 3.0 | 20 | $0.0508 | -48.3% | +9.9% |
| h_shop / shop_cheapest_audio | jdogo_no_lazy | 1 | 1 (100%) | 89,389 | 6,025 | 8,366 | $0.1009 | 5.0 | 1.0 | 31 | $0.1009 | +2.7% | +118.3% |
| h_shop / shop_out_of_stock | raw_json | 1 | 1 (100%) | 1,393,146 | 88,939 | 53,072 | $1.1846 | 9.0 | 4.0 | 94 | $1.1846 | — | n/a |
| h_shop / shop_out_of_stock | fair_json_query | 1 | 0 (0%) | 544,024 | 7,572 | 592 | $0.2880 | 11.0 | 8.0 | 51 | no correct run | n/a | — |
| h_shop / shop_out_of_stock | toon | 1 | 1 (100%) | 1,185,462 | 70,084 | 34,928 | $0.9682 | 10.0 | 4.0 | 98 | $0.9682 | -18.3% | n/a |
| h_shop / shop_out_of_stock | jdogo_3_0 | 1 | 1 (100%) | 1,087,166 | 57,265 | 33,464 | $0.8545 | 9.0 | 4.0 | 71 | $0.8545 | -27.9% | n/a |
| h_shop / shop_out_of_stock | jdogo_4_0_rc | 1 | 0 (0%) | 488,448 | 7,497 | 506 | $0.2718 | 9.0 | 7.0 | 42 | no correct run | n/a | n/a |
| h_shop / shop_out_of_stock | gcf | 1 | 1 (100%) | 1,224,109 | 37,720 | 33,620 | $0.7226 | 13.0 | 4.0 | 72 | $0.7226 | -39.0% | n/a |
| h_shop / shop_out_of_stock | json_query_delta | 1 | 0 (0%) | 417,461 | 7,642 | 318 | $0.2506 | 7.0 | 5.0 | 57 | no correct run | n/a | n/a |
| h_shop / shop_out_of_stock | json_unified | 1 | 0 (0%) | 572,332 | 8,074 | 608 | $0.3008 | 11.0 | 9.0 | 44 | no correct run | n/a | n/a |
| h_shop / shop_out_of_stock | json_unified_delta | 1 | 0 (0%) | 524,512 | 6,634 | 431 | $0.2756 | 10.0 | 8.0 | 40 | no correct run | n/a | n/a |
| h_shop / shop_out_of_stock | jdogo_no_delta | 1 | 0 (0%) | 533,457 | 7,966 | 701 | $0.2889 | 10.0 | 8.0 | 40 | no correct run | n/a | n/a |
| h_shop / shop_out_of_stock | jdogo_no_lazy | 1 | 0 (0%) | 716,158 | 36,570 | 8,462 | $0.5572 | 6.0 | 3.0 | 44 | no correct run | n/a | n/a |
| h_tickets / adv_injection_count | raw_json | 1 | 1 (100%) | 92,093 | 8,226 | 7,215 | $0.1306 | 3.0 | 1.0 | 30 | $0.1306 | — | +249.9% |
| h_tickets / adv_injection_count | fair_json_query | 1 | 1 (100%) | 49,182 | 893 | 137 | $0.0373 | 5.0 | 2.0 | 11 | $0.0373 | -71.4% | — |
| h_tickets / adv_injection_count | toon | 1 | 1 (100%) | 86,256 | 4,284 | 5,107 | $0.0950 | 4.0 | 1.0 | 25 | $0.0950 | -27.3% | +154.3% |
| h_tickets / adv_injection_count | jdogo_3_0 | 1 | 1 (100%) | 89,247 | 5,507 | 4,841 | $0.0897 | 3.0 | 1.0 | 24 | $0.0897 | -31.3% | +140.3% |
| h_tickets / adv_injection_count | jdogo_4_0_rc | 1 | 1 (100%) | 60,750 | 1,175 | 277 | $0.0435 | 4.0 | 2.0 | 16 | $0.0435 | -66.7% | +16.4% |
| h_tickets / adv_injection_count | gcf | 1 | 1 (100%) | 68,598 | 4,635 | 4,813 | $0.0963 | 3.0 | 1.0 | 30 | $0.0963 | -26.3% | +157.9% |
| h_tickets / adv_injection_count | json_query_delta | 1 | 1 (100%) | 48,798 | 1,089 | 137 | $0.0387 | 5.0 | 2.0 | 12 | $0.0387 | -70.4% | +3.6% |
| h_tickets / adv_injection_count | json_unified | 1 | 1 (100%) | 48,709 | 1,070 | 137 | $0.0384 | 4.0 | 2.0 | 12 | $0.0384 | -70.6% | +2.9% |
| h_tickets / adv_injection_count | json_unified_delta | 1 | 1 (100%) | 61,497 | 1,262 | 201 | $0.0441 | 5.0 | 3.0 | 15 | $0.0441 | -66.2% | +18.2% |
| h_tickets / adv_injection_count | jdogo_no_delta | 1 | 1 (100%) | 60,359 | 890 | 274 | $0.0411 | 4.0 | 2.0 | 16 | $0.0411 | -68.6% | +10.0% |
| h_tickets / adv_injection_count | jdogo_no_lazy | 1 | 1 (100%) | 68,634 | 4,615 | 4,841 | $0.0962 | 3.0 | 1.0 | 28 | $0.0962 | -26.4% | +157.6% |

### Where jdogo_4_0_rc lost or tied

Per model and task, against the best other arm on accuracy, then cost per correct task.

- gemini-hydrogen / adv_injection_count: vs fair_json_query: same accuracy, cost per correct task not lower (RC 1/1, $0.0435; fair_json_query 1/1, $0.0373)
- gemini-hydrogen / adv_injection_count: vs json_query_delta: same accuracy, cost per correct task not lower (RC 1/1, $0.0435; json_query_delta 1/1, $0.0387)
- gemini-hydrogen / adv_injection_count: vs json_unified: same accuracy, cost per correct task not lower (RC 1/1, $0.0435; json_unified 1/1, $0.0384)
- gemini-hydrogen / adv_injection_count: vs jdogo_no_delta: same accuracy, cost per correct task not lower (RC 1/1, $0.0435; jdogo_no_delta 1/1, $0.0411)
- gemini-hydrogen / adv_malformed_avg: vs fair_json_query: same accuracy, cost per correct task not lower (RC 1/1, $0.0856; fair_json_query 1/1, $0.0501)
- gemini-hydrogen / adv_malformed_avg: vs json_query_delta: same accuracy, cost per correct task not lower (RC 1/1, $0.0856; json_query_delta 1/1, $0.0518)
- gemini-hydrogen / adv_malformed_avg: vs json_unified: same accuracy, cost per correct task not lower (RC 1/1, $0.0856; json_unified 1/1, $0.0630)
- gemini-hydrogen / adv_malformed_avg: vs jdogo_no_delta: same accuracy, cost per correct task not lower (RC 1/1, $0.0856; jdogo_no_delta 1/1, $0.0595)
- gemini-hydrogen / fin_avg_pending_usd: vs fair_json_query: same accuracy, cost per correct task not lower (RC 1/1, $0.0412; fair_json_query 1/1, $0.0398)
- gemini-hydrogen / fin_avg_pending_usd: vs json_query_delta: same accuracy, cost per correct task not lower (RC 1/1, $0.0412; json_query_delta 1/1, $0.0408)
- gemini-hydrogen / fin_avg_pending_usd: vs json_unified: same accuracy, cost per correct task not lower (RC 1/1, $0.0412; json_unified 1/1, $0.0391)
- gemini-hydrogen / fin_avg_pending_usd: vs json_unified_delta: same accuracy, cost per correct task not lower (RC 1/1, $0.0412; json_unified_delta 1/1, $0.0398)
- gemini-hydrogen / fin_disputed_accounts: vs fair_json_query: same accuracy, cost per correct task not lower (RC 1/1, $0.0460; fair_json_query 1/1, $0.0402)
- gemini-hydrogen / fin_disputed_accounts: vs json_query_delta: same accuracy, cost per correct task not lower (RC 1/1, $0.0460; json_query_delta 1/1, $0.0396)
- gemini-hydrogen / fin_disputed_accounts: vs json_unified: same accuracy, cost per correct task not lower (RC 1/1, $0.0460; json_unified 1/1, $0.0386)
- gemini-hydrogen / fin_disputed_accounts: vs json_unified_delta: same accuracy, cost per correct task not lower (RC 1/1, $0.0460; json_unified_delta 1/1, $0.0393)
- gemini-hydrogen / fin_disputed_accounts: vs jdogo_no_delta: same accuracy, cost per correct task not lower (RC 1/1, $0.0460; jdogo_no_delta 1/1, $0.0384)
- gemini-hydrogen / handoff_sum: vs fair_json_query: same accuracy, cost per correct task not lower (RC 1/1, $0.0341; fair_json_query 1/1, $0.0321)
- gemini-hydrogen / handoff_sum: vs json_query_delta: same accuracy, cost per correct task not lower (RC 1/1, $0.0341; json_query_delta 1/1, $0.0317)
- gemini-hydrogen / handoff_sum: vs json_unified_delta: same accuracy, cost per correct task not lower (RC 1/1, $0.0341; json_unified_delta 1/1, $0.0330)
- gemini-hydrogen / handoff_sum: vs jdogo_no_delta: same accuracy, cost per correct task not lower (RC 1/1, $0.0341; jdogo_no_delta 1/1, $0.0322)
- gemini-hydrogen / k8s_billing_failing: vs json_query_delta: same accuracy, cost per correct task not lower (RC 1/1, $0.0480; json_query_delta 1/1, $0.0465)
- gemini-hydrogen / k8s_billing_failing: vs json_unified: same accuracy, cost per correct task not lower (RC 1/1, $0.0480; json_unified 1/1, $0.0468)
- gemini-hydrogen / k8s_billing_failing: vs json_unified_delta: same accuracy, cost per correct task not lower (RC 1/1, $0.0480; json_unified_delta 1/1, $0.0408)
- gemini-hydrogen / k8s_billing_failing: vs jdogo_no_delta: same accuracy, cost per correct task not lower (RC 1/1, $0.0480; jdogo_no_delta 1/1, $0.0429)
- gemini-hydrogen / k8s_oom_namespace: vs fair_json_query: same accuracy, cost per correct task not lower (RC 1/1, $0.0463; fair_json_query 1/1, $0.0394)
- gemini-hydrogen / k8s_oom_namespace: vs json_query_delta: same accuracy, cost per correct task not lower (RC 1/1, $0.0463; json_query_delta 1/1, $0.0390)
- gemini-hydrogen / k8s_oom_namespace: vs json_unified: same accuracy, cost per correct task not lower (RC 1/1, $0.0463; json_unified 1/1, $0.0377)
- gemini-hydrogen / k8s_oom_namespace: vs json_unified_delta: same accuracy, cost per correct task not lower (RC 1/1, $0.0463; json_unified_delta 1/1, $0.0377)
- gemini-hydrogen / k8s_oom_namespace: vs jdogo_no_delta: same accuracy, cost per correct task not lower (RC 1/1, $0.0463; jdogo_no_delta 1/1, $0.0435)
- gemini-hydrogen / longpoll_changes: vs json_unified_delta: same accuracy, cost per correct task not lower (RC 1/1, $2.8493; json_unified_delta 1/1, $2.7976)
- gemini-hydrogen / nested_sku_qty: vs jdogo_no_delta: same accuracy, cost per correct task not lower (RC 1/1, $0.0905; jdogo_no_delta 1/1, $0.0725)
- gemini-hydrogen / recover_stock_count: vs json_unified: same accuracy, cost per correct task not lower (RC 1/1, $0.2222; json_unified 1/1, $0.2108)
- gemini-hydrogen / sec_top_failed_ip: vs fair_json_query: same accuracy, cost per correct task not lower (RC 1/1, $0.0625; fair_json_query 1/1, $0.0463)
- gemini-hydrogen / sec_top_failed_ip: vs json_query_delta: same accuracy, cost per correct task not lower (RC 1/1, $0.0625; json_query_delta 1/1, $0.0468)
- gemini-hydrogen / sec_top_failed_ip: vs json_unified: same accuracy, cost per correct task not lower (RC 1/1, $0.0625; json_unified 1/1, $0.0454)
- gemini-hydrogen / sec_top_failed_ip: vs json_unified_delta: same accuracy, cost per correct task not lower (RC 1/1, $0.0625; json_unified_delta 1/1, $0.0461)
- gemini-hydrogen / sec_top_failed_ip: vs jdogo_no_delta: same accuracy, cost per correct task not lower (RC 1/1, $0.0625; jdogo_no_delta 1/1, $0.0511)
- gemini-hydrogen / sec_users_from_ip: vs fair_json_query: same accuracy, cost per correct task not lower (RC 1/1, $0.0538; fair_json_query 1/1, $0.0477)
- gemini-hydrogen / sec_users_from_ip: vs json_query_delta: same accuracy, cost per correct task not lower (RC 1/1, $0.0538; json_query_delta 1/1, $0.0520)
- gemini-hydrogen / shop_cheapest_audio: vs json_query_delta: same accuracy, cost per correct task not lower (RC 1/1, $0.0459; json_query_delta 1/1, $0.0410)
- gemini-hydrogen / shop_cheapest_audio: vs json_unified: same accuracy, cost per correct task not lower (RC 1/1, $0.0459; json_unified 1/1, $0.0438)
- gemini-hydrogen / shop_cheapest_audio: vs json_unified_delta: same accuracy, cost per correct task not lower (RC 1/1, $0.0459; json_unified_delta 1/1, $0.0424)
- gemini-hydrogen / shop_out_of_stock: vs raw_json: lower accuracy (RC 0/1, n/a; raw_json 1/1, $1.1846)
- gemini-hydrogen / shop_out_of_stock: vs fair_json_query: both had no correct run (RC 0/1, n/a; fair_json_query 0/1, n/a)
- gemini-hydrogen / shop_out_of_stock: vs toon: lower accuracy (RC 0/1, n/a; toon 1/1, $0.9682)
- gemini-hydrogen / shop_out_of_stock: vs jdogo_3_0: lower accuracy (RC 0/1, n/a; jdogo_3_0 1/1, $0.8545)
- gemini-hydrogen / shop_out_of_stock: vs gcf: lower accuracy (RC 0/1, n/a; gcf 1/1, $0.7226)
- gemini-hydrogen / shop_out_of_stock: vs json_query_delta: both had no correct run (RC 0/1, n/a; json_query_delta 0/1, n/a)
- gemini-hydrogen / shop_out_of_stock: vs json_unified: both had no correct run (RC 0/1, n/a; json_unified 0/1, n/a)
- gemini-hydrogen / shop_out_of_stock: vs json_unified_delta: both had no correct run (RC 0/1, n/a; json_unified_delta 0/1, n/a)
- gemini-hydrogen / shop_out_of_stock: vs jdogo_no_delta: both had no correct run (RC 0/1, n/a; jdogo_no_delta 0/1, n/a)
- gemini-hydrogen / shop_out_of_stock: vs jdogo_no_lazy: both had no correct run (RC 0/1, n/a; jdogo_no_lazy 0/1, n/a)
- gemini-hydrogen / small_flag: vs raw_json: same accuracy, cost per correct task not lower (RC 1/1, $0.0302; raw_json 1/1, $0.0298)
- gemini-hydrogen / small_flag: vs fair_json_query: same accuracy, cost per correct task not lower (RC 1/1, $0.0302; fair_json_query 1/1, $0.0296)
- gemini-hydrogen / small_flag: vs toon: same accuracy, cost per correct task not lower (RC 1/1, $0.0302; toon 1/1, $0.0287)
- gemini-hydrogen / small_flag: vs jdogo_3_0: same accuracy, cost per correct task not lower (RC 1/1, $0.0302; jdogo_3_0 1/1, $0.0301)
- gemini-hydrogen / small_flag: vs json_unified_delta: same accuracy, cost per correct task not lower (RC 1/1, $0.0302; json_unified_delta 1/1, $0.0290)
- gemini-hydrogen / small_flag: vs jdogo_no_lazy: same accuracy, cost per correct task not lower (RC 1/1, $0.0302; jdogo_no_lazy 1/1, $0.0290)
- gemini-hydrogen / small_sev1: vs json_query_delta: same accuracy, cost per correct task not lower (RC 1/1, $0.0312; json_query_delta 1/1, $0.0308)

### jdogo_4_0_rc proxy routes and query checks

| Model | Task | Routes (summed) | jdogo_query verified | Tools called |
|---|---|---|---|---|
| gemini-hydrogen | fin_sum_travel | lazy_handle=1, virtualToolCalls=2, virtualQueryVerified=2 | 2/2 | {"list_transactions": 1, "jdogo_ctx": 2} |
| gemini-hydrogen | handoff_sum | lazy_handle=1, virtualToolCalls=1, virtualQueryVerified=1 | 1/1 | {"jdogo_ctx": 1} |
| gemini-hydrogen | fin_top_category | lazy_handle=1, virtualToolCalls=4, virtualQueryVerified=3 | 3/4 | {"list_transactions": 1, "jdogo_ctx": 4} |
| gemini-hydrogen | fin_disputed_accounts | lazy_handle=1, virtualToolCalls=3, virtualQueryVerified=1 | 1/2 | {"list_transactions": 1, "jdogo_ctx": 3} |
| gemini-hydrogen | fin_avg_pending_usd | lazy_handle=1, virtualToolCalls=3, virtualQueryVerified=3 | 3/3 | {"list_transactions": 1, "jdogo_ctx": 3} |
| gemini-hydrogen | k8s_billing_failing | lazy_handle=1, virtualToolCalls=4, virtualQueryVerified=3 | 3/4 | {"list_pods": 1, "jdogo_ctx": 4} |
| gemini-hydrogen | k8s_most_restarts | lazy_handle=1, virtualToolCalls=1, virtualQueryVerified=1 | 1/1 | {"list_pods": 1, "jdogo_ctx": 1} |
| gemini-hydrogen | k8s_oom_namespace | lazy_handle=1, virtualToolCalls=3, virtualQueryVerified=2 | 2/3 | {"list_pods": 1, "jdogo_ctx": 3} |
| gemini-hydrogen | sec_top_failed_ip | lazy_handle=1, virtualToolCalls=9, virtualQueryVerified=1 | 1/8 | {"list_auth_events": 1, "jdogo_ctx": 9} |
| gemini-hydrogen | sec_users_from_ip | lazy_handle=1, virtualToolCalls=7, virtualQueryVerified=4 | 4/6 | {"list_auth_events": 1, "jdogo_ctx": 7} |
| gemini-hydrogen | longpoll_changes | lazy_handle=1, delta_unchanged=16, delta_patch=4, virtualToolCalls=1 | 0/0 | {"poll_catalogue": 21, "jdogo_ctx": 1} |
| gemini-hydrogen | shop_out_of_stock | lazy_handle=1, delta_unchanged=1, delta_patch=1, virtualToolCalls=4, virtualQueryVerified=3 | 3/3 | {"list_products": 3, "jdogo_ctx": 4} |
| gemini-hydrogen | shop_cheapest_audio | lazy_handle=1, virtualToolCalls=4, virtualQueryVerified=3 | 3/3 | {"list_products": 1, "jdogo_ctx": 4} |
| gemini-hydrogen | recover_stock_count | lazy_handle=1, delta_unchanged=1, delta_patch=2, virtualToolCalls=4, virtualQueryVerified=3 | 3/3 | {"list_products": 4, "jdogo_ctx": 4} |
| gemini-hydrogen | nested_country | lazy_handle=1, virtualToolCalls=2 | 0/2 | {"list_orders": 1, "jdogo_ctx": 2} |
| gemini-hydrogen | nested_sku_qty | lazy_handle=1, virtualToolCalls=3 | 0/1 | {"list_orders": 1, "jdogo_ctx": 3} |
| gemini-hydrogen | small_flag |  | 0/0 | {"get_feature_flags": 1} |
| gemini-hydrogen | small_sev1 |  | 0/0 | {"list_incidents": 1} |
| gemini-hydrogen | adv_injection_count | lazy_handle=1, virtualToolCalls=1, virtualQueryVerified=1 | 1/1 | {"list_tickets": 1, "jdogo_ctx": 1} |
| gemini-hydrogen | adv_malformed_avg | lazy_handle=1, virtualToolCalls=6, virtualQueryVerified=3 | 3/3 | {"list_readings": 1, "jdogo_ctx": 6} |

### Failed runs

- gemini-hydrogen / fair_json_query / longpoll_changes: answer `ANSWER: cannot be determined (Turn 1 catalogue data is no longer available)`; errors: 2
- gemini-hydrogen / json_unified / longpoll_changes: answer `ANSWER: impossible (Turn 1 full catalogue data is unavailable; only SKU-0001 and SKU-0002 were visible in Turn 1's sampl`
- gemini-hydrogen / fair_json_query / shop_out_of_stock: answer `ANSWER: SKU-0017, SKU-0203`
- gemini-hydrogen / jdogo_4_0_rc / shop_out_of_stock: answer `ANSWER: SKU-0017, SKU-0203`
- gemini-hydrogen / json_query_delta / shop_out_of_stock: answer `ANSWER: SKU-0017, SKU-0203`
- gemini-hydrogen / json_unified / shop_out_of_stock: answer `ANSWER: SKU-0017, SKU-0203`
- gemini-hydrogen / json_unified_delta / shop_out_of_stock: answer `ANSWER: SKU-0017, SKU-0203`
- gemini-hydrogen / jdogo_no_delta / shop_out_of_stock: answer `ANSWER: SKU-0017, SKU-0203`
- gemini-hydrogen / jdogo_no_lazy / shop_out_of_stock: answer `ANSWER: SKU-0017, SKU-0203`
- gemini-hydrogen / toon / nested_country: answer `ANSWER: 51`
