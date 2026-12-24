# JDogo adaptive MCP proxy: live agent benchmark

Built 2026-12-22 17:49 from `results/raw_runs.jsonl` (240 runs). Every figure below is computed from that file by `report.py`.

Agents are the local CLIs on the user's own accounts (Claude Code, Codex, Gemini CLI), each answering through one MCP server. Multi-turn tasks resume the same CLI session, so earlier turns are re-sent and billed. One MCP stack per run stays alive across the CLI's invocations, as in an interactive session.

**Cost source per model:** gemini-hydrogen: tokens x list price (results/prices.json)

Input tokens include each CLI's own system prompt and tool definitions, re-sent every agent turn; they are large and the same in every arm. Tool-output tokens are what the MCP layer sent, counted with o200k_base (an estimate for Claude and Gemini).

### All runs

| Group | Arm | Runs | Correct | Input tokens | Uncached input tokens | Output tokens | Tool-output tokens (o200k) | Cost USD | Avg agent turns | Avg tool calls | Avg latency s | Cost per correct task | vs raw_json | vs fair_json_query |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| all | raw_json | 60 | 57 (95%) | 220,340,895 | 17,575,721 | 1,671,430 | 3,753,532 | $54.1067 | 8.2 | 2.2 | 58 | $0.9492 | — | n/a |
| all | toon | 60 | 58 (97%) | 122,786,760 | 15,411,192 | 1,256,039 | 2,500,478 | $40.5902 | 7.2 | 2.2 | 52 | $0.6998 | -26.3% | n/a |
| all | jdogo_4_0_rc | 60 | 57 (95%) | 47,371,592 | 6,448,633 | 331,546 | 93,522 | $15.2288 | 8.1 | 5.2 | 29 | $0.2672 | -71.9% | n/a |
| all | json_unified_delta | 60 | 57 (95%) | 40,388,838 | 6,052,657 | 354,788 | 119,614 | $14.3151 | 7.1 | 5.0 | 28 | $0.2511 | -73.5% | n/a |

Tasks left out of the next table, because their wording decides the answer:

- `shop_out_of_stock`: turn 4 asks what went out of stock since the first check but never asks for a fresh check, and the data changes after check 3; arms that answer from their three checks are marked wrong. The reworded shop_out_of_stock_v2 asks for the fresh check, and every arm answered it correctly (round 5).

### By model, without those tasks

| Group | Arm | Runs | Correct | Input tokens | Uncached input tokens | Output tokens | Tool-output tokens (o200k) | Cost USD | Avg agent turns | Avg tool calls | Avg latency s | Cost per correct task | vs raw_json | vs fair_json_query |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| gemini-hydrogen | raw_json | 57 | 55 (96%) | 215,777,719 | 16,662,840 | 1,458,256 | 3,607,584 | $50.8648 | 8.2 | 2.2 | 57 | $0.9248 | — | n/a |
| gemini-hydrogen | toon | 57 | 56 (98%) | 118,530,821 | 14,696,009 | 1,081,685 | 2,404,426 | $37.9443 | 6.9 | 2.2 | 51 | $0.6776 | -26.7% | n/a |
| gemini-hydrogen | jdogo_4_0_rc | 57 | 57 (100%) | 44,813,088 | 6,107,596 | 306,971 | 92,073 | $14.3666 | 8.1 | 5.1 | 28 | $0.2520 | -72.7% | n/a |
| gemini-hydrogen | json_unified_delta | 57 | 57 (100%) | 38,142,501 | 5,668,539 | 332,864 | 118,434 | $13.4348 | 7.0 | 4.9 | 27 | $0.2357 | -74.5% | n/a |

### By model

| Group | Arm | Runs | Correct | Input tokens | Uncached input tokens | Output tokens | Tool-output tokens (o200k) | Cost USD | Avg agent turns | Avg tool calls | Avg latency s | Cost per correct task | vs raw_json | vs fair_json_query |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| gemini-hydrogen | raw_json | 60 | 57 (95%) | 220,340,895 | 17,575,721 | 1,671,430 | 3,753,532 | $54.1067 | 8.2 | 2.2 | 58 | $0.9492 | — | n/a |
| gemini-hydrogen | toon | 60 | 58 (97%) | 122,786,760 | 15,411,192 | 1,256,039 | 2,500,478 | $40.5902 | 7.2 | 2.2 | 52 | $0.6998 | -26.3% | n/a |
| gemini-hydrogen | jdogo_4_0_rc | 60 | 57 (95%) | 47,371,592 | 6,448,633 | 331,546 | 93,522 | $15.2288 | 8.1 | 5.2 | 29 | $0.2672 | -71.9% | n/a |
| gemini-hydrogen | json_unified_delta | 60 | 57 (95%) | 40,388,838 | 6,052,657 | 354,788 | 119,614 | $14.3151 | 7.1 | 5.0 | 28 | $0.2511 | -73.5% | n/a |

### By workload and task

| Group | Arm | Runs | Correct | Input tokens | Uncached input tokens | Output tokens | Tool-output tokens (o200k) | Cost USD | Avg agent turns | Avg tool calls | Avg latency s | Cost per correct task | vs raw_json | vs fair_json_query |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| h_auth / sec_top_failed_ip | raw_json | 3 | 3 (100%) | 892,779 | 457,740 | 68,978 | 300,159 | $1.2366 | 8.0 | 1.0 | 54 | $0.4122 | — | n/a |
| h_auth / sec_top_failed_ip | toon | 3 | 3 (100%) | 1,099,681 | 396,573 | 73,428 | 222,159 | $1.1983 | 8.0 | 1.0 | 62 | $0.3994 | -3.1% | n/a |
| h_auth / sec_top_failed_ip | jdogo_4_0_rc | 3 | 3 (100%) | 416,988 | 69,346 | 6,781 | 11,370 | $0.1809 | 9.7 | 7.0 | 22 | $0.0603 | -85.4% | n/a |
| h_auth / sec_top_failed_ip | json_unified_delta | 3 | 3 (100%) | 312,742 | 67,622 | 5,334 | 1,298 | $0.1598 | 6.0 | 4.3 | 20 | $0.0533 | -87.1% | n/a |
| h_auth / sec_users_from_ip | raw_json | 3 | 2 (67%) | 833,577 | 435,532 | 53,193 | 300,159 | $1.0821 | 8.0 | 1.0 | 42 | $0.5410 | — | n/a |
| h_auth / sec_users_from_ip | toon | 3 | 3 (100%) | 1,127,691 | 376,214 | 79,486 | 222,160 | $1.2168 | 7.3 | 1.3 | 63 | $0.4056 | -25.0% | n/a |
| h_auth / sec_users_from_ip | jdogo_4_0_rc | 3 | 3 (100%) | 368,894 | 64,934 | 5,987 | 9,574 | $0.1651 | 7.7 | 5.0 | 19 | $0.0550 | -89.8% | n/a |
| h_auth / sec_users_from_ip | json_unified_delta | 3 | 3 (100%) | 321,303 | 53,066 | 7,081 | 8,987 | $0.1528 | 7.3 | 5.3 | 18 | $0.0509 | -90.6% | n/a |
| h_fin / fin_avg_pending_usd | raw_json | 3 | 3 (100%) | 643,926 | 303,931 | 57,284 | 210,510 | $0.9110 | 7.0 | 1.0 | 51 | $0.3037 | — | n/a |
| h_fin / fin_avg_pending_usd | toon | 3 | 3 (100%) | 798,063 | 254,406 | 54,970 | 137,838 | $0.8347 | 6.0 | 1.0 | 56 | $0.2782 | -8.4% | n/a |
| h_fin / fin_avg_pending_usd | jdogo_4_0_rc | 3 | 3 (100%) | 295,855 | 52,324 | 3,946 | 1,969 | $0.1263 | 7.0 | 4.0 | 16 | $0.0421 | -86.1% | n/a |
| h_fin / fin_avg_pending_usd | json_unified_delta | 3 | 3 (100%) | 228,022 | 58,174 | 3,603 | 720 | $0.1270 | 5.0 | 3.0 | 14 | $0.0423 | -86.1% | n/a |
| h_fin / fin_disputed_accounts | raw_json | 3 | 3 (100%) | 941,199 | 314,562 | 40,370 | 210,510 | $0.8216 | 7.0 | 1.0 | 41 | $0.2739 | — | n/a |
| h_fin / fin_disputed_accounts | toon | 3 | 3 (100%) | 842,029 | 251,089 | 43,424 | 137,838 | $0.7466 | 6.3 | 1.0 | 42 | $0.2489 | -9.1% | n/a |
| h_fin / fin_disputed_accounts | jdogo_4_0_rc | 3 | 3 (100%) | 297,416 | 52,215 | 3,920 | 1,770 | $0.1261 | 6.3 | 3.3 | 15 | $0.0420 | -84.7% | n/a |
| h_fin / fin_disputed_accounts | json_unified_delta | 3 | 3 (100%) | 228,251 | 38,169 | 3,552 | 819 | $0.0981 | 5.0 | 3.0 | 13 | $0.0327 | -88.1% | n/a |
| h_fin / fin_sum_travel | raw_json | 3 | 3 (100%) | 794,990 | 334,947 | 73,155 | 210,510 | $1.0856 | 7.0 | 1.0 | 58 | $0.3619 | — | n/a |
| h_fin / fin_sum_travel | toon | 3 | 3 (100%) | 794,813 | 270,245 | 77,807 | 137,838 | $1.0283 | 5.7 | 1.0 | 58 | $0.3428 | -5.3% | n/a |
| h_fin / fin_sum_travel | jdogo_4_0_rc | 3 | 3 (100%) | 353,468 | 58,361 | 5,727 | 2,682 | $0.1526 | 7.0 | 4.3 | 20 | $0.0509 | -85.9% | n/a |
| h_fin / fin_sum_travel | json_unified_delta | 3 | 3 (100%) | 336,295 | 71,163 | 7,544 | 1,617 | $0.1832 | 6.7 | 4.3 | 21 | $0.0611 | -83.1% | n/a |
| h_fin / fin_top_category | raw_json | 3 | 3 (100%) | 835,385 | 317,251 | 220,192 | 210,510 | $2.1662 | 7.0 | 1.0 | 132 | $0.7221 | — | n/a |
| h_fin / fin_top_category | toon | 3 | 3 (100%) | 906,338 | 282,921 | 125,230 | 137,838 | $1.4104 | 5.3 | 1.0 | 88 | $0.4701 | -34.9% | n/a |
| h_fin / fin_top_category | jdogo_4_0_rc | 3 | 3 (100%) | 339,758 | 56,887 | 7,428 | 4,500 | $0.1623 | 10.3 | 7.7 | 24 | $0.0541 | -92.5% | n/a |
| h_fin / fin_top_category | json_unified_delta | 3 | 3 (100%) | 313,816 | 48,777 | 7,983 | 1,038 | $0.1529 | 6.0 | 4.3 | 19 | $0.0510 | -92.9% | n/a |
| h_flags / small_flag | raw_json | 3 | 3 (100%) | 167,027 | 69,107 | 2,042 | 369 | $0.1263 | 2.0 | 1.0 | 10 | $0.0421 | — | n/a |
| h_flags / small_flag | toon | 3 | 3 (100%) | 167,120 | 69,149 | 1,948 | 369 | $0.1257 | 2.0 | 1.0 | 10 | $0.0419 | -0.5% | n/a |
| h_flags / small_flag | jdogo_4_0_rc | 3 | 3 (100%) | 199,374 | 41,117 | 2,153 | 369 | $0.0897 | 3.0 | 1.0 | 11 | $0.0299 | -29.0% | n/a |
| h_flags / small_flag | json_unified_delta | 3 | 3 (100%) | 167,078 | 49,496 | 1,942 | 369 | $0.0976 | 2.0 | 1.0 | 11 | $0.0325 | -22.7% | n/a |
| h_incidents / small_sev1 | raw_json | 3 | 3 (100%) | 166,989 | 69,176 | 3,010 | 549 | $0.1337 | 2.0 | 1.0 | 11 | $0.0446 | — | n/a |
| h_incidents / small_sev1 | toon | 3 | 3 (100%) | 166,831 | 49,175 | 2,583 | 549 | $0.1020 | 2.0 | 1.0 | 10 | $0.0340 | -23.7% | n/a |
| h_incidents / small_sev1 | jdogo_4_0_rc | 3 | 3 (100%) | 200,012 | 40,855 | 3,224 | 549 | $0.0974 | 3.3 | 1.0 | 12 | $0.0325 | -27.1% | n/a |
| h_incidents / small_sev1 | json_unified_delta | 3 | 3 (100%) | 167,923 | 49,807 | 3,004 | 549 | $0.1061 | 2.3 | 1.0 | 11 | $0.0354 | -20.6% | n/a |
| h_longpoll / longpoll_changes | raw_json | 3 | 3 (100%) | 201,078,514 | 11,335,451 | 482,910 | 522,981 | $34.8557 | 43.0 | 21.0 | 260 | $11.6186 | — | n/a |
| h_longpoll / longpoll_changes | toon | 3 | 3 (100%) | 103,858,509 | 10,222,057 | 179,197 | 344,178 | $23.6998 | 22.0 | 21.0 | 180 | $7.8999 | -32.0% | n/a |
| h_longpoll / longpoll_changes | jdogo_4_0_rc | 3 | 3 (100%) | 37,057,636 | 4,702,591 | 187,749 | 3,213 | $10.8886 | 24.7 | 21.7 | 163 | $3.6295 | -68.8% | n/a |
| h_longpoll / longpoll_changes | json_unified_delta | 3 | 3 (100%) | 31,519,071 | 4,353,609 | 180,610 | 17,127 | $9.9224 | 29.0 | 27.0 | 162 | $3.3075 | -71.5% | n/a |
| h_nested / nested_country | raw_json | 3 | 3 (100%) | 518,688 | 146,469 | 28,642 | 72,996 | $0.4624 | 4.0 | 1.0 | 32 | $0.1541 | — | n/a |
| h_nested / nested_country | toon | 3 | 2 (67%) | 494,945 | 179,450 | 36,261 | 76,389 | $0.5648 | 8.3 | 1.0 | 36 | $0.2824 | +83.2% | n/a |
| h_nested / nested_country | jdogo_4_0_rc | 3 | 3 (100%) | 393,214 | 61,661 | 4,384 | 4,673 | $0.1502 | 6.7 | 3.7 | 17 | $0.0501 | -67.5% | n/a |
| h_nested / nested_country | json_unified_delta | 3 | 3 (100%) | 346,687 | 93,011 | 22,904 | 25,579 | $0.3303 | 7.7 | 5.7 | 27 | $0.1101 | -28.6% | n/a |
| h_nested / nested_sku_qty | raw_json | 3 | 3 (100%) | 557,615 | 126,373 | 36,871 | 72,996 | $0.4984 | 4.3 | 1.0 | 35 | $0.1661 | — | n/a |
| h_nested / nested_sku_qty | toon | 3 | 3 (100%) | 555,530 | 181,431 | 39,979 | 76,389 | $0.6000 | 7.7 | 1.0 | 37 | $0.2000 | +20.4% | n/a |
| h_nested / nested_sku_qty | jdogo_4_0_rc | 3 | 3 (100%) | 660,746 | 123,508 | 21,171 | 37,389 | $0.3843 | 8.3 | 4.3 | 33 | $0.1281 | -22.9% | n/a |
| h_nested / nested_sku_qty | json_unified_delta | 3 | 3 (100%) | 585,736 | 139,803 | 35,572 | 47,089 | $0.5099 | 9.3 | 4.7 | 38 | $0.1700 | +2.3% | n/a |
| h_orders / handoff_sum | raw_json | 3 | 3 (100%) | 885,683 | 265,351 | 47,131 | 54,534 | $0.7980 | 1.3 | 0.3 | 38 | $0.2660 | — | n/a |
| h_orders / handoff_sum | toon | 3 | 3 (100%) | 580,913 | 211,732 | 42,824 | 0 | $0.6665 | 1.0 | 0.0 | 33 | $0.2222 | -16.5% | n/a |
| h_orders / handoff_sum | jdogo_4_0_rc | 3 | 3 (100%) | 203,619 | 43,008 | 3,024 | 520 | $0.0992 | 3.0 | 1.0 | 10 | $0.0331 | -87.6% | n/a |
| h_orders / handoff_sum | json_unified_delta | 3 | 3 (100%) | 171,248 | 51,374 | 3,025 | 57 | $0.1087 | 2.0 | 1.0 | 11 | $0.0362 | -86.4% | n/a |
| h_pods / k8s_billing_failing | raw_json | 3 | 2 (67%) | 958,760 | 533,492 | 55,090 | 397,581 | $1.2453 | 12.0 | 1.0 | 49 | $0.6227 | — | n/a |
| h_pods / k8s_billing_failing | toon | 3 | 3 (100%) | 1,004,833 | 396,964 | 39,188 | 249,333 | $0.9349 | 10.0 | 1.0 | 43 | $0.3116 | -49.9% | n/a |
| h_pods / k8s_billing_failing | jdogo_4_0_rc | 3 | 3 (100%) | 317,987 | 73,554 | 3,862 | 1,295 | $0.1576 | 6.7 | 3.7 | 19 | $0.0525 | -91.6% | n/a |
| h_pods / k8s_billing_failing | json_unified_delta | 3 | 3 (100%) | 273,445 | 62,734 | 4,512 | 927 | $0.1437 | 5.0 | 3.0 | 17 | $0.0479 | -92.3% | n/a |
| h_pods / k8s_most_restarts | raw_json | 3 | 3 (100%) | 971,061 | 515,603 | 45,320 | 397,581 | $1.1475 | 12.0 | 1.0 | 44 | $0.3825 | — | n/a |
| h_pods / k8s_most_restarts | toon | 3 | 3 (100%) | 1,074,961 | 382,108 | 35,242 | 249,333 | $0.8894 | 10.0 | 1.0 | 40 | $0.2965 | -22.5% | n/a |
| h_pods / k8s_most_restarts | jdogo_4_0_rc | 3 | 3 (100%) | 295,313 | 52,147 | 3,095 | 1,619 | $0.1197 | 5.7 | 2.7 | 16 | $0.0399 | -89.6% | n/a |
| h_pods / k8s_most_restarts | json_unified_delta | 3 | 3 (100%) | 228,154 | 37,824 | 2,693 | 642 | $0.0912 | 4.0 | 2.0 | 13 | $0.0304 | -92.1% | n/a |
| h_pods / k8s_oom_namespace | raw_json | 3 | 3 (100%) | 1,107,013 | 514,180 | 35,732 | 397,581 | $1.0837 | 12.0 | 1.0 | 42 | $0.3612 | — | n/a |
| h_pods / k8s_oom_namespace | toon | 3 | 3 (100%) | 1,073,283 | 376,170 | 32,466 | 249,333 | $0.8600 | 9.3 | 1.0 | 39 | $0.2867 | -20.6% | n/a |
| h_pods / k8s_oom_namespace | jdogo_4_0_rc | 3 | 3 (100%) | 345,337 | 76,792 | 5,307 | 2,164 | $0.1751 | 9.0 | 6.0 | 18 | $0.0584 | -83.8% | n/a |
| h_pods / k8s_oom_namespace | json_unified_delta | 3 | 3 (100%) | 228,390 | 37,842 | 3,309 | 933 | $0.0959 | 4.0 | 2.0 | 13 | $0.0320 | -91.2% | n/a |
| h_sensors / adv_malformed_avg | raw_json | 3 | 3 (100%) | 329,738 | 113,835 | 34,857 | 27,393 | $0.4484 | 3.3 | 1.0 | 31 | $0.1495 | — | n/a |
| h_sensors / adv_malformed_avg | toon | 3 | 3 (100%) | 278,727 | 74,591 | 28,908 | 16,581 | $0.3440 | 2.0 | 1.0 | 27 | $0.1147 | -23.3% | n/a |
| h_sensors / adv_malformed_avg | jdogo_4_0_rc | 3 | 3 (100%) | 401,065 | 63,578 | 10,494 | 2,393 | $0.1994 | 7.7 | 4.7 | 24 | $0.0665 | -55.5% | n/a |
| h_sensors / adv_malformed_avg | json_unified_delta | 3 | 3 (100%) | 316,934 | 73,036 | 12,379 | 7,886 | $0.2207 | 9.0 | 7.0 | 22 | $0.0736 | -50.8% | n/a |
| h_shop / recover_stock_count | raw_json | 3 | 3 (100%) | 3,362,082 | 611,820 | 139,383 | 159,216 | $2.1694 | 10.0 | 4.0 | 96 | $0.7231 | — | n/a |
| h_shop / recover_stock_count | toon | 3 | 3 (100%) | 3,001,854 | 547,063 | 156,375 | 104,784 | $2.1775 | 12.0 | 4.0 | 95 | $0.7258 | +0.4% | n/a |
| h_shop / recover_stock_count | jdogo_4_0_rc | 3 | 3 (100%) | 2,006,167 | 345,233 | 20,386 | 2,050 | $0.7953 | 14.7 | 8.7 | 52 | $0.2651 | -63.3% | n/a |
| h_shop / recover_stock_count | json_unified_delta | 3 | 3 (100%) | 1,782,881 | 269,979 | 20,348 | 1,677 | $0.6710 | 13.3 | 9.3 | 49 | $0.2237 | -69.1% | n/a |
| h_shop / shop_cheapest_audio | raw_json | 3 | 3 (100%) | 333,061 | 87,501 | 14,728 | 39,804 | $0.2601 | 3.0 | 1.0 | 21 | $0.0867 | — | n/a |
| h_shop / shop_cheapest_audio | toon | 3 | 3 (100%) | 351,037 | 76,654 | 10,613 | 26,196 | $0.2152 | 3.3 | 1.0 | 20 | $0.0717 | -17.3% | n/a |
| h_shop / shop_cheapest_audio | jdogo_4_0_rc | 3 | 3 (100%) | 344,147 | 76,200 | 4,898 | 2,537 | $0.1711 | 6.7 | 3.7 | 18 | $0.0570 | -34.2% | n/a |
| h_shop / shop_cheapest_audio | json_unified_delta | 3 | 3 (100%) | 330,527 | 49,131 | 4,139 | 645 | $0.1258 | 5.0 | 3.0 | 17 | $0.0419 | -51.6% | n/a |
| h_shop / shop_out_of_stock | raw_json | 3 | 2 (67%) | 4,563,176 | 912,881 | 213,174 | 145,948 | $3.2419 | 8.3 | 3.7 | 81 | $1.6209 | — | n/a |
| h_shop / shop_out_of_stock | toon | 3 | 2 (67%) | 4,255,939 | 715,183 | 174,354 | 96,052 | $2.6460 | 13.0 | 3.7 | 80 | $1.3230 | -18.4% | n/a |
| h_shop / shop_out_of_stock | jdogo_4_0_rc | 3 | 0 (0%) | 2,558,504 | 341,037 | 24,575 | 1,449 | $0.8622 | 9.7 | 7.0 | 47 | no correct run | n/a | n/a |
| h_shop / shop_out_of_stock | json_unified_delta | 3 | 0 (0%) | 2,246,337 | 384,118 | 21,924 | 1,180 | $0.8803 | 9.0 | 7.0 | 43 | no correct run | n/a | n/a |
| h_tickets / adv_injection_count | raw_json | 3 | 3 (100%) | 399,632 | 110,519 | 19,368 | 21,645 | $0.3327 | 3.0 | 1.0 | 29 | $0.1109 | — | n/a |
| h_tickets / adv_injection_count | toon | 3 | 3 (100%) | 353,663 | 98,017 | 21,756 | 15,321 | $0.3294 | 3.3 | 1.0 | 28 | $0.1098 | -1.0% | n/a |
| h_tickets / adv_injection_count | jdogo_4_0_rc | 3 | 3 (100%) | 316,092 | 53,285 | 3,435 | 1,437 | $0.1254 | 5.7 | 2.7 | 15 | $0.0418 | -62.3% | n/a |
| h_tickets / adv_injection_count | json_unified_delta | 3 | 3 (100%) | 283,998 | 63,922 | 3,330 | 475 | $0.1374 | 4.3 | 2.3 | 15 | $0.0458 | -58.7% | n/a |

### Spread across repeats

Cost per correct task in each repeat. Records with `seeded_from` were reused from an earlier round, not run again.

| Model | Arm | Per repeat | Lowest | Highest | Reused repeats |
|---|---|---|---:|---:|---|
| gemini-hydrogen | raw_json | 1: 20/20, $0.9189; 2: 19/20, $0.9674; 3: 18/20, $0.9637 | $0.9189 | $0.9674 | 1 |
| gemini-hydrogen | toon | 1: 19/20, $0.7298; 2: 19/20, $0.7274; 3: 20/20, $0.6452 | $0.6452 | $0.7298 | 1 |
| gemini-hydrogen | jdogo_4_0_rc | 1: 19/20, $0.2843; 2: 19/20, $0.2558; 3: 19/20, $0.2614 | $0.2558 | $0.2843 | none |
| gemini-hydrogen | json_unified_delta | 1: 19/20, $0.2253; 2: 19/20, $0.2674; 3: 19/20, $0.2607 | $0.2253 | $0.2674 | 1 |

### Where jdogo_4_0_rc lost or tied

Per model and task, against the best other arm on accuracy, then cost per correct task.

- gemini-hydrogen / fin_disputed_accounts: vs json_unified_delta: same accuracy, cost per correct task not lower (RC 3/3, $0.0420; json_unified_delta 3/3, $0.0327)
- gemini-hydrogen / fin_top_category: vs json_unified_delta: same accuracy, cost per correct task not lower (RC 3/3, $0.0541; json_unified_delta 3/3, $0.0510)
- gemini-hydrogen / k8s_billing_failing: vs json_unified_delta: same accuracy, cost per correct task not lower (RC 3/3, $0.0525; json_unified_delta 3/3, $0.0479)
- gemini-hydrogen / k8s_most_restarts: vs json_unified_delta: same accuracy, cost per correct task not lower (RC 3/3, $0.0399; json_unified_delta 3/3, $0.0304)
- gemini-hydrogen / k8s_oom_namespace: vs json_unified_delta: same accuracy, cost per correct task not lower (RC 3/3, $0.0584; json_unified_delta 3/3, $0.0320)
- gemini-hydrogen / longpoll_changes: vs json_unified_delta: same accuracy, cost per correct task not lower (RC 3/3, $3.6295; json_unified_delta 3/3, $3.3075)
- gemini-hydrogen / recover_stock_count: vs json_unified_delta: same accuracy, cost per correct task not lower (RC 3/3, $0.2651; json_unified_delta 3/3, $0.2237)
- gemini-hydrogen / sec_top_failed_ip: vs json_unified_delta: same accuracy, cost per correct task not lower (RC 3/3, $0.0603; json_unified_delta 3/3, $0.0533)
- gemini-hydrogen / sec_users_from_ip: vs json_unified_delta: same accuracy, cost per correct task not lower (RC 3/3, $0.0550; json_unified_delta 3/3, $0.0509)
- gemini-hydrogen / shop_cheapest_audio: vs json_unified_delta: same accuracy, cost per correct task not lower (RC 3/3, $0.0570; json_unified_delta 3/3, $0.0419)
- gemini-hydrogen / shop_out_of_stock: vs raw_json: lower accuracy (RC 0/3, n/a; raw_json 2/3, $1.6209)
- gemini-hydrogen / shop_out_of_stock: vs toon: lower accuracy (RC 0/3, n/a; toon 2/3, $1.3230)
- gemini-hydrogen / shop_out_of_stock: vs json_unified_delta: both had no correct run (RC 0/3, n/a; json_unified_delta 0/3, n/a)

### jdogo_4_0_rc proxy routes and query checks

| Model | Task | Routes (summed) | jdogo_query verified | Tools called |
|---|---|---|---|---|
| gemini-hydrogen | fin_sum_travel | lazy_handle=1, virtualToolCalls=4, virtualQueryVerified=3 | 3/3 | {"list_transactions": 1, "jdogo_ctx": 4} |
| gemini-hydrogen | fin_top_category | lazy_handle=1, virtualToolCalls=5, virtualQueryVerified=4 | 4/5 | {"list_transactions": 1, "jdogo_ctx": 5} |
| gemini-hydrogen | fin_disputed_accounts | lazy_handle=1, virtualToolCalls=2, virtualQueryVerified=1 | 1/2 | {"list_transactions": 1, "jdogo_ctx": 2} |
| gemini-hydrogen | fin_avg_pending_usd | lazy_handle=1, virtualToolCalls=3, virtualQueryVerified=3 | 3/3 | {"list_transactions": 1, "jdogo_ctx": 3} |
| gemini-hydrogen | k8s_billing_failing | lazy_handle=1, virtualToolCalls=4, virtualQueryVerified=3 | 3/4 | {"list_pods": 1, "jdogo_ctx": 4} |
| gemini-hydrogen | k8s_most_restarts | lazy_handle=1, virtualToolCalls=2, virtualQueryVerified=1 | 1/1 | {"list_pods": 1, "jdogo_ctx": 2} |
| gemini-hydrogen | k8s_oom_namespace | lazy_handle=1, virtualToolCalls=5, virtualQueryVerified=4 | 4/5 | {"list_pods": 1, "jdogo_ctx": 5} |
| gemini-hydrogen | sec_top_failed_ip | lazy_handle=1, virtualToolCalls=5 | 0/5 | {"list_auth_events": 1, "jdogo_ctx": 5} |
| gemini-hydrogen | sec_users_from_ip | lazy_handle=1, virtualToolCalls=3, virtualQueryVerified=1 | 1/1 | {"list_auth_events": 1, "jdogo_ctx": 3} |
| gemini-hydrogen | longpoll_changes | lazy_handle=1, delta_unchanged=16, delta_patch=4, virtualToolCalls=1 | 0/0 | {"poll_catalogue": 21, "jdogo_ctx": 1} |
| gemini-hydrogen | shop_out_of_stock | lazy_handle=1, delta_unchanged=1, delta_patch=1, virtualToolCalls=5, virtualQueryVerified=3 | 3/3 | {"list_products": 3, "jdogo_ctx": 5} |
| gemini-hydrogen | shop_cheapest_audio | lazy_handle=1, virtualToolCalls=3, virtualQueryVerified=2 | 2/2 | {"list_products": 1, "jdogo_ctx": 3} |
| gemini-hydrogen | recover_stock_count | lazy_handle=1, delta_unchanged=1, delta_patch=2, virtualToolCalls=5, virtualQueryVerified=4 | 4/4 | {"list_products": 4, "jdogo_ctx": 5} |
| gemini-hydrogen | handoff_sum | lazy_handle=1, virtualToolCalls=1, virtualQueryVerified=1 | 1/1 | {"jdogo_ctx": 1} |
| gemini-hydrogen | nested_country | lazy_handle=1, virtualToolCalls=2 | 0/1 | {"list_orders": 1, "jdogo_ctx": 2} |
| gemini-hydrogen | nested_sku_qty | lazy_handle=1, virtualToolCalls=2 | 0/1 | {"list_orders": 1, "jdogo_ctx": 2} |
| gemini-hydrogen | small_flag |  | 0/0 | {"get_feature_flags": 1} |
| gemini-hydrogen | small_sev1 |  | 0/0 | {"list_incidents": 1} |
| gemini-hydrogen | adv_injection_count | lazy_handle=1, virtualToolCalls=2, virtualQueryVerified=1 | 1/2 | {"list_tickets": 1, "jdogo_ctx": 2} |
| gemini-hydrogen | adv_malformed_avg | lazy_handle=1, virtualToolCalls=4, virtualQueryVerified=3 | 3/3 | {"list_readings": 1, "jdogo_ctx": 4} |
| gemini-hydrogen | fin_sum_travel | lazy_handle=1, virtualToolCalls=4, virtualQueryVerified=3 | 3/3 | {"list_transactions": 1, "jdogo_ctx": 4} |
| gemini-hydrogen | fin_top_category | lazy_handle=1, virtualToolCalls=10, virtualQueryVerified=9 | 9/10 | {"list_transactions": 1, "jdogo_ctx": 10} |
| gemini-hydrogen | fin_disputed_accounts | lazy_handle=1, virtualToolCalls=3, virtualQueryVerified=1 | 1/2 | {"list_transactions": 1, "jdogo_ctx": 3} |
| gemini-hydrogen | fin_avg_pending_usd | lazy_handle=1, virtualToolCalls=3, virtualQueryVerified=3 | 3/3 | {"list_transactions": 1, "jdogo_ctx": 3} |
| gemini-hydrogen | k8s_billing_failing | lazy_handle=1, virtualToolCalls=2, virtualQueryVerified=1 | 1/2 | {"list_pods": 1, "jdogo_ctx": 2} |
| gemini-hydrogen | k8s_most_restarts | lazy_handle=1, virtualToolCalls=1, virtualQueryVerified=1 | 1/1 | {"list_pods": 1, "jdogo_ctx": 1} |
| gemini-hydrogen | k8s_oom_namespace | lazy_handle=1, virtualToolCalls=5, virtualQueryVerified=4 | 4/5 | {"list_pods": 1, "jdogo_ctx": 5} |
| gemini-hydrogen | sec_top_failed_ip | lazy_handle=1, virtualToolCalls=9, virtualQueryVerified=2 | 2/9 | {"list_auth_events": 1, "jdogo_ctx": 9} |
| gemini-hydrogen | sec_users_from_ip | lazy_handle=1, virtualToolCalls=5, virtualQueryVerified=1 | 1/4 | {"list_auth_events": 1, "jdogo_ctx": 5} |
| gemini-hydrogen | longpoll_changes | lazy_handle=1, delta_unchanged=15, delta_patch=4, virtualToolCalls=1 | 0/0 | {"poll_catalogue": 20, "jdogo_ctx": 1} |
| gemini-hydrogen | shop_out_of_stock | lazy_handle=1, delta_unchanged=1, delta_patch=1, virtualToolCalls=4, virtualQueryVerified=3 | 3/3 | {"list_products": 3, "jdogo_ctx": 4} |
| gemini-hydrogen | shop_cheapest_audio | lazy_handle=1, virtualToolCalls=2, virtualQueryVerified=1 | 1/1 | {"list_products": 1, "jdogo_ctx": 2} |
| gemini-hydrogen | recover_stock_count | lazy_handle=1, delta_unchanged=1, delta_patch=2, virtualToolCalls=5, virtualQueryVerified=4 | 4/4 | {"list_products": 4, "jdogo_ctx": 5} |
| gemini-hydrogen | handoff_sum | lazy_handle=1, virtualToolCalls=1, virtualQueryVerified=1 | 1/1 | {"jdogo_ctx": 1} |
| gemini-hydrogen | nested_country | lazy_handle=1, virtualToolCalls=3 | 0/2 | {"list_orders": 1, "jdogo_ctx": 3} |
| gemini-hydrogen | nested_sku_qty | lazy_handle=1, virtualToolCalls=5 | 0/1 | {"list_orders": 1, "jdogo_ctx": 5} |
| gemini-hydrogen | small_flag |  | 0/0 | {"get_feature_flags": 1} |
| gemini-hydrogen | small_sev1 |  | 0/0 | {"list_incidents": 1} |
| gemini-hydrogen | adv_injection_count | lazy_handle=1, virtualToolCalls=2, virtualQueryVerified=1 | 1/2 | {"list_tickets": 1, "jdogo_ctx": 2} |
| gemini-hydrogen | adv_malformed_avg | lazy_handle=1, virtualToolCalls=4, virtualQueryVerified=3 | 3/3 | {"list_readings": 1, "jdogo_ctx": 4} |
| gemini-hydrogen | fin_sum_travel | lazy_handle=1, virtualToolCalls=2, virtualQueryVerified=2 | 2/2 | {"list_transactions": 1, "jdogo_ctx": 2} |
| gemini-hydrogen | fin_top_category | lazy_handle=1, virtualToolCalls=5, virtualQueryVerified=3 | 3/4 | {"list_transactions": 1, "jdogo_ctx": 5} |
| gemini-hydrogen | fin_disputed_accounts | lazy_handle=1, virtualToolCalls=2, virtualQueryVerified=1 | 1/2 | {"list_transactions": 1, "jdogo_ctx": 2} |
| gemini-hydrogen | fin_avg_pending_usd | lazy_handle=1, virtualToolCalls=3, virtualQueryVerified=3 | 3/3 | {"list_transactions": 1, "jdogo_ctx": 3} |
| gemini-hydrogen | k8s_billing_failing | lazy_handle=1, virtualToolCalls=2, virtualQueryVerified=1 | 1/2 | {"list_pods": 1, "jdogo_ctx": 2} |
| gemini-hydrogen | k8s_most_restarts | lazy_handle=1, virtualToolCalls=2, virtualQueryVerified=1 | 1/1 | {"list_pods": 1, "jdogo_ctx": 2} |
| gemini-hydrogen | k8s_oom_namespace | lazy_handle=1, virtualToolCalls=5, virtualQueryVerified=4 | 4/5 | {"list_pods": 1, "jdogo_ctx": 5} |
| gemini-hydrogen | sec_top_failed_ip | lazy_handle=1, virtualToolCalls=4 | 0/4 | {"list_auth_events": 1, "jdogo_ctx": 4} |
| gemini-hydrogen | sec_users_from_ip | lazy_handle=1, virtualToolCalls=4, virtualQueryVerified=3 | 3/3 | {"list_auth_events": 1, "jdogo_ctx": 4} |
| gemini-hydrogen | longpoll_changes | lazy_handle=1, delta_unchanged=16, delta_patch=4, virtualToolCalls=1 | 0/0 | {"poll_catalogue": 21, "jdogo_ctx": 1} |
| gemini-hydrogen | shop_out_of_stock | lazy_handle=1, delta_unchanged=1, delta_patch=1, virtualToolCalls=3, virtualQueryVerified=2 | 2/2 | {"list_products": 3, "jdogo_ctx": 3} |
| gemini-hydrogen | shop_cheapest_audio | lazy_handle=1, virtualToolCalls=3, virtualQueryVerified=2 | 2/2 | {"list_products": 1, "jdogo_ctx": 3} |
| gemini-hydrogen | recover_stock_count | lazy_handle=1, delta_unchanged=1, delta_patch=2, virtualToolCalls=4, virtualQueryVerified=4 | 4/4 | {"list_products": 4, "jdogo_ctx": 4} |
| gemini-hydrogen | handoff_sum | lazy_handle=1, virtualToolCalls=1, virtualQueryVerified=1 | 1/1 | {"jdogo_ctx": 1} |
| gemini-hydrogen | nested_country | lazy_handle=1, virtualToolCalls=3 | 0/2 | {"list_orders": 1, "jdogo_ctx": 3} |
| gemini-hydrogen | nested_sku_qty | lazy_handle=1, virtualToolCalls=3 | 0/1 | {"list_orders": 1, "jdogo_ctx": 3} |
| gemini-hydrogen | small_flag |  | 0/0 | {"get_feature_flags": 1} |
| gemini-hydrogen | small_sev1 |  | 0/0 | {"list_incidents": 1} |
| gemini-hydrogen | adv_injection_count | lazy_handle=1, virtualToolCalls=1, virtualQueryVerified=1 | 1/1 | {"list_tickets": 1, "jdogo_ctx": 1} |
| gemini-hydrogen | adv_malformed_avg | lazy_handle=1, virtualToolCalls=3, virtualQueryVerified=2 | 2/2 | {"list_readings": 1, "jdogo_ctx": 3} |

### Failed runs

- gemini-hydrogen / json_unified_delta / shop_out_of_stock: answer `ANSWER: SKU-0017, SKU-0203`
- gemini-hydrogen / toon / nested_country: answer `ANSWER: 51`
- gemini-hydrogen / jdogo_4_0_rc / shop_out_of_stock: answer `ANSWER: SKU-0017, SKU-0203`
- gemini-hydrogen / jdogo_4_0_rc / shop_out_of_stock: answer `ANSWER: SKU-0017, SKU-0203`
- gemini-hydrogen / json_unified_delta / shop_out_of_stock: answer `ANSWER: SKU-0017, SKU-0203`
- gemini-hydrogen / toon / shop_out_of_stock: answer `ANSWER: SKU-0017, SKU-0203`
- gemini-hydrogen / raw_json / shop_out_of_stock: answer `ANSWER: SKU-0017, SKU-0203`
- gemini-hydrogen / raw_json / k8s_billing_failing: answer `ANSWER: 87`
- gemini-hydrogen / raw_json / sec_users_from_ip: answer `ANSWER: 80`
- gemini-hydrogen / jdogo_4_0_rc / shop_out_of_stock: answer `ANSWER: SKU-0017, SKU-0203`
- gemini-hydrogen / json_unified_delta / shop_out_of_stock: answer `ANSWER: SKU-0017, SKU-0203`
