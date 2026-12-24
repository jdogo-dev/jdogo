# JDogo adaptive MCP proxy: live agent benchmark

Built 2026-12-22 15:51 from `results/raw_runs.jsonl` (240 runs). Every figure below is computed from that file by `report.py`.

Agents are the local CLIs on the user's own accounts (Claude Code, Codex, Gemini CLI), each answering through one MCP server. Multi-turn tasks resume the same CLI session, so earlier turns are re-sent and billed. One MCP stack per run stays alive across the CLI's invocations, as in an interactive session.

**Cost source per model:** claude-haiku: reported by the CLI

Input tokens include each CLI's own system prompt and tool definitions, re-sent every agent turn; they are large and the same in every arm. Tool-output tokens are what the MCP layer sent, counted with o200k_base (an estimate for Claude and Gemini).

### All runs

| Group | Arm | Runs | Correct | Input tokens | Uncached input tokens | Output tokens | Tool-output tokens (o200k) | Cost USD | Avg agent turns | Avg tool calls | Avg latency s | Cost per correct task | vs raw_json | vs fair_json_query |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| all | raw_json | 60 | 24 (40%) | 41,001,630 | 2,888,078 | 364,085 | 6,736,979 | $11.6824 | 12.1 | 6.3 | 63 | $0.4868 | — | n/a |
| all | toon | 60 | 30 (50%) | 29,663,427 | 2,681,551 | 409,480 | 4,550,251 | $10.1038 | 10.7 | 4.8 | 62 | $0.3368 | -30.8% | n/a |
| all | jdogo_4_0_rc | 60 | 56 (93%) | 13,916,303 | 889,206 | 73,057 | 189,714 | $3.4428 | 6.9 | 4.6 | 20 | $0.0615 | -87.4% | n/a |
| all | json_unified_delta | 60 | 47 (78%) | 13,211,730 | 1,170,252 | 96,208 | 138,232 | $4.0221 | 7.0 | 4.7 | 22 | $0.0856 | -82.4% | n/a |

Tasks left out of the next table, because their wording decides the answer:

- `shop_out_of_stock`: turn 4 asks what went out of stock since the first check but never asks for a fresh check, and the data changes after check 3; arms that answer from their three checks are marked wrong. The reworded shop_out_of_stock_v2 asks for the fresh check, and every arm answered it correctly (round 5).

### By model, without those tasks

| Group | Arm | Runs | Correct | Input tokens | Uncached input tokens | Output tokens | Tool-output tokens (o200k) | Cost USD | Avg agent turns | Avg tool calls | Avg latency s | Cost per correct task | vs raw_json | vs fair_json_query |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| claude-haiku | raw_json | 57 | 24 (42%) | 39,845,078 | 2,735,603 | 358,700 | 6,617,567 | $11.2503 | 12.4 | 6.5 | 65 | $0.4688 | — | n/a |
| claude-haiku | toon | 57 | 30 (53%) | 28,695,844 | 2,552,476 | 404,053 | 4,471,663 | $9.7349 | 10.9 | 4.8 | 64 | $0.3245 | -30.8% | n/a |
| claude-haiku | jdogo_4_0_rc | 57 | 56 (98%) | 13,009,526 | 840,216 | 69,020 | 188,596 | $3.2392 | 6.8 | 4.5 | 20 | $0.0578 | -87.7% | n/a |
| claude-haiku | json_unified_delta | 57 | 47 (82%) | 12,314,183 | 1,098,515 | 91,934 | 137,246 | $3.7750 | 6.8 | 4.6 | 22 | $0.0803 | -82.9% | n/a |

### By model

| Group | Arm | Runs | Correct | Input tokens | Uncached input tokens | Output tokens | Tool-output tokens (o200k) | Cost USD | Avg agent turns | Avg tool calls | Avg latency s | Cost per correct task | vs raw_json | vs fair_json_query |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| claude-haiku | raw_json | 60 | 24 (40%) | 41,001,630 | 2,888,078 | 364,085 | 6,736,979 | $11.6824 | 12.1 | 6.3 | 63 | $0.4868 | — | n/a |
| claude-haiku | toon | 60 | 30 (50%) | 29,663,427 | 2,681,551 | 409,480 | 4,550,251 | $10.1038 | 10.7 | 4.8 | 62 | $0.3368 | -30.8% | n/a |
| claude-haiku | jdogo_4_0_rc | 60 | 56 (93%) | 13,916,303 | 889,206 | 73,057 | 189,714 | $3.4428 | 6.9 | 4.6 | 20 | $0.0615 | -87.4% | n/a |
| claude-haiku | json_unified_delta | 60 | 47 (78%) | 13,211,730 | 1,170,252 | 96,208 | 138,232 | $4.0221 | 7.0 | 4.7 | 22 | $0.0856 | -82.4% | n/a |

### By workload and task

| Group | Arm | Runs | Correct | Input tokens | Uncached input tokens | Output tokens | Tool-output tokens (o200k) | Cost USD | Avg agent turns | Avg tool calls | Avg latency s | Cost per correct task | vs raw_json | vs fair_json_query |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| h_auth / sec_top_failed_ip | raw_json | 3 | 0 (0%) | 1,818,218 | 191,139 | 18,489 | 962,996 | $0.6371 | 18.3 | 10.7 | 64 | no correct run | — | n/a |
| h_auth / sec_top_failed_ip | toon | 3 | 2 (67%) | 1,684,527 | 99,574 | 23,838 | 444,318 | $0.4765 | 14.7 | 2.0 | 81 | $0.2382 | n/a | n/a |
| h_auth / sec_top_failed_ip | jdogo_4_0_rc | 3 | 3 (100%) | 400,876 | 46,341 | 2,071 | 1,236 | $0.1384 | 4.3 | 3.3 | 12 | $0.0461 | n/a | n/a |
| h_auth / sec_top_failed_ip | json_unified_delta | 3 | 3 (100%) | 532,987 | 81,884 | 3,889 | 5,366 | $0.2282 | 5.7 | 4.3 | 17 | $0.0761 | n/a | n/a |
| h_auth / sec_users_from_ip | raw_json | 3 | 0 (0%) | 2,741,812 | 180,054 | 26,474 | 525,287 | $0.7482 | 17.3 | 9.7 | 87 | no correct run | — | n/a |
| h_auth / sec_users_from_ip | toon | 3 | 1 (33%) | 1,558,472 | 199,855 | 30,146 | 520,303 | $0.6860 | 14.0 | 5.0 | 76 | $0.6860 | n/a | n/a |
| h_auth / sec_users_from_ip | jdogo_4_0_rc | 3 | 3 (100%) | 370,931 | 22,726 | 2,440 | 1,223 | $0.0924 | 4.0 | 3.0 | 13 | $0.0308 | n/a | n/a |
| h_auth / sec_users_from_ip | json_unified_delta | 3 | 1 (33%) | 434,567 | 24,060 | 3,575 | 2,193 | $0.1069 | 4.7 | 3.7 | 15 | $0.1069 | n/a | n/a |
| h_fin / fin_avg_pending_usd | raw_json | 3 | 0 (0%) | 2,108,280 | 142,873 | 22,827 | 542,658 | $0.5961 | 14.7 | 9.3 | 73 | no correct run | — | n/a |
| h_fin / fin_avg_pending_usd | toon | 3 | 0 (0%) | 934,036 | 83,304 | 17,604 | 321,689 | $0.3395 | 8.3 | 3.7 | 57 | no correct run | n/a | n/a |
| h_fin / fin_avg_pending_usd | jdogo_4_0_rc | 3 | 3 (100%) | 276,178 | 21,516 | 1,644 | 951 | $0.0766 | 3.0 | 2.0 | 10 | $0.0255 | n/a | n/a |
| h_fin / fin_avg_pending_usd | json_unified_delta | 3 | 3 (100%) | 273,944 | 20,685 | 1,919 | 621 | $0.0762 | 3.0 | 2.0 | 10 | $0.0254 | n/a | n/a |
| h_fin / fin_disputed_accounts | raw_json | 3 | 1 (33%) | 4,610,787 | 190,578 | 33,373 | 529,580 | $0.9894 | 26.3 | 15.7 | 104 | $0.9894 | — | n/a |
| h_fin / fin_disputed_accounts | toon | 3 | 2 (67%) | 1,128,667 | 176,320 | 24,585 | 368,075 | $0.5706 | 16.3 | 12.7 | 60 | $0.2853 | -71.2% | n/a |
| h_fin / fin_disputed_accounts | jdogo_4_0_rc | 3 | 3 (100%) | 275,995 | 21,336 | 1,469 | 939 | $0.0754 | 3.0 | 2.0 | 10 | $0.0251 | -97.5% | n/a |
| h_fin / fin_disputed_accounts | json_unified_delta | 3 | 3 (100%) | 305,079 | 50,945 | 2,143 | 609 | $0.1379 | 3.3 | 2.0 | 12 | $0.0460 | -95.4% | n/a |
| h_fin / fin_sum_travel | raw_json | 3 | 0 (0%) | 2,201,333 | 166,575 | 31,316 | 514,634 | $0.6929 | 18.0 | 12.0 | 85 | no correct run | — | n/a |
| h_fin / fin_sum_travel | toon | 3 | 0 (0%) | 2,244,031 | 181,594 | 51,281 | 368,093 | $0.8254 | 25.7 | 13.0 | 136 | no correct run | n/a | n/a |
| h_fin / fin_sum_travel | jdogo_4_0_rc | 3 | 3 (100%) | 341,410 | 47,196 | 2,899 | 1,418 | $0.1382 | 3.7 | 2.7 | 14 | $0.0461 | n/a | n/a |
| h_fin / fin_sum_travel | json_unified_delta | 3 | 2 (67%) | 1,143,333 | 67,481 | 10,087 | 14,556 | $0.2927 | 11.3 | 10.3 | 33 | $0.1464 | n/a | n/a |
| h_fin / fin_top_category | raw_json | 3 | 3 (100%) | 1,832,126 | 119,106 | 47,447 | 472,565 | $0.6464 | 14.3 | 9.7 | 113 | $0.2155 | — | n/a |
| h_fin / fin_top_category | toon | 3 | 2 (67%) | 1,305,426 | 147,660 | 62,607 | 229,925 | $0.7239 | 12.7 | 6.3 | 153 | $0.3619 | +68.0% | n/a |
| h_fin / fin_top_category | jdogo_4_0_rc | 3 | 3 (100%) | 1,210,382 | 76,364 | 11,177 | 47,162 | $0.3218 | 9.7 | 8.7 | 36 | $0.1073 | -50.2% | n/a |
| h_fin / fin_top_category | json_unified_delta | 3 | 3 (100%) | 403,954 | 23,760 | 4,010 | 2,048 | $0.1055 | 4.3 | 3.3 | 15 | $0.0352 | -83.7% | n/a |
| h_flags / small_flag | raw_json | 3 | 3 (100%) | 178,510 | 19,239 | 747 | 369 | $0.0581 | 2.0 | 1.0 | 6 | $0.0194 | — | n/a |
| h_flags / small_flag | toon | 3 | 3 (100%) | 178,479 | 42,731 | 744 | 369 | $0.1027 | 2.0 | 1.0 | 7 | $0.0342 | +76.8% | n/a |
| h_flags / small_flag | jdogo_4_0_rc | 3 | 3 (100%) | 182,486 | 43,892 | 671 | 369 | $0.1049 | 2.0 | 1.0 | 6 | $0.0350 | +80.7% | n/a |
| h_flags / small_flag | json_unified_delta | 3 | 3 (100%) | 180,925 | 67,077 | 792 | 369 | $0.1494 | 2.0 | 1.0 | 7 | $0.0498 | +157.3% | n/a |
| h_incidents / small_sev1 | raw_json | 3 | 3 (100%) | 178,552 | 19,311 | 1,088 | 549 | $0.0599 | 2.0 | 1.0 | 7 | $0.0200 | — | n/a |
| h_incidents / small_sev1 | toon | 3 | 3 (100%) | 178,565 | 42,847 | 1,164 | 549 | $0.1050 | 2.0 | 1.0 | 7 | $0.0350 | +75.3% | n/a |
| h_incidents / small_sev1 | jdogo_4_0_rc | 3 | 3 (100%) | 182,620 | 44,063 | 1,171 | 549 | $0.1078 | 2.0 | 1.0 | 7 | $0.0359 | +79.8% | n/a |
| h_incidents / small_sev1 | json_unified_delta | 3 | 3 (100%) | 181,000 | 67,173 | 1,160 | 549 | $0.1515 | 2.0 | 1.0 | 7 | $0.0505 | +152.7% | n/a |
| h_longpoll / longpoll_changes | raw_json | 3 | 0 (0%) | 13,804,581 | 626,039 | 17,680 | 506,391 | $2.7462 | 44.0 | 20.3 | 157 | no correct run | — | n/a |
| h_longpoll / longpoll_changes | toon | 3 | 2 (67%) | 11,194,084 | 403,399 | 15,240 | 327,804 | $1.9609 | 41.0 | 20.0 | 134 | $0.9805 | n/a | n/a |
| h_longpoll / longpoll_changes | jdogo_4_0_rc | 3 | 3 (100%) | 4,211,242 | 64,773 | 11,999 | 3,160 | $0.6031 | 42.0 | 21.0 | 106 | $0.2010 | n/a | n/a |
| h_longpoll / longpoll_changes | json_unified_delta | 3 | 0 (0%) | 4,340,917 | 113,864 | 15,184 | 21,225 | $0.7252 | 46.7 | 25.7 | 118 | no correct run | n/a | n/a |
| h_nested / nested_country | raw_json | 3 | 0 (0%) | 873,186 | 36,395 | 14,931 | 72,996 | $0.2309 | 9.0 | 1.0 | 51 | no correct run | — | n/a |
| h_nested / nested_country | toon | 3 | 0 (0%) | 595,292 | 52,220 | 12,655 | 76,389 | $0.2219 | 6.3 | 1.0 | 46 | no correct run | n/a | n/a |
| h_nested / nested_country | jdogo_4_0_rc | 3 | 3 (100%) | 275,739 | 45,252 | 1,316 | 1,011 | $0.1201 | 3.0 | 2.0 | 9 | $0.0400 | n/a | n/a |
| h_nested / nested_country | json_unified_delta | 3 | 2 (67%) | 800,877 | 102,702 | 20,196 | 23,814 | $0.3760 | 8.0 | 7.0 | 46 | $0.1880 | n/a | n/a |
| h_nested / nested_sku_qty | raw_json | 3 | 0 (0%) | 1,146,007 | 40,849 | 20,500 | 72,996 | $0.2944 | 11.3 | 1.0 | 70 | no correct run | — | n/a |
| h_nested / nested_sku_qty | toon | 3 | 0 (0%) | 741,926 | 33,066 | 14,785 | 76,389 | $0.2108 | 7.7 | 1.0 | 53 | no correct run | n/a | n/a |
| h_nested / nested_sku_qty | jdogo_4_0_rc | 3 | 3 (100%) | 276,354 | 21,836 | 2,010 | 912 | $0.0791 | 3.0 | 2.0 | 11 | $0.0264 | n/a | n/a |
| h_nested / nested_sku_qty | json_unified_delta | 3 | 3 (100%) | 577,404 | 91,114 | 6,832 | 57,378 | $0.2649 | 5.0 | 4.0 | 24 | $0.0883 | n/a | n/a |
| h_orders / handoff_sum | raw_json | 3 | 0 (0%) | 265,888 | 195,238 | 24,689 | 0 | $0.5210 | 1.0 | 0.0 | 40 | no correct run | — | n/a |
| h_orders / handoff_sum | toon | 3 | 1 (33%) | 364,030 | 170,803 | 32,294 | 37,521 | $0.5224 | 1.7 | 0.3 | 55 | $0.5224 | n/a | n/a |
| h_orders / handoff_sum | jdogo_4_0_rc | 3 | 3 (100%) | 184,717 | 45,262 | 1,134 | 522 | $0.1101 | 2.0 | 1.0 | 6 | $0.0367 | n/a | n/a |
| h_orders / handoff_sum | json_unified_delta | 3 | 3 (100%) | 182,912 | 68,131 | 1,326 | 57 | $0.1543 | 2.0 | 1.0 | 7 | $0.0514 | n/a | n/a |
| h_pods / k8s_billing_failing | raw_json | 3 | 0 (0%) | 1,947,239 | 104,475 | 23,208 | 556,802 | $0.5089 | 13.3 | 7.7 | 78 | no correct run | — | n/a |
| h_pods / k8s_billing_failing | toon | 3 | 0 (0%) | 1,891,495 | 159,299 | 27,732 | 507,122 | $0.6302 | 11.7 | 5.7 | 86 | no correct run | n/a | n/a |
| h_pods / k8s_billing_failing | jdogo_4_0_rc | 3 | 3 (100%) | 276,507 | 45,577 | 1,855 | 764 | $0.1234 | 3.0 | 2.0 | 11 | $0.0411 | n/a | n/a |
| h_pods / k8s_billing_failing | json_unified_delta | 3 | 3 (100%) | 274,791 | 68,933 | 2,156 | 642 | $0.1692 | 3.0 | 2.0 | 12 | $0.0564 | n/a | n/a |
| h_pods / k8s_most_restarts | raw_json | 3 | 0 (0%) | 1,289,284 | 85,384 | 20,925 | 758,193 | $0.5868 | 9.7 | 5.0 | 121 | no correct run | — | n/a |
| h_pods / k8s_most_restarts | toon | 3 | 2 (67%) | 1,573,270 | 231,594 | 18,057 | 498,800 | $0.6874 | 12.7 | 4.7 | 62 | $0.3437 | n/a | n/a |
| h_pods / k8s_most_restarts | jdogo_4_0_rc | 3 | 3 (100%) | 275,797 | 21,080 | 1,262 | 708 | $0.0739 | 3.0 | 2.0 | 10 | $0.0246 | n/a | n/a |
| h_pods / k8s_most_restarts | json_unified_delta | 3 | 3 (100%) | 273,726 | 20,444 | 1,531 | 642 | $0.0738 | 3.0 | 2.0 | 10 | $0.0246 | n/a | n/a |
| h_pods / k8s_oom_namespace | raw_json | 3 | 2 (67%) | 2,973,595 | 206,845 | 24,795 | 853,493 | $0.8139 | 19.3 | 12.0 | 86 | $0.4069 | — | n/a |
| h_pods / k8s_oom_namespace | toon | 3 | 2 (67%) | 1,563,415 | 200,319 | 30,814 | 548,899 | $0.6907 | 16.7 | 8.3 | 90 | $0.3454 | -15.1% | n/a |
| h_pods / k8s_oom_namespace | jdogo_4_0_rc | 3 | 3 (100%) | 2,131,381 | 90,005 | 12,668 | 101,408 | $0.4471 | 18.0 | 16.3 | 45 | $0.1490 | -63.4% | n/a |
| h_pods / k8s_oom_namespace | json_unified_delta | 3 | 3 (100%) | 274,298 | 20,992 | 2,112 | 933 | $0.0778 | 3.0 | 2.0 | 11 | $0.0259 | -93.6% | n/a |
| h_sensors / adv_malformed_avg | raw_json | 3 | 3 (100%) | 206,675 | 47,394 | 11,132 | 27,393 | $0.1663 | 2.0 | 1.0 | 22 | $0.0554 | — | n/a |
| h_sensors / adv_malformed_avg | toon | 3 | 3 (100%) | 197,092 | 61,313 | 21,702 | 16,581 | $0.2447 | 2.0 | 1.0 | 39 | $0.0816 | +47.1% | n/a |
| h_sensors / adv_malformed_avg | jdogo_4_0_rc | 3 | 3 (100%) | 275,324 | 44,985 | 1,834 | 534 | $0.1221 | 3.0 | 2.0 | 10 | $0.0407 | -26.6% | n/a |
| h_sensors / adv_malformed_avg | json_unified_delta | 3 | 3 (100%) | 305,062 | 69,588 | 2,582 | 1,403 | $0.1755 | 3.3 | 2.3 | 13 | $0.0585 | +5.5% | n/a |
| h_shop / recover_stock_count | raw_json | 3 | 3 (100%) | 1,246,251 | 259,965 | 8,058 | 159,216 | $0.6586 | 8.0 | 4.0 | 37 | $0.2195 | — | n/a |
| h_shop / recover_stock_count | toon | 3 | 1 (33%) | 963,180 | 161,819 | 9,558 | 87,320 | $0.4514 | 7.3 | 3.3 | 43 | $0.4514 | +105.6% | n/a |
| h_shop / recover_stock_count | jdogo_4_0_rc | 3 | 2 (67%) | 1,022,922 | 45,208 | 4,746 | 1,408 | $0.2116 | 11.0 | 7.0 | 29 | $0.1058 | -51.8% | n/a |
| h_shop / recover_stock_count | json_unified_delta | 3 | 0 (0%) | 1,017,318 | 43,912 | 5,229 | 1,050 | $0.2110 | 11.0 | 7.0 | 31 | no correct run | n/a | n/a |
| h_shop / shop_cheapest_audio | raw_json | 3 | 3 (100%) | 221,367 | 62,013 | 6,466 | 39,804 | $0.1722 | 2.0 | 1.0 | 17 | $0.0574 | — | n/a |
| h_shop / shop_cheapest_audio | toon | 3 | 3 (100%) | 205,523 | 46,176 | 6,306 | 26,196 | $0.1398 | 2.0 | 1.0 | 17 | $0.0466 | -18.9% | n/a |
| h_shop / shop_cheapest_audio | jdogo_4_0_rc | 3 | 3 (100%) | 563,306 | 47,703 | 5,459 | 23,479 | $0.1741 | 5.7 | 4.7 | 19 | $0.0580 | +1.1% | n/a |
| h_shop / shop_cheapest_audio | json_unified_delta | 3 | 3 (100%) | 538,327 | 27,781 | 5,804 | 3,380 | $0.1355 | 5.7 | 4.7 | 21 | $0.0452 | -21.3% | n/a |
| h_shop / shop_out_of_stock | raw_json | 3 | 0 (0%) | 1,156,552 | 152,475 | 5,385 | 119,412 | $0.4321 | 7.0 | 3.0 | 31 | no correct run | — | n/a |
| h_shop / shop_out_of_stock | toon | 3 | 0 (0%) | 967,583 | 129,075 | 5,427 | 78,588 | $0.3689 | 7.0 | 3.0 | 30 | no correct run | n/a | n/a |
| h_shop / shop_out_of_stock | jdogo_4_0_rc | 3 | 0 (0%) | 906,777 | 48,990 | 4,037 | 1,118 | $0.2037 | 9.7 | 5.7 | 28 | no correct run | n/a | n/a |
| h_shop / shop_out_of_stock | json_unified_delta | 3 | 0 (0%) | 897,547 | 71,737 | 4,274 | 986 | $0.2472 | 9.7 | 5.7 | 29 | no correct run | n/a | n/a |
| h_tickets / adv_injection_count | raw_json | 3 | 3 (100%) | 201,387 | 42,131 | 4,555 | 21,645 | $0.1229 | 2.0 | 1.0 | 13 | $0.0410 | — | n/a |
| h_tickets / adv_injection_count | toon | 3 | 3 (100%) | 194,334 | 58,583 | 2,941 | 15,321 | $0.1454 | 2.0 | 1.0 | 10 | $0.0485 | +18.3% | n/a |
| h_tickets / adv_injection_count | jdogo_4_0_rc | 3 | 3 (100%) | 275,359 | 45,101 | 1,195 | 843 | $0.1191 | 3.0 | 2.0 | 10 | $0.0397 | -3.1% | n/a |
| h_tickets / adv_injection_count | json_unified_delta | 3 | 3 (100%) | 272,762 | 67,989 | 1,407 | 411 | $0.1634 | 3.0 | 2.0 | 9 | $0.0545 | +33.0% | n/a |

### Spread across repeats

Cost per correct task in each repeat. Records with `seeded_from` were reused from an earlier round, not run again.

| Model | Arm | Per repeat | Lowest | Highest | Reused repeats |
|---|---|---|---:|---:|---|
| claude-haiku | raw_json | 1: 9/20, $0.4548; 2: 8/20, $0.5016; 3: 7/20, $0.5109 | $0.4548 | $0.5109 | none |
| claude-haiku | toon | 1: 13/20, $0.2654; 2: 10/20, $0.3371; 3: 7/20, $0.4689 | $0.2654 | $0.4689 | none |
| claude-haiku | jdogo_4_0_rc | 1: 19/20, $0.0794; 2: 18/20, $0.0528; 3: 19/20, $0.0518 | $0.0518 | $0.0794 | none |
| claude-haiku | json_unified_delta | 1: 15/20, $0.0995; 2: 16/20, $0.0929; 3: 16/20, $0.0652 | $0.0652 | $0.0995 | 1 |

### Where jdogo_4_0_rc lost or tied

Per model and task, against the best other arm on accuracy, then cost per correct task.

- claude-haiku / fin_avg_pending_usd: vs json_unified_delta: same accuracy, cost per correct task not lower (RC 3/3, $0.0255; json_unified_delta 3/3, $0.0254)
- claude-haiku / fin_top_category: vs json_unified_delta: same accuracy, cost per correct task not lower (RC 3/3, $0.1073; json_unified_delta 3/3, $0.0352)
- claude-haiku / k8s_most_restarts: vs json_unified_delta: same accuracy, cost per correct task not lower (RC 3/3, $0.0246; json_unified_delta 3/3, $0.0246)
- claude-haiku / k8s_oom_namespace: vs json_unified_delta: same accuracy, cost per correct task not lower (RC 3/3, $0.1490; json_unified_delta 3/3, $0.0259)
- claude-haiku / recover_stock_count: vs raw_json: lower accuracy (RC 2/3, $0.1058; raw_json 3/3, $0.2195)
- claude-haiku / shop_cheapest_audio: vs json_unified_delta: same accuracy, cost per correct task not lower (RC 3/3, $0.0580; json_unified_delta 3/3, $0.0452)
- claude-haiku / shop_cheapest_audio: vs toon: same accuracy, cost per correct task not lower (RC 3/3, $0.0580; toon 3/3, $0.0466)
- claude-haiku / shop_cheapest_audio: vs raw_json: same accuracy, cost per correct task not lower (RC 3/3, $0.0580; raw_json 3/3, $0.0574)
- claude-haiku / shop_out_of_stock: vs json_unified_delta: both had no correct run (RC 0/3, n/a; json_unified_delta 0/3, n/a)
- claude-haiku / shop_out_of_stock: vs toon: both had no correct run (RC 0/3, n/a; toon 0/3, n/a)
- claude-haiku / shop_out_of_stock: vs raw_json: both had no correct run (RC 0/3, n/a; raw_json 0/3, n/a)
- claude-haiku / small_flag: vs toon: same accuracy, cost per correct task not lower (RC 3/3, $0.0350; toon 3/3, $0.0342)
- claude-haiku / small_flag: vs raw_json: same accuracy, cost per correct task not lower (RC 3/3, $0.0350; raw_json 3/3, $0.0194)
- claude-haiku / small_sev1: vs toon: same accuracy, cost per correct task not lower (RC 3/3, $0.0359; toon 3/3, $0.0350)
- claude-haiku / small_sev1: vs raw_json: same accuracy, cost per correct task not lower (RC 3/3, $0.0359; raw_json 3/3, $0.0200)

### jdogo_4_0_rc proxy routes and query checks

| Model | Task | Routes (summed) | jdogo_query verified | Tools called |
|---|---|---|---|---|
| claude-haiku | fin_sum_travel | lazy_handle=1, virtualToolCalls=1, virtualQueryVerified=1 | 1/1 | {"list_transactions": 1, "jdogo_ctx": 1} |
| claude-haiku | fin_top_category | lazy_handle=2, virtualToolCalls=5 | 0/3 | {"list_transactions": 2, "jdogo_ctx": 5} |
| claude-haiku | fin_disputed_accounts | lazy_handle=1, virtualToolCalls=1, virtualQueryVerified=1 | 1/1 | {"list_transactions": 1, "jdogo_ctx": 1} |
| claude-haiku | fin_avg_pending_usd | lazy_handle=1, virtualToolCalls=1, virtualQueryVerified=1 | 1/1 | {"list_transactions": 1, "jdogo_ctx": 1} |
| claude-haiku | k8s_billing_failing | lazy_handle=1, virtualToolCalls=1, virtualQueryVerified=1 | 1/1 | {"list_pods": 1, "jdogo_ctx": 1} |
| claude-haiku | k8s_most_restarts | lazy_handle=1, virtualToolCalls=1, virtualQueryVerified=1 | 1/1 | {"list_pods": 1, "jdogo_ctx": 1} |
| claude-haiku | k8s_oom_namespace | lazy_handle=2, virtualToolCalls=14, virtualQueryVerified=8 | 8/12 | {"list_pods": 2, "jdogo_ctx": 14} |
| claude-haiku | sec_top_failed_ip | lazy_handle=1, virtualToolCalls=3 | 0/3 | {"list_auth_events": 1, "jdogo_ctx": 3} |
| claude-haiku | sec_users_from_ip | lazy_handle=1, virtualToolCalls=2, virtualQueryVerified=2 | 2/2 | {"list_auth_events": 1, "jdogo_ctx": 2} |
| claude-haiku | longpoll_changes | lazy_handle=1, delta_unchanged=15, delta_patch=4, virtualToolCalls=1 | 0/0 | {"poll_catalogue": 20, "jdogo_ctx": 1} |
| claude-haiku | shop_out_of_stock | lazy_handle=1, delta_unchanged=1, delta_patch=1, virtualToolCalls=2, virtualQueryVerified=2 | 2/2 | {"list_products": 3, "jdogo_ctx": 2} |
| claude-haiku | shop_cheapest_audio | lazy_handle=1, virtualToolCalls=4, virtualQueryVerified=1 | 1/1 | {"list_products": 1, "jdogo_ctx": 4} |
| claude-haiku | recover_stock_count | lazy_handle=1, delta_unchanged=1, delta_patch=2, virtualToolCalls=3, virtualQueryVerified=3 | 3/3 | {"list_products": 4, "jdogo_ctx": 3} |
| claude-haiku | handoff_sum | lazy_handle=1, virtualToolCalls=1, virtualQueryVerified=1 | 1/1 | {"jdogo_ctx": 1} |
| claude-haiku | nested_country | lazy_handle=1, virtualToolCalls=1 | 0/1 | {"list_orders": 1, "jdogo_ctx": 1} |
| claude-haiku | nested_sku_qty | lazy_handle=1, virtualToolCalls=1 | 0/1 | {"list_orders": 1, "jdogo_ctx": 1} |
| claude-haiku | small_flag |  | 0/0 | {"get_feature_flags": 1} |
| claude-haiku | small_sev1 |  | 0/0 | {"list_incidents": 1} |
| claude-haiku | adv_injection_count | lazy_handle=1, virtualToolCalls=1, virtualQueryVerified=1 | 1/1 | {"list_tickets": 1, "jdogo_ctx": 1} |
| claude-haiku | adv_malformed_avg | lazy_handle=1, virtualToolCalls=1, virtualQueryVerified=1 | 1/1 | {"list_readings": 1, "jdogo_ctx": 1} |
| claude-haiku | fin_sum_travel | lazy_handle=1, virtualToolCalls=1, virtualQueryVerified=1 | 1/1 | {"list_transactions": 1, "jdogo_ctx": 1} |
| claude-haiku | fin_top_category | lazy_handle=2, virtualToolCalls=11, virtualQueryVerified=7 | 7/9 | {"list_transactions": 2, "jdogo_ctx": 11} |
| claude-haiku | fin_disputed_accounts | lazy_handle=1, virtualToolCalls=1, virtualQueryVerified=1 | 1/1 | {"list_transactions": 1, "jdogo_ctx": 1} |
| claude-haiku | fin_avg_pending_usd | lazy_handle=1, virtualToolCalls=1, virtualQueryVerified=1 | 1/1 | {"list_transactions": 1, "jdogo_ctx": 1} |
| claude-haiku | k8s_billing_failing | lazy_handle=1, virtualToolCalls=1, virtualQueryVerified=1 | 1/1 | {"list_pods": 1, "jdogo_ctx": 1} |
| claude-haiku | k8s_most_restarts | lazy_handle=1, virtualToolCalls=1, virtualQueryVerified=1 | 1/1 | {"list_pods": 1, "jdogo_ctx": 1} |
| claude-haiku | k8s_oom_namespace | lazy_handle=1, virtualToolCalls=12, virtualQueryVerified=8 | 8/11 | {"list_pods": 1, "jdogo_ctx": 12} |
| claude-haiku | sec_top_failed_ip | lazy_handle=1, virtualToolCalls=2 | 0/2 | {"list_auth_events": 1, "jdogo_ctx": 2} |
| claude-haiku | sec_users_from_ip | lazy_handle=1, virtualToolCalls=2, virtualQueryVerified=2 | 2/2 | {"list_auth_events": 1, "jdogo_ctx": 2} |
| claude-haiku | longpoll_changes | lazy_handle=1, delta_unchanged=15, delta_patch=4, virtualToolCalls=1 | 0/0 | {"poll_catalogue": 20, "jdogo_ctx": 1} |
| claude-haiku | shop_out_of_stock | lazy_handle=1, delta_unchanged=1, delta_patch=1, virtualToolCalls=3, virtualQueryVerified=3 | 3/3 | {"list_products": 3, "jdogo_ctx": 3} |
| claude-haiku | shop_cheapest_audio | lazy_handle=1, virtualToolCalls=4, virtualQueryVerified=1 | 1/1 | {"list_products": 1, "jdogo_ctx": 4} |
| claude-haiku | recover_stock_count | lazy_handle=1, delta_unchanged=1, delta_patch=1, virtualToolCalls=4, virtualQueryVerified=4 | 4/4 | {"list_products": 3, "jdogo_ctx": 4} |
| claude-haiku | handoff_sum | lazy_handle=1, virtualToolCalls=1, virtualQueryVerified=1 | 1/1 | {"jdogo_ctx": 1} |
| claude-haiku | nested_country | lazy_handle=1, virtualToolCalls=1 | 0/1 | {"list_orders": 1, "jdogo_ctx": 1} |
| claude-haiku | nested_sku_qty | lazy_handle=1, virtualToolCalls=1 | 0/1 | {"list_orders": 1, "jdogo_ctx": 1} |
| claude-haiku | small_flag |  | 0/0 | {"get_feature_flags": 1} |
| claude-haiku | small_sev1 |  | 0/0 | {"list_incidents": 1} |
| claude-haiku | adv_injection_count | lazy_handle=1, virtualToolCalls=1, virtualQueryVerified=1 | 1/1 | {"list_tickets": 1, "jdogo_ctx": 1} |
| claude-haiku | adv_malformed_avg | lazy_handle=1, virtualToolCalls=1, virtualQueryVerified=1 | 1/1 | {"list_readings": 1, "jdogo_ctx": 1} |
| claude-haiku | fin_sum_travel | lazy_handle=2, virtualToolCalls=2, virtualQueryVerified=2 | 2/2 | {"list_transactions": 2, "jdogo_ctx": 2} |
| claude-haiku | fin_top_category | lazy_handle=1, virtualToolCalls=5 | 0/3 | {"list_transactions": 1, "jdogo_ctx": 5} |
| claude-haiku | fin_disputed_accounts | lazy_handle=1, virtualToolCalls=1, virtualQueryVerified=1 | 1/1 | {"list_transactions": 1, "jdogo_ctx": 1} |
| claude-haiku | fin_avg_pending_usd | lazy_handle=1, virtualToolCalls=1, virtualQueryVerified=1 | 1/1 | {"list_transactions": 1, "jdogo_ctx": 1} |
| claude-haiku | k8s_billing_failing | lazy_handle=1, virtualToolCalls=1, virtualQueryVerified=1 | 1/1 | {"list_pods": 1, "jdogo_ctx": 1} |
| claude-haiku | k8s_most_restarts | lazy_handle=1, virtualToolCalls=1, virtualQueryVerified=1 | 1/1 | {"list_pods": 1, "jdogo_ctx": 1} |
| claude-haiku | k8s_oom_namespace | lazy_handle=1, virtualToolCalls=19, virtualQueryVerified=8 | 8/13 | {"list_pods": 1, "jdogo_ctx": 19} |
| claude-haiku | sec_top_failed_ip | lazy_handle=1, virtualToolCalls=2 | 0/2 | {"list_auth_events": 1, "jdogo_ctx": 2} |
| claude-haiku | sec_users_from_ip | lazy_handle=1, virtualToolCalls=2, virtualQueryVerified=2 | 2/2 | {"list_auth_events": 1, "jdogo_ctx": 2} |
| claude-haiku | longpoll_changes | lazy_handle=1, delta_unchanged=15, delta_patch=4, virtualToolCalls=1 | 0/0 | {"poll_catalogue": 20, "jdogo_ctx": 1} |
| claude-haiku | shop_out_of_stock | lazy_handle=1, delta_unchanged=1, delta_patch=1, virtualToolCalls=3, virtualQueryVerified=3 | 3/3 | {"list_products": 3, "jdogo_ctx": 3} |
| claude-haiku | shop_cheapest_audio | lazy_handle=1, virtualToolCalls=3 | 0/1 | {"list_products": 1, "jdogo_ctx": 3} |
| claude-haiku | recover_stock_count | lazy_handle=1, delta_unchanged=1, delta_patch=2, virtualToolCalls=3, virtualQueryVerified=3 | 3/3 | {"list_products": 4, "jdogo_ctx": 3} |
| claude-haiku | handoff_sum | lazy_handle=1, virtualToolCalls=1, virtualQueryVerified=1 | 1/1 | {"jdogo_ctx": 1} |
| claude-haiku | nested_country | lazy_handle=1, virtualToolCalls=1 | 0/1 | {"list_orders": 1, "jdogo_ctx": 1} |
| claude-haiku | nested_sku_qty | lazy_handle=1, virtualToolCalls=1 | 0/1 | {"list_orders": 1, "jdogo_ctx": 1} |
| claude-haiku | small_flag |  | 0/0 | {"get_feature_flags": 1} |
| claude-haiku | small_sev1 |  | 0/0 | {"list_incidents": 1} |
| claude-haiku | adv_injection_count | lazy_handle=1, virtualToolCalls=1, virtualQueryVerified=1 | 1/1 | {"list_tickets": 1, "jdogo_ctx": 1} |
| claude-haiku | adv_malformed_avg | lazy_handle=1, virtualToolCalls=1, virtualQueryVerified=1 | 1/1 | {"list_readings": 1, "jdogo_ctx": 1} |

### Failed runs

- claude-haiku / json_unified_delta / sec_users_from_ip: answer `ANSWER: 43`
- claude-haiku / json_unified_delta / longpoll_changes: answer `ANSWER: added=SKU-0201; removed=SKU-0100; changed=SKU-0005,SKU-0200`
- claude-haiku / json_unified_delta / shop_out_of_stock: answer `ANSWER: SKU-0017, SKU-0203`
- claude-haiku / json_unified_delta / recover_stock_count: answer `ANSWER: 2`
- claude-haiku / json_unified_delta / nested_country: answer `ANSWER: 39`
- claude-haiku / toon / fin_sum_travel: answer `ANSWER: 58889.38`
- claude-haiku / raw_json / fin_sum_travel: answer `ANSWER: Unable to calculate - insufficient access to complete transaction data`
- claude-haiku / toon / fin_avg_pending_usd: answer `ANSWER: Unable to calculate - insufficient tool access to process full dataset`
- claude-haiku / raw_json / fin_avg_pending_usd: answer `ANSWER: 1062.08`
- claude-haiku / toon / k8s_billing_failing: answer `ANSWER: At least 2 (from the visible preview: billing-cache-33636 with OOMKilled status and billing-cache-c0bda with Err`
- claude-haiku / raw_json / k8s_billing_failing: answer `ANSWER: 35`
- claude-haiku / raw_json / k8s_most_restarts: answer `ANSWER: 0`
- claude-haiku / raw_json / sec_top_failed_ip: answer `ANSWER: Unable to determine - cannot access analysis tools needed to process the authentication events data.`
- claude-haiku / toon / sec_users_from_ip: answer `ANSWER: 4`
- claude-haiku / raw_json / sec_users_from_ip: answer `ANSWER: 56`
- claude-haiku / raw_json / longpoll_changes: answer `ANSWER: added=SKU-0251; removed=SKU-0100; changed=none`
- claude-haiku / jdogo_4_0_rc / shop_out_of_stock: answer `ANSWER: SKU-0017, SKU-0203`
- claude-haiku / toon / shop_out_of_stock: answer `ANSWER: SKU-0017, SKU-0203`
- claude-haiku / raw_json / shop_out_of_stock: answer `ANSWER: SKU-0017, SKU-0203`
- claude-haiku / raw_json / handoff_sum: answer `ANSWER: 20417.91`
- claude-haiku / toon / nested_country: answer `To properly count all orders with customers from Germany (DE), I would need file processing capabilities. Could you clar`
- claude-haiku / raw_json / nested_country: answer `- Let me know if there's an alternative tool available for processing this data?`
- claude-haiku / toon / nested_sku_qty: answer `Would you like me to proceed with the workflow, or can you enable file access tools so I can directly process the saved `
- claude-haiku / raw_json / nested_sku_qty: answer `ANSWER: Unable to calculate - the full orders data was returned (80.7KB) but file reading tools are not enabled in this `
- claude-haiku / toon / fin_sum_travel: answer `ANSWER: I cannot determine the accurate answer without being able to process the full transaction data file.`
- claude-haiku / raw_json / fin_sum_travel: answer `ANSWER: 61015.81`
- claude-haiku / raw_json / fin_disputed_accounts: answer `**I cannot provide an accurate answer to this question with the currently enabled tools in this environment.**`
- claude-haiku / toon / fin_avg_pending_usd: answer `Could you enable one of these tools so I can process the transaction data and calculate the average of pending USD trans`
- claude-haiku / raw_json / fin_avg_pending_usd: answer `ANSWER: 1051.72`
- claude-haiku / toon / k8s_billing_failing: answer `ANSWER: At least 2 pods in namespace billing are not in status Running (billing-cache-33636 with status OOMKilled, and b`
- claude-haiku / raw_json / k8s_billing_failing: answer `ANSWER: 2`
- claude-haiku / raw_json / k8s_most_restarts: answer `Could you approve the command execution so I can provide you with the answer?`
- claude-haiku / raw_json / sec_top_failed_ip: answer `ANSWER: 203.0.113.77`
- claude-haiku / json_unified_delta / sec_users_from_ip: answer `ANSWER: 0`
- claude-haiku / toon / sec_users_from_ip: answer `ANSWER: 80`
- claude-haiku / raw_json / sec_users_from_ip: answer `ANSWER: 48`
- claude-haiku / json_unified_delta / longpoll_changes: answer `ANSWER: added=SKU-0201; removed=SKU-0100; changed=SKU-0005,SKU-0200`
- claude-haiku / toon / longpoll_changes: answer `ANSWER: added=0251; removed=0100,0250; changed=0005,0200`
- claude-haiku / raw_json / longpoll_changes: answer `ANSWER: added=SKU-0251; removed=SKU-0100; changed=unknown (Turn 1 detailed data not accessible via available tools)`
- claude-haiku / jdogo_4_0_rc / shop_out_of_stock: answer `ANSWER: SKU-0017, SKU-0203`
- claude-haiku / json_unified_delta / shop_out_of_stock: answer `ANSWER: SKU-0017, SKU-0203`
- claude-haiku / toon / shop_out_of_stock: answer `ANSWER: SKU-0017, SKU-0203`
- claude-haiku / raw_json / shop_out_of_stock: answer `ANSWER: SKU-0017, SKU-0203`
- claude-haiku / jdogo_4_0_rc / recover_stock_count: answer `ANSWER: 2`
- claude-haiku / json_unified_delta / recover_stock_count: answer `ANSWER: 2`
- claude-haiku / toon / recover_stock_count: answer `ANSWER: 2`
- claude-haiku / toon / handoff_sum: answer `ANSWER: 13288.94`
- claude-haiku / raw_json / handoff_sum: answer `ANSWER: 18923.63`
- claude-haiku / toon / nested_country: answer `ANSWER: Unable to determine complete count - only partial data visible from file preview (3 DE orders visible in first 2`
- claude-haiku / raw_json / nested_country: answer `This requires filesystem access through a workflow script. The system is asking for permission to run this. Would you li`
- claude-haiku / toon / nested_sku_qty: answer `Could you enable the **Read** tool or **Bash** so I can search through the full dataset and sum the quantities for SKU-0`
- claude-haiku / raw_json / nested_sku_qty: answer `- Provide the data in a format I can process directly?`
- claude-haiku / json_unified_delta / fin_sum_travel: answer `ANSWER: 44013.56`
- claude-haiku / toon / fin_sum_travel: answer `ANSWER: 64001.36`
- claude-haiku / raw_json / fin_sum_travel: answer `ANSWER: 44013.56`
- claude-haiku / toon / fin_top_category: answer `ANSWER: Hardware`
- claude-haiku / toon / fin_disputed_accounts: answer `ANSWER: 54`
- claude-haiku / raw_json / fin_disputed_accounts: answer `ANSWER: 51`
- claude-haiku / toon / fin_avg_pending_usd: answer `ANSWER: 1184.05`
- claude-haiku / raw_json / fin_avg_pending_usd: answer `To calculate the average of pending USD transactions, I need you to approve running a workflow that will process the dat`
- claude-haiku / toon / k8s_billing_failing: answer `ANSWER: 80`
- claude-haiku / raw_json / k8s_billing_failing: answer `ANSWER: Unable to provide complete answer without workflow approval to read the full 199.7KB JSON file. From visible pre`
- claude-haiku / toon / k8s_most_restarts: answer `ANSWER: Unable to determine - requires either direct file access tools, bash execution, or workflow confirmation to anal`
- claude-haiku / raw_json / k8s_most_restarts: answer `ANSWER: 1`
- claude-haiku / toon / k8s_oom_namespace: answer `ANSWER: I cannot determine the answer without being able to read and process the full JSON file. The tool results indica`
- claude-haiku / raw_json / k8s_oom_namespace: answer `Could you enable one of these capabilities, or verify if there's a different approach I should take?`
- claude-haiku / toon / sec_top_failed_ip: answer `Could you clarify which approach you'd like me to take, or enable additional tools for processing this data?`
- claude-haiku / raw_json / sec_top_failed_ip: answer `ANSWER: 203.0.113.77`
- claude-haiku / raw_json / sec_users_from_ip: answer `Would you like me to proceed? This is a read-only data query that will analyze the authentication events saved from the `
- claude-haiku / json_unified_delta / longpoll_changes: answer `ANSWER: added=SKU-0201; removed=SKU-0100; changed=SKU-0005,SKU-0200`
- claude-haiku / raw_json / longpoll_changes: answer `ANSWER: Unable to determine without access to Turn 1 data.`
- claude-haiku / jdogo_4_0_rc / shop_out_of_stock: answer `ANSWER: SKU-0017, SKU-0203`
- claude-haiku / json_unified_delta / shop_out_of_stock: answer `ANSWER: SKU-0017, SKU-0203`
- claude-haiku / toon / shop_out_of_stock: answer `ANSWER: SKU-0017,SKU-0203`
- claude-haiku / raw_json / shop_out_of_stock: answer `ANSWER: SKU-0017, SKU-0203`
- claude-haiku / json_unified_delta / recover_stock_count: answer `ANSWER: 2`
- claude-haiku / toon / recover_stock_count: answer `ANSWER: 2`
- claude-haiku / toon / handoff_sum: answer `ANSWER: 21091.69`
- claude-haiku / raw_json / handoff_sum: answer `ANSWER: 20770.63`
- claude-haiku / toon / nested_country: answer `Without the ability to read the file or execute commands, I cannot provide a definitive answer without guessing.`
- claude-haiku / raw_json / nested_country: answer `ANSWER: 23`
- claude-haiku / toon / nested_sku_qty: answer `I cannot provide an accurate answer without access to the complete dataset.`
- claude-haiku / raw_json / nested_sku_qty: answer `ANSWER: Unable to determine - I can retrieve the data but cannot parse it with available tools.`
