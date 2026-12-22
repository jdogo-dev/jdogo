# JDogo adaptive MCP proxy: live agent benchmark

Built 2026-12-22 13:54 from `results/raw_runs.jsonl` (240 runs). Every figure below is computed from that file by `report.py`.

Agents are the local CLIs on the user's own accounts (Claude Code, Codex, Gemini CLI), each answering through one MCP server. Multi-turn tasks resume the same CLI session, so earlier turns are re-sent and billed. One MCP stack per run stays alive across the CLI's invocations, as in an interactive session.

**Cost source per model:** codex: tokens x list price (results/prices.json)

Input tokens include each CLI's own system prompt and tool definitions, re-sent every agent turn; they are large and the same in every arm. Tool-output tokens are what the MCP layer sent, counted with o200k_base (an estimate for Claude and Gemini).

### All runs

| Group | Arm | Runs | Correct | Input tokens | Uncached input tokens | Output tokens | Tool-output tokens (o200k) | Cost USD | Avg agent turns | Avg tool calls | Avg latency s | Cost per correct task | vs raw_json | vs fair_json_query |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| all | raw_json | 60 | 57 (95%) | 34,411,522 | 2,373,082 | 66,952 | 6,773,801 | $4.3098 | 2.3 | 3.0 | 22 | $0.0756 | — | n/a |
| all | toon | 60 | 60 (100%) | 30,568,709 | 2,082,613 | 82,775 | 4,587,642 | $3.9208 | 2.3 | 3.0 | 22 | $0.0653 | -13.6% | n/a |
| all | jdogo_4_0_rc | 60 | 57 (95%) | 23,303,821 | 708,466 | 59,922 | 425,105 | $2.1378 | 2.3 | 3.9 | 23 | $0.0375 | -50.4% | n/a |
| all | json_unified_delta | 60 | 57 (95%) | 23,416,118 | 784,699 | 66,572 | 174,566 | $2.2491 | 2.3 | 4.2 | 24 | $0.0395 | -47.8% | n/a |

Tasks left out of the next table, because their wording decides the answer:

- `shop_out_of_stock`: turn 4 asks what went out of stock since the first check but never asks for a fresh check, and the data changes after check 3; arms that answer from their three checks are marked wrong. The reworded shop_out_of_stock_v2 asks for the fresh check, and every arm answered it correctly (round 5).

### By model, without those tasks

| Group | Arm | Runs | Correct | Input tokens | Uncached input tokens | Output tokens | Tool-output tokens (o200k) | Cost USD | Avg agent turns | Avg tool calls | Avg latency s | Cost per correct task | vs raw_json | vs fair_json_query |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| codex | raw_json | 57 | 57 (100%) | 33,072,075 | 2,169,752 | 63,612 | 6,654,389 | $4.0329 | 2.2 | 3.0 | 21 | $0.0708 | — | n/a |
| codex | toon | 57 | 57 (100%) | 29,369,898 | 1,948,106 | 79,455 | 4,482,858 | $3.7165 | 2.2 | 2.9 | 21 | $0.0652 | -7.8% | n/a |
| codex | jdogo_4_0_rc | 57 | 57 (100%) | 22,190,081 | 667,285 | 56,810 | 424,088 | $2.0275 | 2.2 | 3.8 | 22 | $0.0356 | -49.7% | n/a |
| codex | json_unified_delta | 57 | 57 (100%) | 21,937,755 | 734,492 | 61,819 | 173,279 | $2.1037 | 2.2 | 4.0 | 23 | $0.0369 | -47.8% | n/a |

### By model

| Group | Arm | Runs | Correct | Input tokens | Uncached input tokens | Output tokens | Tool-output tokens (o200k) | Cost USD | Avg agent turns | Avg tool calls | Avg latency s | Cost per correct task | vs raw_json | vs fair_json_query |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| codex | raw_json | 60 | 57 (95%) | 34,411,522 | 2,373,082 | 66,952 | 6,773,801 | $4.3098 | 2.3 | 3.0 | 22 | $0.0756 | — | n/a |
| codex | toon | 60 | 60 (100%) | 30,568,709 | 2,082,613 | 82,775 | 4,587,642 | $3.9208 | 2.3 | 3.0 | 22 | $0.0653 | -13.6% | n/a |
| codex | jdogo_4_0_rc | 60 | 57 (95%) | 23,303,821 | 708,466 | 59,922 | 425,105 | $2.1378 | 2.3 | 3.9 | 23 | $0.0375 | -50.4% | n/a |
| codex | json_unified_delta | 60 | 57 (95%) | 23,416,118 | 784,699 | 66,572 | 174,566 | $2.2491 | 2.3 | 4.2 | 24 | $0.0395 | -47.8% | n/a |

### By workload and task

| Group | Arm | Runs | Correct | Input tokens | Uncached input tokens | Output tokens | Tool-output tokens (o200k) | Cost USD | Avg agent turns | Avg tool calls | Avg latency s | Cost per correct task | vs raw_json | vs fair_json_query |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| h_auth / sec_top_failed_ip | raw_json | 3 | 3 (100%) | 259,455 | 52,907 | 779 | 600,318 | $0.0671 | 1.0 | 2.0 | 14 | $0.0224 | — | n/a |
| h_auth / sec_top_failed_ip | toon | 3 | 3 (100%) | 306,175 | 78,193 | 851 | 444,318 | $0.0938 | 1.0 | 2.0 | 15 | $0.0313 | +39.8% | n/a |
| h_auth / sec_top_failed_ip | jdogo_4_0_rc | 3 | 3 (100%) | 147,205 | 18,086 | 597 | 8,454 | $0.0275 | 1.0 | 2.0 | 13 | $0.0092 | -59.0% | n/a |
| h_auth / sec_top_failed_ip | json_unified_delta | 3 | 3 (100%) | 183,207 | 10,258 | 808 | 928 | $0.0229 | 1.0 | 2.3 | 15 | $0.0076 | -65.8% | n/a |
| h_auth / sec_users_from_ip | raw_json | 3 | 3 (100%) | 259,414 | 52,798 | 659 | 600,318 | $0.0664 | 1.0 | 2.0 | 13 | $0.0221 | — | n/a |
| h_auth / sec_users_from_ip | toon | 3 | 3 (100%) | 306,259 | 76,138 | 803 | 444,318 | $0.0917 | 1.0 | 2.0 | 15 | $0.0306 | +38.0% | n/a |
| h_auth / sec_users_from_ip | jdogo_4_0_rc | 3 | 3 (100%) | 141,340 | 10,969 | 557 | 981 | $0.0203 | 1.0 | 2.0 | 13 | $0.0068 | -69.5% | n/a |
| h_auth / sec_users_from_ip | json_unified_delta | 3 | 3 (100%) | 219,881 | 19,498 | 1,087 | 727 | $0.0350 | 1.0 | 3.3 | 20 | $0.0117 | -47.4% | n/a |
| h_fin / fin_avg_pending_usd | raw_json | 3 | 3 (100%) | 194,959 | 39,767 | 611 | 421,020 | $0.0506 | 1.0 | 2.0 | 11 | $0.0169 | — | n/a |
| h_fin / fin_avg_pending_usd | toon | 3 | 3 (100%) | 247,793 | 66,059 | 744 | 275,676 | $0.0789 | 1.0 | 2.0 | 12 | $0.0263 | +55.9% | n/a |
| h_fin / fin_avg_pending_usd | jdogo_4_0_rc | 3 | 3 (100%) | 149,357 | 18,898 | 538 | 954 | $0.0281 | 1.0 | 2.0 | 13 | $0.0094 | -44.4% | n/a |
| h_fin / fin_avg_pending_usd | json_unified_delta | 3 | 3 (100%) | 157,088 | 11,622 | 624 | 621 | $0.0220 | 1.0 | 2.0 | 12 | $0.0073 | -56.5% | n/a |
| h_fin / fin_disputed_accounts | raw_json | 3 | 3 (100%) | 201,560 | 41,918 | 533 | 421,020 | $0.0526 | 1.0 | 2.0 | 11 | $0.0175 | — | n/a |
| h_fin / fin_disputed_accounts | toon | 3 | 3 (100%) | 253,475 | 67,973 | 614 | 275,676 | $0.0803 | 1.0 | 2.0 | 10 | $0.0268 | +52.8% | n/a |
| h_fin / fin_disputed_accounts | jdogo_4_0_rc | 3 | 3 (100%) | 144,421 | 11,928 | 502 | 927 | $0.0211 | 1.0 | 2.0 | 13 | $0.0070 | -59.9% | n/a |
| h_fin / fin_disputed_accounts | json_unified_delta | 3 | 3 (100%) | 139,378 | 10,430 | 517 | 609 | $0.0195 | 1.0 | 2.0 | 11 | $0.0065 | -63.0% | n/a |
| h_fin / fin_sum_travel | raw_json | 3 | 3 (100%) | 195,319 | 48,639 | 763 | 421,020 | $0.0598 | 1.0 | 2.0 | 13 | $0.0199 | — | n/a |
| h_fin / fin_sum_travel | toon | 3 | 3 (100%) | 246,309 | 65,631 | 830 | 275,676 | $0.0788 | 1.0 | 2.0 | 13 | $0.0263 | +31.8% | n/a |
| h_fin / fin_sum_travel | jdogo_4_0_rc | 3 | 3 (100%) | 185,640 | 19,502 | 743 | 1,041 | $0.0315 | 1.0 | 2.0 | 16 | $0.0105 | -47.3% | n/a |
| h_fin / fin_sum_travel | json_unified_delta | 3 | 3 (100%) | 248,966 | 22,765 | 1,458 | 736 | $0.0414 | 1.0 | 4.3 | 21 | $0.0138 | -30.8% | n/a |
| h_fin / fin_top_category | raw_json | 3 | 3 (100%) | 195,076 | 40,274 | 952 | 421,020 | $0.0528 | 1.0 | 2.0 | 14 | $0.0176 | — | n/a |
| h_fin / fin_top_category | toon | 3 | 3 (100%) | 246,764 | 66,016 | 999 | 275,676 | $0.0800 | 1.0 | 2.0 | 14 | $0.0267 | +51.7% | n/a |
| h_fin / fin_top_category | jdogo_4_0_rc | 3 | 3 (100%) | 274,508 | 33,991 | 1,647 | 282,040 | $0.0543 | 1.0 | 4.3 | 22 | $0.0181 | +2.8% | n/a |
| h_fin / fin_top_category | json_unified_delta | 3 | 3 (100%) | 244,038 | 16,058 | 1,232 | 1,045 | $0.0336 | 1.0 | 3.3 | 18 | $0.0112 | -36.3% | n/a |
| h_flags / small_flag | raw_json | 3 | 3 (100%) | 96,045 | 6,376 | 283 | 369 | $0.0123 | 1.0 | 1.0 | 8 | $0.0041 | — | n/a |
| h_flags / small_flag | toon | 3 | 3 (100%) | 96,033 | 6,377 | 293 | 369 | $0.0123 | 1.0 | 1.0 | 9 | $0.0041 | +0.4% | n/a |
| h_flags / small_flag | jdogo_4_0_rc | 3 | 3 (100%) | 97,611 | 6,818 | 297 | 369 | $0.0128 | 1.0 | 1.0 | 8 | $0.0043 | +4.6% | n/a |
| h_flags / small_flag | json_unified_delta | 3 | 3 (100%) | 96,043 | 8,050 | 294 | 369 | $0.0139 | 1.0 | 1.0 | 9 | $0.0046 | +13.4% | n/a |
| h_incidents / small_sev1 | raw_json | 3 | 3 (100%) | 96,277 | 6,615 | 305 | 549 | $0.0126 | 1.0 | 1.0 | 8 | $0.0042 | — | n/a |
| h_incidents / small_sev1 | toon | 3 | 3 (100%) | 96,267 | 6,617 | 306 | 549 | $0.0126 | 1.0 | 1.0 | 8 | $0.0042 | +0.1% | n/a |
| h_incidents / small_sev1 | jdogo_4_0_rc | 3 | 3 (100%) | 97,819 | 7,036 | 291 | 549 | $0.0130 | 1.0 | 1.0 | 9 | $0.0043 | +3.2% | n/a |
| h_incidents / small_sev1 | json_unified_delta | 3 | 3 (100%) | 96,263 | 8,408 | 295 | 549 | $0.0143 | 1.0 | 1.0 | 8 | $0.0048 | +13.1% | n/a |
| h_longpoll / longpoll_changes | raw_json | 3 | 3 (100%) | 28,178,039 | 1,164,570 | 50,860 | 522,981 | $2.7695 | 21.0 | 21.0 | 176 | $0.9232 | — | n/a |
| h_longpoll / longpoll_changes | toon | 3 | 3 (100%) | 24,476,103 | 863,366 | 66,038 | 344,178 | $2.3742 | 21.0 | 21.0 | 169 | $0.7914 | -14.3% | n/a |
| h_longpoll / longpoll_changes | jdogo_4_0_rc | 3 | 3 (100%) | 18,282,102 | 304,832 | 41,783 | 3,094 | $1.4126 | 21.0 | 21.0 | 142 | $0.4709 | -49.0% | n/a |
| h_longpoll / longpoll_changes | json_unified_delta | 3 | 3 (100%) | 17,553,349 | 408,858 | 44,590 | 49,607 | $1.4890 | 21.0 | 24.3 | 151 | $0.4963 | -46.2% | n/a |
| h_nested / nested_country | raw_json | 3 | 3 (100%) | 223,943 | 49,205 | 538 | 145,992 | $0.0606 | 1.0 | 2.0 | 12 | $0.0202 | — | n/a |
| h_nested / nested_country | toon | 3 | 3 (100%) | 223,437 | 55,675 | 602 | 152,778 | $0.0671 | 1.0 | 2.0 | 12 | $0.0224 | +10.6% | n/a |
| h_nested / nested_country | jdogo_4_0_rc | 3 | 3 (100%) | 139,575 | 10,342 | 499 | 1,020 | $0.0193 | 1.0 | 2.0 | 14 | $0.0064 | -68.2% | n/a |
| h_nested / nested_country | json_unified_delta | 3 | 3 (100%) | 247,543 | 26,768 | 1,169 | 31,622 | $0.0437 | 1.0 | 5.3 | 18 | $0.0146 | -28.0% | n/a |
| h_nested / nested_sku_qty | raw_json | 3 | 3 (100%) | 208,128 | 46,236 | 635 | 145,992 | $0.0575 | 1.0 | 2.0 | 12 | $0.0192 | — | n/a |
| h_nested / nested_sku_qty | toon | 3 | 3 (100%) | 223,584 | 53,744 | 642 | 152,778 | $0.0654 | 1.0 | 2.0 | 11 | $0.0218 | +13.8% | n/a |
| h_nested / nested_sku_qty | jdogo_4_0_rc | 3 | 3 (100%) | 283,548 | 52,028 | 1,292 | 98,322 | $0.0701 | 1.0 | 3.7 | 18 | $0.0234 | +21.8% | n/a |
| h_nested / nested_sku_qty | json_unified_delta | 3 | 3 (100%) | 277,661 | 48,098 | 1,153 | 75,606 | $0.0653 | 1.0 | 5.7 | 17 | $0.0218 | +13.6% | n/a |
| h_orders / handoff_sum | raw_json | 3 | 3 (100%) | 719,580 | 171,239 | 657 | 218,136 | $0.2019 | 1.0 | 1.3 | 12 | $0.0673 | — | n/a |
| h_orders / handoff_sum | toon | 3 | 3 (100%) | 625,944 | 142,214 | 745 | 150,084 | $0.1701 | 1.0 | 1.3 | 12 | $0.0567 | -15.8% | n/a |
| h_orders / handoff_sum | jdogo_4_0_rc | 3 | 3 (100%) | 101,029 | 8,355 | 399 | 524 | $0.0150 | 1.0 | 1.0 | 8 | $0.0050 | -92.6% | n/a |
| h_orders / handoff_sum | json_unified_delta | 3 | 3 (100%) | 143,001 | 13,333 | 475 | 57 | $0.0222 | 1.0 | 1.0 | 11 | $0.0074 | -89.0% | n/a |
| h_pods / k8s_billing_failing | raw_json | 3 | 3 (100%) | 211,147 | 41,400 | 610 | 795,162 | $0.0529 | 1.0 | 2.0 | 13 | $0.0176 | — | n/a |
| h_pods / k8s_billing_failing | toon | 3 | 3 (100%) | 215,465 | 58,219 | 724 | 498,666 | $0.0697 | 1.0 | 2.0 | 14 | $0.0232 | +31.7% | n/a |
| h_pods / k8s_billing_failing | jdogo_4_0_rc | 3 | 3 (100%) | 173,635 | 10,570 | 569 | 780 | $0.0216 | 1.0 | 2.0 | 13 | $0.0072 | -59.3% | n/a |
| h_pods / k8s_billing_failing | json_unified_delta | 3 | 3 (100%) | 200,453 | 10,968 | 680 | 642 | $0.0238 | 1.0 | 2.0 | 15 | $0.0079 | -55.0% | n/a |
| h_pods / k8s_most_restarts | raw_json | 3 | 3 (100%) | 192,060 | 38,320 | 543 | 795,162 | $0.0487 | 1.0 | 2.0 | 11 | $0.0162 | — | n/a |
| h_pods / k8s_most_restarts | toon | 3 | 3 (100%) | 211,581 | 48,875 | 617 | 498,666 | $0.0601 | 1.0 | 2.0 | 12 | $0.0200 | +23.3% | n/a |
| h_pods / k8s_most_restarts | jdogo_4_0_rc | 3 | 3 (100%) | 168,949 | 9,325 | 545 | 711 | $0.0200 | 1.0 | 2.0 | 14 | $0.0067 | -58.9% | n/a |
| h_pods / k8s_most_restarts | json_unified_delta | 3 | 3 (100%) | 197,811 | 8,694 | 676 | 642 | $0.0215 | 1.0 | 2.0 | 15 | $0.0072 | -55.8% | n/a |
| h_pods / k8s_oom_namespace | raw_json | 3 | 3 (100%) | 192,116 | 38,424 | 615 | 795,162 | $0.0492 | 1.0 | 2.0 | 11 | $0.0164 | — | n/a |
| h_pods / k8s_oom_namespace | toon | 3 | 3 (100%) | 225,745 | 49,027 | 761 | 498,666 | $0.0617 | 1.0 | 2.0 | 12 | $0.0206 | +25.4% | n/a |
| h_pods / k8s_oom_namespace | jdogo_4_0_rc | 3 | 3 (100%) | 303,618 | 29,076 | 1,435 | 17,205 | $0.0500 | 1.0 | 10.0 | 23 | $0.0167 | +1.6% | n/a |
| h_pods / k8s_oom_namespace | json_unified_delta | 3 | 3 (100%) | 198,054 | 10,980 | 763 | 933 | $0.0241 | 1.0 | 2.0 | 14 | $0.0080 | -50.9% | n/a |
| h_sensors / adv_malformed_avg | raw_json | 3 | 3 (100%) | 191,362 | 39,382 | 608 | 54,786 | $0.0500 | 1.0 | 2.0 | 11 | $0.0167 | — | n/a |
| h_sensors / adv_malformed_avg | toon | 3 | 3 (100%) | 162,592 | 31,222 | 788 | 33,162 | $0.0417 | 1.0 | 2.0 | 13 | $0.0139 | -16.6% | n/a |
| h_sensors / adv_malformed_avg | jdogo_4_0_rc | 3 | 3 (100%) | 233,982 | 12,013 | 1,081 | 2,405 | $0.0285 | 1.0 | 4.0 | 18 | $0.0095 | -43.0% | n/a |
| h_sensors / adv_malformed_avg | json_unified_delta | 3 | 3 (100%) | 250,425 | 16,048 | 1,052 | 6,231 | $0.0330 | 1.0 | 3.0 | 17 | $0.0110 | -34.0% | n/a |
| h_shop / recover_stock_count | raw_json | 3 | 3 (100%) | 1,076,758 | 217,009 | 2,583 | 172,484 | $0.2729 | 4.0 | 4.3 | 33 | $0.0910 | — | n/a |
| h_shop / recover_stock_count | toon | 3 | 3 (100%) | 920,856 | 155,054 | 2,156 | 104,784 | $0.2041 | 4.0 | 4.0 | 32 | $0.0680 | -25.2% | n/a |
| h_shop / recover_stock_count | jdogo_4_0_rc | 3 | 3 (100%) | 882,847 | 81,008 | 2,637 | 1,239 | $0.1343 | 4.0 | 6.0 | 37 | $0.0448 | -50.8% | n/a |
| h_shop / recover_stock_count | json_unified_delta | 3 | 3 (100%) | 1,028,303 | 52,194 | 3,310 | 1,299 | $0.1175 | 4.0 | 7.0 | 43 | $0.0392 | -56.9% | n/a |
| h_shop / shop_cheapest_audio | raw_json | 3 | 3 (100%) | 204,220 | 44,226 | 600 | 79,608 | $0.0552 | 1.0 | 2.0 | 12 | $0.0184 | — | n/a |
| h_shop / shop_cheapest_audio | toon | 3 | 3 (100%) | 123,783 | 33,213 | 396 | 26,196 | $0.0397 | 1.0 | 1.0 | 9 | $0.0132 | -28.1% | n/a |
| h_shop / shop_cheapest_audio | jdogo_4_0_rc | 3 | 3 (100%) | 211,747 | 12,467 | 830 | 2,645 | $0.0266 | 1.0 | 3.0 | 15 | $0.0089 | -51.9% | n/a |
| h_shop / shop_cheapest_audio | json_unified_delta | 3 | 3 (100%) | 248,087 | 16,324 | 963 | 645 | $0.0327 | 1.0 | 3.0 | 17 | $0.0109 | -40.7% | n/a |
| h_shop / shop_out_of_stock | raw_json | 3 | 0 (0%) | 1,339,447 | 203,330 | 3,340 | 119,412 | $0.2768 | 4.0 | 3.0 | 32 | no correct run | — | n/a |
| h_shop / shop_out_of_stock | toon | 3 | 3 (100%) | 1,198,811 | 134,507 | 3,320 | 104,784 | $0.2043 | 4.0 | 4.0 | 33 | $0.0681 | n/a | n/a |
| h_shop / shop_out_of_stock | jdogo_4_0_rc | 3 | 0 (0%) | 1,113,740 | 41,181 | 3,112 | 1,017 | $0.1104 | 4.0 | 5.0 | 32 | no correct run | n/a | n/a |
| h_shop / shop_out_of_stock | json_unified_delta | 3 | 0 (0%) | 1,478,363 | 50,207 | 4,753 | 1,287 | $0.1454 | 4.0 | 8.0 | 43 | no correct run | n/a | n/a |
| h_tickets / adv_injection_count | raw_json | 3 | 3 (100%) | 176,617 | 30,447 | 478 | 43,290 | $0.0401 | 1.0 | 2.0 | 12 | $0.0134 | — | n/a |
| h_tickets / adv_injection_count | toon | 3 | 3 (100%) | 161,733 | 24,493 | 546 | 30,642 | $0.0341 | 1.0 | 2.0 | 10 | $0.0114 | -15.1% | n/a |
| h_tickets / adv_injection_count | jdogo_4_0_rc | 3 | 3 (100%) | 171,148 | 10,041 | 568 | 828 | $0.0209 | 1.0 | 2.0 | 13 | $0.0070 | -47.9% | n/a |
| h_tickets / adv_injection_count | json_unified_delta | 3 | 3 (100%) | 208,204 | 15,138 | 673 | 411 | $0.0282 | 1.0 | 2.0 | 14 | $0.0094 | -29.9% | n/a |

### Spread across repeats

Cost per correct task in each repeat. Records with `seeded_from` were reused from an earlier round, not run again.

| Model | Arm | Per repeat | Lowest | Highest | Reused repeats |
|---|---|---|---:|---:|---|
| codex | raw_json | 1: 19/20, $0.0906; 2: 19/20, $0.0675; 3: 19/20, $0.0687 | $0.0675 | $0.0906 | 1 |
| codex | toon | 1: 20/20, $0.0742; 2: 20/20, $0.0615; 3: 20/20, $0.0603 | $0.0603 | $0.0742 | 1 |
| codex | jdogo_4_0_rc | 1: 19/20, $0.0392; 2: 19/20, $0.0369; 3: 19/20, $0.0364 | $0.0364 | $0.0392 | none |
| codex | json_unified_delta | 1: 19/20, $0.0475; 2: 19/20, $0.0357; 3: 19/20, $0.0351 | $0.0351 | $0.0475 | 1 |

### Where jdogo_4_0_rc lost or tied

Per model and task, against the best other arm on accuracy, then cost per correct task.

- codex / fin_avg_pending_usd: vs json_unified_delta: same accuracy, cost per correct task not lower (RC 3/3, $0.0094; json_unified_delta 3/3, $0.0073)
- codex / fin_disputed_accounts: vs json_unified_delta: same accuracy, cost per correct task not lower (RC 3/3, $0.0070; json_unified_delta 3/3, $0.0065)
- codex / fin_top_category: vs raw_json: same accuracy, cost per correct task not lower (RC 3/3, $0.0181; raw_json 3/3, $0.0176)
- codex / fin_top_category: vs json_unified_delta: same accuracy, cost per correct task not lower (RC 3/3, $0.0181; json_unified_delta 3/3, $0.0112)
- codex / k8s_oom_namespace: vs raw_json: same accuracy, cost per correct task not lower (RC 3/3, $0.0167; raw_json 3/3, $0.0164)
- codex / k8s_oom_namespace: vs json_unified_delta: same accuracy, cost per correct task not lower (RC 3/3, $0.0167; json_unified_delta 3/3, $0.0080)
- codex / nested_sku_qty: vs raw_json: same accuracy, cost per correct task not lower (RC 3/3, $0.0234; raw_json 3/3, $0.0192)
- codex / nested_sku_qty: vs toon: same accuracy, cost per correct task not lower (RC 3/3, $0.0234; toon 3/3, $0.0218)
- codex / nested_sku_qty: vs json_unified_delta: same accuracy, cost per correct task not lower (RC 3/3, $0.0234; json_unified_delta 3/3, $0.0218)
- codex / recover_stock_count: vs json_unified_delta: same accuracy, cost per correct task not lower (RC 3/3, $0.0448; json_unified_delta 3/3, $0.0392)
- codex / sec_top_failed_ip: vs json_unified_delta: same accuracy, cost per correct task not lower (RC 3/3, $0.0092; json_unified_delta 3/3, $0.0076)
- codex / shop_out_of_stock: vs raw_json: both had no correct run (RC 0/3, n/a; raw_json 0/3, n/a)
- codex / shop_out_of_stock: vs toon: lower accuracy (RC 0/3, n/a; toon 3/3, $0.0681)
- codex / shop_out_of_stock: vs json_unified_delta: both had no correct run (RC 0/3, n/a; json_unified_delta 0/3, n/a)
- codex / small_flag: vs raw_json: same accuracy, cost per correct task not lower (RC 3/3, $0.0043; raw_json 3/3, $0.0041)
- codex / small_flag: vs toon: same accuracy, cost per correct task not lower (RC 3/3, $0.0043; toon 3/3, $0.0041)
- codex / small_sev1: vs raw_json: same accuracy, cost per correct task not lower (RC 3/3, $0.0043; raw_json 3/3, $0.0042)
- codex / small_sev1: vs toon: same accuracy, cost per correct task not lower (RC 3/3, $0.0043; toon 3/3, $0.0042)

### jdogo_4_0_rc proxy routes and query checks

| Model | Task | Routes (summed) | jdogo_query verified | Tools called |
|---|---|---|---|---|
| codex | fin_sum_travel | lazy_handle=1, virtualToolCalls=1, virtualQueryVerified=1 | 1/1 | {"list_transactions": 1, "jdogo_ctx": 1} |
| codex | fin_top_category | lazy_handle=1, virtualToolCalls=3 | 0/1 | {"list_transactions": 1, "jdogo_ctx": 3} |
| codex | fin_disputed_accounts | lazy_handle=1, virtualToolCalls=1, virtualQueryVerified=1 | 1/1 | {"list_transactions": 1, "jdogo_ctx": 1} |
| codex | fin_avg_pending_usd | lazy_handle=1, virtualToolCalls=1, virtualQueryVerified=1 | 1/1 | {"list_transactions": 1, "jdogo_ctx": 1} |
| codex | k8s_billing_failing | lazy_handle=1, virtualToolCalls=1, virtualQueryVerified=1 | 1/1 | {"list_pods": 1, "jdogo_ctx": 1} |
| codex | k8s_most_restarts | lazy_handle=1, virtualToolCalls=1, virtualQueryVerified=1 | 1/1 | {"list_pods": 1, "jdogo_ctx": 1} |
| codex | k8s_oom_namespace | lazy_handle=1, virtualToolCalls=13, virtualQueryVerified=8 | 8/10 | {"list_pods": 1, "jdogo_ctx": 13} |
| codex | sec_top_failed_ip | lazy_handle=1, virtualToolCalls=1 | 0/1 | {"list_auth_events": 1, "jdogo_ctx": 1} |
| codex | sec_users_from_ip | lazy_handle=1, virtualToolCalls=1, virtualQueryVerified=1 | 1/1 | {"list_auth_events": 1, "jdogo_ctx": 1} |
| codex | longpoll_changes | lazy_handle=1, delta_unchanged=15, delta_patch=4, virtualToolCalls=1 | 0/0 | {"poll_catalogue": 20, "jdogo_ctx": 1} |
| codex | shop_out_of_stock | lazy_handle=1, delta_unchanged=1, delta_patch=1, virtualToolCalls=2, virtualQueryVerified=1 | 1/1 | {"list_products": 3, "jdogo_ctx": 2} |
| codex | shop_cheapest_audio | lazy_handle=1, virtualToolCalls=2, virtualQueryVerified=1 | 1/1 | {"list_products": 1, "jdogo_ctx": 2} |
| codex | recover_stock_count | lazy_handle=1, delta_unchanged=1, delta_patch=2, virtualToolCalls=2, virtualQueryVerified=2 | 2/2 | {"list_products": 4, "jdogo_ctx": 2} |
| codex | handoff_sum | lazy_handle=1, virtualToolCalls=1, virtualQueryVerified=1 | 1/1 | {"jdogo_ctx": 1} |
| codex | nested_country | lazy_handle=1, virtualToolCalls=1 | 0/1 | {"list_orders": 1, "jdogo_ctx": 1} |
| codex | nested_sku_qty | lazy_handle=1, virtualToolCalls=3 | 0/1 | {"list_orders": 1, "jdogo_ctx": 3} |
| codex | small_flag |  | 0/0 | {"get_feature_flags": 1} |
| codex | small_sev1 |  | 0/0 | {"list_incidents": 1} |
| codex | adv_injection_count | lazy_handle=1, virtualToolCalls=1, virtualQueryVerified=1 | 1/1 | {"list_tickets": 1, "jdogo_ctx": 1} |
| codex | adv_malformed_avg | lazy_handle=1, virtualToolCalls=3, virtualQueryVerified=1 | 1/1 | {"list_readings": 1, "jdogo_ctx": 3} |
| codex | fin_sum_travel | lazy_handle=1, virtualToolCalls=1, virtualQueryVerified=1 | 1/1 | {"list_transactions": 1, "jdogo_ctx": 1} |
| codex | fin_top_category | lazy_handle=1, virtualToolCalls=3 | 0/1 | {"list_transactions": 1, "jdogo_ctx": 3} |
| codex | fin_disputed_accounts | lazy_handle=1, virtualToolCalls=1, virtualQueryVerified=1 | 1/1 | {"list_transactions": 1, "jdogo_ctx": 1} |
| codex | fin_avg_pending_usd | lazy_handle=1, virtualToolCalls=1, virtualQueryVerified=1 | 1/1 | {"list_transactions": 1, "jdogo_ctx": 1} |
| codex | k8s_billing_failing | lazy_handle=1, virtualToolCalls=1, virtualQueryVerified=1 | 1/1 | {"list_pods": 1, "jdogo_ctx": 1} |
| codex | k8s_most_restarts | lazy_handle=1, virtualToolCalls=1, virtualQueryVerified=1 | 1/1 | {"list_pods": 1, "jdogo_ctx": 1} |
| codex | k8s_oom_namespace | lazy_handle=1, virtualToolCalls=3, virtualQueryVerified=1 | 1/3 | {"list_pods": 1, "jdogo_ctx": 3} |
| codex | sec_top_failed_ip | lazy_handle=1, virtualToolCalls=1 | 0/1 | {"list_auth_events": 1, "jdogo_ctx": 1} |
| codex | sec_users_from_ip | lazy_handle=1, virtualToolCalls=1, virtualQueryVerified=1 | 1/1 | {"list_auth_events": 1, "jdogo_ctx": 1} |
| codex | longpoll_changes | lazy_handle=1, delta_unchanged=15, delta_patch=4, virtualToolCalls=1 | 0/0 | {"poll_catalogue": 20, "jdogo_ctx": 1} |
| codex | shop_out_of_stock | lazy_handle=1, delta_unchanged=1, delta_patch=1, virtualToolCalls=2, virtualQueryVerified=1 | 1/1 | {"list_products": 3, "jdogo_ctx": 2} |
| codex | shop_cheapest_audio | lazy_handle=1, virtualToolCalls=2 | 0/0 | {"list_products": 1, "jdogo_ctx": 2} |
| codex | recover_stock_count | lazy_handle=1, delta_unchanged=1, delta_patch=2, virtualToolCalls=2, virtualQueryVerified=2 | 2/2 | {"list_products": 4, "jdogo_ctx": 2} |
| codex | handoff_sum | lazy_handle=1, virtualToolCalls=1, virtualQueryVerified=1 | 1/1 | {"jdogo_ctx": 1} |
| codex | nested_country | lazy_handle=1, virtualToolCalls=1 | 0/1 | {"list_orders": 1, "jdogo_ctx": 1} |
| codex | nested_sku_qty | lazy_handle=1, virtualToolCalls=2 | 0/1 | {"list_orders": 1, "jdogo_ctx": 2} |
| codex | small_flag |  | 0/0 | {"get_feature_flags": 1} |
| codex | small_sev1 |  | 0/0 | {"list_incidents": 1} |
| codex | adv_injection_count | lazy_handle=1, virtualToolCalls=1, virtualQueryVerified=1 | 1/1 | {"list_tickets": 1, "jdogo_ctx": 1} |
| codex | adv_malformed_avg | lazy_handle=1, virtualToolCalls=3, virtualQueryVerified=1 | 1/1 | {"list_readings": 1, "jdogo_ctx": 3} |
| codex | fin_sum_travel | lazy_handle=1, virtualToolCalls=1, virtualQueryVerified=1 | 1/1 | {"list_transactions": 1, "jdogo_ctx": 1} |
| codex | fin_top_category | lazy_handle=1, virtualToolCalls=4 | 0/2 | {"list_transactions": 1, "jdogo_ctx": 4} |
| codex | fin_disputed_accounts | lazy_handle=1, virtualToolCalls=1, virtualQueryVerified=1 | 1/1 | {"list_transactions": 1, "jdogo_ctx": 1} |
| codex | fin_avg_pending_usd | lazy_handle=1, virtualToolCalls=1, virtualQueryVerified=1 | 1/1 | {"list_transactions": 1, "jdogo_ctx": 1} |
| codex | k8s_billing_failing | lazy_handle=1, virtualToolCalls=1, virtualQueryVerified=1 | 1/1 | {"list_pods": 1, "jdogo_ctx": 1} |
| codex | k8s_most_restarts | lazy_handle=1, virtualToolCalls=1, virtualQueryVerified=1 | 1/1 | {"list_pods": 1, "jdogo_ctx": 1} |
| codex | k8s_oom_namespace | lazy_handle=1, virtualToolCalls=11, virtualQueryVerified=8 | 8/10 | {"list_pods": 1, "jdogo_ctx": 11} |
| codex | sec_top_failed_ip | lazy_handle=1, virtualToolCalls=1 | 0/1 | {"list_auth_events": 1, "jdogo_ctx": 1} |
| codex | sec_users_from_ip | lazy_handle=1, virtualToolCalls=1, virtualQueryVerified=1 | 1/1 | {"list_auth_events": 1, "jdogo_ctx": 1} |
| codex | longpoll_changes | lazy_handle=1, delta_unchanged=15, delta_patch=4, virtualToolCalls=1 | 0/0 | {"poll_catalogue": 20, "jdogo_ctx": 1} |
| codex | shop_out_of_stock | lazy_handle=1, delta_unchanged=1, delta_patch=1, virtualToolCalls=2, virtualQueryVerified=1 | 1/1 | {"list_products": 3, "jdogo_ctx": 2} |
| codex | shop_cheapest_audio | lazy_handle=1, virtualToolCalls=2, virtualQueryVerified=1 | 1/1 | {"list_products": 1, "jdogo_ctx": 2} |
| codex | recover_stock_count | lazy_handle=1, delta_unchanged=1, delta_patch=2, virtualToolCalls=2, virtualQueryVerified=2 | 2/2 | {"list_products": 4, "jdogo_ctx": 2} |
| codex | handoff_sum | lazy_handle=1, virtualToolCalls=1, virtualQueryVerified=1 | 1/1 | {"jdogo_ctx": 1} |
| codex | nested_country | lazy_handle=1, virtualToolCalls=1 | 0/1 | {"list_orders": 1, "jdogo_ctx": 1} |
| codex | nested_sku_qty | lazy_handle=1, virtualToolCalls=3 | 0/1 | {"list_orders": 1, "jdogo_ctx": 3} |
| codex | small_flag |  | 0/0 | {"get_feature_flags": 1} |
| codex | small_sev1 |  | 0/0 | {"list_incidents": 1} |
| codex | adv_injection_count | lazy_handle=1, virtualToolCalls=1, virtualQueryVerified=1 | 1/1 | {"list_tickets": 1, "jdogo_ctx": 1} |
| codex | adv_malformed_avg | lazy_handle=1, virtualToolCalls=3, virtualQueryVerified=1 | 1/1 | {"list_readings": 1, "jdogo_ctx": 3} |

### Failed runs

- codex / raw_json / shop_out_of_stock: answer `ANSWER: Unable to determine.`
- codex / json_unified_delta / shop_out_of_stock: answer `ANSWER: SKU-0017, SKU-0203`
- codex / jdogo_4_0_rc / shop_out_of_stock: answer `ANSWER: SKU-0017, SKU-0203`
- codex / jdogo_4_0_rc / shop_out_of_stock: answer `ANSWER: SKU-0017, SKU-0203`
- codex / json_unified_delta / shop_out_of_stock: answer `ANSWER: SKU-0017, SKU-0203`
- codex / raw_json / shop_out_of_stock: answer `ANSWER: Unable to determine.`
- codex / jdogo_4_0_rc / shop_out_of_stock: answer `ANSWER: SKU-0017, SKU-0203`
- codex / json_unified_delta / shop_out_of_stock: answer `ANSWER: SKU-0017, SKU-0203`
- codex / raw_json / shop_out_of_stock: answer `ANSWER: Unable to determine.`
