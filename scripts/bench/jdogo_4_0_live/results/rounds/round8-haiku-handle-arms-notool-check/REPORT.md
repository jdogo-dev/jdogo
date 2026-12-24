# JDogo adaptive MCP proxy: live agent benchmark

Built 2026-12-09 10:26 from `results/raw_runs.jsonl` (147 runs). Every figure below is computed from that file by `report.py`.

Agents are the local CLIs on the user's own accounts (Claude Code, Codex, Gemini CLI), each answering through one MCP server. Multi-turn tasks resume the same CLI session, so earlier turns are re-sent and billed. One MCP stack per run stays alive across the CLI's invocations, as in an interactive session.

**Cost source per model:** claude-haiku: reported by the CLI

Input tokens include each CLI's own system prompt and tool definitions, re-sent every agent turn; they are large and the same in every arm. Tool-output tokens are what the MCP layer sent, counted with o200k_base (an estimate for Claude and Gemini).

### All runs

| Group | Arm | Runs | Correct | Input tokens | Output tokens | Tool-output tokens (o200k) | Cost USD | Avg agent turns | Avg tool calls | Avg latency s | Cost per correct task | vs raw_json | vs fair_json_query |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| all | fair_json_query | 21 | 17 (81%) | 4,978,882 | 40,579 | 48,205 | $1.1344 | 7.2 | 4.8 | 27 | $0.0667 | n/a | — |
| all | jdogo_4_0_rc | 21 | 18 (86%) | 5,334,078 | 26,617 | 75,512 | $1.5976 | 7.6 | 5.1 | 25 | $0.0888 | n/a | +33.0% |
| all | json_query_delta | 21 | 17 (81%) | 4,648,926 | 32,274 | 70,780 | $1.6625 | 7.1 | 4.6 | 25 | $0.0978 | n/a | +46.6% |
| all | json_unified | 21 | 16 (76%) | 5,581,871 | 42,914 | 38,300 | $1.2206 | 8.1 | 5.6 | 709 | $0.0763 | n/a | +14.3% |
| all | json_unified_delta | 21 | 16 (76%) | 4,735,492 | 37,903 | 31,018 | $1.5673 | 7.2 | 4.8 | 26 | $0.0980 | n/a | +46.8% |
| all | jdogo_no_delta | 21 | 19 (90%) | 4,823,536 | 21,172 | 60,262 | $0.9670 | 7.0 | 4.6 | 23 | $0.0509 | n/a | -23.7% |
| all | jdogo_no_lazy | 21 | 13 (62%) | 6,981,730 | 122,723 | 1,398,153 | $3.2331 | 9.7 | 5.2 | 60 | $0.2487 | n/a | +272.7% |

### By model

| Group | Arm | Runs | Correct | Input tokens | Output tokens | Tool-output tokens (o200k) | Cost USD | Avg agent turns | Avg tool calls | Avg latency s | Cost per correct task | vs raw_json | vs fair_json_query |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| claude-haiku | fair_json_query | 21 | 17 (81%) | 4,978,882 | 40,579 | 48,205 | $1.1344 | 7.2 | 4.8 | 27 | $0.0667 | n/a | — |
| claude-haiku | jdogo_4_0_rc | 21 | 18 (86%) | 5,334,078 | 26,617 | 75,512 | $1.5976 | 7.6 | 5.1 | 25 | $0.0888 | n/a | +33.0% |
| claude-haiku | json_query_delta | 21 | 17 (81%) | 4,648,926 | 32,274 | 70,780 | $1.6625 | 7.1 | 4.6 | 25 | $0.0978 | n/a | +46.6% |
| claude-haiku | json_unified | 21 | 16 (76%) | 5,581,871 | 42,914 | 38,300 | $1.2206 | 8.1 | 5.6 | 709 | $0.0763 | n/a | +14.3% |
| claude-haiku | json_unified_delta | 21 | 16 (76%) | 4,735,492 | 37,903 | 31,018 | $1.5673 | 7.2 | 4.8 | 26 | $0.0980 | n/a | +46.8% |
| claude-haiku | jdogo_no_delta | 21 | 19 (90%) | 4,823,536 | 21,172 | 60,262 | $0.9670 | 7.0 | 4.6 | 23 | $0.0509 | n/a | -23.7% |
| claude-haiku | jdogo_no_lazy | 21 | 13 (62%) | 6,981,730 | 122,723 | 1,398,153 | $3.2331 | 9.7 | 5.2 | 60 | $0.2487 | n/a | +272.7% |

### By workload and task

| Group | Arm | Runs | Correct | Input tokens | Output tokens | Tool-output tokens (o200k) | Cost USD | Avg agent turns | Avg tool calls | Avg latency s | Cost per correct task | vs raw_json | vs fair_json_query |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| h_auth / sec_top_failed_ip | fair_json_query | 1 | 1 (100%) | 157,205 | 1,138 | 1,259 | $0.0377 | 5.0 | 4.0 | 17 | $0.0377 | n/a | — |
| h_auth / sec_top_failed_ip | jdogo_4_0_rc | 1 | 1 (100%) | 123,170 | 629 | 407 | $0.0750 | 4.0 | 3.0 | 15 | $0.0750 | n/a | +99.1% |
| h_auth / sec_top_failed_ip | json_query_delta | 1 | 1 (100%) | 188,878 | 1,226 | 1,259 | $0.0875 | 6.0 | 4.0 | 18 | $0.0875 | n/a | +132.4% |
| h_auth / sec_top_failed_ip | json_unified | 1 | 1 (100%) | 153,397 | 938 | 281 | $0.0339 | 5.0 | 4.0 | 14 | $0.0339 | n/a | -9.9% |
| h_auth / sec_top_failed_ip | json_unified_delta | 1 | 1 (100%) | 217,931 | 1,506 | 636 | $0.1024 | 7.0 | 5.0 | 22 | $0.1024 | n/a | +171.9% |
| h_auth / sec_top_failed_ip | jdogo_no_delta | 1 | 1 (100%) | 123,178 | 732 | 415 | $0.0302 | 4.0 | 3.0 | 15 | $0.0302 | n/a | -19.9% |
| h_auth / sec_top_failed_ip | jdogo_no_lazy | 1 | 0 (0%) | 159,689 | 4,295 | 66,106 | $0.1033 | 5.0 | 1.0 | 50 | no correct run | n/a | n/a |
| h_auth / sec_users_from_ip | fair_json_query | 1 | 1 (100%) | 187,091 | 1,416 | 277 | $0.0407 | 6.0 | 5.0 | 19 | $0.0407 | n/a | — |
| h_auth / sec_users_from_ip | jdogo_4_0_rc | 1 | 0 (0%) | 123,595 | 789 | 403 | $0.0306 | 4.0 | 3.0 | 14 | no correct run | n/a | n/a |
| h_auth / sec_users_from_ip | json_query_delta | 1 | 1 (100%) | 230,381 | 1,480 | 5,502 | $0.0559 | 7.0 | 6.0 | 20 | $0.0559 | n/a | +37.1% |
| h_auth / sec_users_from_ip | json_unified | 1 | 1 (100%) | 155,462 | 948 | 1,236 | $0.0361 | 5.0 | 4.0 | 15 | $0.0361 | n/a | -11.3% |
| h_auth / sec_users_from_ip | json_unified_delta | 1 | 0 (0%) | 155,564 | 1,292 | 736 | $0.0375 | 5.0 | 4.0 | 17 | no correct run | n/a | n/a |
| h_auth / sec_users_from_ip | jdogo_no_delta | 1 | 1 (100%) | 123,187 | 707 | 401 | $0.0300 | 4.0 | 3.0 | 14 | $0.0300 | n/a | -26.4% |
| h_auth / sec_users_from_ip | jdogo_no_lazy | 1 | 0 (0%) | 846,669 | 10,404 | 198,893 | $0.3077 | 16.0 | 11.0 | 107 | no correct run | n/a | n/a |
| h_fin / fin_avg_pending_usd | fair_json_query | 1 | 1 (100%) | 92,287 | 778 | 207 | $0.0265 | 3.0 | 2.0 | 13 | $0.0265 | n/a | — |
| h_fin / fin_avg_pending_usd | jdogo_4_0_rc | 1 | 1 (100%) | 91,941 | 504 | 320 | $0.0253 | 3.0 | 2.0 | 13 | $0.0253 | n/a | -4.7% |
| h_fin / fin_avg_pending_usd | json_query_delta | 1 | 1 (100%) | 91,836 | 568 | 207 | $0.0249 | 3.0 | 2.0 | 12 | $0.0249 | n/a | -5.8% |
| h_fin / fin_avg_pending_usd | json_unified | 1 | 1 (100%) | 91,281 | 599 | 207 | $0.0251 | 3.0 | 2.0 | 11 | $0.0251 | n/a | -5.2% |
| h_fin / fin_avg_pending_usd | json_unified_delta | 1 | 1 (100%) | 91,458 | 722 | 207 | $0.0260 | 3.0 | 2.0 | 12 | $0.0260 | n/a | -1.9% |
| h_fin / fin_avg_pending_usd | jdogo_no_delta | 1 | 1 (100%) | 91,801 | 474 | 323 | $0.0249 | 3.0 | 2.0 | 13 | $0.0249 | n/a | -5.8% |
| h_fin / fin_avg_pending_usd | jdogo_no_lazy | 1 | 0 (0%) | 199,665 | 6,546 | 88,960 | $0.0800 | 6.0 | 2.0 | 76 | no correct run | n/a | n/a |
| h_fin / fin_disputed_accounts | fair_json_query | 1 | 1 (100%) | 91,884 | 589 | 203 | $0.0251 | 3.0 | 2.0 | 13 | $0.0251 | n/a | — |
| h_fin / fin_disputed_accounts | jdogo_4_0_rc | 1 | 1 (100%) | 123,023 | 974 | 313 | $0.1338 | 4.0 | 2.0 | 21 | $0.1338 | n/a | +434.0% |
| h_fin / fin_disputed_accounts | json_query_delta | 1 | 1 (100%) | 122,597 | 865 | 203 | $0.0875 | 4.0 | 2.0 | 17 | $0.0875 | n/a | +249.3% |
| h_fin / fin_disputed_accounts | json_unified | 1 | 1 (100%) | 153,308 | 1,073 | 203 | $0.0463 | 5.0 | 2.0 | 19 | $0.0463 | n/a | +85.0% |
| h_fin / fin_disputed_accounts | json_unified_delta | 1 | 1 (100%) | 122,726 | 1,038 | 203 | $0.0884 | 4.0 | 2.0 | 18 | $0.0884 | n/a | +253.0% |
| h_fin / fin_disputed_accounts | jdogo_no_delta | 1 | 1 (100%) | 91,801 | 445 | 316 | $0.0248 | 3.0 | 2.0 | 13 | $0.0248 | n/a | -1.1% |
| h_fin / fin_disputed_accounts | jdogo_no_lazy | 1 | 1 (100%) | 462,661 | 10,155 | 134,306 | $0.2241 | 27.0 | 20.0 | 86 | $0.2241 | n/a | +794.5% |
| h_fin / fin_sum_travel | fair_json_query | 1 | 1 (100%) | 299,964 | 3,786 | 5,521 | $0.0901 | 9.0 | 7.0 | 40 | $0.0901 | n/a | — |
| h_fin / fin_sum_travel | jdogo_4_0_rc | 1 | 0 (0%) | 29,793 | 606 | 0 | $0.0175 | 1.0 | 0.0 | 13 | no correct run | n/a | n/a |
| h_fin / fin_sum_travel | json_query_delta | 1 | 0 (0%) | 201,661 | 3,931 | 11,948 | $0.1356 | 6.0 | 4.0 | 36 | no correct run | n/a | n/a |
| h_fin / fin_sum_travel | json_unified | 1 | 1 (100%) | 479,480 | 4,546 | 2,716 | $0.1081 | 14.0 | 12.0 | 47 | $0.1081 | n/a | +20.1% |
| h_fin / fin_sum_travel | json_unified_delta | 1 | 1 (100%) | 253,235 | 2,369 | 656 | $0.0545 | 8.0 | 7.0 | 26 | $0.0545 | n/a | -39.5% |
| h_fin / fin_sum_travel | jdogo_no_delta | 1 | 1 (100%) | 91,952 | 572 | 346 | $0.0257 | 3.0 | 2.0 | 13 | $0.0257 | n/a | -71.5% |
| h_fin / fin_sum_travel | jdogo_no_lazy | 1 | 1 (100%) | 748,580 | 14,044 | 134,153 | $0.3144 | 25.0 | 17.0 | 134 | $0.3144 | n/a | +249.1% |
| h_fin / fin_top_category | fair_json_query | 1 | 1 (100%) | 336,161 | 3,390 | 2,806 | $0.0740 | 10.0 | 9.0 | 36 | $0.0740 | n/a | — |
| h_fin / fin_top_category | jdogo_4_0_rc | 1 | 1 (100%) | 731,219 | 4,614 | 33,632 | $0.1391 | 19.0 | 18.0 | 52 | $0.1391 | n/a | +87.9% |
| h_fin / fin_top_category | json_query_delta | 1 | 1 (100%) | 92,103 | 863 | 310 | $0.0268 | 3.0 | 2.0 | 13 | $0.0268 | n/a | -63.8% |
| h_fin / fin_top_category | json_unified | 1 | 1 (100%) | 291,984 | 2,237 | 2,897 | $0.0617 | 9.0 | 8.0 | 14302 | $0.0617 | n/a | -16.6% |
| h_fin / fin_top_category | json_unified_delta | 1 | 1 (100%) | 123,760 | 1,652 | 325 | $0.0354 | 4.0 | 3.0 | 19 | $0.0354 | n/a | -52.1% |
| h_fin / fin_top_category | jdogo_no_delta | 1 | 1 (100%) | 184,884 | 1,059 | 15,391 | $0.0671 | 5.0 | 4.0 | 19 | $0.0671 | n/a | -9.3% |
| h_fin / fin_top_category | jdogo_no_lazy | 1 | 0 (0%) | 262,594 | 5,834 | 44,480 | $0.1245 | 8.0 | 1.0 | 68 | no correct run | n/a | n/a |
| h_flags / small_flag | fair_json_query | 1 | 1 (100%) | 60,841 | 377 | 123 | $0.0204 | 2.0 | 1.0 | 8 | $0.0204 | n/a | — |
| h_flags / small_flag | jdogo_4_0_rc | 1 | 1 (100%) | 60,790 | 239 | 123 | $0.0653 | 2.0 | 1.0 | 7 | $0.0653 | n/a | +221.0% |
| h_flags / small_flag | json_query_delta | 1 | 1 (100%) | 60,789 | 331 | 123 | $0.0659 | 2.0 | 1.0 | 7 | $0.0659 | n/a | +223.7% |
| h_flags / small_flag | json_unified | 1 | 1 (100%) | 60,296 | 243 | 123 | $0.0194 | 2.0 | 1.0 | 7 | $0.0194 | n/a | -4.8% |
| h_flags / small_flag | json_unified_delta | 1 | 1 (100%) | 60,315 | 286 | 123 | $0.0651 | 2.0 | 1.0 | 7 | $0.0651 | n/a | +219.8% |
| h_flags / small_flag | jdogo_no_delta | 1 | 1 (100%) | 60,700 | 239 | 123 | $0.0198 | 2.0 | 1.0 | 6 | $0.0198 | n/a | -2.6% |
| h_flags / small_flag | jdogo_no_lazy | 1 | 1 (100%) | 59,864 | 191 | 123 | $0.0641 | 2.0 | 1.0 | 6 | $0.0641 | n/a | +214.8% |
| h_incidents / small_sev1 | fair_json_query | 1 | 1 (100%) | 60,755 | 384 | 183 | $0.0202 | 2.0 | 1.0 | 7 | $0.0202 | n/a | — |
| h_incidents / small_sev1 | jdogo_4_0_rc | 1 | 1 (100%) | 60,809 | 343 | 183 | $0.0659 | 2.0 | 1.0 | 7 | $0.0659 | n/a | +225.6% |
| h_incidents / small_sev1 | json_query_delta | 1 | 1 (100%) | 60,896 | 538 | 183 | $0.0671 | 2.0 | 1.0 | 9 | $0.0671 | n/a | +231.7% |
| h_incidents / small_sev1 | json_unified | 1 | 1 (100%) | 60,348 | 447 | 183 | $0.0205 | 2.0 | 1.0 | 8 | $0.0205 | n/a | +1.4% |
| h_incidents / small_sev1 | json_unified_delta | 1 | 1 (100%) | 60,368 | 450 | 183 | $0.0660 | 2.0 | 1.0 | 8 | $0.0660 | n/a | +226.2% |
| h_incidents / small_sev1 | jdogo_no_delta | 1 | 1 (100%) | 60,751 | 394 | 183 | $0.0207 | 2.0 | 1.0 | 8 | $0.0207 | n/a | +2.4% |
| h_incidents / small_sev1 | jdogo_no_lazy | 1 | 1 (100%) | 59,971 | 389 | 183 | $0.0653 | 2.0 | 1.0 | 7 | $0.0653 | n/a | +222.5% |
| h_longpoll / longpoll_changes | fair_json_query | 1 | 0 (0%) | 1,518,737 | 4,955 | 4,912 | $0.2114 | 44.0 | 23.0 | 137 | no correct run | n/a | — |
| h_longpoll / longpoll_changes | jdogo_4_0_rc | 1 | 1 (100%) | 1,406,887 | 4,059 | 1,002 | $0.2318 | 42.0 | 21.0 | 130 | $0.2318 | n/a | n/a |
| h_longpoll / longpoll_changes | json_query_delta | 1 | 1 (100%) | 1,442,906 | 5,214 | 4,825 | $0.2538 | 49.0 | 28.0 | 137 | $0.2538 | n/a | n/a |
| h_longpoll / longpoll_changes | json_unified | 1 | 0 (0%) | 1,519,397 | 7,558 | 4,645 | $0.2281 | 45.0 | 24.0 | 161 | no correct run | n/a | n/a |
| h_longpoll / longpoll_changes | json_unified_delta | 1 | 0 (0%) | 1,445,728 | 5,158 | 4,085 | $0.2509 | 47.0 | 26.0 | 134 | no correct run | n/a | n/a |
| h_longpoll / longpoll_changes | jdogo_no_delta | 1 | 1 (100%) | 1,435,519 | 3,172 | 2,827 | $0.1872 | 42.0 | 21.0 | 122 | $0.1872 | n/a | n/a |
| h_longpoll / longpoll_changes | jdogo_no_lazy | 1 | 1 (100%) | 1,614,732 | 4,708 | 6,088 | $0.2659 | 42.0 | 21.0 | 137 | $0.2659 | n/a | n/a |
| h_nested / nested_country | fair_json_query | 1 | 0 (0%) | 227,563 | 10,484 | 4,989 | $0.1022 | 7.0 | 6.0 | 64 | no correct run | n/a | — |
| h_nested / nested_country | jdogo_4_0_rc | 1 | 1 (100%) | 91,875 | 496 | 346 | $0.0706 | 3.0 | 2.0 | 10 | $0.0706 | n/a | n/a |
| h_nested / nested_country | json_query_delta | 1 | 0 (0%) | 213,163 | 4,094 | 18,132 | $0.1434 | 6.0 | 5.0 | 35 | no correct run | n/a | n/a |
| h_nested / nested_country | json_unified | 1 | 0 (0%) | 191,201 | 6,270 | 4,628 | $0.0754 | 6.0 | 5.0 | 39 | no correct run | n/a | n/a |
| h_nested / nested_country | json_unified_delta | 1 | 0 (0%) | 289,395 | 11,024 | 4,968 | $0.1563 | 9.0 | 8.0 | 66 | no correct run | n/a | n/a |
| h_nested / nested_country | jdogo_no_delta | 1 | 1 (100%) | 91,826 | 464 | 346 | $0.0250 | 3.0 | 2.0 | 10 | $0.0250 | n/a | n/a |
| h_nested / nested_country | jdogo_no_lazy | 1 | 1 (100%) | 74,760 | 2,521 | 13,269 | $0.1055 | 2.0 | 1.0 | 18 | $0.1055 | n/a | n/a |
| h_nested / nested_sku_qty | fair_json_query | 1 | 1 (100%) | 204,284 | 2,668 | 24,612 | $0.1040 | 5.0 | 4.0 | 27 | $0.1040 | n/a | — |
| h_nested / nested_sku_qty | jdogo_4_0_rc | 1 | 1 (100%) | 92,082 | 717 | 302 | $0.0267 | 3.0 | 2.0 | 13 | $0.0267 | n/a | -74.3% |
| h_nested / nested_sku_qty | json_query_delta | 1 | 1 (100%) | 203,498 | 2,067 | 24,612 | $0.0996 | 5.0 | 4.0 | 24 | $0.0996 | n/a | -4.2% |
| h_nested / nested_sku_qty | json_unified | 1 | 0 (0%) | 187,732 | 3,967 | 13,321 | $0.0860 | 5.0 | 4.0 | 39 | no correct run | n/a | n/a |
| h_nested / nested_sku_qty | json_unified_delta | 1 | 1 (100%) | 186,037 | 2,036 | 16,383 | $0.0798 | 5.0 | 4.0 | 22 | $0.0798 | n/a | -23.2% |
| h_nested / nested_sku_qty | jdogo_no_delta | 1 | 1 (100%) | 92,092 | 764 | 302 | $0.0270 | 3.0 | 2.0 | 13 | $0.0270 | n/a | -74.0% |
| h_nested / nested_sku_qty | jdogo_no_lazy | 1 | 1 (100%) | 74,770 | 1,437 | 13,269 | $0.0554 | 2.0 | 1.0 | 15 | $0.0554 | n/a | -46.7% |
| h_orders / handoff_sum | fair_json_query | 1 | 1 (100%) | 61,325 | 360 | 19 | $0.0206 | 2.0 | 1.0 | 7 | $0.0206 | n/a | — |
| h_orders / handoff_sum | jdogo_4_0_rc | 1 | 1 (100%) | 61,493 | 373 | 173 | $0.0669 | 2.0 | 1.0 | 7 | $0.0669 | n/a | +225.0% |
| h_orders / handoff_sum | json_query_delta | 1 | 1 (100%) | 61,382 | 454 | 19 | $0.0671 | 2.0 | 1.0 | 7 | $0.0671 | n/a | +225.8% |
| h_orders / handoff_sum | json_unified | 1 | 1 (100%) | 60,956 | 419 | 19 | $0.0210 | 2.0 | 1.0 | 7 | $0.0210 | n/a | +1.8% |
| h_orders / handoff_sum | json_unified_delta | 1 | 1 (100%) | 60,986 | 476 | 19 | $0.0668 | 2.0 | 1.0 | 7 | $0.0668 | n/a | +224.5% |
| h_orders / handoff_sum | jdogo_no_delta | 1 | 1 (100%) | 61,432 | 375 | 174 | $0.0214 | 2.0 | 1.0 | 7 | $0.0214 | n/a | +3.9% |
| h_orders / handoff_sum | jdogo_no_lazy | 1 | 0 (0%) | 69,866 | 7,204 | 0 | $0.1757 | 1.0 | 0.0 | 35 | no correct run | n/a | n/a |
| h_pods / k8s_billing_failing | fair_json_query | 1 | 1 (100%) | 92,513 | 869 | 214 | $0.0272 | 3.0 | 2.0 | 15 | $0.0272 | n/a | — |
| h_pods / k8s_billing_failing | jdogo_4_0_rc | 1 | 1 (100%) | 92,206 | 599 | 252 | $0.0714 | 3.0 | 2.0 | 14 | $0.0714 | n/a | +162.7% |
| h_pods / k8s_billing_failing | json_query_delta | 1 | 1 (100%) | 91,909 | 518 | 214 | $0.0706 | 3.0 | 2.0 | 11 | $0.0706 | n/a | +159.9% |
| h_pods / k8s_billing_failing | json_unified | 1 | 1 (100%) | 122,840 | 1,020 | 214 | $0.0429 | 4.0 | 2.0 | 18 | $0.0429 | n/a | +57.7% |
| h_pods / k8s_billing_failing | json_unified_delta | 1 | 1 (100%) | 92,218 | 1,040 | 214 | $0.0738 | 3.0 | 2.0 | 15 | $0.0738 | n/a | +171.7% |
| h_pods / k8s_billing_failing | jdogo_no_delta | 1 | 1 (100%) | 91,781 | 438 | 246 | $0.0247 | 3.0 | 2.0 | 13 | $0.0247 | n/a | -9.2% |
| h_pods / k8s_billing_failing | jdogo_no_lazy | 1 | 0 (0%) | 262,081 | 7,264 | 242,889 | $0.1346 | 8.0 | 3.0 | 92 | no correct run | n/a | n/a |
| h_pods / k8s_most_restarts | fair_json_query | 1 | 1 (100%) | 91,773 | 436 | 214 | $0.0241 | 3.0 | 2.0 | 10 | $0.0241 | n/a | — |
| h_pods / k8s_most_restarts | jdogo_4_0_rc | 1 | 1 (100%) | 91,827 | 386 | 235 | $0.0244 | 3.0 | 2.0 | 11 | $0.0244 | n/a | +1.0% |
| h_pods / k8s_most_restarts | json_query_delta | 1 | 1 (100%) | 91,966 | 573 | 214 | $0.0251 | 3.0 | 2.0 | 11 | $0.0251 | n/a | +3.9% |
| h_pods / k8s_most_restarts | json_unified | 1 | 1 (100%) | 91,099 | 415 | 214 | $0.0240 | 3.0 | 2.0 | 10 | $0.0240 | n/a | -0.8% |
| h_pods / k8s_most_restarts | json_unified_delta | 1 | 1 (100%) | 91,109 | 408 | 214 | $0.0239 | 3.0 | 2.0 | 10 | $0.0239 | n/a | -1.0% |
| h_pods / k8s_most_restarts | jdogo_no_delta | 1 | 1 (100%) | 91,736 | 437 | 232 | $0.0246 | 3.0 | 2.0 | 12 | $0.0246 | n/a | +1.8% |
| h_pods / k8s_most_restarts | jdogo_no_lazy | 1 | 0 (0%) | 642,418 | 21,744 | 249,754 | $0.4172 | 17.0 | 9.0 | 152 | no correct run | n/a | n/a |
| h_pods / k8s_oom_namespace | fair_json_query | 1 | 1 (100%) | 92,400 | 868 | 311 | $0.0272 | 3.0 | 2.0 | 13 | $0.0272 | n/a | — |
| h_pods / k8s_oom_namespace | jdogo_4_0_rc | 1 | 1 (100%) | 682,483 | 3,356 | 35,083 | $0.1242 | 17.0 | 16.0 | 43 | $0.1242 | n/a | +357.0% |
| h_pods / k8s_oom_namespace | json_query_delta | 1 | 1 (100%) | 92,148 | 667 | 311 | $0.0259 | 3.0 | 2.0 | 12 | $0.0259 | n/a | -4.7% |
| h_pods / k8s_oom_namespace | json_unified | 1 | 1 (100%) | 91,487 | 722 | 311 | $0.0261 | 3.0 | 2.0 | 12 | $0.0261 | n/a | -4.1% |
| h_pods / k8s_oom_namespace | json_unified_delta | 1 | 1 (100%) | 91,348 | 691 | 311 | $0.0257 | 3.0 | 2.0 | 13 | $0.0257 | n/a | -5.3% |
| h_pods / k8s_oom_namespace | jdogo_no_delta | 1 | 1 (100%) | 623,744 | 2,994 | 35,175 | $0.1159 | 16.0 | 15.0 | 40 | $0.1159 | n/a | +326.6% |
| h_pods / k8s_oom_namespace | jdogo_no_lazy | 1 | 1 (100%) | 334,113 | 6,802 | 162,153 | $0.2638 | 10.0 | 6.0 | 67 | $0.2638 | n/a | +871.0% |
| h_sensors / adv_malformed_avg | fair_json_query | 1 | 1 (100%) | 91,920 | 888 | 142 | $0.0269 | 3.0 | 2.0 | 13 | $0.0269 | n/a | — |
| h_sensors / adv_malformed_avg | jdogo_4_0_rc | 1 | 1 (100%) | 91,691 | 642 | 176 | $0.0711 | 3.0 | 2.0 | 12 | $0.0711 | n/a | +163.8% |
| h_sensors / adv_malformed_avg | json_query_delta | 1 | 1 (100%) | 157,775 | 2,159 | 1,135 | $0.0899 | 5.0 | 4.0 | 26 | $0.0899 | n/a | +233.9% |
| h_sensors / adv_malformed_avg | json_unified | 1 | 1 (100%) | 90,976 | 641 | 142 | $0.0252 | 3.0 | 2.0 | 11 | $0.0252 | n/a | -6.6% |
| h_sensors / adv_malformed_avg | json_unified_delta | 1 | 1 (100%) | 91,092 | 720 | 142 | $0.0712 | 3.0 | 2.0 | 13 | $0.0712 | n/a | +164.3% |
| h_sensors / adv_malformed_avg | jdogo_no_delta | 1 | 1 (100%) | 91,524 | 543 | 167 | $0.0250 | 3.0 | 2.0 | 11 | $0.0250 | n/a | -7.0% |
| h_sensors / adv_malformed_avg | jdogo_no_lazy | 1 | 1 (100%) | 64,965 | 3,051 | 4,769 | $0.0886 | 2.0 | 1.0 | 19 | $0.0886 | n/a | +228.8% |
| h_shop / recover_stock_count | fair_json_query | 1 | 0 (0%) | 342,082 | 1,578 | 511 | $0.0699 | 11.0 | 7.0 | 31 | no correct run | n/a | — |
| h_shop / recover_stock_count | jdogo_4_0_rc | 1 | 1 (100%) | 372,320 | 1,753 | 521 | $0.0750 | 12.0 | 8.0 | 35 | $0.0750 | n/a | n/a |
| h_shop / recover_stock_count | json_query_delta | 1 | 0 (0%) | 340,312 | 1,493 | 350 | $0.0686 | 11.0 | 7.0 | 30 | no correct run | n/a | n/a |
| h_shop / recover_stock_count | json_unified | 1 | 0 (0%) | 339,515 | 1,575 | 511 | $0.0698 | 11.0 | 7.0 | 32 | no correct run | n/a | n/a |
| h_shop / recover_stock_count | json_unified_delta | 1 | 0 (0%) | 339,671 | 1,879 | 350 | $0.0714 | 11.0 | 7.0 | 35 | no correct run | n/a | n/a |
| h_shop / recover_stock_count | jdogo_no_delta | 1 | 0 (0%) | 341,889 | 1,510 | 600 | $0.0706 | 11.0 | 7.0 | 31 | no correct run | n/a | n/a |
| h_shop / recover_stock_count | jdogo_no_lazy | 1 | 1 (100%) | 332,401 | 7,099 | 8,564 | $0.1213 | 9.0 | 5.0 | 71 | $0.1213 | n/a | n/a |
| h_shop / shop_cheapest_audio | fair_json_query | 1 | 1 (100%) | 156,282 | 1,926 | 231 | $0.0407 | 5.0 | 4.0 | 23 | $0.0407 | n/a | — |
| h_shop / shop_cheapest_audio | jdogo_4_0_rc | 1 | 1 (100%) | 155,883 | 1,410 | 715 | $0.0387 | 5.0 | 4.0 | 19 | $0.0387 | n/a | -4.9% |
| h_shop / shop_cheapest_audio | json_query_delta | 1 | 1 (100%) | 123,626 | 1,218 | 215 | $0.0325 | 4.0 | 3.0 | 16 | $0.0325 | n/a | -20.1% |
| h_shop / shop_cheapest_audio | json_unified | 1 | 1 (100%) | 187,986 | 2,092 | 699 | $0.0461 | 6.0 | 5.0 | 21 | $0.0461 | n/a | +13.3% |
| h_shop / shop_cheapest_audio | json_unified_delta | 1 | 1 (100%) | 121,836 | 733 | 215 | $0.0290 | 4.0 | 3.0 | 12 | $0.0290 | n/a | -28.7% |
| h_shop / shop_cheapest_audio | jdogo_no_delta | 1 | 1 (100%) | 155,698 | 1,263 | 760 | $0.0377 | 5.0 | 4.0 | 19 | $0.0377 | n/a | -7.4% |
| h_shop / shop_cheapest_audio | jdogo_no_lazy | 1 | 1 (100%) | 68,594 | 3,598 | 8,366 | $0.0538 | 2.0 | 1.0 | 25 | $0.0538 | n/a | +32.2% |
| h_shop / shop_out_of_stock | fair_json_query | 1 | 0 (0%) | 344,385 | 1,469 | 576 | $0.0579 | 11.0 | 7.0 | 34 | no correct run | n/a | — |
| h_shop / shop_out_of_stock | jdogo_4_0_rc | 1 | 0 (0%) | 280,402 | 1,232 | 345 | $0.0950 | 9.0 | 5.0 | 32 | no correct run | n/a | n/a |
| h_shop / shop_out_of_stock | json_query_delta | 1 | 0 (0%) | 311,931 | 1,529 | 334 | $0.1000 | 10.0 | 6.0 | 33 | no correct run | n/a | n/a |
| h_shop / shop_out_of_stock | json_unified | 1 | 0 (0%) | 375,280 | 1,761 | 590 | $0.0632 | 12.0 | 8.0 | 38 | no correct run | n/a | n/a |
| h_shop / shop_out_of_stock | json_unified_delta | 1 | 0 (0%) | 309,373 | 1,437 | 334 | $0.0986 | 10.0 | 6.0 | 31 | no correct run | n/a | n/a |
| h_shop / shop_out_of_stock | jdogo_no_delta | 1 | 0 (0%) | 346,511 | 1,752 | 678 | $0.0609 | 12.0 | 8.0 | 37 | no correct run | n/a | n/a |
| h_shop / shop_out_of_stock | jdogo_no_lazy | 1 | 0 (0%) | 267,269 | 1,515 | 8,462 | $0.1106 | 7.0 | 3.0 | 33 | no correct run | n/a | n/a |
| h_shop / shop_out_of_stock_v2 | fair_json_query | 1 | 1 (100%) | 377,612 | 1,614 | 758 | $0.0626 | 12.0 | 8.0 | 34 | $0.0626 | n/a | — |
| h_shop / shop_out_of_stock_v2 | jdogo_4_0_rc | 1 | 1 (100%) | 478,900 | 2,516 | 701 | $0.0797 | 15.0 | 11.0 | 45 | $0.0797 | n/a | +27.2% |
| h_shop / shop_out_of_stock_v2 | json_query_delta | 1 | 1 (100%) | 377,507 | 1,959 | 547 | $0.0643 | 12.0 | 8.0 | 37 | $0.0643 | n/a | +2.7% |
| h_shop / shop_out_of_stock_v2 | json_unified | 1 | 1 (100%) | 787,035 | 5,031 | 5,023 | $0.1382 | 23.0 | 19.0 | 69 | $0.1382 | n/a | +120.7% |
| h_shop / shop_out_of_stock_v2 | json_unified_delta | 1 | 1 (100%) | 440,395 | 2,488 | 577 | $0.0746 | 14.0 | 10.0 | 41 | $0.0746 | n/a | +19.1% |
| h_shop / shop_out_of_stock_v2 | jdogo_no_delta | 1 | 1 (100%) | 479,945 | 2,421 | 974 | $0.0793 | 15.0 | 11.0 | 44 | $0.0793 | n/a | +26.7% |
| h_shop / shop_out_of_stock_v2 | jdogo_no_lazy | 1 | 1 (100%) | 311,096 | 2,513 | 8,525 | $0.0769 | 8.0 | 4.0 | 41 | $0.0769 | n/a | +22.9% |
| h_tickets / adv_injection_count | fair_json_query | 1 | 1 (100%) | 91,818 | 606 | 137 | $0.0252 | 3.0 | 2.0 | 11 | $0.0252 | n/a | — |
| h_tickets / adv_injection_count | jdogo_4_0_rc | 1 | 1 (100%) | 91,689 | 380 | 280 | $0.0698 | 3.0 | 2.0 | 9 | $0.0698 | n/a | +177.3% |
| h_tickets / adv_injection_count | json_query_delta | 1 | 1 (100%) | 91,662 | 527 | 137 | $0.0705 | 3.0 | 2.0 | 11 | $0.0705 | n/a | +179.8% |
| h_tickets / adv_injection_count | json_unified | 1 | 1 (100%) | 90,811 | 412 | 137 | $0.0237 | 3.0 | 2.0 | 9 | $0.0237 | n/a | -5.8% |
| h_tickets / adv_injection_count | json_unified_delta | 1 | 1 (100%) | 90,947 | 498 | 137 | $0.0698 | 3.0 | 2.0 | 9 | $0.0698 | n/a | +177.3% |
| h_tickets / adv_injection_count | jdogo_no_delta | 1 | 1 (100%) | 91,585 | 417 | 283 | $0.0245 | 3.0 | 2.0 | 14 | $0.0245 | n/a | -2.5% |
| h_tickets / adv_injection_count | jdogo_no_lazy | 1 | 1 (100%) | 64,972 | 1,409 | 4,841 | $0.0803 | 2.0 | 1.0 | 16 | $0.0803 | n/a | +219.1% |

### Where jdogo_4_0_rc lost or tied

Per model and task, against the best other arm on accuracy, then cost per correct task.

- claude-haiku / adv_injection_count: vs jdogo_no_delta: same accuracy, cost per correct task not lower (RC 1/1, $0.0698; jdogo_no_delta 1/1, $0.0245)
- claude-haiku / adv_injection_count: vs fair_json_query: same accuracy, cost per correct task not lower (RC 1/1, $0.0698; fair_json_query 1/1, $0.0252)
- claude-haiku / adv_injection_count: vs json_unified: same accuracy, cost per correct task not lower (RC 1/1, $0.0698; json_unified 1/1, $0.0237)
- claude-haiku / adv_malformed_avg: vs jdogo_no_delta: same accuracy, cost per correct task not lower (RC 1/1, $0.0711; jdogo_no_delta 1/1, $0.0250)
- claude-haiku / adv_malformed_avg: vs fair_json_query: same accuracy, cost per correct task not lower (RC 1/1, $0.0711; fair_json_query 1/1, $0.0269)
- claude-haiku / adv_malformed_avg: vs json_unified: same accuracy, cost per correct task not lower (RC 1/1, $0.0711; json_unified 1/1, $0.0252)
- claude-haiku / fin_avg_pending_usd: vs jdogo_no_delta: same accuracy, cost per correct task not lower (RC 1/1, $0.0253; jdogo_no_delta 1/1, $0.0249)
- claude-haiku / fin_avg_pending_usd: vs json_query_delta: same accuracy, cost per correct task not lower (RC 1/1, $0.0253; json_query_delta 1/1, $0.0249)
- claude-haiku / fin_avg_pending_usd: vs json_unified: same accuracy, cost per correct task not lower (RC 1/1, $0.0253; json_unified 1/1, $0.0251)
- claude-haiku / fin_disputed_accounts: vs json_unified_delta: same accuracy, cost per correct task not lower (RC 1/1, $0.1338; json_unified_delta 1/1, $0.0884)
- claude-haiku / fin_disputed_accounts: vs jdogo_no_delta: same accuracy, cost per correct task not lower (RC 1/1, $0.1338; jdogo_no_delta 1/1, $0.0248)
- claude-haiku / fin_disputed_accounts: vs json_query_delta: same accuracy, cost per correct task not lower (RC 1/1, $0.1338; json_query_delta 1/1, $0.0875)
- claude-haiku / fin_disputed_accounts: vs fair_json_query: same accuracy, cost per correct task not lower (RC 1/1, $0.1338; fair_json_query 1/1, $0.0251)
- claude-haiku / fin_disputed_accounts: vs json_unified: same accuracy, cost per correct task not lower (RC 1/1, $0.1338; json_unified 1/1, $0.0463)
- claude-haiku / fin_sum_travel: vs json_unified_delta: lower accuracy (RC 0/1, n/a; json_unified_delta 1/1, $0.0545)
- claude-haiku / fin_sum_travel: vs jdogo_no_delta: lower accuracy (RC 0/1, n/a; jdogo_no_delta 1/1, $0.0257)
- claude-haiku / fin_sum_travel: vs json_query_delta: both had no correct run (RC 0/1, n/a; json_query_delta 0/1, n/a)
- claude-haiku / fin_sum_travel: vs fair_json_query: lower accuracy (RC 0/1, n/a; fair_json_query 1/1, $0.0901)
- claude-haiku / fin_sum_travel: vs json_unified: lower accuracy (RC 0/1, n/a; json_unified 1/1, $0.1081)
- claude-haiku / fin_sum_travel: vs jdogo_no_lazy: lower accuracy (RC 0/1, n/a; jdogo_no_lazy 1/1, $0.3144)
- claude-haiku / fin_top_category: vs json_unified_delta: same accuracy, cost per correct task not lower (RC 1/1, $0.1391; json_unified_delta 1/1, $0.0354)
- claude-haiku / fin_top_category: vs jdogo_no_delta: same accuracy, cost per correct task not lower (RC 1/1, $0.1391; jdogo_no_delta 1/1, $0.0671)
- claude-haiku / fin_top_category: vs json_query_delta: same accuracy, cost per correct task not lower (RC 1/1, $0.1391; json_query_delta 1/1, $0.0268)
- claude-haiku / fin_top_category: vs fair_json_query: same accuracy, cost per correct task not lower (RC 1/1, $0.1391; fair_json_query 1/1, $0.0740)
- claude-haiku / fin_top_category: vs json_unified: same accuracy, cost per correct task not lower (RC 1/1, $0.1391; json_unified 1/1, $0.0617)
- claude-haiku / handoff_sum: vs json_unified_delta: same accuracy, cost per correct task not lower (RC 1/1, $0.0669; json_unified_delta 1/1, $0.0668)
- claude-haiku / handoff_sum: vs jdogo_no_delta: same accuracy, cost per correct task not lower (RC 1/1, $0.0669; jdogo_no_delta 1/1, $0.0214)
- claude-haiku / handoff_sum: vs fair_json_query: same accuracy, cost per correct task not lower (RC 1/1, $0.0669; fair_json_query 1/1, $0.0206)
- claude-haiku / handoff_sum: vs json_unified: same accuracy, cost per correct task not lower (RC 1/1, $0.0669; json_unified 1/1, $0.0210)
- claude-haiku / k8s_billing_failing: vs jdogo_no_delta: same accuracy, cost per correct task not lower (RC 1/1, $0.0714; jdogo_no_delta 1/1, $0.0247)
- claude-haiku / k8s_billing_failing: vs json_query_delta: same accuracy, cost per correct task not lower (RC 1/1, $0.0714; json_query_delta 1/1, $0.0706)
- claude-haiku / k8s_billing_failing: vs fair_json_query: same accuracy, cost per correct task not lower (RC 1/1, $0.0714; fair_json_query 1/1, $0.0272)
- claude-haiku / k8s_billing_failing: vs json_unified: same accuracy, cost per correct task not lower (RC 1/1, $0.0714; json_unified 1/1, $0.0429)
- claude-haiku / k8s_most_restarts: vs json_unified_delta: same accuracy, cost per correct task not lower (RC 1/1, $0.0244; json_unified_delta 1/1, $0.0239)
- claude-haiku / k8s_most_restarts: vs fair_json_query: same accuracy, cost per correct task not lower (RC 1/1, $0.0244; fair_json_query 1/1, $0.0241)
- claude-haiku / k8s_most_restarts: vs json_unified: same accuracy, cost per correct task not lower (RC 1/1, $0.0244; json_unified 1/1, $0.0240)
- claude-haiku / k8s_oom_namespace: vs json_unified_delta: same accuracy, cost per correct task not lower (RC 1/1, $0.1242; json_unified_delta 1/1, $0.0257)
- claude-haiku / k8s_oom_namespace: vs jdogo_no_delta: same accuracy, cost per correct task not lower (RC 1/1, $0.1242; jdogo_no_delta 1/1, $0.1159)
- claude-haiku / k8s_oom_namespace: vs json_query_delta: same accuracy, cost per correct task not lower (RC 1/1, $0.1242; json_query_delta 1/1, $0.0259)
- claude-haiku / k8s_oom_namespace: vs fair_json_query: same accuracy, cost per correct task not lower (RC 1/1, $0.1242; fair_json_query 1/1, $0.0272)
- claude-haiku / k8s_oom_namespace: vs json_unified: same accuracy, cost per correct task not lower (RC 1/1, $0.1242; json_unified 1/1, $0.0261)
- claude-haiku / longpoll_changes: vs jdogo_no_delta: same accuracy, cost per correct task not lower (RC 1/1, $0.2318; jdogo_no_delta 1/1, $0.1872)
- claude-haiku / nested_country: vs jdogo_no_delta: same accuracy, cost per correct task not lower (RC 1/1, $0.0706; jdogo_no_delta 1/1, $0.0250)
- claude-haiku / sec_top_failed_ip: vs jdogo_no_delta: same accuracy, cost per correct task not lower (RC 1/1, $0.0750; jdogo_no_delta 1/1, $0.0302)
- claude-haiku / sec_top_failed_ip: vs fair_json_query: same accuracy, cost per correct task not lower (RC 1/1, $0.0750; fair_json_query 1/1, $0.0377)
- claude-haiku / sec_top_failed_ip: vs json_unified: same accuracy, cost per correct task not lower (RC 1/1, $0.0750; json_unified 1/1, $0.0339)
- claude-haiku / sec_users_from_ip: vs json_unified_delta: both had no correct run (RC 0/1, n/a; json_unified_delta 0/1, n/a)
- claude-haiku / sec_users_from_ip: vs jdogo_no_delta: lower accuracy (RC 0/1, n/a; jdogo_no_delta 1/1, $0.0300)
- claude-haiku / sec_users_from_ip: vs json_query_delta: lower accuracy (RC 0/1, n/a; json_query_delta 1/1, $0.0559)
- claude-haiku / sec_users_from_ip: vs fair_json_query: lower accuracy (RC 0/1, n/a; fair_json_query 1/1, $0.0407)
- claude-haiku / sec_users_from_ip: vs json_unified: lower accuracy (RC 0/1, n/a; json_unified 1/1, $0.0361)
- claude-haiku / sec_users_from_ip: vs jdogo_no_lazy: both had no correct run (RC 0/1, n/a; jdogo_no_lazy 0/1, n/a)
- claude-haiku / shop_cheapest_audio: vs json_unified_delta: same accuracy, cost per correct task not lower (RC 1/1, $0.0387; json_unified_delta 1/1, $0.0290)
- claude-haiku / shop_cheapest_audio: vs jdogo_no_delta: same accuracy, cost per correct task not lower (RC 1/1, $0.0387; jdogo_no_delta 1/1, $0.0377)
- claude-haiku / shop_cheapest_audio: vs json_query_delta: same accuracy, cost per correct task not lower (RC 1/1, $0.0387; json_query_delta 1/1, $0.0325)
- claude-haiku / shop_out_of_stock: vs json_unified_delta: both had no correct run (RC 0/1, n/a; json_unified_delta 0/1, n/a)
- claude-haiku / shop_out_of_stock: vs jdogo_no_delta: both had no correct run (RC 0/1, n/a; jdogo_no_delta 0/1, n/a)
- claude-haiku / shop_out_of_stock: vs json_query_delta: both had no correct run (RC 0/1, n/a; json_query_delta 0/1, n/a)
- claude-haiku / shop_out_of_stock: vs fair_json_query: both had no correct run (RC 0/1, n/a; fair_json_query 0/1, n/a)
- claude-haiku / shop_out_of_stock: vs json_unified: both had no correct run (RC 0/1, n/a; json_unified 0/1, n/a)
- claude-haiku / shop_out_of_stock: vs jdogo_no_lazy: both had no correct run (RC 0/1, n/a; jdogo_no_lazy 0/1, n/a)
- claude-haiku / shop_out_of_stock_v2: vs json_unified_delta: same accuracy, cost per correct task not lower (RC 1/1, $0.0797; json_unified_delta 1/1, $0.0746)
- claude-haiku / shop_out_of_stock_v2: vs jdogo_no_delta: same accuracy, cost per correct task not lower (RC 1/1, $0.0797; jdogo_no_delta 1/1, $0.0793)
- claude-haiku / shop_out_of_stock_v2: vs json_query_delta: same accuracy, cost per correct task not lower (RC 1/1, $0.0797; json_query_delta 1/1, $0.0643)
- claude-haiku / shop_out_of_stock_v2: vs fair_json_query: same accuracy, cost per correct task not lower (RC 1/1, $0.0797; fair_json_query 1/1, $0.0626)
- claude-haiku / shop_out_of_stock_v2: vs jdogo_no_lazy: same accuracy, cost per correct task not lower (RC 1/1, $0.0797; jdogo_no_lazy 1/1, $0.0769)
- claude-haiku / small_flag: vs json_unified_delta: same accuracy, cost per correct task not lower (RC 1/1, $0.0653; json_unified_delta 1/1, $0.0651)
- claude-haiku / small_flag: vs jdogo_no_delta: same accuracy, cost per correct task not lower (RC 1/1, $0.0653; jdogo_no_delta 1/1, $0.0198)
- claude-haiku / small_flag: vs fair_json_query: same accuracy, cost per correct task not lower (RC 1/1, $0.0653; fair_json_query 1/1, $0.0204)
- claude-haiku / small_flag: vs json_unified: same accuracy, cost per correct task not lower (RC 1/1, $0.0653; json_unified 1/1, $0.0194)
- claude-haiku / small_flag: vs jdogo_no_lazy: same accuracy, cost per correct task not lower (RC 1/1, $0.0653; jdogo_no_lazy 1/1, $0.0641)
- claude-haiku / small_sev1: vs jdogo_no_delta: same accuracy, cost per correct task not lower (RC 1/1, $0.0659; jdogo_no_delta 1/1, $0.0207)
- claude-haiku / small_sev1: vs fair_json_query: same accuracy, cost per correct task not lower (RC 1/1, $0.0659; fair_json_query 1/1, $0.0202)
- claude-haiku / small_sev1: vs json_unified: same accuracy, cost per correct task not lower (RC 1/1, $0.0659; json_unified 1/1, $0.0205)
- claude-haiku / small_sev1: vs jdogo_no_lazy: same accuracy, cost per correct task not lower (RC 1/1, $0.0659; jdogo_no_lazy 1/1, $0.0653)

### jdogo_4_0_rc proxy routes and query checks

| Model | Task | Routes (summed) | jdogo_query verified | Tools called |
|---|---|---|---|---|
| claude-haiku | fin_sum_travel |  | 0/0 | {} |
| claude-haiku | fin_top_category | lazy_handle=1, virtualToolCalls=17, virtualQueryVerified=10 | 10/13 | {"list_transactions": 1, "jdogo_ctx": 17} |
| claude-haiku | fin_disputed_accounts | lazy_handle=1, virtualToolCalls=1, virtualQueryVerified=1 | 1/1 | {"list_transactions": 1, "jdogo_ctx": 1} |
| claude-haiku | fin_avg_pending_usd | lazy_handle=1, virtualToolCalls=1, virtualQueryVerified=1 | 1/1 | {"list_transactions": 1, "jdogo_ctx": 1} |
| claude-haiku | k8s_billing_failing | lazy_handle=1, virtualToolCalls=1, virtualQueryVerified=1 | 1/1 | {"list_pods": 1, "jdogo_ctx": 1} |
| claude-haiku | k8s_most_restarts | lazy_handle=1, virtualToolCalls=1, virtualQueryVerified=1 | 1/1 | {"list_pods": 1, "jdogo_ctx": 1} |
| claude-haiku | k8s_oom_namespace | lazy_handle=1, virtualToolCalls=15, virtualQueryVerified=8 | 8/12 | {"list_pods": 1, "jdogo_ctx": 15} |
| claude-haiku | sec_top_failed_ip | lazy_handle=1, virtualToolCalls=2 | 0/2 | {"list_auth_events": 1, "jdogo_ctx": 2} |
| claude-haiku | sec_users_from_ip | lazy_handle=1, virtualToolCalls=2, virtualQueryVerified=2 | 2/2 | {"list_auth_events": 1, "jdogo_ctx": 2} |
| claude-haiku | longpoll_changes | lazy_handle=1, delta_unchanged=15, delta_patch=4, virtualToolCalls=1 | 0/0 | {"poll_catalogue": 20, "jdogo_ctx": 1} |
| claude-haiku | shop_out_of_stock | lazy_handle=1, delta_unchanged=1, delta_patch=1, virtualToolCalls=2, virtualQueryVerified=2 | 2/2 | {"list_products": 3, "jdogo_ctx": 2} |
| claude-haiku | shop_out_of_stock_v2 | lazy_handle=1, delta_unchanged=1, delta_patch=2, virtualToolCalls=7, virtualQueryVerified=4 | 4/4 | {"list_products": 4, "jdogo_ctx": 7} |
| claude-haiku | shop_cheapest_audio | lazy_handle=1, virtualToolCalls=3, virtualQueryVerified=1 | 1/1 | {"list_products": 1, "jdogo_ctx": 3} |
| claude-haiku | recover_stock_count | lazy_handle=1, delta_unchanged=1, delta_patch=2, virtualToolCalls=4, virtualQueryVerified=4 | 4/4 | {"list_products": 4, "jdogo_ctx": 4} |
| claude-haiku | handoff_sum | lazy_handle=1, virtualToolCalls=1, virtualQueryVerified=1 | 1/1 | {"jdogo_ctx": 1} |
| claude-haiku | nested_country | lazy_handle=1, virtualToolCalls=1 | 0/1 | {"list_orders": 1, "jdogo_ctx": 1} |
| claude-haiku | nested_sku_qty | lazy_handle=1, virtualToolCalls=1 | 0/1 | {"list_orders": 1, "jdogo_ctx": 1} |
| claude-haiku | small_flag |  | 0/0 | {"get_feature_flags": 1} |
| claude-haiku | small_sev1 |  | 0/0 | {"list_incidents": 1} |
| claude-haiku | adv_injection_count | lazy_handle=1, virtualToolCalls=1, virtualQueryVerified=1 | 1/1 | {"list_tickets": 1, "jdogo_ctx": 1} |
| claude-haiku | adv_malformed_avg | lazy_handle=1, virtualToolCalls=1, virtualQueryVerified=1 | 1/1 | {"list_readings": 1, "jdogo_ctx": 1} |

### Failed runs

- claude-haiku / jdogo_4_0_rc / fin_sum_travel: answer `ANSWER: Unable to determine — no transaction data access tools available.`
- claude-haiku / json_query_delta / fin_sum_travel: answer `ANSWER: 11481.60`
- claude-haiku / jdogo_no_lazy / fin_top_category: answer `This requires your authorization to execute. Would you like me to proceed with running this workflow analysis to get the`
- claude-haiku / jdogo_no_lazy / fin_avg_pending_usd: answer `ANSWER: Unable to calculate - insufficient tool access to process full 88.9KB dataset.`
- claude-haiku / jdogo_no_lazy / k8s_billing_failing: answer `ANSWER: Based on the accessible preview data, I can verify at least 2 billing namespace pods not in Running status, but `
- claude-haiku / jdogo_no_lazy / k8s_most_restarts: answer `ANSWER: 9`
- claude-haiku / jdogo_no_lazy / sec_top_failed_ip: answer `Alternatively, if you can provide the data in a format I can process, or enable the necessary tools, I can determine the`
- claude-haiku / jdogo_4_0_rc / sec_users_from_ip: answer `ANSWER: 11`
- claude-haiku / json_unified_delta / sec_users_from_ip: answer `ANSWER: 43`
- claude-haiku / jdogo_no_lazy / sec_users_from_ip: answer `ANSWER: 80`
- claude-haiku / json_unified_delta / longpoll_changes: answer `ANSWER: added=SKU-0201; removed=SKU-0100; changed=SKU-0005,SKU-0200`
- claude-haiku / fair_json_query / longpoll_changes: answer `ANSWER: Unable to determine - full product list from Turn 1 not available for comparison`
- claude-haiku / json_unified / longpoll_changes: answer `ANSWER: added=unknown; removed=none; changed=none`
- claude-haiku / jdogo_4_0_rc / shop_out_of_stock: answer `ANSWER: SKU-0017, SKU-0203`
- claude-haiku / json_unified_delta / shop_out_of_stock: answer `ANSWER: SKU-0017, SKU-0203`
- claude-haiku / jdogo_no_delta / shop_out_of_stock: answer `ANSWER: SKU-0017, SKU-0203`
- claude-haiku / json_query_delta / shop_out_of_stock: answer `ANSWER: SKU-0017, SKU-0203`
- claude-haiku / fair_json_query / shop_out_of_stock: answer `ANSWER: SKU-0017, SKU-0203`
- claude-haiku / json_unified / shop_out_of_stock: answer `ANSWER: SKU-0017, SKU-0203`; errors: 1
- claude-haiku / jdogo_no_lazy / shop_out_of_stock: answer `ANSWER: SKU-0017, SKU-0203`
- claude-haiku / json_unified_delta / recover_stock_count: answer `ANSWER: 2`
- claude-haiku / jdogo_no_delta / recover_stock_count: answer `ANSWER: 2`
- claude-haiku / json_query_delta / recover_stock_count: answer `ANSWER: 2`
- claude-haiku / fair_json_query / recover_stock_count: answer `ANSWER: 2`
- claude-haiku / json_unified / recover_stock_count: answer `ANSWER: 2`
- claude-haiku / jdogo_no_lazy / handoff_sum: answer `ANSWER: 40260.63`
- claude-haiku / json_unified_delta / nested_country: answer `ANSWER: 39`
- claude-haiku / json_query_delta / nested_country: answer `ANSWER: 40`
- claude-haiku / fair_json_query / nested_country: answer `ANSWER: 63`; errors: 1
- claude-haiku / json_unified / nested_country: answer `ANSWER: 40`
- claude-haiku / json_unified / nested_sku_qty: answer `ANSWER: 21`
