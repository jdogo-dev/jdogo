# JDogo adaptive MCP proxy: live agent benchmark

Built 2026-12-08 04:18 from `results/raw_runs.jsonl` (60 runs). Every figure below is computed from that file by `report.py`.

Agents are the local CLIs on the user's own accounts (Claude Code, Codex, Gemini CLI), each answering through one MCP server. Multi-turn tasks resume the same CLI session, so earlier turns are re-sent and billed. One MCP stack per run stays alive across the CLI's invocations, as in an interactive session.

**Cost source per model:** claude-haiku: reported by the CLI; codex: tokens x list price (results/prices.json)

Input tokens include each CLI's own system prompt and tool definitions, re-sent every agent turn; they are large and the same in every arm. Tool-output tokens are what the MCP layer sent, counted with o200k_base (an estimate for Claude and Gemini).

### All runs

| Group | Arm | Runs | Correct | Input tokens | Output tokens | Tool-output tokens (o200k) | Cost USD | Avg agent turns | Avg tool calls | Avg latency s | Cost per correct task | vs raw_json | vs fair_json_query |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| all | raw_json | 12 | 8 (67%) | 4,297,582 | 26,358 | 686,544 | $1.3739 | 5.2 | 3.0 | 31 | $0.1717 | — | +171.1% |
| all | fair_json_query | 12 | 10 (83%) | 2,276,107 | 10,865 | 26,295 | $0.6336 | 4.2 | 3.3 | 21 | $0.0634 | -63.1% | — |
| all | toon | 12 | 10 (83%) | 3,778,486 | 34,143 | 440,537 | $1.1750 | 4.8 | 3.0 | 31 | $0.1175 | -31.6% | +85.5% |
| all | jdogo_3_0 | 12 | 10 (83%) | 4,190,776 | 26,060 | 435,960 | $1.1209 | 4.9 | 3.1 | 33 | $0.1121 | -34.7% | +76.9% |
| all | jdogo_4_0_rc | 12 | 12 (100%) | 2,323,109 | 9,292 | 34,666 | $0.7102 | 4.2 | 3.2 | 20 | $0.0592 | -65.5% | -6.6% |

### By model

| Group | Arm | Runs | Correct | Input tokens | Output tokens | Tool-output tokens (o200k) | Cost USD | Avg agent turns | Avg tool calls | Avg latency s | Cost per correct task | vs raw_json | vs fair_json_query |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| claude-haiku | raw_json | 6 | 3 (50%) | 2,278,825 | 21,593 | 336,487 | $1.0130 | 7.7 | 3.0 | 40 | $0.3377 | — | +247.6% |
| claude-haiku | fair_json_query | 6 | 5 (83%) | 1,098,896 | 7,482 | 6,849 | $0.4857 | 5.8 | 3.2 | 22 | $0.0971 | -71.2% | — |
| claude-haiku | toon | 6 | 4 (67%) | 1,962,455 | 29,698 | 227,328 | $0.7669 | 7.0 | 3.2 | 42 | $0.1917 | -43.2% | +97.4% |
| claude-haiku | jdogo_3_0 | 6 | 4 (67%) | 1,950,494 | 22,075 | 227,880 | $0.6708 | 7.2 | 3.3 | 44 | $0.1677 | -50.3% | +72.6% |
| claude-haiku | jdogo_4_0_rc | 6 | 6 (100%) | 1,118,501 | 6,074 | 30,881 | $0.4908 | 5.8 | 3.2 | 21 | $0.0818 | -75.8% | -15.8% |
| codex | raw_json | 6 | 5 (83%) | 2,018,757 | 4,765 | 350,057 | $0.3610 | 2.7 | 3.0 | 21 | $0.0722 | — | +144.1% |
| codex | fair_json_query | 6 | 5 (83%) | 1,177,211 | 3,383 | 19,446 | $0.1479 | 2.7 | 3.5 | 21 | $0.0296 | -59.0% | — |
| codex | toon | 6 | 6 (100%) | 1,816,031 | 4,445 | 213,209 | $0.4081 | 2.7 | 2.8 | 20 | $0.0680 | -5.8% | +130.0% |
| codex | jdogo_3_0 | 6 | 6 (100%) | 2,240,282 | 3,985 | 208,080 | $0.4502 | 2.7 | 2.8 | 22 | $0.0750 | +3.9% | +153.7% |
| codex | jdogo_4_0_rc | 6 | 6 (100%) | 1,204,608 | 3,218 | 3,785 | $0.2194 | 2.7 | 3.3 | 20 | $0.0366 | -49.3% | +23.7% |

### By workload and task

| Group | Arm | Runs | Correct | Input tokens | Output tokens | Tool-output tokens (o200k) | Cost USD | Avg agent turns | Avg tool calls | Avg latency s | Cost per correct task | vs raw_json | vs fair_json_query |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| config / config_timeout | raw_json | 2 | 2 (100%) | 92,233 | 345 | 356 | $0.0771 | 1.5 | 1.0 | 8 | $0.0386 | — | +8.5% |
| config / config_timeout | fair_json_query | 2 | 2 (100%) | 93,614 | 482 | 356 | $0.0711 | 1.5 | 1.0 | 9 | $0.0355 | -7.8% | — |
| config / config_timeout | toon | 2 | 2 (100%) | 92,250 | 419 | 356 | $0.0328 | 1.5 | 1.0 | 7 | $0.0164 | -57.4% | -53.8% |
| config / config_timeout | jdogo_3_0 | 2 | 2 (100%) | 92,948 | 460 | 356 | $0.0254 | 1.5 | 1.0 | 8 | $0.0127 | -67.1% | -64.3% |
| config / config_timeout | jdogo_4_0_rc | 2 | 2 (100%) | 96,196 | 497 | 356 | $0.0736 | 1.5 | 1.0 | 7 | $0.0368 | -4.5% | +3.6% |
| large / large_sum | raw_json | 2 | 1 (50%) | 389,569 | 5,421 | 218,156 | $0.1445 | 5.5 | 2.0 | 33 | $0.1445 | — | +275.3% |
| large / large_sum | fair_json_query | 2 | 2 (100%) | 138,581 | 617 | 442 | $0.0770 | 2.0 | 2.0 | 9 | $0.0385 | -73.4% | — |
| large / large_sum | toon | 2 | 1 (50%) | 438,814 | 12,852 | 150,141 | $0.2540 | 5.0 | 3.0 | 45 | $0.2540 | +75.7% | +559.5% |
| large / large_sum | jdogo_3_0 | 2 | 1 (50%) | 278,963 | 3,727 | 146,236 | $0.0870 | 3.5 | 2.0 | 27 | $0.0870 | -39.8% | +125.9% |
| large / large_sum | jdogo_4_0_rc | 2 | 2 (100%) | 150,872 | 737 | 665 | $0.0367 | 2.0 | 2.0 | 10 | $0.0183 | -87.3% | -52.4% |
| medium / medium_count | raw_json | 2 | 2 (100%) | 96,814 | 1,401 | 5,450 | $0.0818 | 1.5 | 1.0 | 10 | $0.0409 | — | -10.9% |
| medium / medium_count | fair_json_query | 2 | 2 (100%) | 146,792 | 1,831 | 8,188 | $0.0918 | 2.0 | 2.0 | 15 | $0.0459 | +12.2% | — |
| medium / medium_count | toon | 2 | 2 (100%) | 95,137 | 1,708 | 3,782 | $0.0361 | 1.5 | 1.0 | 11 | $0.0181 | -55.8% | -60.6% |
| medium / medium_count | jdogo_3_0 | 2 | 2 (100%) | 95,701 | 1,283 | 3,748 | $0.0344 | 1.5 | 1.0 | 11 | $0.0172 | -57.9% | -62.5% |
| medium / medium_count | jdogo_4_0_rc | 2 | 2 (100%) | 98,841 | 938 | 3,748 | $0.0888 | 1.5 | 1.0 | 10 | $0.0444 | +8.6% | -3.2% |
| pods / pods_detail | raw_json | 2 | 1 (50%) | 346,624 | 3,808 | 149,228 | $0.1273 | 5.0 | 2.5 | 28 | $0.1273 | — | +233.9% |
| pods / pods_detail | fair_json_query | 2 | 2 (100%) | 145,942 | 566 | 546 | $0.0763 | 2.0 | 2.0 | 11 | $0.0381 | -70.1% | — |
| pods / pods_detail | toon | 2 | 1 (50%) | 229,743 | 2,193 | 70,392 | $0.0711 | 3.5 | 1.5 | 16 | $0.0711 | -44.1% | +86.5% |
| pods / pods_detail | jdogo_3_0 | 2 | 2 (100%) | 401,467 | 6,083 | 74,745 | $0.1338 | 5.5 | 3.0 | 38 | $0.0669 | -47.5% | +75.5% |
| pods / pods_detail | jdogo_4_0_rc | 2 | 2 (100%) | 152,100 | 670 | 486 | $0.0804 | 2.0 | 2.0 | 12 | $0.0402 | -68.4% | +5.4% |
| poll / poll_changes | raw_json | 2 | 1 (50%) | 1,778,862 | 6,131 | 149,866 | $0.4504 | 8.5 | 5.5 | 50 | $0.4504 | — | n/a |
| poll / poll_changes | fair_json_query | 2 | 0 (0%) | 944,296 | 5,072 | 14,525 | $0.1969 | 9.0 | 6.5 | 48 | no correct run | n/a | — |
| poll / poll_changes | toon | 2 | 2 (100%) | 1,547,300 | 5,059 | 103,242 | $0.3724 | 8.5 | 5.5 | 47 | $0.1862 | -58.7% | n/a |
| poll / poll_changes | jdogo_3_0 | 2 | 2 (100%) | 1,962,638 | 5,206 | 100,855 | $0.4530 | 8.5 | 5.5 | 51 | $0.2265 | -49.7% | n/a |
| poll / poll_changes | jdogo_4_0_rc | 2 | 2 (100%) | 989,344 | 3,801 | 28,269 | $0.2984 | 9.5 | 7.0 | 42 | $0.1492 | -66.9% | n/a |
| poll / recover_sum | raw_json | 2 | 1 (50%) | 1,593,480 | 9,252 | 163,488 | $0.4928 | 9.0 | 6.0 | 56 | $0.4928 | — | +717.7% |
| poll / recover_sum | fair_json_query | 2 | 2 (100%) | 806,882 | 2,297 | 2,238 | $0.1205 | 9.0 | 6.5 | 37 | $0.0603 | -87.8% | — |
| poll / recover_sum | toon | 2 | 2 (100%) | 1,375,242 | 11,912 | 112,624 | $0.4086 | 9.0 | 6.0 | 60 | $0.2043 | -58.5% | +238.9% |
| poll / recover_sum | jdogo_3_0 | 2 | 1 (50%) | 1,359,059 | 9,301 | 110,020 | $0.3874 | 9.0 | 6.0 | 62 | $0.3874 | -21.4% | +542.8% |
| poll / recover_sum | jdogo_4_0_rc | 2 | 2 (100%) | 835,756 | 2,649 | 1,142 | $0.1323 | 9.0 | 6.5 | 40 | $0.0661 | -86.6% | +9.7% |

### Where jdogo_4_0_rc lost or tied

Per model and task, against the best other arm on accuracy, then cost per correct task.

- claude-haiku / config_timeout: vs raw_json: same accuracy, cost per correct task not lower (RC 1/1, $0.0686; raw_json 1/1, $0.0641)
- claude-haiku / config_timeout: vs fair_json_query: same accuracy, cost per correct task not lower (RC 1/1, $0.0686; fair_json_query 1/1, $0.0663)
- claude-haiku / config_timeout: vs toon: same accuracy, cost per correct task not lower (RC 1/1, $0.0686; toon 1/1, $0.0198)
- claude-haiku / config_timeout: vs jdogo_3_0: same accuracy, cost per correct task not lower (RC 1/1, $0.0686; jdogo_3_0 1/1, $0.0204)
- claude-haiku / medium_count: vs toon: same accuracy, cost per correct task not lower (RC 1/1, $0.0742; toon 1/1, $0.0299)
- claude-haiku / medium_count: vs jdogo_3_0: same accuracy, cost per correct task not lower (RC 1/1, $0.0742; jdogo_3_0 1/1, $0.0282)
- claude-haiku / pods_detail: vs fair_json_query: same accuracy, cost per correct task not lower (RC 1/1, $0.0728; fair_json_query 1/1, $0.0699)
- claude-haiku / recover_sum: vs fair_json_query: same accuracy, cost per correct task not lower (RC 1/1, $0.0742; fair_json_query 1/1, $0.0714)
- codex / config_timeout: vs fair_json_query: same accuracy, cost per correct task not lower (RC 1/1, $0.0050; fair_json_query 1/1, $0.0048)
- codex / config_timeout: vs jdogo_3_0: same accuracy, cost per correct task not lower (RC 1/1, $0.0050; jdogo_3_0 1/1, $0.0050)
- codex / large_sum: vs fair_json_query: same accuracy, cost per correct task not lower (RC 1/1, $0.0103; fair_json_query 1/1, $0.0069)
- codex / medium_count: vs raw_json: same accuracy, cost per correct task not lower (RC 1/1, $0.0146; raw_json 1/1, $0.0069)
- codex / medium_count: vs fair_json_query: same accuracy, cost per correct task not lower (RC 1/1, $0.0146; fair_json_query 1/1, $0.0087)
- codex / medium_count: vs toon: same accuracy, cost per correct task not lower (RC 1/1, $0.0146; toon 1/1, $0.0062)
- codex / medium_count: vs jdogo_3_0: same accuracy, cost per correct task not lower (RC 1/1, $0.0146; jdogo_3_0 1/1, $0.0062)
- codex / pods_detail: vs fair_json_query: same accuracy, cost per correct task not lower (RC 1/1, $0.0076; fair_json_query 1/1, $0.0063)
- codex / recover_sum: vs fair_json_query: same accuracy, cost per correct task not lower (RC 1/1, $0.0580; fair_json_query 1/1, $0.0492)

### jdogo_4_0_rc proxy routes and query checks

| Model | Task | Routes (summed) | jdogo_query verified | Tools called |
|---|---|---|---|---|
| claude-haiku | config_timeout |  | 0/0 | {"get_service_configs": 1} |
| codex | config_timeout |  | 0/0 | {"get_service_configs": 1} |
| claude-haiku | medium_count | jdogo=1 | 0/0 | {"list_recent_orders": 1} |
| codex | medium_count | jdogo=1 | 0/0 | {"list_recent_orders": 1} |
| claude-haiku | large_sum | lazy_handle=1, virtualToolCalls=1, virtualQueryVerified=1 | 1/1 | {"list_orders": 1, "jdogo_query": 1} |
| codex | large_sum | lazy_handle=1, virtualToolCalls=1, virtualQueryVerified=1 | 1/1 | {"list_orders": 1, "jdogo_query": 1} |
| claude-haiku | pods_detail | lazy_handle=1, virtualToolCalls=1 | 0/0 | {"list_pods": 1, "jdogo_lookup": 1} |
| codex | pods_detail | lazy_handle=1, virtualToolCalls=1 | 0/0 | {"list_pods": 1, "jdogo_lookup": 1} |
| claude-haiku | poll_changes | lazy_handle=1, delta_unchanged=2, delta_patch=2, virtualToolCalls=2 | 0/0 | {"poll_orders": 5, "jdogo_snapshot": 2} |
| codex | poll_changes | lazy_handle=1, delta_unchanged=3, delta_patch=2, virtualToolCalls=1 | 0/0 | {"poll_orders": 6, "jdogo_diff": 1} |
| claude-haiku | recover_sum | lazy_handle=1, delta_unchanged=2, delta_patch=2, virtualToolCalls=1, virtualQueryVerified=1 | 1/1 | {"poll_orders": 5, "jdogo_query": 1} |
| codex | recover_sum | lazy_handle=1, delta_unchanged=3, delta_patch=2, virtualToolCalls=1, virtualQueryVerified=1 | 1/1 | {"poll_orders": 6, "jdogo_query": 1} |

### Failed runs

- claude-haiku / raw_json / large_sum: answer `ANSWER: Unable to execute - awaiting approval or access to run the data processing script`
- claude-haiku / toon / large_sum: answer `ANSWER: 61725.04`
- claude-haiku / jdogo_3_0 / large_sum: answer `Could you please enable one of these tools so I can extract and calculate the answer?`
- claude-haiku / raw_json / pods_detail: answer `ANSWER: I am unable to retrieve the last_error for pod notify-cache-6eb3e because the tool output exceeds context limits`
- claude-haiku / toon / pods_detail: answer `ANSWER: Unable to retrieve - file access tools not available in this context.`
- claude-haiku / fair_json_query / poll_changes: answer `ANSWER: added=none; removed=none; changed=none`
- codex / raw_json / poll_changes: answer `ANSWER: added=ORD-00251; removed=ORD-00020; changed=unknown`
- codex / fair_json_query / poll_changes: answer `ANSWER: added=unknown; removed=unknown; changed=unknown`
- claude-haiku / raw_json / recover_sum: answer `ANSWER: 62780.33`
- claude-haiku / jdogo_3_0 / recover_sum: answer `ANSWER: 61841.29`
