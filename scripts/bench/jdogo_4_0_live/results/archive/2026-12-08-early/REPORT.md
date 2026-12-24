# JDogo adaptive MCP proxy: live agent benchmark

**Scope (early results, 2026-12-08):** 4 models (Claude Haiku via Claude Code, Codex `gpt-6.1-terra`, Gemini 4 Hydrogen and Gemini 4 Neon via Antigravity) × 5 tasks (`medium_count`, `large_sum`, `pods_detail`, `poll_changes`, `recover_sum`) × 6 arms, **one run per cell** (120 runs). Other runs in `raw_runs.jsonl` (Claude Sonnet, other tasks) are not in these tables.

**Read with care:**
- One run per cell. Prompt caching moves single-run cost a lot (Claude Code re-sends its own prompt every turn; a different tool list misses the cache the other arms share). Repeats are needed before any figure is published.
- The RC is a pinned snapshot of the uncommitted branch build, `rc-63fc80503845` (`vendor/jdogo-rc-63fc80503845/BUILD.txt`); `jdogo_3_0` runs the same build with default settings. 27 runs on an earlier RC build (seven `jdogo_*` tools) are in `superseded_rc_runs.jsonl`, not here.
- The Haiku and Codex cells of the five non-GCF arms come from the earlier smoke run; the RC cells were re-run on the pinned build.
- One run lost to a harness fault (the benchmark's MCP daemon dropped Antigravity's first connection) is in `excluded_runs.jsonl` and was re-run.
- GCF runs `@blackwell-systems/gcf-proxy` 0.11.5 with `--session --delta`; TOON is `@toon-format/toon` 4.4.0. The fair JSON baseline is `arm_proxy.mjs` mode `fair_json`, with the RC's own thresholds.

Built 2026-12-08 11:13 from `results/raw_runs.jsonl` (120 runs). Every figure below is computed from that file by `report.py`.

Agents are the local CLIs on the user's own accounts (Claude Code, Codex, Gemini CLI), each answering through one MCP server. Multi-turn tasks resume the same CLI session, so earlier turns are re-sent and billed. One MCP stack per run stays alive across the CLI's invocations, as in an interactive session.

**Cost source per model:** claude-haiku: reported by the CLI; codex: tokens x list price (results/prices.json); gemini-hydrogen: tokens x list price (results/prices.json); gemini-neon: tokens x list price (results/prices.json)

Input tokens include each CLI's own system prompt and tool definitions, re-sent every agent turn; they are large and the same in every arm. Tool-output tokens are what the MCP layer sent, counted with o200k_base (an estimate for Claude and Gemini).

### All runs

| Group | Arm | Runs | Correct | Input tokens | Output tokens | Tool-output tokens (o200k) | Cost USD | Avg agent turns | Avg tool calls | Avg latency s | Cost per correct task | vs raw_json | vs fair_json_query |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| all | raw_json | 20 | 16 (80%) | 16,171,205 | 294,990 | 1,202,280 | $10.9711 | 6.8 | 3.2 | 63 | $0.6857 | — | +268.7% |
| all | fair_json_query | 20 | 16 (80%) | 4,703,232 | 54,709 | 43,249 | $2.9754 | 6.3 | 3.9 | 33 | $0.1860 | -72.9% | — |
| all | toon | 20 | 18 (90%) | 9,169,010 | 266,818 | 791,191 | $7.2925 | 7.5 | 3.2 | 65 | $0.4051 | -40.9% | +117.9% |
| all | jdogo_3_0 | 20 | 18 (90%) | 9,789,655 | 226,101 | 778,290 | $6.9622 | 7.3 | 3.2 | 64 | $0.3868 | -43.6% | +108.0% |
| all | jdogo_4_0_rc | 20 | 20 (100%) | 4,597,483 | 53,886 | 14,433 | $2.9117 | 5.4 | 3.7 | 929 | $0.1456 | -78.8% | -21.7% |
| all | gcf | 20 | 19 (95%) | 9,371,156 | 272,792 | 807,647 | $7.4321 | 7.2 | 3.2 | 70 | $0.3912 | -43.0% | +110.3% |

### By model

| Group | Arm | Runs | Correct | Input tokens | Output tokens | Tool-output tokens (o200k) | Cost USD | Avg agent turns | Avg tool calls | Avg latency s | Cost per correct task | vs raw_json | vs fair_json_query |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| claude-haiku | raw_json | 5 | 2 (40%) | 2,219,281 | 21,342 | 336,309 | $0.9488 | 8.8 | 3.4 | 47 | $0.4744 | — | +352.4% |
| claude-haiku | fair_json_query | 5 | 4 (80%) | 1,038,005 | 7,106 | 6,671 | $0.4194 | 6.6 | 3.6 | 25 | $0.1049 | -77.9% | — |
| claude-haiku | toon | 5 | 3 (60%) | 1,902,912 | 29,373 | 227,150 | $0.7470 | 8.0 | 3.6 | 49 | $0.2490 | -47.5% | +137.5% |
| claude-haiku | jdogo_3_0 | 5 | 3 (60%) | 1,890,567 | 21,719 | 227,702 | $0.6504 | 8.2 | 3.8 | 51 | $0.2168 | -54.3% | +106.8% |
| claude-haiku | jdogo_4_0_rc | 5 | 5 (100%) | 995,788 | 5,351 | 3,531 | $0.3982 | 6.4 | 3.4 | 23 | $0.0796 | -83.2% | -24.0% |
| claude-haiku | gcf | 5 | 4 (80%) | 1,993,943 | 37,562 | 243,227 | $0.8004 | 8.4 | 3.8 | 62 | $0.2001 | -57.8% | +90.8% |
| codex | raw_json | 5 | 4 (80%) | 1,986,068 | 4,671 | 349,879 | $0.3480 | 3.0 | 3.4 | 24 | $0.0870 | — | +143.2% |
| codex | fair_json_query | 5 | 4 (80%) | 1,144,488 | 3,277 | 19,268 | $0.1431 | 3.0 | 4.0 | 23 | $0.0358 | -58.9% | — |
| codex | toon | 5 | 5 (100%) | 1,783,324 | 4,351 | 213,031 | $0.3951 | 3.0 | 3.2 | 22 | $0.0790 | -9.2% | +120.9% |
| codex | jdogo_3_0 | 5 | 5 (100%) | 2,207,261 | 3,881 | 207,902 | $0.4452 | 3.0 | 3.2 | 25 | $0.0890 | +2.4% | +148.9% |
| codex | jdogo_4_0_rc | 5 | 5 (100%) | 1,141,692 | 3,146 | 3,575 | $0.1554 | 3.0 | 3.6 | 24 | $0.0311 | -64.3% | -13.1% |
| codex | gcf | 5 | 5 (100%) | 1,787,966 | 4,573 | 222,551 | $0.3492 | 3.0 | 3.4 | 25 | $0.0698 | -19.7% | +95.2% |
| gemini-hydrogen | raw_json | 5 | 5 (100%) | 5,972,385 | 89,662 | 258,046 | $2.7696 | 7.6 | 3.0 | 51 | $0.5539 | — | +188.8% |
| gemini-hydrogen | fair_json_query | 5 | 4 (80%) | 1,248,692 | 19,028 | 5,638 | $0.7673 | 6.6 | 3.6 | 27 | $0.1918 | -65.4% | — |
| gemini-hydrogen | toon | 5 | 5 (100%) | 2,986,442 | 106,961 | 175,505 | $2.0014 | 9.8 | 3.0 | 59 | $0.4003 | -27.7% | +108.7% |
| gemini-hydrogen | jdogo_3_0 | 5 | 5 (100%) | 3,097,908 | 77,267 | 171,343 | $1.8014 | 9.0 | 3.0 | 53 | $0.3603 | -35.0% | +87.8% |
| gemini-hydrogen | jdogo_4_0_rc | 5 | 5 (100%) | 1,282,892 | 20,070 | 3,795 | $0.7975 | 6.2 | 4.2 | 3613 | $0.1595 | -71.2% | -16.8% |
| gemini-hydrogen | gcf | 5 | 5 (100%) | 2,965,815 | 94,906 | 175,631 | $1.9029 | 9.0 | 3.0 | 61 | $0.3806 | -31.3% | +98.4% |
| gemini-neon | raw_json | 5 | 5 (100%) | 5,993,471 | 179,315 | 258,046 | $6.9046 | 7.8 | 3.0 | 131 | $1.3809 | — | +235.7% |
| gemini-neon | fair_json_query | 5 | 4 (80%) | 1,272,047 | 25,298 | 11,672 | $1.6456 | 9.0 | 4.4 | 59 | $0.4114 | -70.2% | — |
| gemini-neon | toon | 5 | 5 (100%) | 2,496,332 | 126,133 | 175,505 | $4.1489 | 9.0 | 3.0 | 128 | $0.8298 | -39.9% | +101.7% |
| gemini-neon | jdogo_3_0 | 5 | 5 (100%) | 2,593,919 | 123,234 | 171,343 | $4.0653 | 9.2 | 3.0 | 129 | $0.8131 | -41.1% | +97.6% |
| gemini-neon | jdogo_4_0_rc | 5 | 5 (100%) | 1,177,111 | 25,319 | 3,532 | $1.5606 | 6.0 | 3.6 | 55 | $0.3121 | -77.4% | -24.1% |
| gemini-neon | gcf | 5 | 5 (100%) | 2,623,432 | 135,751 | 166,238 | $4.3797 | 8.2 | 2.8 | 133 | $0.8759 | -36.6% | +112.9% |

### By workload and task

| Group | Arm | Runs | Correct | Input tokens | Output tokens | Tool-output tokens (o200k) | Cost USD | Avg agent turns | Avg tool calls | Avg latency s | Cost per correct task | vs raw_json | vs fair_json_query |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| large / large_sum | raw_json | 4 | 3 (75%) | 799,138 | 65,696 | 327,234 | $1.3940 | 6.0 | 1.5 | 69 | $0.4647 | — | +850.9% |
| large / large_sum | fair_json_query | 4 | 4 (100%) | 234,958 | 3,004 | 884 | $0.1955 | 3.8 | 2.0 | 16 | $0.0489 | -89.5% | — |
| large / large_sum | toon | 4 | 3 (75%) | 859,904 | 88,786 | 225,193 | $1.5328 | 5.8 | 2.0 | 79 | $0.5109 | +10.0% | +945.5% |
| large / large_sum | jdogo_3_0 | 4 | 3 (75%) | 596,358 | 54,508 | 219,354 | $1.0534 | 4.0 | 1.5 | 62 | $0.3511 | -24.4% | +618.6% |
| large / large_sum | jdogo_4_0_rc | 4 | 4 (100%) | 262,480 | 3,639 | 1,537 | $0.2336 | 3.5 | 2.8 | 4498 | $0.0584 | -87.4% | +19.5% |
| large / large_sum | gcf | 4 | 3 (75%) | 848,742 | 82,318 | 264,644 | $1.4364 | 5.5 | 2.5 | 77 | $0.4788 | +3.0% | +879.8% |
| medium / medium_count | raw_json | 4 | 4 (100%) | 171,983 | 6,343 | 10,900 | $0.2195 | 1.8 | 1.0 | 13 | $0.0549 | — | -7.4% |
| medium / medium_count | fair_json_query | 4 | 4 (100%) | 224,404 | 7,382 | 13,638 | $0.2370 | 3.2 | 1.5 | 16 | $0.0592 | +8.0% | — |
| medium / medium_count | toon | 4 | 4 (100%) | 168,739 | 7,697 | 7,564 | $0.1546 | 1.8 | 1.0 | 16 | $0.0387 | -29.6% | -34.8% |
| medium / medium_count | jdogo_3_0 | 4 | 4 (100%) | 169,664 | 7,331 | 7,496 | $0.1813 | 2.0 | 1.0 | 22 | $0.0453 | -17.4% | -23.5% |
| medium / medium_count | jdogo_4_0_rc | 4 | 4 (100%) | 170,963 | 7,115 | 7,496 | $0.2274 | 2.0 | 1.0 | 14 | $0.0568 | +3.6% | -4.1% |
| medium / medium_count | gcf | 4 | 4 (100%) | 168,316 | 6,622 | 7,588 | $0.1681 | 1.8 | 1.0 | 14 | $0.0420 | -23.4% | -29.0% |
| pods / pods_detail | raw_json | 4 | 3 (75%) | 495,840 | 6,909 | 223,816 | $0.3272 | 4.0 | 1.8 | 25 | $0.1091 | — | +135.3% |
| pods / pods_detail | fair_json_query | 4 | 4 (100%) | 242,117 | 2,128 | 1,092 | $0.1854 | 4.0 | 2.0 | 15 | $0.0464 | -57.5% | — |
| pods / pods_detail | toon | 4 | 3 (75%) | 417,671 | 5,785 | 117,320 | $0.3382 | 3.8 | 1.2 | 22 | $0.1127 | +3.4% | +143.2% |
| pods / pods_detail | jdogo_3_0 | 4 | 4 (100%) | 581,457 | 9,663 | 120,525 | $0.3897 | 4.8 | 2.0 | 34 | $0.0974 | -10.7% | +110.2% |
| pods / pods_detail | jdogo_4_0_rc | 4 | 4 (100%) | 254,169 | 2,320 | 942 | $0.1643 | 3.0 | 2.0 | 18 | $0.0411 | -62.3% | -11.4% |
| pods / pods_detail | gcf | 4 | 4 (100%) | 482,970 | 8,780 | 94,024 | $0.3325 | 3.8 | 1.0 | 33 | $0.0831 | -23.8% | +79.3% |
| poll / poll_changes | raw_json | 4 | 3 (75%) | 8,472,624 | 122,431 | 313,354 | $5.0395 | 10.8 | 5.8 | 96 | $1.6798 | — | n/a |
| poll / poll_changes | fair_json_query | 4 | 0 (0%) | 2,227,950 | 27,584 | 22,959 | $1.3629 | 10.5 | 7.2 | 69 | no correct run | n/a | — |
| poll / poll_changes | toon | 4 | 4 (100%) | 4,159,966 | 85,000 | 215,866 | $2.7973 | 13.0 | 5.8 | 100 | $0.6993 | -58.4% | n/a |
| poll / poll_changes | jdogo_3_0 | 4 | 4 (100%) | 4,952,336 | 78,055 | 210,875 | $2.9713 | 13.0 | 5.8 | 97 | $0.7428 | -55.8% | n/a |
| poll / poll_changes | jdogo_4_0_rc | 4 | 4 (100%) | 2,141,665 | 19,705 | 2,106 | $1.2100 | 8.5 | 6.0 | 55 | $0.3025 | -82.0% | n/a |
| poll / poll_changes | gcf | 4 | 4 (100%) | 4,092,459 | 94,654 | 206,611 | $3.0036 | 11.2 | 5.5 | 112 | $0.7509 | -55.3% | n/a |
| poll / recover_sum | raw_json | 4 | 3 (75%) | 6,231,620 | 93,611 | 326,976 | $3.9909 | 11.5 | 6.0 | 111 | $1.3303 | — | +435.0% |
| poll / recover_sum | fair_json_query | 4 | 4 (100%) | 1,773,803 | 14,611 | 4,676 | $0.9946 | 10.0 | 6.8 | 51 | $0.2486 | -81.3% | — |
| poll / recover_sum | toon | 4 | 4 (100%) | 3,562,730 | 79,550 | 225,248 | $2.4697 | 13.0 | 6.0 | 106 | $0.6174 | -53.6% | +148.3% |
| poll / recover_sum | jdogo_3_0 | 4 | 3 (75%) | 3,489,840 | 76,544 | 220,040 | $2.3665 | 13.0 | 6.0 | 106 | $0.7888 | -40.7% | +217.3% |
| poll / recover_sum | jdogo_4_0_rc | 4 | 4 (100%) | 1,768,206 | 21,107 | 2,352 | $1.0765 | 10.0 | 6.8 | 59 | $0.2691 | -79.8% | +8.2% |
| poll / recover_sum | gcf | 4 | 4 (100%) | 3,778,669 | 80,418 | 234,780 | $2.4915 | 13.5 | 6.2 | 114 | $0.6229 | -53.2% | +150.5% |

### Where jdogo_4_0_rc lost or tied

Per model and task, against the best other arm on accuracy, then cost per correct task.

- claude-haiku / large_sum: vs fair_json_query: same accuracy, cost per correct task not lower (RC 1/1, $0.0712; fair_json_query 1/1, $0.0701)
- claude-haiku / medium_count: vs toon: same accuracy, cost per correct task not lower (RC 1/1, $0.0725; toon 1/1, $0.0299)
- claude-haiku / medium_count: vs jdogo_3_0: same accuracy, cost per correct task not lower (RC 1/1, $0.0725; jdogo_3_0 1/1, $0.0282)
- claude-haiku / medium_count: vs gcf: same accuracy, cost per correct task not lower (RC 1/1, $0.0725; gcf 1/1, $0.0278)
- claude-haiku / pods_detail: vs fair_json_query: same accuracy, cost per correct task not lower (RC 1/1, $0.0707; fair_json_query 1/1, $0.0699)
- claude-haiku / recover_sum: vs fair_json_query: same accuracy, cost per correct task not lower (RC 1/1, $0.0728; fair_json_query 1/1, $0.0714)
- codex / large_sum: vs fair_json_query: same accuracy, cost per correct task not lower (RC 1/1, $0.0174; fair_json_query 1/1, $0.0069)
- codex / medium_count: vs toon: same accuracy, cost per correct task not lower (RC 1/1, $0.0065; toon 1/1, $0.0062)
- codex / medium_count: vs jdogo_3_0: same accuracy, cost per correct task not lower (RC 1/1, $0.0065; jdogo_3_0 1/1, $0.0062)
- codex / medium_count: vs gcf: same accuracy, cost per correct task not lower (RC 1/1, $0.0065; gcf 1/1, $0.0060)
- codex / pods_detail: vs fair_json_query: same accuracy, cost per correct task not lower (RC 1/1, $0.0075; fair_json_query 1/1, $0.0063)
- gemini-hydrogen / large_sum: vs fair_json_query: same accuracy, cost per correct task not lower (RC 1/1, $0.0668; fair_json_query 1/1, $0.0389)
- gemini-hydrogen / medium_count: vs raw_json: same accuracy, cost per correct task not lower (RC 1/1, $0.0479; raw_json 1/1, $0.0449)
- gemini-hydrogen / pods_detail: vs fair_json_query: same accuracy, cost per correct task not lower (RC 1/1, $0.0415; fair_json_query 1/1, $0.0352)
- gemini-neon / medium_count: vs raw_json: same accuracy, cost per correct task not lower (RC 1/1, $0.1004; raw_json 1/1, $0.0928)
- gemini-neon / medium_count: vs fair_json_query: same accuracy, cost per correct task not lower (RC 1/1, $0.1004; fair_json_query 1/1, $0.0949)
- gemini-neon / medium_count: vs toon: same accuracy, cost per correct task not lower (RC 1/1, $0.1004; toon 1/1, $0.0683)
- gemini-neon / medium_count: vs jdogo_3_0: same accuracy, cost per correct task not lower (RC 1/1, $0.1004; jdogo_3_0 1/1, $0.0989)
- gemini-neon / medium_count: vs gcf: same accuracy, cost per correct task not lower (RC 1/1, $0.1004; gcf 1/1, $0.0857)
- gemini-neon / recover_sum: vs fair_json_query: same accuracy, cost per correct task not lower (RC 1/1, $0.6643; fair_json_query 1/1, $0.5821)

### jdogo_4_0_rc proxy routes and query checks

| Model | Task | Routes (summed) | jdogo_query verified | Tools called |
|---|---|---|---|---|
| claude-haiku | medium_count | jdogo=1 | 0/0 | {"list_recent_orders": 1} |
| codex | medium_count | jdogo=1 | 0/0 | {"list_recent_orders": 1} |
| claude-haiku | large_sum | lazy_handle=1, virtualToolCalls=1, virtualQueryVerified=1 | 1/1 | {"list_orders": 1, "jdogo_ctx": 1} |
| codex | large_sum | lazy_handle=1, virtualToolCalls=1, virtualQueryVerified=1 | 1/1 | {"list_orders": 1, "jdogo_ctx": 1} |
| claude-haiku | pods_detail | lazy_handle=1, virtualToolCalls=1 | 0/0 | {"list_pods": 1, "jdogo_ctx": 1} |
| codex | pods_detail | lazy_handle=1, virtualToolCalls=1 | 0/0 | {"list_pods": 1, "jdogo_ctx": 1} |
| claude-haiku | poll_changes | lazy_handle=1, delta_unchanged=2, delta_patch=2, virtualToolCalls=1 | 0/0 | {"poll_orders": 5, "jdogo_ctx": 1} |
| codex | poll_changes | lazy_handle=1, delta_unchanged=2, delta_patch=2, virtualToolCalls=1 | 0/0 | {"poll_orders": 5, "jdogo_ctx": 1} |
| claude-haiku | recover_sum | lazy_handle=1, delta_unchanged=2, delta_patch=2, virtualToolCalls=1, virtualQueryVerified=1 | 1/1 | {"poll_orders": 5, "jdogo_ctx": 1} |
| codex | recover_sum | lazy_handle=1, delta_unchanged=3, delta_patch=2, virtualToolCalls=1, virtualQueryVerified=1 | 1/1 | {"poll_orders": 6, "jdogo_ctx": 1} |
| gemini-hydrogen | medium_count | jdogo=1 | 0/0 | {"list_recent_orders": 1} |
| gemini-hydrogen | large_sum | lazy_handle=2, virtualToolCalls=3, virtualQueryVerified=1 | 1/3 | {"list_orders": 2, "jdogo_ctx": 3} |
| gemini-hydrogen | pods_detail | lazy_handle=1, virtualToolCalls=1 | 0/0 | {"list_pods": 1, "jdogo_ctx": 1} |
| gemini-hydrogen | poll_changes | lazy_handle=1, delta_unchanged=2, delta_patch=2, virtualToolCalls=1 | 0/0 | {"poll_orders": 5, "jdogo_ctx": 1} |
| gemini-hydrogen | recover_sum | lazy_handle=1, delta_unchanged=3, delta_patch=2, virtualToolCalls=1, virtualQueryVerified=1 | 1/1 | {"poll_orders": 6, "jdogo_ctx": 1} |
| gemini-neon | medium_count | jdogo=1 | 0/0 | {"list_recent_orders": 1} |
| gemini-neon | large_sum | lazy_handle=1, virtualToolCalls=1, virtualQueryVerified=1 | 1/1 | {"list_orders": 1, "jdogo_ctx": 1} |
| gemini-neon | pods_detail | lazy_handle=1, virtualToolCalls=1 | 0/0 | {"list_pods": 1, "jdogo_ctx": 1} |
| gemini-neon | poll_changes | lazy_handle=1, delta_unchanged=2, delta_patch=2, virtualToolCalls=1 | 0/0 | {"poll_orders": 5, "jdogo_ctx": 1} |
| gemini-neon | recover_sum | lazy_handle=1, delta_unchanged=3, delta_patch=2, virtualToolCalls=1, virtualQueryVerified=1 | 1/1 | {"poll_orders": 6, "jdogo_ctx": 1} |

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
- claude-haiku / gcf / large_sum: answer `ANSWER: 71600.92`
- gemini-hydrogen / fair_json_query / poll_changes: answer `ANSWER: added=none; removed=none; changed=none`
- gemini-neon / fair_json_query / poll_changes: answer `ANSWER: added=unknown; removed=unknown; changed=unknown`; errors: 1
