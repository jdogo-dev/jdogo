# JDogo adaptive MCP proxy: live agent benchmark

Built 2026-12-08 17:26 from `results/raw_runs.jsonl` (60 runs). Every figure below is computed from that file by `report.py`.

Agents are the local CLIs on the user's own accounts (Claude Code, Codex, Gemini CLI), each answering through one MCP server. Multi-turn tasks resume the same CLI session, so earlier turns are re-sent and billed. One MCP stack per run stays alive across the CLI's invocations, as in an interactive session.

**Cost source per model:** codex: tokens x list price (results/prices.json)

Input tokens include each CLI's own system prompt and tool definitions, re-sent every agent turn; they are large and the same in every arm. Tool-output tokens are what the MCP layer sent, counted with o200k_base (an estimate for Claude and Gemini).

### All runs

| Group | Arm | Runs | Correct | Input tokens | Output tokens | Tool-output tokens (o200k) | Cost USD | Avg agent turns | Avg tool calls | Avg latency s | Cost per correct task | vs raw_json | vs fair_json_query |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| all | jdogo_4_0_rc | 20 | 19 (95%) | 7,772,196 | 20,186 | 182,216 | $0.9005 | 2.3 | 5.0 | 24 | $0.0474 | n/a | n/a |
| all | jdogo_no_delta | 20 | 18 (90%) | 8,009,206 | 21,222 | 38,702 | $0.9257 | 2.3 | 4.4 | 24 | $0.0514 | n/a | n/a |
| all | jdogo_no_lazy | 20 | 18 (90%) | 10,716,413 | 20,618 | 1,027,981 | $1.4861 | 2.3 | 3.4 | 25 | $0.0826 | n/a | n/a |

### By model

| Group | Arm | Runs | Correct | Input tokens | Output tokens | Tool-output tokens (o200k) | Cost USD | Avg agent turns | Avg tool calls | Avg latency s | Cost per correct task | vs raw_json | vs fair_json_query |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| codex | jdogo_4_0_rc | 20 | 19 (95%) | 7,772,196 | 20,186 | 182,216 | $0.9005 | 2.3 | 5.0 | 24 | $0.0474 | n/a | n/a |
| codex | jdogo_no_delta | 20 | 18 (90%) | 8,009,206 | 21,222 | 38,702 | $0.9257 | 2.3 | 4.4 | 24 | $0.0514 | n/a | n/a |
| codex | jdogo_no_lazy | 20 | 18 (90%) | 10,716,413 | 20,618 | 1,027,981 | $1.4861 | 2.3 | 3.4 | 25 | $0.0826 | n/a | n/a |

### By workload and task

| Group | Arm | Runs | Correct | Input tokens | Output tokens | Tool-output tokens (o200k) | Cost USD | Avg agent turns | Avg tool calls | Avg latency s | Cost per correct task | vs raw_json | vs fair_json_query |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| h_auth / sec_top_failed_ip | jdogo_4_0_rc | 1 | 1 (100%) | 64,939 | 208 | 2,817 | $0.0141 | 1.0 | 2.0 | 13 | $0.0141 | n/a | n/a |
| h_auth / sec_top_failed_ip | jdogo_no_delta | 1 | 1 (100%) | 64,782 | 221 | 2,817 | $0.0123 | 1.0 | 2.0 | 14 | $0.0123 | n/a | n/a |
| h_auth / sec_top_failed_ip | jdogo_no_lazy | 1 | 1 (100%) | 145,224 | 467 | 132,247 | $0.0414 | 1.0 | 3.0 | 21 | $0.0414 | n/a | n/a |
| h_auth / sec_users_from_ip | jdogo_4_0_rc | 1 | 1 (100%) | 46,255 | 194 | 334 | $0.0071 | 1.0 | 2.0 | 12 | $0.0071 | n/a | n/a |
| h_auth / sec_users_from_ip | jdogo_no_delta | 1 | 1 (100%) | 46,010 | 184 | 337 | $0.0068 | 1.0 | 2.0 | 14 | $0.0068 | n/a | n/a |
| h_auth / sec_users_from_ip | jdogo_no_lazy | 1 | 1 (100%) | 162,502 | 433 | 66,356 | $0.0347 | 1.0 | 4.0 | 24 | $0.0347 | n/a | n/a |
| h_fin / fin_avg_pending_usd | jdogo_4_0_rc | 1 | 1 (100%) | 55,961 | 179 | 323 | $0.0099 | 1.0 | 2.0 | 15 | $0.0099 | n/a | n/a |
| h_fin / fin_avg_pending_usd | jdogo_no_delta | 1 | 1 (100%) | 45,959 | 195 | 326 | $0.0097 | 1.0 | 2.0 | 12 | $0.0097 | n/a | n/a |
| h_fin / fin_avg_pending_usd | jdogo_no_lazy | 1 | 1 (100%) | 145,862 | 532 | 88,997 | $0.0340 | 1.0 | 3.0 | 21 | $0.0340 | n/a | n/a |
| h_fin / fin_disputed_accounts | jdogo_4_0_rc | 1 | 1 (100%) | 47,813 | 171 | 313 | $0.0074 | 1.0 | 2.0 | 14 | $0.0074 | n/a | n/a |
| h_fin / fin_disputed_accounts | jdogo_no_delta | 1 | 1 (100%) | 47,563 | 160 | 310 | $0.0073 | 1.0 | 2.0 | 13 | $0.0073 | n/a | n/a |
| h_fin / fin_disputed_accounts | jdogo_no_lazy | 1 | 1 (100%) | 148,174 | 480 | 133,476 | $0.0323 | 1.0 | 4.0 | 22 | $0.0323 | n/a | n/a |
| h_fin / fin_sum_travel | jdogo_4_0_rc | 1 | 1 (100%) | 57,236 | 248 | 343 | $0.0064 | 1.0 | 2.0 | 19 | $0.0064 | n/a | n/a |
| h_fin / fin_sum_travel | jdogo_no_delta | 1 | 1 (100%) | 55,887 | 233 | 352 | $0.0102 | 1.0 | 2.0 | 16 | $0.0102 | n/a | n/a |
| h_fin / fin_sum_travel | jdogo_no_lazy | 1 | 1 (100%) | 146,132 | 479 | 44,725 | $0.0322 | 1.0 | 3.0 | 21 | $0.0322 | n/a | n/a |
| h_fin / fin_top_category | jdogo_4_0_rc | 1 | 1 (100%) | 82,571 | 527 | 1,905 | $0.0126 | 1.0 | 10.0 | 23 | $0.0126 | n/a | n/a |
| h_fin / fin_top_category | jdogo_no_delta | 1 | 1 (100%) | 82,196 | 493 | 1,938 | $0.0140 | 1.0 | 10.0 | 22 | $0.0140 | n/a | n/a |
| h_fin / fin_top_category | jdogo_no_lazy | 1 | 1 (100%) | 145,477 | 658 | 88,995 | $0.0343 | 1.0 | 3.0 | 26 | $0.0343 | n/a | n/a |
| h_flags / small_flag | jdogo_4_0_rc | 1 | 1 (100%) | 32,301 | 99 | 123 | $0.0064 | 1.0 | 1.0 | 8 | $0.0064 | n/a | n/a |
| h_flags / small_flag | jdogo_no_delta | 1 | 1 (100%) | 32,219 | 101 | 123 | $0.0063 | 1.0 | 1.0 | 7 | $0.0063 | n/a | n/a |
| h_flags / small_flag | jdogo_no_lazy | 1 | 1 (100%) | 32,201 | 101 | 123 | $0.0061 | 1.0 | 1.0 | 9 | $0.0061 | n/a | n/a |
| h_incidents / small_sev1 | jdogo_4_0_rc | 1 | 1 (100%) | 32,341 | 89 | 183 | $0.0046 | 1.0 | 1.0 | 7 | $0.0046 | n/a | n/a |
| h_incidents / small_sev1 | jdogo_no_delta | 1 | 1 (100%) | 32,279 | 98 | 183 | $0.0046 | 1.0 | 1.0 | 8 | $0.0046 | n/a | n/a |
| h_incidents / small_sev1 | jdogo_no_lazy | 1 | 1 (100%) | 32,269 | 99 | 183 | $0.0046 | 1.0 | 1.0 | 7 | $0.0046 | n/a | n/a |
| h_longpoll / longpoll_changes | jdogo_4_0_rc | 1 | 1 (100%) | 6,039,059 | 13,708 | 1,002 | $0.6164 | 21.0 | 21.0 | 147 | $0.6164 | n/a | n/a |
| h_longpoll / longpoll_changes | jdogo_no_delta | 1 | 1 (100%) | 6,318,102 | 14,903 | 2,834 | $0.6617 | 21.0 | 22.0 | 154 | $0.6617 | n/a | n/a |
| h_longpoll / longpoll_changes | jdogo_no_lazy | 1 | 1 (100%) | 8,294,003 | 13,305 | 6,236 | $0.8949 | 21.0 | 22.0 | 140 | $0.8949 | n/a | n/a |
| h_nested / nested_country | jdogo_4_0_rc | 1 | 1 (100%) | 47,809 | 157 | 343 | $0.0074 | 1.0 | 2.0 | 12 | $0.0074 | n/a | n/a |
| h_nested / nested_country | jdogo_no_delta | 1 | 1 (100%) | 45,940 | 167 | 340 | $0.0096 | 1.0 | 2.0 | 13 | $0.0096 | n/a | n/a |
| h_nested / nested_country | jdogo_no_lazy | 1 | 1 (100%) | 71,390 | 252 | 13,269 | $0.0222 | 1.0 | 1.0 | 14 | $0.0222 | n/a | n/a |
| h_nested / nested_sku_qty | jdogo_4_0_rc | 1 | 1 (100%) | 59,602 | 226 | 13,364 | $0.0232 | 1.0 | 2.0 | 12 | $0.0232 | n/a | n/a |
| h_nested / nested_sku_qty | jdogo_no_delta | 1 | 1 (100%) | 74,915 | 493 | 24,647 | $0.0258 | 1.0 | 3.0 | 18 | $0.0258 | n/a | n/a |
| h_nested / nested_sku_qty | jdogo_no_lazy | 1 | 1 (100%) | 47,317 | 144 | 13,269 | $0.0191 | 1.0 | 1.0 | 11 | $0.0191 | n/a | n/a |
| h_orders / handoff_sum | jdogo_4_0_rc | 1 | 1 (100%) | 33,417 | 135 | 176 | $0.0053 | 1.0 | 1.0 | 9 | $0.0053 | n/a | n/a |
| h_orders / handoff_sum | jdogo_no_delta | 1 | 1 (100%) | 33,317 | 128 | 173 | $0.0051 | 1.0 | 1.0 | 18 | $0.0051 | n/a | n/a |
| h_orders / handoff_sum | jdogo_no_lazy | 1 | 0 (0%) | 143,370 | 576 | 0 | $0.0840 | 1.0 | 0.0 | 19 | no correct run | n/a | n/a |
| h_pods / k8s_billing_failing | jdogo_4_0_rc | 1 | 1 (100%) | 58,128 | 176 | 249 | $0.0064 | 1.0 | 2.0 | 14 | $0.0064 | n/a | n/a |
| h_pods / k8s_billing_failing | jdogo_no_delta | 1 | 1 (100%) | 57,997 | 196 | 246 | $0.0102 | 1.0 | 2.0 | 13 | $0.0102 | n/a | n/a |
| h_pods / k8s_billing_failing | jdogo_no_lazy | 1 | 1 (100%) | 130,268 | 358 | 81,103 | $0.0254 | 1.0 | 3.0 | 18 | $0.0254 | n/a | n/a |
| h_pods / k8s_most_restarts | jdogo_4_0_rc | 1 | 1 (100%) | 55,896 | 185 | 232 | $0.0182 | 1.0 | 2.0 | 16 | $0.0182 | n/a | n/a |
| h_pods / k8s_most_restarts | jdogo_no_delta | 1 | 1 (100%) | 55,673 | 186 | 235 | $0.0089 | 1.0 | 2.0 | 16 | $0.0089 | n/a | n/a |
| h_pods / k8s_most_restarts | jdogo_no_lazy | 1 | 1 (100%) | 128,136 | 378 | 161,963 | $0.0263 | 1.0 | 3.0 | 22 | $0.0263 | n/a | n/a |
| h_pods / k8s_oom_namespace | jdogo_4_0_rc | 1 | 1 (100%) | 187,012 | 1,016 | 158,426 | $0.0413 | 1.0 | 27.0 | 40 | $0.0413 | n/a | n/a |
| h_pods / k8s_oom_namespace | jdogo_no_delta | 1 | 1 (100%) | 80,983 | 406 | 1,208 | $0.0110 | 1.0 | 11.0 | 21 | $0.0110 | n/a | n/a |
| h_pods / k8s_oom_namespace | jdogo_no_lazy | 1 | 1 (100%) | 99,781 | 363 | 161,963 | $0.0239 | 1.0 | 3.0 | 20 | $0.0239 | n/a | n/a |
| h_sensors / adv_malformed_avg | jdogo_4_0_rc | 1 | 1 (100%) | 82,026 | 590 | 795 | $0.0115 | 1.0 | 4.0 | 24 | $0.0115 | n/a | n/a |
| h_sensors / adv_malformed_avg | jdogo_no_delta | 1 | 1 (100%) | 68,681 | 326 | 800 | $0.0108 | 1.0 | 4.0 | 17 | $0.0108 | n/a | n/a |
| h_sensors / adv_malformed_avg | jdogo_no_lazy | 1 | 1 (100%) | 53,231 | 325 | 4,769 | $0.0114 | 1.0 | 1.0 | 16 | $0.0114 | n/a | n/a |
| h_shop / recover_stock_count | jdogo_4_0_rc | 1 | 1 (100%) | 295,346 | 810 | 392 | $0.0380 | 4.0 | 6.0 | 37 | $0.0380 | n/a | n/a |
| h_shop / recover_stock_count | jdogo_no_delta | 1 | 0 (0%) | 309,394 | 914 | 630 | $0.0343 | 4.0 | 7.0 | 37 | no correct run | n/a | n/a |
| h_shop / recover_stock_count | jdogo_no_lazy | 1 | 1 (100%) | 294,374 | 618 | 8,578 | $0.0617 | 4.0 | 5.0 | 32 | $0.0617 | n/a | n/a |
| h_shop / shop_cheapest_audio | jdogo_4_0_rc | 1 | 1 (100%) | 69,345 | 271 | 292 | $0.0099 | 1.0 | 3.0 | 15 | $0.0099 | n/a | n/a |
| h_shop / shop_cheapest_audio | jdogo_no_delta | 1 | 1 (100%) | 69,043 | 275 | 296 | $0.0118 | 1.0 | 3.0 | 14 | $0.0118 | n/a | n/a |
| h_shop / shop_cheapest_audio | jdogo_no_lazy | 1 | 1 (100%) | 41,125 | 134 | 8,366 | $0.0119 | 1.0 | 1.0 | 11 | $0.0119 | n/a | n/a |
| h_shop / shop_out_of_stock | jdogo_4_0_rc | 1 | 0 (0%) | 368,208 | 1,014 | 339 | $0.0470 | 4.0 | 5.0 | 39 | no correct run | n/a | n/a |
| h_shop / shop_out_of_stock | jdogo_no_delta | 1 | 0 (0%) | 431,518 | 1,365 | 630 | $0.0576 | 4.0 | 7.0 | 38 | no correct run | n/a | n/a |
| h_shop / shop_out_of_stock | jdogo_no_lazy | 1 | 0 (0%) | 417,973 | 751 | 8,522 | $0.0759 | 4.0 | 4.0 | 30 | no correct run | n/a | n/a |
| h_tickets / adv_injection_count | jdogo_4_0_rc | 1 | 1 (100%) | 56,931 | 183 | 265 | $0.0075 | 1.0 | 2.0 | 12 | $0.0075 | n/a | n/a |
| h_tickets / adv_injection_count | jdogo_no_delta | 1 | 1 (100%) | 56,748 | 178 | 277 | $0.0075 | 1.0 | 2.0 | 13 | $0.0075 | n/a | n/a |
| h_tickets / adv_injection_count | jdogo_no_lazy | 1 | 1 (100%) | 37,604 | 165 | 4,841 | $0.0100 | 1.0 | 1.0 | 10 | $0.0100 | n/a | n/a |

### Where jdogo_4_0_rc lost or tied

Per model and task, against the best other arm on accuracy, then cost per correct task.

- codex / adv_malformed_avg: vs jdogo_no_delta: same accuracy, cost per correct task not lower (RC 1/1, $0.0115; jdogo_no_delta 1/1, $0.0108)
- codex / adv_malformed_avg: vs jdogo_no_lazy: same accuracy, cost per correct task not lower (RC 1/1, $0.0115; jdogo_no_lazy 1/1, $0.0114)
- codex / fin_avg_pending_usd: vs jdogo_no_delta: same accuracy, cost per correct task not lower (RC 1/1, $0.0099; jdogo_no_delta 1/1, $0.0097)
- codex / fin_disputed_accounts: vs jdogo_no_delta: same accuracy, cost per correct task not lower (RC 1/1, $0.0074; jdogo_no_delta 1/1, $0.0073)
- codex / handoff_sum: vs jdogo_no_delta: same accuracy, cost per correct task not lower (RC 1/1, $0.0053; jdogo_no_delta 1/1, $0.0051)
- codex / k8s_most_restarts: vs jdogo_no_delta: same accuracy, cost per correct task not lower (RC 1/1, $0.0182; jdogo_no_delta 1/1, $0.0089)
- codex / k8s_oom_namespace: vs jdogo_no_delta: same accuracy, cost per correct task not lower (RC 1/1, $0.0413; jdogo_no_delta 1/1, $0.0110)
- codex / k8s_oom_namespace: vs jdogo_no_lazy: same accuracy, cost per correct task not lower (RC 1/1, $0.0413; jdogo_no_lazy 1/1, $0.0239)
- codex / nested_sku_qty: vs jdogo_no_lazy: same accuracy, cost per correct task not lower (RC 1/1, $0.0232; jdogo_no_lazy 1/1, $0.0191)
- codex / sec_top_failed_ip: vs jdogo_no_delta: same accuracy, cost per correct task not lower (RC 1/1, $0.0141; jdogo_no_delta 1/1, $0.0123)
- codex / sec_users_from_ip: vs jdogo_no_delta: same accuracy, cost per correct task not lower (RC 1/1, $0.0071; jdogo_no_delta 1/1, $0.0068)
- codex / shop_out_of_stock: vs jdogo_no_delta: both had no correct run (RC 0/1, n/a; jdogo_no_delta 0/1, n/a)
- codex / shop_out_of_stock: vs jdogo_no_lazy: both had no correct run (RC 0/1, n/a; jdogo_no_lazy 0/1, n/a)
- codex / small_flag: vs jdogo_no_delta: same accuracy, cost per correct task not lower (RC 1/1, $0.0064; jdogo_no_delta 1/1, $0.0063)
- codex / small_flag: vs jdogo_no_lazy: same accuracy, cost per correct task not lower (RC 1/1, $0.0064; jdogo_no_lazy 1/1, $0.0061)
- codex / small_sev1: vs jdogo_no_delta: same accuracy, cost per correct task not lower (RC 1/1, $0.0046; jdogo_no_delta 1/1, $0.0046)
- codex / small_sev1: vs jdogo_no_lazy: same accuracy, cost per correct task not lower (RC 1/1, $0.0046; jdogo_no_lazy 1/1, $0.0046)

### jdogo_4_0_rc proxy routes and query checks

| Model | Task | Routes (summed) | jdogo_query verified | Tools called |
|---|---|---|---|---|
| codex | fin_sum_travel | lazy_handle=1, virtualToolCalls=1, virtualQueryVerified=1 | 1/1 | {"list_transactions": 1, "jdogo_ctx": 1} |
| codex | fin_top_category | lazy_handle=1, virtualToolCalls=9, virtualQueryVerified=7 | 7/9 | {"list_transactions": 1, "jdogo_ctx": 9} |
| codex | fin_disputed_accounts | lazy_handle=1, virtualToolCalls=1, virtualQueryVerified=1 | 1/1 | {"list_transactions": 1, "jdogo_ctx": 1} |
| codex | fin_avg_pending_usd | lazy_handle=1, virtualToolCalls=1, virtualQueryVerified=1 | 1/1 | {"list_transactions": 1, "jdogo_ctx": 1} |
| codex | k8s_billing_failing | lazy_handle=1, virtualToolCalls=1, virtualQueryVerified=1 | 1/1 | {"list_pods": 1, "jdogo_ctx": 1} |
| codex | k8s_most_restarts | lazy_handle=1, virtualToolCalls=1, virtualQueryVerified=1 | 1/1 | {"list_pods": 1, "jdogo_ctx": 1} |
| codex | k8s_oom_namespace | lazy_handle=1, virtualToolCalls=26 | 0/3 | {"list_pods": 1, "jdogo_ctx": 26} |
| codex | sec_top_failed_ip | lazy_handle=1, virtualToolCalls=1 | 0/1 | {"list_auth_events": 1, "jdogo_ctx": 1} |
| codex | sec_users_from_ip | lazy_handle=1, virtualToolCalls=1, virtualQueryVerified=1 | 1/1 | {"list_auth_events": 1, "jdogo_ctx": 1} |
| codex | longpoll_changes | lazy_handle=1, delta_unchanged=15, delta_patch=4, virtualToolCalls=1 | 0/0 | {"poll_catalogue": 20, "jdogo_ctx": 1} |
| codex | shop_out_of_stock | lazy_handle=1, delta_unchanged=1, delta_patch=1, virtualToolCalls=2, virtualQueryVerified=1 | 1/1 | {"list_products": 3, "jdogo_ctx": 2} |
| codex | shop_cheapest_audio | lazy_handle=1, virtualToolCalls=2, virtualQueryVerified=1 | 1/1 | {"list_products": 1, "jdogo_ctx": 2} |
| codex | recover_stock_count | lazy_handle=1, delta_unchanged=1, delta_patch=2, virtualToolCalls=2, virtualQueryVerified=2 | 2/2 | {"list_products": 4, "jdogo_ctx": 2} |
| codex | handoff_sum | lazy_handle=1, virtualToolCalls=1, virtualQueryVerified=1 | 1/1 | {"jdogo_ctx": 1} |
| codex | nested_country | lazy_handle=1, virtualToolCalls=1 | 0/1 | {"list_orders": 1, "jdogo_ctx": 1} |
| codex | nested_sku_qty | lazy_handle=1, virtualToolCalls=1 | 0/0 | {"list_orders": 1, "jdogo_ctx": 1} |
| codex | small_flag |  | 0/0 | {"get_feature_flags": 1} |
| codex | small_sev1 |  | 0/0 | {"list_incidents": 1} |
| codex | adv_injection_count | lazy_handle=1, virtualToolCalls=1, virtualQueryVerified=1 | 1/1 | {"list_tickets": 1, "jdogo_ctx": 1} |
| codex | adv_malformed_avg | lazy_handle=1, virtualToolCalls=3, virtualQueryVerified=1 | 1/1 | {"list_readings": 1, "jdogo_ctx": 3} |

### Failed runs

- codex / jdogo_4_0_rc / shop_out_of_stock: answer `ANSWER: SKU-0017, SKU-0203`
- codex / jdogo_no_delta / shop_out_of_stock: answer `ANSWER: SKU-0017, SKU-0203`
- codex / jdogo_no_lazy / shop_out_of_stock: answer `ANSWER: SKU-0017, SKU-0203`
- codex / jdogo_no_delta / recover_stock_count: answer `ANSWER: 2`
- codex / jdogo_no_lazy / handoff_sum: answer `ANSWER: 22831.59`
