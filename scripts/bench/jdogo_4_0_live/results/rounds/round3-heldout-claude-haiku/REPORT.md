# JDogo adaptive MCP proxy: live agent benchmark

Built 2026-12-09 04:04 from `results/raw_runs.jsonl` (231 runs). Every figure below is computed from that file by `report.py`.

Agents are the local CLIs on the user's own accounts (Claude Code, Codex, Gemini CLI), each answering through one MCP server. Multi-turn tasks resume the same CLI session, so earlier turns are re-sent and billed. One MCP stack per run stays alive across the CLI's invocations, as in an interactive session.

**Cost source per model:** claude-haiku: reported by the CLI

Input tokens include each CLI's own system prompt and tool definitions, re-sent every agent turn; they are large and the same in every arm. Tool-output tokens are what the MCP layer sent, counted with o200k_base (an estimate for Claude and Gemini).

### All runs

| Group | Arm | Runs | Correct | Input tokens | Output tokens | Tool-output tokens (o200k) | Cost USD | Avg agent turns | Avg tool calls | Avg latency s | Cost per correct task | vs raw_json | vs fair_json_query |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| all | raw_json | 21 | 10 (48%) | 14,389,651 | 130,376 | 1,881,920 | $4.6353 | 12.2 | 5.8 | 66 | $0.4635 | — | +383.5% |
| all | fair_json_query | 21 | 16 (76%) | 4,789,323 | 30,588 | 39,110 | $1.5339 | 7.0 | 4.6 | 24 | $0.0959 | -79.3% | — |
| all | toon | 21 | 12 (57%) | 10,542,020 | 133,216 | 1,689,360 | $3.4367 | 11.0 | 5.0 | 64 | $0.2864 | -38.2% | +198.7% |
| all | jdogo_3_0 | 21 | 12 (57%) | 9,129,336 | 148,652 | 1,567,051 | $3.3831 | 8.7 | 4.3 | 70 | $0.2819 | -39.2% | +194.1% |
| all | jdogo_4_0_rc | 21 | 16 (76%) | 5,779,988 | 31,765 | 127,395 | $1.7271 | 7.3 | 4.8 | 27 | $0.1079 | -76.7% | +12.6% |
| all | gcf | 21 | 12 (57%) | 9,742,013 | 125,841 | 1,330,952 | $3.0511 | 9.3 | 4.7 | 64 | $0.2543 | -45.1% | +165.2% |
| all | json_query_delta | 21 | 17 (81%) | 5,008,590 | 39,639 | 48,421 | $1.1271 | 7.5 | 5.1 | 27 | $0.0663 | -85.7% | -30.8% |
| all | json_unified | 21 | 15 (71%) | 5,016,026 | 45,316 | 51,335 | $1.7119 | 7.4 | 5.0 | 408 | $0.1141 | -75.4% | +19.0% |
| all | json_unified_delta | 21 | 19 (90%) | 4,948,843 | 36,389 | 56,721 | $1.1184 | 7.4 | 5.0 | 26 | $0.0589 | -87.3% | -38.6% |
| all | jdogo_no_delta | 21 | 18 (86%) | 4,973,771 | 27,828 | 106,603 | $1.1137 | 7.1 | 4.8 | 23 | $0.0619 | -86.7% | -35.5% |
| all | jdogo_no_lazy | 21 | 17 (81%) | 7,979,178 | 80,213 | 1,380,328 | $2.3752 | 9.8 | 6.8 | 47 | $0.1397 | -69.9% | +45.7% |

### By model

| Group | Arm | Runs | Correct | Input tokens | Output tokens | Tool-output tokens (o200k) | Cost USD | Avg agent turns | Avg tool calls | Avg latency s | Cost per correct task | vs raw_json | vs fair_json_query |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| claude-haiku | raw_json | 21 | 10 (48%) | 14,389,651 | 130,376 | 1,881,920 | $4.6353 | 12.2 | 5.8 | 66 | $0.4635 | — | +383.5% |
| claude-haiku | fair_json_query | 21 | 16 (76%) | 4,789,323 | 30,588 | 39,110 | $1.5339 | 7.0 | 4.6 | 24 | $0.0959 | -79.3% | — |
| claude-haiku | toon | 21 | 12 (57%) | 10,542,020 | 133,216 | 1,689,360 | $3.4367 | 11.0 | 5.0 | 64 | $0.2864 | -38.2% | +198.7% |
| claude-haiku | jdogo_3_0 | 21 | 12 (57%) | 9,129,336 | 148,652 | 1,567,051 | $3.3831 | 8.7 | 4.3 | 70 | $0.2819 | -39.2% | +194.1% |
| claude-haiku | jdogo_4_0_rc | 21 | 16 (76%) | 5,779,988 | 31,765 | 127,395 | $1.7271 | 7.3 | 4.8 | 27 | $0.1079 | -76.7% | +12.6% |
| claude-haiku | gcf | 21 | 12 (57%) | 9,742,013 | 125,841 | 1,330,952 | $3.0511 | 9.3 | 4.7 | 64 | $0.2543 | -45.1% | +165.2% |
| claude-haiku | json_query_delta | 21 | 17 (81%) | 5,008,590 | 39,639 | 48,421 | $1.1271 | 7.5 | 5.1 | 27 | $0.0663 | -85.7% | -30.8% |
| claude-haiku | json_unified | 21 | 15 (71%) | 5,016,026 | 45,316 | 51,335 | $1.7119 | 7.4 | 5.0 | 408 | $0.1141 | -75.4% | +19.0% |
| claude-haiku | json_unified_delta | 21 | 19 (90%) | 4,948,843 | 36,389 | 56,721 | $1.1184 | 7.4 | 5.0 | 26 | $0.0589 | -87.3% | -38.6% |
| claude-haiku | jdogo_no_delta | 21 | 18 (86%) | 4,973,771 | 27,828 | 106,603 | $1.1137 | 7.1 | 4.8 | 23 | $0.0619 | -86.7% | -35.5% |
| claude-haiku | jdogo_no_lazy | 21 | 17 (81%) | 7,979,178 | 80,213 | 1,380,328 | $2.3752 | 9.8 | 6.8 | 47 | $0.1397 | -69.9% | +45.7% |

### By workload and task

| Group | Arm | Runs | Correct | Input tokens | Output tokens | Tool-output tokens (o200k) | Cost USD | Avg agent turns | Avg tool calls | Avg latency s | Cost per correct task | vs raw_json | vs fair_json_query |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| h_auth / sec_top_failed_ip | raw_json | 1 | 0 (0%) | 534,964 | 12,333 | 200,106 | $0.2246 | 14.0 | 2.0 | 105 | no correct run | — | n/a |
| h_auth / sec_top_failed_ip | fair_json_query | 1 | 1 (100%) | 156,243 | 901 | 1,259 | $0.0817 | 5.0 | 4.0 | 16 | $0.0817 | n/a | — |
| h_auth / sec_top_failed_ip | toon | 1 | 1 (100%) | 393,781 | 7,703 | 203,711 | $0.1439 | 11.0 | 4.0 | 75 | $0.1439 | n/a | +76.1% |
| h_auth / sec_top_failed_ip | jdogo_3_0 | 1 | 1 (100%) | 349,529 | 10,418 | 132,212 | $0.1234 | 10.0 | 2.0 | 105 | $0.1234 | n/a | +51.0% |
| h_auth / sec_top_failed_ip | jdogo_4_0_rc | 1 | 1 (100%) | 156,543 | 1,095 | 1,086 | $0.0829 | 5.0 | 4.0 | 19 | $0.0829 | n/a | +1.4% |
| h_auth / sec_top_failed_ip | gcf | 1 | 0 (0%) | 124,068 | 2,122 | 72,059 | $0.0390 | 4.0 | 1.0 | 26 | no correct run | n/a | n/a |
| h_auth / sec_top_failed_ip | json_query_delta | 1 | 1 (100%) | 155,216 | 1,008 | 539 | $0.0351 | 5.0 | 4.0 | 16 | $0.0351 | n/a | -57.1% |
| h_auth / sec_top_failed_ip | json_unified | 1 | 1 (100%) | 155,527 | 1,006 | 1,159 | $0.0819 | 5.0 | 4.0 | 16 | $0.0819 | n/a | +0.3% |
| h_auth / sec_top_failed_ip | json_unified_delta | 1 | 1 (100%) | 155,117 | 1,094 | 1,793 | $0.0380 | 5.0 | 4.0 | 17 | $0.0380 | n/a | -53.5% |
| h_auth / sec_top_failed_ip | jdogo_no_delta | 1 | 1 (100%) | 219,376 | 1,183 | 1,196 | $0.0446 | 7.0 | 6.0 | 20 | $0.0446 | n/a | -45.4% |
| h_auth / sec_top_failed_ip | jdogo_no_lazy | 1 | 1 (100%) | 882,702 | 11,267 | 268,165 | $0.3262 | 18.0 | 15.0 | 120 | $0.3262 | n/a | +299.1% |
| h_auth / sec_users_from_ip | raw_json | 1 | 0 (0%) | 365,261 | 5,190 | 100,053 | $0.0922 | 12.0 | 1.0 | 53 | no correct run | — | n/a |
| h_auth / sec_users_from_ip | fair_json_query | 1 | 1 (100%) | 220,229 | 1,706 | 330 | $0.0463 | 7.0 | 6.0 | 23 | $0.0463 | n/a | — |
| h_auth / sec_users_from_ip | toon | 1 | 0 (0%) | 495,349 | 13,750 | 148,301 | $0.3000 | 19.0 | 15.0 | 106 | no correct run | n/a | n/a |
| h_auth / sec_users_from_ip | jdogo_3_0 | 1 | 0 (0%) | 231,099 | 11,770 | 132,447 | $0.2399 | 9.0 | 6.0 | 87 | no correct run | n/a | n/a |
| h_auth / sec_users_from_ip | jdogo_4_0_rc | 1 | 0 (0%) | 92,186 | 797 | 219 | $0.0271 | 3.0 | 2.0 | 15 | no correct run | n/a | n/a |
| h_auth / sec_users_from_ip | gcf | 1 | 1 (100%) | 1,434,008 | 16,879 | 216,484 | $0.4132 | 25.0 | 17.0 | 152 | $0.4132 | n/a | +792.3% |
| h_auth / sec_users_from_ip | json_query_delta | 1 | 1 (100%) | 165,744 | 1,218 | 5,236 | $0.0469 | 5.0 | 4.0 | 19 | $0.0469 | n/a | +1.3% |
| h_auth / sec_users_from_ip | json_unified | 1 | 1 (100%) | 187,427 | 1,318 | 1,252 | $0.0418 | 6.0 | 5.0 | 19 | $0.0418 | n/a | -9.8% |
| h_auth / sec_users_from_ip | json_unified_delta | 1 | 1 (100%) | 91,333 | 701 | 205 | $0.0257 | 3.0 | 2.0 | 13 | $0.0257 | n/a | -44.4% |
| h_auth / sec_users_from_ip | jdogo_no_delta | 1 | 0 (0%) | 169,245 | 1,449 | 6,998 | $0.0531 | 5.0 | 4.0 | 20 | no correct run | n/a | n/a |
| h_auth / sec_users_from_ip | jdogo_no_lazy | 1 | 1 (100%) | 230,210 | 1,349 | 132,465 | $0.0497 | 7.0 | 6.0 | 25 | $0.0497 | n/a | +7.3% |
| h_fin / fin_avg_pending_usd | raw_json | 1 | 0 (0%) | 153,849 | 1,724 | 70,170 | $0.0393 | 5.0 | 1.0 | 25 | no correct run | — | n/a |
| h_fin / fin_avg_pending_usd | fair_json_query | 1 | 1 (100%) | 91,847 | 558 | 207 | $0.0249 | 3.0 | 2.0 | 11 | $0.0249 | n/a | — |
| h_fin / fin_avg_pending_usd | toon | 1 | 0 (0%) | 377,536 | 9,143 | 45,946 | $0.1138 | 11.0 | 1.0 | 94 | no correct run | n/a | n/a |
| h_fin / fin_avg_pending_usd | jdogo_3_0 | 1 | 0 (0%) | 338,821 | 11,248 | 133,745 | $0.2025 | 11.0 | 9.0 | 94 | no correct run | n/a | n/a |
| h_fin / fin_avg_pending_usd | jdogo_4_0_rc | 1 | 1 (100%) | 91,813 | 392 | 326 | $0.0245 | 3.0 | 2.0 | 11 | $0.0245 | n/a | -1.5% |
| h_fin / fin_avg_pending_usd | gcf | 1 | 0 (0%) | 525,904 | 14,283 | 138,839 | $0.2434 | 23.0 | 17.0 | 113 | no correct run | n/a | n/a |
| h_fin / fin_avg_pending_usd | json_query_delta | 1 | 1 (100%) | 92,175 | 745 | 207 | $0.0262 | 3.0 | 2.0 | 13 | $0.0262 | n/a | +5.3% |
| h_fin / fin_avg_pending_usd | json_unified | 1 | 1 (100%) | 91,102 | 511 | 207 | $0.0245 | 3.0 | 2.0 | 12 | $0.0245 | n/a | -1.6% |
| h_fin / fin_avg_pending_usd | json_unified_delta | 1 | 1 (100%) | 91,451 | 685 | 207 | $0.0257 | 3.0 | 2.0 | 14 | $0.0257 | n/a | +3.4% |
| h_fin / fin_avg_pending_usd | jdogo_no_delta | 1 | 1 (100%) | 91,793 | 504 | 323 | $0.0252 | 3.0 | 2.0 | 13 | $0.0252 | n/a | +1.1% |
| h_fin / fin_avg_pending_usd | jdogo_no_lazy | 1 | 1 (100%) | 334,114 | 2,735 | 89,238 | $0.0697 | 10.0 | 7.0 | 43 | $0.0697 | n/a | +179.9% |
| h_fin / fin_disputed_accounts | raw_json | 1 | 1 (100%) | 975,775 | 14,486 | 210,523 | $0.3431 | 29.0 | 19.0 | 131 | $0.3431 | — | n/a |
| h_fin / fin_disputed_accounts | fair_json_query | 1 | 0 (0%) | 92,107 | 699 | 203 | $0.0259 | 3.0 | 2.0 | 13 | no correct run | n/a | — |
| h_fin / fin_disputed_accounts | toon | 1 | 1 (100%) | 990,240 | 8,275 | 91,892 | $0.1807 | 27.0 | 2.0 | 102 | $0.1807 | -47.4% | n/a |
| h_fin / fin_disputed_accounts | jdogo_3_0 | 1 | 1 (100%) | 519,886 | 13,267 | 178,021 | $0.2514 | 12.0 | 6.0 | 131 | $0.2514 | -26.7% | n/a |
| h_fin / fin_disputed_accounts | jdogo_4_0_rc | 1 | 0 (0%) | 91,911 | 518 | 304 | $0.0253 | 3.0 | 2.0 | 12 | no correct run | n/a | n/a |
| h_fin / fin_disputed_accounts | gcf | 1 | 0 (0%) | 531,283 | 8,261 | 138,504 | $0.1284 | 15.0 | 3.0 | 91 | no correct run | n/a | n/a |
| h_fin / fin_disputed_accounts | json_query_delta | 1 | 1 (100%) | 92,164 | 766 | 203 | $0.0263 | 3.0 | 2.0 | 13 | $0.0263 | -92.3% | n/a |
| h_fin / fin_disputed_accounts | json_unified | 1 | 1 (100%) | 91,457 | 784 | 203 | $0.0263 | 3.0 | 2.0 | 13 | $0.0263 | -92.3% | n/a |
| h_fin / fin_disputed_accounts | json_unified_delta | 1 | 1 (100%) | 91,197 | 568 | 203 | $0.0248 | 3.0 | 2.0 | 12 | $0.0248 | -92.8% | n/a |
| h_fin / fin_disputed_accounts | jdogo_no_delta | 1 | 1 (100%) | 91,753 | 453 | 310 | $0.0248 | 3.0 | 2.0 | 12 | $0.0248 | -92.8% | n/a |
| h_fin / fin_disputed_accounts | jdogo_no_lazy | 1 | 0 (0%) | 608,642 | 12,018 | 133,695 | $0.1525 | 17.0 | 16.0 | 103 | no correct run | n/a | n/a |
| h_fin / fin_sum_travel | raw_json | 1 | 1 (100%) | 1,583,750 | 15,395 | 210,556 | $0.4115 | 23.0 | 19.0 | 142 | $0.4115 | — | +489.7% |
| h_fin / fin_sum_travel | fair_json_query | 1 | 1 (100%) | 329,639 | 3,147 | 1,707 | $0.0698 | 10.0 | 9.0 | 35 | $0.0698 | -83.0% | — |
| h_fin / fin_sum_travel | toon | 1 | 0 (0%) | 421,948 | 13,307 | 91,925 | $0.2251 | 10.0 | 4.0 | 91 | no correct run | n/a | n/a |
| h_fin / fin_sum_travel | jdogo_3_0 | 1 | 0 (0%) | 249,874 | 19,358 | 89,061 | $0.2261 | 7.0 | 4.0 | 117 | no correct run | n/a | n/a |
| h_fin / fin_sum_travel | jdogo_4_0_rc | 1 | 0 (0%) | 92,316 | 818 | 290 | $0.0274 | 3.0 | 2.0 | 13 | no correct run | n/a | n/a |
| h_fin / fin_sum_travel | gcf | 1 | 0 (0%) | 876,650 | 13,706 | 92,555 | $0.2530 | 19.0 | 12.0 | 133 | no correct run | n/a | n/a |
| h_fin / fin_sum_travel | json_query_delta | 1 | 0 (0%) | 331,359 | 3,058 | 2,662 | $0.0713 | 10.0 | 9.0 | 32 | no correct run | n/a | n/a |
| h_fin / fin_sum_travel | json_unified | 1 | 0 (0%) | 453,112 | 3,532 | 973 | $0.0836 | 14.0 | 13.0 | 35 | no correct run | n/a | n/a |
| h_fin / fin_sum_travel | json_unified_delta | 1 | 1 (100%) | 91,241 | 599 | 206 | $0.0251 | 3.0 | 2.0 | 11 | $0.0251 | -93.9% | -64.0% |
| h_fin / fin_sum_travel | jdogo_no_delta | 1 | 1 (100%) | 91,929 | 611 | 358 | $0.0258 | 3.0 | 2.0 | 13 | $0.0258 | -93.7% | -63.0% |
| h_fin / fin_sum_travel | jdogo_no_lazy | 1 | 1 (100%) | 424,065 | 6,986 | 89,287 | $0.2105 | 12.0 | 8.0 | 95 | $0.2105 | -48.8% | +201.7% |
| h_fin / fin_top_category | raw_json | 1 | 1 (100%) | 1,028,418 | 22,169 | 119,305 | $0.4151 | 26.0 | 12.0 | 189 | $0.4151 | — | +467.2% |
| h_fin / fin_top_category | fair_json_query | 1 | 1 (100%) | 92,217 | 922 | 308 | $0.0732 | 3.0 | 2.0 | 12 | $0.0732 | -82.4% | — |
| h_fin / fin_top_category | toon | 1 | 1 (100%) | 249,189 | 14,543 | 91,925 | $0.2022 | 7.0 | 4.0 | 114 | $0.2022 | -51.3% | +176.3% |
| h_fin / fin_top_category | jdogo_3_0 | 1 | 0 (0%) | 505,681 | 18,218 | 89,469 | $0.2671 | 18.0 | 12.0 | 155 | no correct run | n/a | n/a |
| h_fin / fin_top_category | jdogo_4_0_rc | 1 | 1 (100%) | 897,856 | 8,137 | 60,187 | $0.2777 | 15.0 | 13.0 | 93 | $0.2777 | -33.1% | +279.4% |
| h_fin / fin_top_category | gcf | 1 | 1 (100%) | 343,336 | 22,243 | 92,383 | $0.2486 | 8.0 | 4.0 | 168 | $0.2486 | -40.1% | +239.6% |
| h_fin / fin_top_category | json_query_delta | 1 | 1 (100%) | 296,058 | 2,730 | 2,349 | $0.0646 | 9.0 | 8.0 | 33 | $0.0646 | -84.4% | -11.7% |
| h_fin / fin_top_category | json_unified | 1 | 1 (100%) | 262,903 | 2,127 | 2,880 | $0.1034 | 8.0 | 7.0 | 26 | $0.1034 | -75.1% | +41.3% |
| h_fin / fin_top_category | json_unified_delta | 1 | 1 (100%) | 287,563 | 2,087 | 1,654 | $0.0577 | 9.0 | 8.0 | 25 | $0.0577 | -86.1% | -21.2% |
| h_fin / fin_top_category | jdogo_no_delta | 1 | 1 (100%) | 170,975 | 4,915 | 6,510 | $0.0753 | 5.0 | 4.0 | 38 | $0.0753 | -81.8% | +2.9% |
| h_fin / fin_top_category | jdogo_no_lazy | 1 | 1 (100%) | 1,102,157 | 4,027 | 184,946 | $0.2560 | 22.0 | 21.0 | 66 | $0.2560 | -38.3% | +249.8% |
| h_flags / small_flag | raw_json | 1 | 1 (100%) | 59,492 | 250 | 123 | $0.0640 | 2.0 | 1.0 | 7 | $0.0640 | — | -2.4% |
| h_flags / small_flag | fair_json_query | 1 | 1 (100%) | 60,767 | 287 | 123 | $0.0656 | 2.0 | 1.0 | 7 | $0.0656 | +2.4% | — |
| h_flags / small_flag | toon | 1 | 1 (100%) | 59,488 | 241 | 123 | $0.0193 | 2.0 | 1.0 | 7 | $0.0193 | -69.9% | -70.6% |
| h_flags / small_flag | jdogo_3_0 | 1 | 1 (100%) | 59,841 | 243 | 123 | $0.0197 | 2.0 | 1.0 | 7 | $0.0197 | -69.3% | -70.0% |
| h_flags / small_flag | jdogo_4_0_rc | 1 | 1 (100%) | 60,810 | 262 | 123 | $0.0655 | 2.0 | 1.0 | 7 | $0.0655 | +2.3% | -0.1% |
| h_flags / small_flag | gcf | 1 | 1 (100%) | 59,427 | 245 | 75 | $0.0192 | 2.0 | 1.0 | 6 | $0.0192 | -70.0% | -70.7% |
| h_flags / small_flag | json_query_delta | 1 | 1 (100%) | 60,730 | 245 | 123 | $0.0195 | 2.0 | 1.0 | 6 | $0.0195 | -69.6% | -70.3% |
| h_flags / small_flag | json_unified | 1 | 1 (100%) | 60,289 | 217 | 123 | $0.0647 | 2.0 | 1.0 | 7 | $0.0647 | +1.0% | -1.4% |
| h_flags / small_flag | json_unified_delta | 1 | 1 (100%) | 60,313 | 246 | 123 | $0.0194 | 2.0 | 1.0 | 6 | $0.0194 | -69.7% | -70.4% |
| h_flags / small_flag | jdogo_no_delta | 1 | 1 (100%) | 60,711 | 235 | 123 | $0.0198 | 2.0 | 1.0 | 7 | $0.0198 | -69.1% | -69.8% |
| h_flags / small_flag | jdogo_no_lazy | 1 | 1 (100%) | 60,689 | 279 | 123 | $0.0200 | 2.0 | 1.0 | 7 | $0.0200 | -68.7% | -69.5% |
| h_incidents / small_sev1 | raw_json | 1 | 1 (100%) | 59,512 | 361 | 183 | $0.0646 | 2.0 | 1.0 | 7 | $0.0646 | — | -2.2% |
| h_incidents / small_sev1 | fair_json_query | 1 | 1 (100%) | 60,744 | 384 | 183 | $0.0661 | 2.0 | 1.0 | 7 | $0.0661 | +2.2% | — |
| h_incidents / small_sev1 | toon | 1 | 1 (100%) | 59,497 | 333 | 183 | $0.0198 | 2.0 | 1.0 | 7 | $0.0198 | -69.4% | -70.0% |
| h_incidents / small_sev1 | jdogo_3_0 | 1 | 1 (100%) | 59,876 | 372 | 183 | $0.0204 | 2.0 | 1.0 | 7 | $0.0204 | -68.5% | -69.1% |
| h_incidents / small_sev1 | jdogo_4_0_rc | 1 | 1 (100%) | 60,792 | 404 | 183 | $0.0662 | 2.0 | 1.0 | 8 | $0.0662 | +2.4% | +0.2% |
| h_incidents / small_sev1 | gcf | 1 | 1 (100%) | 59,446 | 372 | 124 | $0.0199 | 2.0 | 1.0 | 7 | $0.0199 | -69.2% | -69.9% |
| h_incidents / small_sev1 | json_query_delta | 1 | 1 (100%) | 60,798 | 428 | 183 | $0.0205 | 2.0 | 1.0 | 7 | $0.0205 | -68.3% | -68.9% |
| h_incidents / small_sev1 | json_unified | 1 | 1 (100%) | 60,336 | 369 | 183 | $0.0656 | 2.0 | 1.0 | 7 | $0.0656 | +1.4% | -0.8% |
| h_incidents / small_sev1 | json_unified_delta | 1 | 1 (100%) | 60,354 | 378 | 183 | $0.0202 | 2.0 | 1.0 | 7 | $0.0202 | -68.8% | -69.4% |
| h_incidents / small_sev1 | jdogo_no_delta | 1 | 1 (100%) | 60,780 | 430 | 183 | $0.0209 | 2.0 | 1.0 | 7 | $0.0209 | -67.6% | -68.3% |
| h_incidents / small_sev1 | jdogo_no_lazy | 1 | 1 (100%) | 60,727 | 390 | 183 | $0.0207 | 2.0 | 1.0 | 7 | $0.0207 | -68.0% | -68.7% |
| h_longpoll / longpoll_changes | raw_json | 1 | 0 (0%) | 4,588,269 | 7,948 | 166,032 | $0.9592 | 44.0 | 20.0 | 206 | no correct run | — | n/a |
| h_longpoll / longpoll_changes | fair_json_query | 1 | 0 (0%) | 1,479,072 | 4,212 | 4,770 | $0.2480 | 43.0 | 22.0 | 136 | no correct run | n/a | — |
| h_longpoll / longpoll_changes | toon | 1 | 1 (100%) | 3,724,848 | 4,757 | 109,268 | $0.6361 | 41.0 | 20.0 | 155 | $0.6361 | n/a | n/a |
| h_longpoll / longpoll_changes | jdogo_3_0 | 1 | 1 (100%) | 3,668,652 | 5,723 | 104,944 | $0.6300 | 41.0 | 20.0 | 176 | $0.6300 | n/a | n/a |
| h_longpoll / longpoll_changes | jdogo_4_0_rc | 1 | 1 (100%) | 1,400,670 | 3,860 | 1,068 | $0.2299 | 42.0 | 21.0 | 130 | $0.2299 | n/a | n/a |
| h_longpoll / longpoll_changes | gcf | 1 | 1 (100%) | 3,636,990 | 5,391 | 105,264 | $0.6220 | 41.0 | 20.0 | 167 | $0.6220 | n/a | n/a |
| h_longpoll / longpoll_changes | json_query_delta | 1 | 1 (100%) | 1,581,592 | 9,144 | 4,159 | $0.2471 | 50.0 | 29.0 | 171 | $0.2471 | n/a | n/a |
| h_longpoll / longpoll_changes | json_unified | 1 | 0 (0%) | 1,439,665 | 6,659 | 9,588 | $0.3276 | 42.0 | 21.0 | 8134 | no correct run | n/a | n/a |
| h_longpoll / longpoll_changes | json_unified_delta | 1 | 1 (100%) | 1,476,379 | 7,815 | 8,221 | $0.2288 | 47.0 | 26.0 | 141 | $0.2288 | n/a | n/a |
| h_longpoll / longpoll_changes | jdogo_no_delta | 1 | 1 (100%) | 1,478,071 | 3,378 | 2,920 | $0.2386 | 43.0 | 22.0 | 112 | $0.2386 | n/a | n/a |
| h_longpoll / longpoll_changes | jdogo_no_lazy | 1 | 1 (100%) | 1,623,060 | 4,192 | 6,048 | $0.2183 | 42.0 | 21.0 | 124 | $0.2183 | n/a | n/a |
| h_nested / nested_country | raw_json | 1 | 0 (0%) | 499,018 | 6,794 | 24,332 | $0.1546 | 15.0 | 1.0 | 69 | no correct run | — | n/a |
| h_nested / nested_country | fair_json_query | 1 | 1 (100%) | 275,618 | 6,287 | 26,221 | $0.1826 | 7.0 | 6.0 | 44 | $0.1826 | n/a | — |
| h_nested / nested_country | toon | 1 | 0 (0%) | 317,220 | 3,169 | 25,463 | $0.0666 | 10.0 | 1.0 | 39 | no correct run | n/a | n/a |
| h_nested / nested_country | jdogo_3_0 | 1 | 1 (100%) | 74,649 | 1,970 | 13,269 | $0.0579 | 2.0 | 1.0 | 16 | $0.0579 | n/a | -68.3% |
| h_nested / nested_country | jdogo_4_0_rc | 1 | 1 (100%) | 91,921 | 532 | 334 | $0.0709 | 3.0 | 2.0 | 11 | $0.0709 | n/a | -61.2% |
| h_nested / nested_country | gcf | 1 | 0 (0%) | 191,703 | 6,952 | 23,427 | $0.0773 | 6.0 | 1.0 | 74 | no correct run | n/a | n/a |
| h_nested / nested_country | json_query_delta | 1 | 0 (0%) | 227,233 | 7,468 | 4,989 | $0.0865 | 7.0 | 6.0 | 49 | no correct run | n/a | n/a |
| h_nested / nested_country | json_unified | 1 | 0 (0%) | 223,825 | 14,793 | 4,707 | $0.1673 | 7.0 | 6.0 | 81 | no correct run | n/a | n/a |
| h_nested / nested_country | json_unified_delta | 1 | 1 (100%) | 234,421 | 3,148 | 8,820 | $0.0730 | 7.0 | 6.0 | 29 | $0.0730 | n/a | -60.0% |
| h_nested / nested_country | jdogo_no_delta | 1 | 1 (100%) | 91,783 | 540 | 334 | $0.0254 | 3.0 | 2.0 | 11 | $0.0254 | n/a | -86.1% |
| h_nested / nested_country | jdogo_no_lazy | 1 | 1 (100%) | 121,889 | 6,846 | 13,290 | $0.0891 | 3.0 | 2.0 | 39 | $0.0891 | n/a | -51.2% |
| h_nested / nested_sku_qty | raw_json | 1 | 0 (0%) | 155,374 | 2,411 | 24,332 | $0.0451 | 5.0 | 1.0 | 31 | no correct run | — | n/a |
| h_nested / nested_sku_qty | fair_json_query | 1 | 0 (0%) | 190,544 | 2,487 | 771 | $0.0492 | 6.0 | 5.0 | 28 | no correct run | n/a | — |
| h_nested / nested_sku_qty | toon | 1 | 0 (0%) | 222,515 | 6,268 | 25,463 | $0.0750 | 7.0 | 1.0 | 65 | no correct run | n/a | n/a |
| h_nested / nested_sku_qty | jdogo_3_0 | 1 | 1 (100%) | 74,686 | 967 | 13,269 | $0.0530 | 2.0 | 1.0 | 12 | $0.0530 | n/a | n/a |
| h_nested / nested_sku_qty | jdogo_4_0_rc | 1 | 1 (100%) | 91,973 | 594 | 296 | $0.0259 | 3.0 | 2.0 | 12 | $0.0259 | n/a | n/a |
| h_nested / nested_sku_qty | gcf | 1 | 1 (100%) | 36,020 | 135 | 23,427 | $0.0760 | 1.0 | 1.0 | 52 | $0.0760 | n/a | n/a |
| h_nested / nested_sku_qty | json_query_delta | 1 | 1 (100%) | 171,356 | 2,207 | 24,596 | $0.0967 | 4.0 | 3.0 | 22 | $0.0967 | n/a | n/a |
| h_nested / nested_sku_qty | json_unified | 1 | 0 (0%) | 135,704 | 1,931 | 11,002 | $0.0617 | 4.0 | 3.0 | 20 | no correct run | n/a | n/a |
| h_nested / nested_sku_qty | json_unified_delta | 1 | 1 (100%) | 243,472 | 2,142 | 24,632 | $0.1049 | 6.0 | 5.0 | 24 | $0.1049 | n/a | n/a |
| h_nested / nested_sku_qty | jdogo_no_delta | 1 | 1 (100%) | 91,861 | 535 | 308 | $0.0254 | 3.0 | 2.0 | 10 | $0.0254 | n/a | n/a |
| h_nested / nested_sku_qty | jdogo_no_lazy | 1 | 1 (100%) | 75,546 | 1,107 | 13,269 | $0.0539 | 2.0 | 1.0 | 13 | $0.0539 | n/a | n/a |
| h_orders / handoff_sum | raw_json | 1 | 0 (0%) | 88,628 | 12,262 | 0 | $0.2386 | 1.0 | 0.0 | 56 | no correct run | — | n/a |
| h_orders / handoff_sum | fair_json_query | 1 | 1 (100%) | 61,361 | 398 | 19 | $0.0668 | 2.0 | 1.0 | 7 | $0.0668 | n/a | — |
| h_orders / handoff_sum | toon | 1 | 0 (0%) | 71,611 | 8,995 | 0 | $0.1434 | 1.0 | 0.0 | 47 | no correct run | n/a | n/a |
| h_orders / handoff_sum | jdogo_3_0 | 1 | 0 (0%) | 69,830 | 6,151 | 0 | $0.1257 | 1.0 | 0.0 | 34 | no correct run | n/a | n/a |
| h_orders / handoff_sum | jdogo_4_0_rc | 1 | 1 (100%) | 61,509 | 362 | 174 | $0.0669 | 2.0 | 1.0 | 7 | $0.0669 | n/a | +0.2% |
| h_orders / handoff_sum | gcf | 1 | 0 (0%) | 69,615 | 5,886 | 0 | $0.1239 | 1.0 | 0.0 | 37 | no correct run | n/a | n/a |
| h_orders / handoff_sum | json_query_delta | 1 | 1 (100%) | 61,408 | 418 | 19 | $0.0210 | 2.0 | 1.0 | 7 | $0.0210 | n/a | -68.5% |
| h_orders / handoff_sum | json_unified | 1 | 1 (100%) | 61,021 | 498 | 19 | $0.0670 | 2.0 | 1.0 | 7 | $0.0670 | n/a | +0.3% |
| h_orders / handoff_sum | json_unified_delta | 1 | 1 (100%) | 61,018 | 497 | 19 | $0.0215 | 2.0 | 1.0 | 7 | $0.0215 | n/a | -67.8% |
| h_orders / handoff_sum | jdogo_no_delta | 1 | 1 (100%) | 61,441 | 339 | 174 | $0.0212 | 2.0 | 1.0 | 6 | $0.0212 | n/a | -68.2% |
| h_orders / handoff_sum | jdogo_no_lazy | 1 | 1 (100%) | 286,104 | 2,325 | 235 | $0.1332 | 4.0 | 3.0 | 22 | $0.1332 | n/a | +99.5% |
| h_pods / k8s_billing_failing | raw_json | 1 | 0 (0%) | 420,172 | 3,830 | 132,527 | $0.1273 | 13.0 | 1.0 | 45 | no correct run | — | n/a |
| h_pods / k8s_billing_failing | fair_json_query | 1 | 1 (100%) | 92,077 | 652 | 214 | $0.0715 | 3.0 | 2.0 | 12 | $0.0715 | n/a | — |
| h_pods / k8s_billing_failing | toon | 1 | 0 (0%) | 226,167 | 2,673 | 332,444 | $0.0591 | 7.0 | 4.0 | 43 | no correct run | n/a | n/a |
| h_pods / k8s_billing_failing | jdogo_3_0 | 1 | 0 (0%) | 1,180,300 | 23,042 | 246,454 | $0.4785 | 22.0 | 9.0 | 228 | no correct run | n/a | n/a |
| h_pods / k8s_billing_failing | jdogo_4_0_rc | 1 | 1 (100%) | 91,986 | 536 | 264 | $0.0709 | 3.0 | 2.0 | 15 | $0.0709 | n/a | -0.9% |
| h_pods / k8s_billing_failing | gcf | 1 | 0 (0%) | 218,843 | 1,686 | 83,178 | $0.0469 | 7.0 | 1.0 | 25 | no correct run | n/a | n/a |
| h_pods / k8s_billing_failing | json_query_delta | 1 | 1 (100%) | 92,109 | 654 | 214 | $0.0257 | 3.0 | 2.0 | 14 | $0.0257 | n/a | -64.1% |
| h_pods / k8s_billing_failing | json_unified | 1 | 1 (100%) | 91,542 | 645 | 214 | $0.0711 | 3.0 | 2.0 | 13 | $0.0711 | n/a | -0.6% |
| h_pods / k8s_billing_failing | json_unified_delta | 1 | 1 (100%) | 91,486 | 620 | 214 | $0.0255 | 3.0 | 2.0 | 12 | $0.0255 | n/a | -64.4% |
| h_pods / k8s_billing_failing | jdogo_no_delta | 1 | 1 (100%) | 91,973 | 672 | 255 | $0.0261 | 3.0 | 2.0 | 13 | $0.0261 | n/a | -63.5% |
| h_pods / k8s_billing_failing | jdogo_no_lazy | 1 | 0 (0%) | 645,660 | 9,547 | 243,551 | $0.3215 | 21.0 | 17.0 | 111 | no correct run | n/a | n/a |
| h_pods / k8s_most_restarts | raw_json | 1 | 0 (0%) | 1,578,134 | 8,821 | 270,524 | $0.4138 | 22.0 | 18.0 | 107 | no correct run | — | n/a |
| h_pods / k8s_most_restarts | fair_json_query | 1 | 1 (100%) | 91,717 | 384 | 214 | $0.0238 | 3.0 | 2.0 | 9 | $0.0238 | n/a | — |
| h_pods / k8s_most_restarts | toon | 1 | 1 (100%) | 1,014,908 | 12,973 | 166,630 | $0.3891 | 37.0 | 26.0 | 130 | $0.3891 | n/a | +1534.6% |
| h_pods / k8s_most_restarts | jdogo_3_0 | 1 | 0 (0%) | 190,835 | 3,877 | 161,926 | $0.0593 | 6.0 | 2.0 | 54 | no correct run | n/a | n/a |
| h_pods / k8s_most_restarts | jdogo_4_0_rc | 1 | 1 (100%) | 91,816 | 442 | 229 | $0.0247 | 3.0 | 2.0 | 12 | $0.0247 | n/a | +3.6% |
| h_pods / k8s_most_restarts | gcf | 1 | 0 (0%) | 189,036 | 4,448 | 166,356 | $0.0598 | 6.0 | 2.0 | 56 | no correct run | n/a | n/a |
| h_pods / k8s_most_restarts | json_query_delta | 1 | 1 (100%) | 91,643 | 357 | 214 | $0.0236 | 3.0 | 2.0 | 10 | $0.0236 | n/a | -0.8% |
| h_pods / k8s_most_restarts | json_unified | 1 | 1 (100%) | 91,189 | 487 | 214 | $0.0244 | 3.0 | 2.0 | 11 | $0.0244 | n/a | +2.7% |
| h_pods / k8s_most_restarts | json_unified_delta | 1 | 1 (100%) | 91,158 | 469 | 214 | $0.0243 | 3.0 | 2.0 | 10 | $0.0243 | n/a | +2.1% |
| h_pods / k8s_most_restarts | jdogo_no_delta | 1 | 1 (100%) | 91,703 | 408 | 232 | $0.0244 | 3.0 | 2.0 | 11 | $0.0244 | n/a | +2.6% |
| h_pods / k8s_most_restarts | jdogo_no_lazy | 1 | 1 (100%) | 254,690 | 1,194 | 81,188 | $0.0482 | 8.0 | 5.0 | 24 | $0.0482 | n/a | +102.6% |
| h_pods / k8s_oom_namespace | raw_json | 1 | 1 (100%) | 874,846 | 3,965 | 190,860 | $0.2522 | 15.0 | 12.0 | 54 | $0.2522 | — | +860.9% |
| h_pods / k8s_oom_namespace | fair_json_query | 1 | 1 (100%) | 92,113 | 756 | 226 | $0.0262 | 3.0 | 2.0 | 12 | $0.0262 | -89.6% | — |
| h_pods / k8s_oom_namespace | toon | 1 | 1 (100%) | 688,247 | 7,376 | 249,400 | $0.3131 | 12.0 | 7.0 | 79 | $0.3131 | +24.1% | +1092.9% |
| h_pods / k8s_oom_namespace | jdogo_3_0 | 1 | 0 (0%) | 299,741 | 7,670 | 161,926 | $0.0974 | 9.0 | 2.0 | 86 | no correct run | n/a | n/a |
| h_pods / k8s_oom_namespace | jdogo_4_0_rc | 1 | 1 (100%) | 1,086,749 | 5,379 | 52,020 | $0.2160 | 19.0 | 16.0 | 65 | $0.2160 | -14.4% | +722.9% |
| h_pods / k8s_oom_namespace | gcf | 1 | 1 (100%) | 191,214 | 5,415 | 66,673 | $0.1313 | 6.0 | 3.0 | 41 | $0.1313 | -47.9% | +400.5% |
| h_pods / k8s_oom_namespace | json_query_delta | 1 | 1 (100%) | 92,061 | 660 | 226 | $0.0257 | 3.0 | 2.0 | 11 | $0.0257 | -89.8% | -2.0% |
| h_pods / k8s_oom_namespace | json_unified | 1 | 1 (100%) | 91,408 | 793 | 311 | $0.0264 | 3.0 | 2.0 | 12 | $0.0264 | -89.6% | +0.4% |
| h_pods / k8s_oom_namespace | json_unified_delta | 1 | 1 (100%) | 91,509 | 710 | 311 | $0.0260 | 3.0 | 2.0 | 12 | $0.0260 | -89.7% | -0.9% |
| h_pods / k8s_oom_namespace | jdogo_no_delta | 1 | 1 (100%) | 581,502 | 3,795 | 62,067 | $0.1198 | 15.0 | 14.0 | 51 | $0.1198 | -52.5% | +356.5% |
| h_pods / k8s_oom_namespace | jdogo_no_lazy | 1 | 1 (100%) | 157,390 | 974 | 81,144 | $0.0363 | 5.0 | 4.0 | 20 | $0.0363 | -85.6% | +38.5% |
| h_sensors / adv_malformed_avg | raw_json | 1 | 1 (100%) | 68,863 | 4,581 | 9,131 | $0.1044 | 2.0 | 1.0 | 25 | $0.1044 | — | +48.0% |
| h_sensors / adv_malformed_avg | fair_json_query | 1 | 1 (100%) | 91,566 | 561 | 142 | $0.0705 | 3.0 | 2.0 | 10 | $0.0705 | -32.5% | — |
| h_sensors / adv_malformed_avg | toon | 1 | 1 (100%) | 65,674 | 5,066 | 5,527 | $0.0558 | 2.0 | 1.0 | 27 | $0.0558 | -46.6% | -20.9% |
| h_sensors / adv_malformed_avg | jdogo_3_0 | 1 | 1 (100%) | 64,944 | 4,017 | 4,769 | $0.0487 | 2.0 | 1.0 | 25 | $0.0487 | -53.3% | -30.9% |
| h_sensors / adv_malformed_avg | jdogo_4_0_rc | 1 | 1 (100%) | 91,666 | 551 | 176 | $0.0706 | 3.0 | 2.0 | 11 | $0.0706 | -32.4% | +0.1% |
| h_sensors / adv_malformed_avg | gcf | 1 | 1 (100%) | 65,329 | 3,666 | 5,931 | $0.0481 | 2.0 | 1.0 | 22 | $0.0481 | -54.0% | -31.8% |
| h_sensors / adv_malformed_avg | json_query_delta | 1 | 1 (100%) | 91,837 | 755 | 142 | $0.0261 | 3.0 | 2.0 | 12 | $0.0261 | -75.0% | -63.0% |
| h_sensors / adv_malformed_avg | json_unified | 1 | 1 (100%) | 90,979 | 577 | 142 | $0.0702 | 3.0 | 2.0 | 10 | $0.0702 | -32.7% | -0.4% |
| h_sensors / adv_malformed_avg | json_unified_delta | 1 | 1 (100%) | 345,757 | 7,065 | 2,357 | $0.0992 | 10.0 | 9.0 | 70 | $0.0992 | -5.0% | +40.6% |
| h_sensors / adv_malformed_avg | jdogo_no_delta | 1 | 1 (100%) | 91,449 | 552 | 167 | $0.0250 | 3.0 | 2.0 | 11 | $0.0250 | -76.1% | -64.6% |
| h_sensors / adv_malformed_avg | jdogo_no_lazy | 1 | 1 (100%) | 65,792 | 2,645 | 4,769 | $0.0420 | 2.0 | 1.0 | 19 | $0.0420 | -59.7% | -40.4% |
| h_shop / recover_stock_count | raw_json | 1 | 0 (0%) | 355,544 | 1,957 | 39,804 | $0.1805 | 7.0 | 3.0 | 36 | no correct run | — | n/a |
| h_shop / recover_stock_count | fair_json_query | 1 | 0 (0%) | 341,249 | 1,331 | 511 | $0.0683 | 11.0 | 7.0 | 29 | no correct run | n/a | — |
| h_shop / recover_stock_count | toon | 1 | 0 (0%) | 315,769 | 5,058 | 26,196 | $0.1580 | 7.0 | 3.0 | 51 | no correct run | n/a | n/a |
| h_shop / recover_stock_count | jdogo_3_0 | 1 | 1 (100%) | 351,219 | 3,559 | 33,464 | $0.1661 | 8.0 | 4.0 | 43 | $0.1661 | n/a | n/a |
| h_shop / recover_stock_count | jdogo_4_0_rc | 1 | 0 (0%) | 277,531 | 1,299 | 327 | $0.0619 | 9.0 | 5.0 | 31 | no correct run | n/a | n/a |
| h_shop / recover_stock_count | gcf | 1 | 1 (100%) | 354,133 | 5,240 | 33,620 | $0.1766 | 8.0 | 4.0 | 57 | $0.1766 | n/a | n/a |
| h_shop / recover_stock_count | json_query_delta | 1 | 0 (0%) | 341,253 | 1,682 | 350 | $0.0703 | 11.0 | 7.0 | 32 | no correct run | n/a | n/a |
| h_shop / recover_stock_count | json_unified | 1 | 0 (0%) | 339,210 | 1,518 | 511 | $0.0691 | 11.0 | 7.0 | 30 | no correct run | n/a | n/a |
| h_shop / recover_stock_count | json_unified_delta | 1 | 0 (0%) | 338,291 | 1,739 | 350 | $0.0702 | 11.0 | 7.0 | 31 | no correct run | n/a | n/a |
| h_shop / recover_stock_count | jdogo_no_delta | 1 | 0 (0%) | 342,114 | 1,383 | 670 | $0.0700 | 11.0 | 7.0 | 30 | no correct run | n/a | n/a |
| h_shop / recover_stock_count | jdogo_no_lazy | 1 | 0 (0%) | 289,533 | 1,333 | 8,513 | $0.0793 | 8.0 | 4.0 | 29 | no correct run | n/a | n/a |
| h_shop / shop_cheapest_audio | raw_json | 1 | 1 (100%) | 73,804 | 1,563 | 13,268 | $0.0545 | 2.0 | 1.0 | 14 | $0.0545 | — | +67.4% |
| h_shop / shop_cheapest_audio | fair_json_query | 1 | 1 (100%) | 123,812 | 1,194 | 215 | $0.0326 | 4.0 | 3.0 | 15 | $0.0326 | -40.2% | — |
| h_shop / shop_cheapest_audio | toon | 1 | 1 (100%) | 68,547 | 1,455 | 8,732 | $0.0434 | 2.0 | 1.0 | 13 | $0.0434 | -20.3% | +33.4% |
| h_shop / shop_cheapest_audio | jdogo_3_0 | 1 | 1 (100%) | 68,541 | 1,578 | 8,366 | $0.0437 | 2.0 | 1.0 | 15 | $0.0437 | -19.8% | +34.2% |
| h_shop / shop_cheapest_audio | jdogo_4_0_rc | 1 | 1 (100%) | 199,496 | 1,918 | 8,667 | $0.0615 | 6.0 | 5.0 | 22 | $0.0615 | +12.8% | +88.8% |
| h_shop / shop_cheapest_audio | gcf | 1 | 1 (100%) | 68,123 | 3,507 | 8,405 | $0.0528 | 2.0 | 1.0 | 24 | $0.0528 | -3.0% | +62.3% |
| h_shop / shop_cheapest_audio | json_query_delta | 1 | 1 (100%) | 158,322 | 1,776 | 880 | $0.0413 | 5.0 | 4.0 | 22 | $0.0413 | -24.2% | +26.8% |
| h_shop / shop_cheapest_audio | json_unified | 1 | 1 (100%) | 173,944 | 3,397 | 11,789 | $0.0744 | 5.0 | 4.0 | 28 | $0.0744 | +36.6% | +128.6% |
| h_shop / shop_cheapest_audio | json_unified_delta | 1 | 1 (100%) | 122,037 | 876 | 215 | $0.0299 | 4.0 | 3.0 | 12 | $0.0299 | -45.1% | -8.1% |
| h_shop / shop_cheapest_audio | jdogo_no_delta | 1 | 1 (100%) | 167,104 | 2,073 | 8,552 | $0.0578 | 5.0 | 4.0 | 20 | $0.0578 | +6.1% | +77.5% |
| h_shop / shop_cheapest_audio | jdogo_no_lazy | 1 | 1 (100%) | 69,338 | 1,488 | 8,366 | $0.0433 | 2.0 | 1.0 | 14 | $0.0433 | -20.5% | +33.0% |
| h_shop / shop_out_of_stock | raw_json | 1 | 0 (0%) | 385,414 | 1,725 | 39,804 | $0.1884 | 7.0 | 3.0 | 33 | no correct run | — | n/a |
| h_shop / shop_out_of_stock | fair_json_query | 1 | 0 (0%) | 344,571 | 1,339 | 576 | $0.1029 | 11.0 | 7.0 | 30 | no correct run | n/a | — |
| h_shop / shop_out_of_stock | toon | 1 | 0 (0%) | 322,954 | 1,644 | 26,196 | $0.1073 | 7.0 | 3.0 | 32 | no correct run | n/a | n/a |
| h_shop / shop_out_of_stock | jdogo_3_0 | 1 | 0 (0%) | 318,593 | 1,488 | 25,098 | $0.1040 | 7.0 | 3.0 | 31 | no correct run | n/a | n/a |
| h_shop / shop_out_of_stock | jdogo_4_0_rc | 1 | 0 (0%) | 280,220 | 1,303 | 327 | $0.0953 | 9.0 | 5.0 | 29 | no correct run | n/a | n/a |
| h_shop / shop_out_of_stock | gcf | 1 | 0 (0%) | 316,978 | 1,411 | 25,215 | $0.1028 | 7.0 | 3.0 | 29 | no correct run | n/a | n/a |
| h_shop / shop_out_of_stock | json_query_delta | 1 | 0 (0%) | 343,960 | 1,675 | 430 | $0.0591 | 12.0 | 8.0 | 32 | no correct run | n/a | n/a |
| h_shop / shop_out_of_stock | json_unified | 1 | 0 (0%) | 415,533 | 1,754 | 4,949 | $0.1231 | 13.0 | 9.0 | 34 | no correct run | n/a | n/a |
| h_shop / shop_out_of_stock | json_unified_delta | 1 | 0 (0%) | 309,855 | 1,548 | 334 | $0.0539 | 10.0 | 6.0 | 30 | no correct run | n/a | n/a |
| h_shop / shop_out_of_stock | jdogo_no_delta | 1 | 0 (0%) | 377,710 | 1,517 | 700 | $0.0625 | 12.0 | 8.0 | 33 | no correct run | n/a | n/a |
| h_shop / shop_out_of_stock | jdogo_no_lazy | 1 | 0 (0%) | 269,000 | 1,328 | 8,462 | $0.0648 | 7.0 | 3.0 | 30 | no correct run | n/a | n/a |
| h_shop / shop_out_of_stock_v2 | raw_json | 1 | 1 (100%) | 473,423 | 1,595 | 53,072 | $0.1793 | 8.0 | 4.0 | 33 | $0.1793 | — | +164.2% |
| h_shop / shop_out_of_stock_v2 | fair_json_query | 1 | 1 (100%) | 410,297 | 1,892 | 774 | $0.0678 | 13.0 | 9.0 | 35 | $0.0678 | -62.2% | — |
| h_shop / shop_out_of_stock_v2 | toon | 1 | 1 (100%) | 391,732 | 2,375 | 34,928 | $0.1359 | 8.0 | 4.0 | 39 | $0.1359 | -24.2% | +100.3% |
| h_shop / shop_out_of_stock_v2 | jdogo_3_0 | 1 | 1 (100%) | 387,900 | 2,160 | 33,464 | $0.1322 | 8.0 | 4.0 | 40 | $0.1322 | -26.3% | +94.8% |
| h_shop / shop_out_of_stock_v2 | jdogo_4_0_rc | 1 | 1 (100%) | 378,336 | 2,006 | 512 | $0.0652 | 12.0 | 8.0 | 36 | $0.0652 | -63.6% | -3.9% |
| h_shop / shop_out_of_stock_v2 | gcf | 1 | 1 (100%) | 385,419 | 2,276 | 33,620 | $0.1320 | 8.0 | 4.0 | 38 | $0.1320 | -26.4% | +94.6% |
| h_shop / shop_out_of_stock_v2 | json_query_delta | 1 | 1 (100%) | 409,957 | 2,152 | 563 | $0.0691 | 13.0 | 9.0 | 35 | $0.0691 | -61.4% | +1.9% |
| h_shop / shop_out_of_stock_v2 | json_unified | 1 | 1 (100%) | 408,950 | 1,903 | 772 | $0.0679 | 13.0 | 9.0 | 36 | $0.0679 | -62.1% | +0.1% |
| h_shop / shop_out_of_stock_v2 | json_unified_delta | 1 | 1 (100%) | 523,981 | 2,945 | 6,323 | $0.1006 | 16.0 | 12.0 | 45 | $0.1006 | -43.9% | +48.3% |
| h_shop / shop_out_of_stock_v2 | jdogo_no_delta | 1 | 1 (100%) | 458,992 | 2,471 | 13,943 | $0.1036 | 14.0 | 10.0 | 41 | $0.1036 | -42.2% | +52.8% |
| h_shop / shop_out_of_stock_v2 | jdogo_no_lazy | 1 | 1 (100%) | 315,835 | 2,808 | 8,528 | $0.0794 | 8.0 | 4.0 | 40 | $0.0794 | -55.7% | +17.0% |
| h_tickets / adv_injection_count | raw_json | 1 | 1 (100%) | 67,141 | 1,016 | 7,215 | $0.0832 | 2.0 | 1.0 | 13 | $0.0832 | — | +18.5% |
| h_tickets / adv_injection_count | fair_json_query | 1 | 1 (100%) | 91,533 | 491 | 137 | $0.0702 | 3.0 | 2.0 | 9 | $0.0702 | -15.6% | — |
| h_tickets / adv_injection_count | toon | 1 | 1 (100%) | 64,800 | 4,112 | 5,107 | $0.0493 | 2.0 | 1.0 | 26 | $0.0493 | -40.7% | -29.8% |
| h_tickets / adv_injection_count | jdogo_3_0 | 1 | 1 (100%) | 64,839 | 1,556 | 4,841 | $0.0362 | 2.0 | 1.0 | 16 | $0.0362 | -56.4% | -48.4% |
| h_tickets / adv_injection_count | jdogo_4_0_rc | 1 | 1 (100%) | 91,888 | 560 | 283 | $0.0710 | 3.0 | 2.0 | 11 | $0.0710 | -14.6% | +1.2% |
| h_tickets / adv_injection_count | gcf | 1 | 1 (100%) | 64,488 | 1,717 | 4,813 | $0.0367 | 2.0 | 1.0 | 16 | $0.0367 | -55.9% | -47.8% |
| h_tickets / adv_injection_count | json_query_delta | 1 | 1 (100%) | 91,615 | 493 | 137 | $0.0244 | 3.0 | 2.0 | 9 | $0.0244 | -70.7% | -65.3% |
| h_tickets / adv_injection_count | json_unified | 1 | 1 (100%) | 90,903 | 497 | 137 | $0.0698 | 3.0 | 2.0 | 10 | $0.0698 | -16.1% | -0.6% |
| h_tickets / adv_injection_count | json_unified_delta | 1 | 1 (100%) | 90,910 | 457 | 137 | $0.0241 | 3.0 | 2.0 | 9 | $0.0241 | -71.0% | -65.7% |
| h_tickets / adv_injection_count | jdogo_no_delta | 1 | 1 (100%) | 91,506 | 385 | 280 | $0.0243 | 3.0 | 2.0 | 10 | $0.0243 | -70.8% | -65.4% |
| h_tickets / adv_injection_count | jdogo_no_lazy | 1 | 1 (100%) | 102,035 | 5,375 | 4,863 | $0.0606 | 3.0 | 2.0 | 35 | $0.0606 | -27.2% | -13.7% |

### Where jdogo_4_0_rc lost or tied

Per model and task, against the best other arm on accuracy, then cost per correct task.

- claude-haiku / adv_injection_count: vs fair_json_query: same accuracy, cost per correct task not lower (RC 1/1, $0.0710; fair_json_query 1/1, $0.0702)
- claude-haiku / adv_injection_count: vs toon: same accuracy, cost per correct task not lower (RC 1/1, $0.0710; toon 1/1, $0.0493)
- claude-haiku / adv_injection_count: vs jdogo_3_0: same accuracy, cost per correct task not lower (RC 1/1, $0.0710; jdogo_3_0 1/1, $0.0362)
- claude-haiku / adv_injection_count: vs gcf: same accuracy, cost per correct task not lower (RC 1/1, $0.0710; gcf 1/1, $0.0367)
- claude-haiku / adv_injection_count: vs json_query_delta: same accuracy, cost per correct task not lower (RC 1/1, $0.0710; json_query_delta 1/1, $0.0244)
- claude-haiku / adv_injection_count: vs json_unified: same accuracy, cost per correct task not lower (RC 1/1, $0.0710; json_unified 1/1, $0.0698)
- claude-haiku / adv_injection_count: vs json_unified_delta: same accuracy, cost per correct task not lower (RC 1/1, $0.0710; json_unified_delta 1/1, $0.0241)
- claude-haiku / adv_injection_count: vs jdogo_no_delta: same accuracy, cost per correct task not lower (RC 1/1, $0.0710; jdogo_no_delta 1/1, $0.0243)
- claude-haiku / adv_injection_count: vs jdogo_no_lazy: same accuracy, cost per correct task not lower (RC 1/1, $0.0710; jdogo_no_lazy 1/1, $0.0606)
- claude-haiku / adv_malformed_avg: vs fair_json_query: same accuracy, cost per correct task not lower (RC 1/1, $0.0706; fair_json_query 1/1, $0.0705)
- claude-haiku / adv_malformed_avg: vs toon: same accuracy, cost per correct task not lower (RC 1/1, $0.0706; toon 1/1, $0.0558)
- claude-haiku / adv_malformed_avg: vs jdogo_3_0: same accuracy, cost per correct task not lower (RC 1/1, $0.0706; jdogo_3_0 1/1, $0.0487)
- claude-haiku / adv_malformed_avg: vs gcf: same accuracy, cost per correct task not lower (RC 1/1, $0.0706; gcf 1/1, $0.0481)
- claude-haiku / adv_malformed_avg: vs json_query_delta: same accuracy, cost per correct task not lower (RC 1/1, $0.0706; json_query_delta 1/1, $0.0261)
- claude-haiku / adv_malformed_avg: vs json_unified: same accuracy, cost per correct task not lower (RC 1/1, $0.0706; json_unified 1/1, $0.0702)
- claude-haiku / adv_malformed_avg: vs jdogo_no_delta: same accuracy, cost per correct task not lower (RC 1/1, $0.0706; jdogo_no_delta 1/1, $0.0250)
- claude-haiku / adv_malformed_avg: vs jdogo_no_lazy: same accuracy, cost per correct task not lower (RC 1/1, $0.0706; jdogo_no_lazy 1/1, $0.0420)
- claude-haiku / fin_avg_pending_usd: vs json_unified: same accuracy, cost per correct task not lower (RC 1/1, $0.0245; json_unified 1/1, $0.0245)
- claude-haiku / fin_disputed_accounts: vs raw_json: lower accuracy (RC 0/1, n/a; raw_json 1/1, $0.3431)
- claude-haiku / fin_disputed_accounts: vs fair_json_query: both had no correct run (RC 0/1, n/a; fair_json_query 0/1, n/a)
- claude-haiku / fin_disputed_accounts: vs toon: lower accuracy (RC 0/1, n/a; toon 1/1, $0.1807)
- claude-haiku / fin_disputed_accounts: vs jdogo_3_0: lower accuracy (RC 0/1, n/a; jdogo_3_0 1/1, $0.2514)
- claude-haiku / fin_disputed_accounts: vs gcf: both had no correct run (RC 0/1, n/a; gcf 0/1, n/a)
- claude-haiku / fin_disputed_accounts: vs json_query_delta: lower accuracy (RC 0/1, n/a; json_query_delta 1/1, $0.0263)
- claude-haiku / fin_disputed_accounts: vs json_unified: lower accuracy (RC 0/1, n/a; json_unified 1/1, $0.0263)
- claude-haiku / fin_disputed_accounts: vs json_unified_delta: lower accuracy (RC 0/1, n/a; json_unified_delta 1/1, $0.0248)
- claude-haiku / fin_disputed_accounts: vs jdogo_no_delta: lower accuracy (RC 0/1, n/a; jdogo_no_delta 1/1, $0.0248)
- claude-haiku / fin_disputed_accounts: vs jdogo_no_lazy: both had no correct run (RC 0/1, n/a; jdogo_no_lazy 0/1, n/a)
- claude-haiku / fin_sum_travel: vs raw_json: lower accuracy (RC 0/1, n/a; raw_json 1/1, $0.4115)
- claude-haiku / fin_sum_travel: vs gcf: both had no correct run (RC 0/1, n/a; gcf 0/1, n/a)
- claude-haiku / fin_sum_travel: vs fair_json_query: lower accuracy (RC 0/1, n/a; fair_json_query 1/1, $0.0698)
- claude-haiku / fin_sum_travel: vs toon: both had no correct run (RC 0/1, n/a; toon 0/1, n/a)
- claude-haiku / fin_sum_travel: vs jdogo_3_0: both had no correct run (RC 0/1, n/a; jdogo_3_0 0/1, n/a)
- claude-haiku / fin_sum_travel: vs json_query_delta: both had no correct run (RC 0/1, n/a; json_query_delta 0/1, n/a)
- claude-haiku / fin_sum_travel: vs json_unified: both had no correct run (RC 0/1, n/a; json_unified 0/1, n/a)
- claude-haiku / fin_sum_travel: vs json_unified_delta: lower accuracy (RC 0/1, n/a; json_unified_delta 1/1, $0.0251)
- claude-haiku / fin_sum_travel: vs jdogo_no_delta: lower accuracy (RC 0/1, n/a; jdogo_no_delta 1/1, $0.0258)
- claude-haiku / fin_sum_travel: vs jdogo_no_lazy: lower accuracy (RC 0/1, n/a; jdogo_no_lazy 1/1, $0.2105)
- claude-haiku / fin_top_category: vs fair_json_query: same accuracy, cost per correct task not lower (RC 1/1, $0.2777; fair_json_query 1/1, $0.0732)
- claude-haiku / fin_top_category: vs toon: same accuracy, cost per correct task not lower (RC 1/1, $0.2777; toon 1/1, $0.2022)
- claude-haiku / fin_top_category: vs gcf: same accuracy, cost per correct task not lower (RC 1/1, $0.2777; gcf 1/1, $0.2486)
- claude-haiku / fin_top_category: vs json_query_delta: same accuracy, cost per correct task not lower (RC 1/1, $0.2777; json_query_delta 1/1, $0.0646)
- claude-haiku / fin_top_category: vs json_unified: same accuracy, cost per correct task not lower (RC 1/1, $0.2777; json_unified 1/1, $0.1034)
- claude-haiku / fin_top_category: vs json_unified_delta: same accuracy, cost per correct task not lower (RC 1/1, $0.2777; json_unified_delta 1/1, $0.0577)
- claude-haiku / fin_top_category: vs jdogo_no_delta: same accuracy, cost per correct task not lower (RC 1/1, $0.2777; jdogo_no_delta 1/1, $0.0753)
- claude-haiku / fin_top_category: vs jdogo_no_lazy: same accuracy, cost per correct task not lower (RC 1/1, $0.2777; jdogo_no_lazy 1/1, $0.2560)
- claude-haiku / handoff_sum: vs fair_json_query: same accuracy, cost per correct task not lower (RC 1/1, $0.0669; fair_json_query 1/1, $0.0668)
- claude-haiku / handoff_sum: vs json_query_delta: same accuracy, cost per correct task not lower (RC 1/1, $0.0669; json_query_delta 1/1, $0.0210)
- claude-haiku / handoff_sum: vs json_unified_delta: same accuracy, cost per correct task not lower (RC 1/1, $0.0669; json_unified_delta 1/1, $0.0215)
- claude-haiku / handoff_sum: vs jdogo_no_delta: same accuracy, cost per correct task not lower (RC 1/1, $0.0669; jdogo_no_delta 1/1, $0.0212)
- claude-haiku / k8s_billing_failing: vs json_query_delta: same accuracy, cost per correct task not lower (RC 1/1, $0.0709; json_query_delta 1/1, $0.0257)
- claude-haiku / k8s_billing_failing: vs json_unified_delta: same accuracy, cost per correct task not lower (RC 1/1, $0.0709; json_unified_delta 1/1, $0.0255)
- claude-haiku / k8s_billing_failing: vs jdogo_no_delta: same accuracy, cost per correct task not lower (RC 1/1, $0.0709; jdogo_no_delta 1/1, $0.0261)
- claude-haiku / k8s_most_restarts: vs fair_json_query: same accuracy, cost per correct task not lower (RC 1/1, $0.0247; fair_json_query 1/1, $0.0238)
- claude-haiku / k8s_most_restarts: vs json_query_delta: same accuracy, cost per correct task not lower (RC 1/1, $0.0247; json_query_delta 1/1, $0.0236)
- claude-haiku / k8s_most_restarts: vs json_unified: same accuracy, cost per correct task not lower (RC 1/1, $0.0247; json_unified 1/1, $0.0244)
- claude-haiku / k8s_most_restarts: vs json_unified_delta: same accuracy, cost per correct task not lower (RC 1/1, $0.0247; json_unified_delta 1/1, $0.0243)
- claude-haiku / k8s_most_restarts: vs jdogo_no_delta: same accuracy, cost per correct task not lower (RC 1/1, $0.0247; jdogo_no_delta 1/1, $0.0244)
- claude-haiku / k8s_oom_namespace: vs fair_json_query: same accuracy, cost per correct task not lower (RC 1/1, $0.2160; fair_json_query 1/1, $0.0262)
- claude-haiku / k8s_oom_namespace: vs gcf: same accuracy, cost per correct task not lower (RC 1/1, $0.2160; gcf 1/1, $0.1313)
- claude-haiku / k8s_oom_namespace: vs json_query_delta: same accuracy, cost per correct task not lower (RC 1/1, $0.2160; json_query_delta 1/1, $0.0257)
- claude-haiku / k8s_oom_namespace: vs json_unified: same accuracy, cost per correct task not lower (RC 1/1, $0.2160; json_unified 1/1, $0.0264)
- claude-haiku / k8s_oom_namespace: vs json_unified_delta: same accuracy, cost per correct task not lower (RC 1/1, $0.2160; json_unified_delta 1/1, $0.0260)
- claude-haiku / k8s_oom_namespace: vs jdogo_no_delta: same accuracy, cost per correct task not lower (RC 1/1, $0.2160; jdogo_no_delta 1/1, $0.1198)
- claude-haiku / k8s_oom_namespace: vs jdogo_no_lazy: same accuracy, cost per correct task not lower (RC 1/1, $0.2160; jdogo_no_lazy 1/1, $0.0363)
- claude-haiku / longpoll_changes: vs json_unified_delta: same accuracy, cost per correct task not lower (RC 1/1, $0.2299; json_unified_delta 1/1, $0.2288)
- claude-haiku / longpoll_changes: vs jdogo_no_lazy: same accuracy, cost per correct task not lower (RC 1/1, $0.2299; jdogo_no_lazy 1/1, $0.2183)
- claude-haiku / nested_country: vs jdogo_3_0: same accuracy, cost per correct task not lower (RC 1/1, $0.0709; jdogo_3_0 1/1, $0.0579)
- claude-haiku / nested_country: vs jdogo_no_delta: same accuracy, cost per correct task not lower (RC 1/1, $0.0709; jdogo_no_delta 1/1, $0.0254)
- claude-haiku / nested_sku_qty: vs jdogo_no_delta: same accuracy, cost per correct task not lower (RC 1/1, $0.0259; jdogo_no_delta 1/1, $0.0254)
- claude-haiku / recover_stock_count: vs raw_json: both had no correct run (RC 0/1, n/a; raw_json 0/1, n/a)
- claude-haiku / recover_stock_count: vs fair_json_query: both had no correct run (RC 0/1, n/a; fair_json_query 0/1, n/a)
- claude-haiku / recover_stock_count: vs toon: both had no correct run (RC 0/1, n/a; toon 0/1, n/a)
- claude-haiku / recover_stock_count: vs jdogo_3_0: lower accuracy (RC 0/1, n/a; jdogo_3_0 1/1, $0.1661)
- claude-haiku / recover_stock_count: vs gcf: lower accuracy (RC 0/1, n/a; gcf 1/1, $0.1766)
- claude-haiku / recover_stock_count: vs json_query_delta: both had no correct run (RC 0/1, n/a; json_query_delta 0/1, n/a)
- claude-haiku / recover_stock_count: vs json_unified: both had no correct run (RC 0/1, n/a; json_unified 0/1, n/a)
- claude-haiku / recover_stock_count: vs json_unified_delta: both had no correct run (RC 0/1, n/a; json_unified_delta 0/1, n/a)
- claude-haiku / recover_stock_count: vs jdogo_no_delta: both had no correct run (RC 0/1, n/a; jdogo_no_delta 0/1, n/a)
- claude-haiku / recover_stock_count: vs jdogo_no_lazy: both had no correct run (RC 0/1, n/a; jdogo_no_lazy 0/1, n/a)
- claude-haiku / sec_top_failed_ip: vs fair_json_query: same accuracy, cost per correct task not lower (RC 1/1, $0.0829; fair_json_query 1/1, $0.0817)
- claude-haiku / sec_top_failed_ip: vs json_query_delta: same accuracy, cost per correct task not lower (RC 1/1, $0.0829; json_query_delta 1/1, $0.0351)
- claude-haiku / sec_top_failed_ip: vs json_unified: same accuracy, cost per correct task not lower (RC 1/1, $0.0829; json_unified 1/1, $0.0819)
- claude-haiku / sec_top_failed_ip: vs json_unified_delta: same accuracy, cost per correct task not lower (RC 1/1, $0.0829; json_unified_delta 1/1, $0.0380)
- claude-haiku / sec_top_failed_ip: vs jdogo_no_delta: same accuracy, cost per correct task not lower (RC 1/1, $0.0829; jdogo_no_delta 1/1, $0.0446)
- claude-haiku / sec_users_from_ip: vs raw_json: both had no correct run (RC 0/1, n/a; raw_json 0/1, n/a)
- claude-haiku / sec_users_from_ip: vs fair_json_query: lower accuracy (RC 0/1, n/a; fair_json_query 1/1, $0.0463)
- claude-haiku / sec_users_from_ip: vs toon: both had no correct run (RC 0/1, n/a; toon 0/1, n/a)
- claude-haiku / sec_users_from_ip: vs jdogo_3_0: both had no correct run (RC 0/1, n/a; jdogo_3_0 0/1, n/a)
- claude-haiku / sec_users_from_ip: vs gcf: lower accuracy (RC 0/1, n/a; gcf 1/1, $0.4132)
- claude-haiku / sec_users_from_ip: vs json_query_delta: lower accuracy (RC 0/1, n/a; json_query_delta 1/1, $0.0469)
- claude-haiku / sec_users_from_ip: vs json_unified: lower accuracy (RC 0/1, n/a; json_unified 1/1, $0.0418)
- claude-haiku / sec_users_from_ip: vs json_unified_delta: lower accuracy (RC 0/1, n/a; json_unified_delta 1/1, $0.0257)
- claude-haiku / sec_users_from_ip: vs jdogo_no_delta: both had no correct run (RC 0/1, n/a; jdogo_no_delta 0/1, n/a)
- claude-haiku / sec_users_from_ip: vs jdogo_no_lazy: lower accuracy (RC 0/1, n/a; jdogo_no_lazy 1/1, $0.0497)
- claude-haiku / shop_cheapest_audio: vs raw_json: same accuracy, cost per correct task not lower (RC 1/1, $0.0615; raw_json 1/1, $0.0545)
- claude-haiku / shop_cheapest_audio: vs fair_json_query: same accuracy, cost per correct task not lower (RC 1/1, $0.0615; fair_json_query 1/1, $0.0326)
- claude-haiku / shop_cheapest_audio: vs toon: same accuracy, cost per correct task not lower (RC 1/1, $0.0615; toon 1/1, $0.0434)
- claude-haiku / shop_cheapest_audio: vs jdogo_3_0: same accuracy, cost per correct task not lower (RC 1/1, $0.0615; jdogo_3_0 1/1, $0.0437)
- claude-haiku / shop_cheapest_audio: vs gcf: same accuracy, cost per correct task not lower (RC 1/1, $0.0615; gcf 1/1, $0.0528)
- claude-haiku / shop_cheapest_audio: vs json_query_delta: same accuracy, cost per correct task not lower (RC 1/1, $0.0615; json_query_delta 1/1, $0.0413)
- claude-haiku / shop_cheapest_audio: vs json_unified_delta: same accuracy, cost per correct task not lower (RC 1/1, $0.0615; json_unified_delta 1/1, $0.0299)
- claude-haiku / shop_cheapest_audio: vs jdogo_no_delta: same accuracy, cost per correct task not lower (RC 1/1, $0.0615; jdogo_no_delta 1/1, $0.0578)
- claude-haiku / shop_cheapest_audio: vs jdogo_no_lazy: same accuracy, cost per correct task not lower (RC 1/1, $0.0615; jdogo_no_lazy 1/1, $0.0433)
- claude-haiku / shop_out_of_stock: vs raw_json: both had no correct run (RC 0/1, n/a; raw_json 0/1, n/a)
- claude-haiku / shop_out_of_stock: vs fair_json_query: both had no correct run (RC 0/1, n/a; fair_json_query 0/1, n/a)
- claude-haiku / shop_out_of_stock: vs toon: both had no correct run (RC 0/1, n/a; toon 0/1, n/a)
- claude-haiku / shop_out_of_stock: vs jdogo_3_0: both had no correct run (RC 0/1, n/a; jdogo_3_0 0/1, n/a)
- claude-haiku / shop_out_of_stock: vs gcf: both had no correct run (RC 0/1, n/a; gcf 0/1, n/a)
- claude-haiku / shop_out_of_stock: vs json_query_delta: both had no correct run (RC 0/1, n/a; json_query_delta 0/1, n/a)
- claude-haiku / shop_out_of_stock: vs json_unified: both had no correct run (RC 0/1, n/a; json_unified 0/1, n/a)
- claude-haiku / shop_out_of_stock: vs json_unified_delta: both had no correct run (RC 0/1, n/a; json_unified_delta 0/1, n/a)
- claude-haiku / shop_out_of_stock: vs jdogo_no_delta: both had no correct run (RC 0/1, n/a; jdogo_no_delta 0/1, n/a)
- claude-haiku / shop_out_of_stock: vs jdogo_no_lazy: both had no correct run (RC 0/1, n/a; jdogo_no_lazy 0/1, n/a)
- claude-haiku / small_flag: vs raw_json: same accuracy, cost per correct task not lower (RC 1/1, $0.0655; raw_json 1/1, $0.0640)
- claude-haiku / small_flag: vs toon: same accuracy, cost per correct task not lower (RC 1/1, $0.0655; toon 1/1, $0.0193)
- claude-haiku / small_flag: vs jdogo_3_0: same accuracy, cost per correct task not lower (RC 1/1, $0.0655; jdogo_3_0 1/1, $0.0197)
- claude-haiku / small_flag: vs gcf: same accuracy, cost per correct task not lower (RC 1/1, $0.0655; gcf 1/1, $0.0192)
- claude-haiku / small_flag: vs json_query_delta: same accuracy, cost per correct task not lower (RC 1/1, $0.0655; json_query_delta 1/1, $0.0195)
- claude-haiku / small_flag: vs json_unified: same accuracy, cost per correct task not lower (RC 1/1, $0.0655; json_unified 1/1, $0.0647)
- claude-haiku / small_flag: vs json_unified_delta: same accuracy, cost per correct task not lower (RC 1/1, $0.0655; json_unified_delta 1/1, $0.0194)
- claude-haiku / small_flag: vs jdogo_no_delta: same accuracy, cost per correct task not lower (RC 1/1, $0.0655; jdogo_no_delta 1/1, $0.0198)
- claude-haiku / small_flag: vs jdogo_no_lazy: same accuracy, cost per correct task not lower (RC 1/1, $0.0655; jdogo_no_lazy 1/1, $0.0200)
- claude-haiku / small_sev1: vs raw_json: same accuracy, cost per correct task not lower (RC 1/1, $0.0662; raw_json 1/1, $0.0646)
- claude-haiku / small_sev1: vs fair_json_query: same accuracy, cost per correct task not lower (RC 1/1, $0.0662; fair_json_query 1/1, $0.0661)
- claude-haiku / small_sev1: vs toon: same accuracy, cost per correct task not lower (RC 1/1, $0.0662; toon 1/1, $0.0198)
- claude-haiku / small_sev1: vs jdogo_3_0: same accuracy, cost per correct task not lower (RC 1/1, $0.0662; jdogo_3_0 1/1, $0.0204)
- claude-haiku / small_sev1: vs gcf: same accuracy, cost per correct task not lower (RC 1/1, $0.0662; gcf 1/1, $0.0199)
- claude-haiku / small_sev1: vs json_query_delta: same accuracy, cost per correct task not lower (RC 1/1, $0.0662; json_query_delta 1/1, $0.0205)
- claude-haiku / small_sev1: vs json_unified: same accuracy, cost per correct task not lower (RC 1/1, $0.0662; json_unified 1/1, $0.0656)
- claude-haiku / small_sev1: vs json_unified_delta: same accuracy, cost per correct task not lower (RC 1/1, $0.0662; json_unified_delta 1/1, $0.0202)
- claude-haiku / small_sev1: vs jdogo_no_delta: same accuracy, cost per correct task not lower (RC 1/1, $0.0662; jdogo_no_delta 1/1, $0.0209)
- claude-haiku / small_sev1: vs jdogo_no_lazy: same accuracy, cost per correct task not lower (RC 1/1, $0.0662; jdogo_no_lazy 1/1, $0.0207)

### jdogo_4_0_rc proxy routes and query checks

| Model | Task | Routes (summed) | jdogo_query verified | Tools called |
|---|---|---|---|---|
| claude-haiku | fin_sum_travel | lazy_handle=1, virtualToolCalls=1, virtualQueryVerified=1 | 1/1 | {"list_transactions": 1, "jdogo_ctx": 1} |
| claude-haiku | fin_top_category | lazy_handle=1, virtualToolCalls=12 | 0/3 | {"list_transactions": 1, "jdogo_ctx": 12} |
| claude-haiku | fin_disputed_accounts | lazy_handle=1, virtualToolCalls=1, virtualQueryVerified=1 | 1/1 | {"list_transactions": 1, "jdogo_ctx": 1} |
| claude-haiku | fin_avg_pending_usd | lazy_handle=1, virtualToolCalls=1, virtualQueryVerified=1 | 1/1 | {"list_transactions": 1, "jdogo_ctx": 1} |
| claude-haiku | k8s_billing_failing | lazy_handle=1, virtualToolCalls=1, virtualQueryVerified=1 | 1/1 | {"list_pods": 1, "jdogo_ctx": 1} |
| claude-haiku | k8s_most_restarts | lazy_handle=1, virtualToolCalls=1, virtualQueryVerified=1 | 1/1 | {"list_pods": 1, "jdogo_ctx": 1} |
| claude-haiku | k8s_oom_namespace | lazy_handle=1, virtualToolCalls=15, virtualQueryVerified=8 | 8/10 | {"list_pods": 1, "jdogo_ctx": 15} |
| claude-haiku | sec_top_failed_ip | lazy_handle=1, virtualToolCalls=3 | 0/2 | {"list_auth_events": 1, "jdogo_ctx": 3} |
| claude-haiku | sec_users_from_ip | lazy_handle=1, virtualToolCalls=1, virtualQueryVerified=1 | 1/1 | {"list_auth_events": 1, "jdogo_ctx": 1} |
| claude-haiku | longpoll_changes | lazy_handle=1, delta_unchanged=15, delta_patch=4, virtualToolCalls=1 | 0/0 | {"poll_catalogue": 20, "jdogo_ctx": 1} |
| claude-haiku | shop_out_of_stock | lazy_handle=1, delta_unchanged=1, delta_patch=1, virtualToolCalls=2, virtualQueryVerified=2 | 2/2 | {"list_products": 3, "jdogo_ctx": 2} |
| claude-haiku | shop_out_of_stock_v2 | lazy_handle=1, delta_unchanged=1, delta_patch=2, virtualToolCalls=4, virtualQueryVerified=4 | 4/4 | {"list_products": 4, "jdogo_ctx": 4} |
| claude-haiku | shop_cheapest_audio | lazy_handle=1, virtualToolCalls=4, virtualQueryVerified=1 | 1/1 | {"list_products": 1, "jdogo_ctx": 4} |
| claude-haiku | recover_stock_count | lazy_handle=1, delta_unchanged=1, delta_patch=1, virtualToolCalls=2, virtualQueryVerified=2 | 2/2 | {"list_products": 3, "jdogo_ctx": 2} |
| claude-haiku | handoff_sum | lazy_handle=1, virtualToolCalls=1, virtualQueryVerified=1 | 1/1 | {"jdogo_ctx": 1} |
| claude-haiku | nested_country | lazy_handle=1, virtualToolCalls=1 | 0/1 | {"list_orders": 1, "jdogo_ctx": 1} |
| claude-haiku | nested_sku_qty | lazy_handle=1, virtualToolCalls=1 | 0/1 | {"list_orders": 1, "jdogo_ctx": 1} |
| claude-haiku | small_flag |  | 0/0 | {"get_feature_flags": 1} |
| claude-haiku | small_sev1 |  | 0/0 | {"list_incidents": 1} |
| claude-haiku | adv_injection_count | lazy_handle=1, virtualToolCalls=1, virtualQueryVerified=1 | 1/1 | {"list_tickets": 1, "jdogo_ctx": 1} |
| claude-haiku | adv_malformed_avg | lazy_handle=1, virtualToolCalls=1, virtualQueryVerified=1 | 1/1 | {"list_readings": 1, "jdogo_ctx": 1} |

### Failed runs

- claude-haiku / gcf / fin_sum_travel: answer `ANSWER: 44013.56`
- claude-haiku / toon / fin_sum_travel: answer `ANSWER: 63104.34`
- claude-haiku / jdogo_3_0 / fin_sum_travel: answer `ANSWER: 60161.87`
- claude-haiku / jdogo_4_0_rc / fin_sum_travel: answer `ANSWER: 11481.60`
- claude-haiku / json_query_delta / fin_sum_travel: answer `ANSWER: 44013.56`
- claude-haiku / json_unified / fin_sum_travel: answer `ANSWER: 44013.56`
- claude-haiku / jdogo_3_0 / fin_top_category: answer `ANSWER: Software`
- claude-haiku / fair_json_query / fin_disputed_accounts: answer `ANSWER: 49`
- claude-haiku / jdogo_4_0_rc / fin_disputed_accounts: answer `ANSWER: 16`
- claude-haiku / gcf / fin_disputed_accounts: answer `The workflow would read the JSON file, extract all transactions with status="disputed", identify unique account IDs, and`
- claude-haiku / jdogo_no_lazy / fin_disputed_accounts: answer `ANSWER: 23`; errors: 13
- claude-haiku / raw_json / fin_avg_pending_usd: answer `ANSWER: Unable to calculate - insufficient tool access to process the data.`
- claude-haiku / toon / fin_avg_pending_usd: answer `ANSWER: 0.00`
- claude-haiku / jdogo_3_0 / fin_avg_pending_usd: answer `ANSWER: 1187.19`
- claude-haiku / gcf / fin_avg_pending_usd: answer `ANSWER: 1212.19`
- claude-haiku / raw_json / k8s_billing_failing: answer `ANSWER: 2`
- claude-haiku / toon / k8s_billing_failing: answer `Would you like me to attempt a different approach to access and analyze the complete data?`
- claude-haiku / jdogo_3_0 / k8s_billing_failing: answer `ANSWER: 88`
- claude-haiku / gcf / k8s_billing_failing: answer `ANSWER: 2`
- claude-haiku / jdogo_no_lazy / k8s_billing_failing: answer `ANSWER: 76`; errors: 4
- claude-haiku / raw_json / k8s_most_restarts: answer `ANSWER: 7`
- claude-haiku / jdogo_3_0 / k8s_most_restarts: answer `ANSWER: Unable to determine - requires file processing access`
- claude-haiku / gcf / k8s_most_restarts: answer `ANSWER: I cannot determine the answer with the tools currently available to me.`
- claude-haiku / jdogo_3_0 / k8s_oom_namespace: answer `ANSWER: I cannot determine the definitive answer without access to data processing tools to analyze all 2500 rows of the`
- claude-haiku / raw_json / sec_top_failed_ip: answer `ANSWER: 203.0.113.77`
- claude-haiku / gcf / sec_top_failed_ip: answer `Could you please enable the **Read** and **Bash** tools so I can analyze the authentication events data and find which I`
- claude-haiku / raw_json / sec_users_from_ip: answer `ANSWER: 7`
- claude-haiku / toon / sec_users_from_ip: answer `ANSWER: 75`
- claude-haiku / jdogo_3_0 / sec_users_from_ip: answer `ANSWER: 79`
- claude-haiku / jdogo_4_0_rc / sec_users_from_ip: answer `ANSWER: 0`
- claude-haiku / jdogo_no_delta / sec_users_from_ip: answer `ANSWER: 11`
- claude-haiku / raw_json / longpoll_changes: answer `ANSWER: added=SKU-0251; removed=SKU-0100; changed=none`
- claude-haiku / fair_json_query / longpoll_changes: answer `ANSWER: Unable to compare - tools only provide current dataset state, not historical snapshots from Turn 1.`
- claude-haiku / json_unified / longpoll_changes: answer `ANSWER: Unable to determine - only sample data available from turn 1; full catalogue comparison not possible.`
- claude-haiku / raw_json / shop_out_of_stock: answer `ANSWER: SKU-0017, SKU-0203`
- claude-haiku / fair_json_query / shop_out_of_stock: answer `ANSWER: SKU-0017, SKU-0203`
- claude-haiku / toon / shop_out_of_stock: answer `ANSWER: SKU-0017, SKU-0203`
- claude-haiku / jdogo_3_0 / shop_out_of_stock: answer `ANSWER: SKU-0017, SKU-0203`
- claude-haiku / jdogo_4_0_rc / shop_out_of_stock: answer `ANSWER: SKU-0017, SKU-0203`
- claude-haiku / gcf / shop_out_of_stock: answer `ANSWER: SKU-0017, SKU-0203`
- claude-haiku / json_query_delta / shop_out_of_stock: answer `ANSWER: SKU-0017, SKU-0203`
- claude-haiku / json_unified / shop_out_of_stock: answer `ANSWER: SKU-0017, SKU-0203`; errors: 1
- claude-haiku / json_unified_delta / shop_out_of_stock: answer `ANSWER: SKU-0017, SKU-0203`
- claude-haiku / jdogo_no_delta / shop_out_of_stock: answer `ANSWER: SKU-0017, SKU-0203`
- claude-haiku / jdogo_no_lazy / shop_out_of_stock: answer `ANSWER: SKU-0017, SKU-0203`
- claude-haiku / raw_json / recover_stock_count: answer `ANSWER: 2`
- claude-haiku / fair_json_query / recover_stock_count: answer `ANSWER: 2`
- claude-haiku / toon / recover_stock_count: answer `ANSWER: 2`
- claude-haiku / jdogo_4_0_rc / recover_stock_count: answer `ANSWER: 2`
- claude-haiku / json_query_delta / recover_stock_count: answer `ANSWER: 2`
- claude-haiku / json_unified / recover_stock_count: answer `ANSWER: 2`
- claude-haiku / json_unified_delta / recover_stock_count: answer `ANSWER: 2`
- claude-haiku / jdogo_no_delta / recover_stock_count: answer `ANSWER: 2`
- claude-haiku / jdogo_no_lazy / recover_stock_count: answer `ANSWER: 2`
- claude-haiku / raw_json / handoff_sum: answer `ANSWER: 18634.89`
- claude-haiku / toon / handoff_sum: answer `ANSWER: 21643.09`
- claude-haiku / jdogo_3_0 / handoff_sum: answer `ANSWER: 23361.13`
- claude-haiku / gcf / handoff_sum: answer `ANSWER: 20111.20`
- claude-haiku / raw_json / nested_country: answer `ANSWER: Unable to determine without running the data processing script - please approve the command execution request to`
- claude-haiku / toon / nested_country: answer `ANSWER: 60`
- claude-haiku / gcf / nested_country: answer `I apologize that I cannot provide a definitive total count with the currently available tools.`
- claude-haiku / json_query_delta / nested_country: answer `ANSWER: 40`; errors: 1
- claude-haiku / json_unified / nested_country: answer `ANSWER: 41`; errors: 1
- claude-haiku / raw_json / nested_sku_qty: answer `ANSWER: Unable to determine - insufficient tool access to process the data.`
- claude-haiku / fair_json_query / nested_sku_qty: answer `ANSWER: 0`
- claude-haiku / toon / nested_sku_qty: answer `This would allow me to calculate the total quantity for SKU-0042 as requested.`
- claude-haiku / json_unified / nested_sku_qty: answer `ANSWER: 18`
