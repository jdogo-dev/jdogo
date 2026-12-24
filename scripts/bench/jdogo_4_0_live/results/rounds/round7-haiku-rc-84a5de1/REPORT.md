# JDogo adaptive MCP proxy: live agent benchmark

Built 2026-12-09 05:02 from `results/raw_runs.jsonl` (21 runs). Every figure below is computed from that file by `report.py`.

Agents are the local CLIs on the user's own accounts (Claude Code, Codex, Gemini CLI), each answering through one MCP server. Multi-turn tasks resume the same CLI session, so earlier turns are re-sent and billed. One MCP stack per run stays alive across the CLI's invocations, as in an interactive session.

**Cost source per model:** claude-haiku: reported by the CLI

Input tokens include each CLI's own system prompt and tool definitions, re-sent every agent turn; they are large and the same in every arm. Tool-output tokens are what the MCP layer sent, counted with o200k_base (an estimate for Claude and Gemini).

### All runs

| Group | Arm | Runs | Correct | Input tokens | Output tokens | Tool-output tokens (o200k) | Cost USD | Avg agent turns | Avg tool calls | Avg latency s | Cost per correct task | vs raw_json | vs fair_json_query |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| all | jdogo_4_0_rc | 21 | 15 (71%) | 4,702,385 | 29,454 | 64,135 | $1.4674 | 6.7 | 3.9 | 34 | $0.0978 | n/a | n/a |

### By model

| Group | Arm | Runs | Correct | Input tokens | Output tokens | Tool-output tokens (o200k) | Cost USD | Avg agent turns | Avg tool calls | Avg latency s | Cost per correct task | vs raw_json | vs fair_json_query |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| claude-haiku | jdogo_4_0_rc | 21 | 15 (71%) | 4,702,385 | 29,454 | 64,135 | $1.4674 | 6.7 | 3.9 | 34 | $0.0978 | n/a | n/a |

### By workload and task

| Group | Arm | Runs | Correct | Input tokens | Output tokens | Tool-output tokens (o200k) | Cost USD | Avg agent turns | Avg tool calls | Avg latency s | Cost per correct task | vs raw_json | vs fair_json_query |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| h_auth / sec_top_failed_ip | jdogo_4_0_rc | 1 | 0 (0%) | 29,773 | 708 | 0 | $0.0180 | 1.0 | 0.0 | 17 | no correct run | n/a | n/a |
| h_auth / sec_users_from_ip | jdogo_4_0_rc | 1 | 1 (100%) | 155,417 | 1,477 | 413 | $0.0956 | 5.0 | 3.0 | 32 | $0.0956 | n/a | n/a |
| h_fin / fin_avg_pending_usd | jdogo_4_0_rc | 1 | 0 (0%) | 29,782 | 605 | 0 | $0.0626 | 1.0 | 0.0 | 13 | no correct run | n/a | n/a |
| h_fin / fin_disputed_accounts | jdogo_4_0_rc | 1 | 1 (100%) | 91,769 | 412 | 310 | $0.0246 | 3.0 | 2.0 | 14 | $0.0246 | n/a | n/a |
| h_fin / fin_sum_travel | jdogo_4_0_rc | 1 | 1 (100%) | 92,057 | 537 | 343 | $0.0710 | 3.0 | 2.0 | 15 | $0.0710 | n/a | n/a |
| h_fin / fin_top_category | jdogo_4_0_rc | 1 | 1 (100%) | 232,727 | 1,613 | 15,431 | $0.0758 | 6.0 | 5.0 | 26 | $0.0758 | n/a | n/a |
| h_flags / small_flag | jdogo_4_0_rc | 1 | 0 (0%) | 29,783 | 447 | 0 | $0.0167 | 1.0 | 0.0 | 12 | no correct run | n/a | n/a |
| h_incidents / small_sev1 | jdogo_4_0_rc | 1 | 0 (0%) | 29,770 | 593 | 0 | $0.0174 | 1.0 | 0.0 | 14 | no correct run | n/a | n/a |
| h_longpoll / longpoll_changes | jdogo_4_0_rc | 1 | 1 (100%) | 1,370,963 | 3,518 | 987 | $0.2362 | 41.0 | 20.0 | 184 | $0.2362 | n/a | n/a |
| h_nested / nested_country | jdogo_4_0_rc | 1 | 1 (100%) | 122,773 | 1,047 | 340 | $0.0436 | 4.0 | 2.0 | 23 | $0.0436 | n/a | n/a |
| h_nested / nested_sku_qty | jdogo_4_0_rc | 1 | 1 (100%) | 122,496 | 796 | 305 | $0.0420 | 4.0 | 2.0 | 18 | $0.0420 | n/a | n/a |
| h_orders / handoff_sum | jdogo_4_0_rc | 1 | 1 (100%) | 61,564 | 483 | 175 | $0.0676 | 2.0 | 1.0 | 10 | $0.0676 | n/a | n/a |
| h_pods / k8s_billing_failing | jdogo_4_0_rc | 1 | 1 (100%) | 122,848 | 928 | 261 | $0.0883 | 4.0 | 2.0 | 25 | $0.0883 | n/a | n/a |
| h_pods / k8s_most_restarts | jdogo_4_0_rc | 1 | 1 (100%) | 123,029 | 940 | 241 | $0.0429 | 4.0 | 2.0 | 22 | $0.0429 | n/a | n/a |
| h_pods / k8s_oom_namespace | jdogo_4_0_rc | 1 | 1 (100%) | 762,633 | 4,278 | 35,152 | $0.1507 | 19.0 | 16.0 | 63 | $0.1507 | n/a | n/a |
| h_sensors / adv_malformed_avg | jdogo_4_0_rc | 1 | 1 (100%) | 122,173 | 862 | 179 | $0.0420 | 4.0 | 2.0 | 22 | $0.0420 | n/a | n/a |
| h_shop / recover_stock_count | jdogo_4_0_rc | 1 | 0 (0%) | 247,467 | 1,550 | 299 | $0.0720 | 8.0 | 4.0 | 42 | no correct run | n/a | n/a |
| h_shop / shop_cheapest_audio | jdogo_4_0_rc | 1 | 1 (100%) | 230,504 | 2,988 | 8,618 | $0.0701 | 7.0 | 6.0 | 32 | $0.0701 | n/a | n/a |
| h_shop / shop_out_of_stock | jdogo_4_0_rc | 1 | 0 (0%) | 251,058 | 1,714 | 299 | $0.1066 | 8.0 | 4.0 | 52 | no correct run | n/a | n/a |
| h_shop / shop_out_of_stock_v2 | jdogo_4_0_rc | 1 | 1 (100%) | 349,830 | 2,568 | 502 | $0.0775 | 11.0 | 7.0 | 49 | $0.0775 | n/a | n/a |
| h_tickets / adv_injection_count | jdogo_4_0_rc | 1 | 1 (100%) | 123,969 | 1,390 | 280 | $0.0463 | 4.0 | 2.0 | 26 | $0.0463 | n/a | n/a |

### Where jdogo_4_0_rc lost or tied

Per model and task, against the best other arm on accuracy, then cost per correct task.

- none in these runs

### jdogo_4_0_rc proxy routes and query checks

| Model | Task | Routes (summed) | jdogo_query verified | Tools called |
|---|---|---|---|---|
| claude-haiku | fin_sum_travel | lazy_handle=1, virtualToolCalls=1, virtualQueryVerified=1 | 1/1 | {"list_transactions": 1, "jdogo_ctx": 1} |
| claude-haiku | fin_top_category | lazy_handle=1, virtualToolCalls=4 | 0/3 | {"list_transactions": 1, "jdogo_ctx": 4} |
| claude-haiku | fin_disputed_accounts | lazy_handle=1, virtualToolCalls=1, virtualQueryVerified=1 | 1/1 | {"list_transactions": 1, "jdogo_ctx": 1} |
| claude-haiku | fin_avg_pending_usd |  | 0/0 | {} |
| claude-haiku | k8s_billing_failing | lazy_handle=1, virtualToolCalls=1, virtualQueryVerified=1 | 1/1 | {"list_pods": 1, "jdogo_ctx": 1} |
| claude-haiku | k8s_most_restarts | lazy_handle=1, virtualToolCalls=1, virtualQueryVerified=1 | 1/1 | {"list_pods": 1, "jdogo_ctx": 1} |
| claude-haiku | k8s_oom_namespace | lazy_handle=1, virtualToolCalls=15, virtualQueryVerified=9 | 9/12 | {"list_pods": 1, "jdogo_ctx": 15} |
| claude-haiku | sec_top_failed_ip |  | 0/0 | {} |
| claude-haiku | sec_users_from_ip | lazy_handle=1, virtualToolCalls=2, virtualQueryVerified=2 | 2/2 | {"list_auth_events": 1, "jdogo_ctx": 2} |
| claude-haiku | longpoll_changes | lazy_handle=1, delta_unchanged=14, delta_patch=4, virtualToolCalls=1 | 0/0 | {"poll_catalogue": 19, "jdogo_ctx": 1} |
| claude-haiku | shop_out_of_stock | lazy_handle=1, delta_patch=1, virtualToolCalls=2, virtualQueryVerified=2 | 2/2 | {"list_products": 2, "jdogo_ctx": 2} |
| claude-haiku | shop_out_of_stock_v2 | lazy_handle=1, delta_patch=2, virtualToolCalls=4, virtualQueryVerified=3 | 3/3 | {"list_products": 3, "jdogo_ctx": 4} |
| claude-haiku | shop_cheapest_audio | lazy_handle=1, delta_unchanged=1, virtualToolCalls=4 | 0/1 | {"list_products": 2, "jdogo_ctx": 4} |
| claude-haiku | recover_stock_count | lazy_handle=1, delta_patch=1, virtualToolCalls=2, virtualQueryVerified=2 | 2/2 | {"list_products": 2, "jdogo_ctx": 2} |
| claude-haiku | handoff_sum | lazy_handle=1, virtualToolCalls=1, virtualQueryVerified=1 | 1/1 | {"jdogo_ctx": 1} |
| claude-haiku | nested_country | lazy_handle=1, virtualToolCalls=1 | 0/1 | {"list_orders": 1, "jdogo_ctx": 1} |
| claude-haiku | nested_sku_qty | lazy_handle=1, virtualToolCalls=1 | 0/1 | {"list_orders": 1, "jdogo_ctx": 1} |
| claude-haiku | small_flag |  | 0/0 | {} |
| claude-haiku | small_sev1 |  | 0/0 | {} |
| claude-haiku | adv_injection_count | lazy_handle=1, virtualToolCalls=1, virtualQueryVerified=1 | 1/1 | {"list_tickets": 1, "jdogo_ctx": 1} |
| claude-haiku | adv_malformed_avg | lazy_handle=1, virtualToolCalls=1, virtualQueryVerified=1 | 1/1 | {"list_readings": 1, "jdogo_ctx": 1} |

### Failed runs

- claude-haiku / jdogo_4_0_rc / fin_avg_pending_usd: answer `ANSWER: Unable to determine - no transaction data tools available`
- claude-haiku / jdogo_4_0_rc / sec_top_failed_ip: answer `ANSWER: I cannot determine this—I lack access to login data querying tools.`
- claude-haiku / jdogo_4_0_rc / shop_out_of_stock: answer `ANSWER: SKU-0017, SKU-0203`
- claude-haiku / jdogo_4_0_rc / recover_stock_count: answer `ANSWER: 2`
- claude-haiku / jdogo_4_0_rc / small_flag: answer `ANSWER: I cannot retrieve this information with available tools.`
- claude-haiku / jdogo_4_0_rc / small_sev1: answer `ANSWER: Unable to determine—no incident management tool available.`
