# JDogo adaptive MCP proxy: live agent benchmark

Built 2026-12-22 22:05 from `results/raw_runs.jsonl` (3 runs). Every figure below is computed from that file by `report.py`.

Agents are the local CLIs on the user's own accounts (Claude Code, Codex, Gemini CLI), each answering through one MCP server. Multi-turn tasks resume the same CLI session, so earlier turns are re-sent and billed. One MCP stack per run stays alive across the CLI's invocations, as in an interactive session.

**Cost source per model:** codex: tokens x list price (results/prices.json)

Input tokens include each CLI's own system prompt and tool definitions, re-sent every agent turn; they are large and the same in every arm. Tool-output tokens are what the MCP layer sent, counted with o200k_base (an estimate for Claude and Gemini).

### All runs

| Group | Arm | Runs | Correct | Input tokens | Uncached input tokens | Output tokens | Tool-output tokens (o200k) | Cost USD | Avg agent turns | Avg tool calls | Avg latency s | Cost per correct task | vs raw_json | vs fair_json_query |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| all | jdogo_4_0_rc | 3 | 3 (100%) | 151,541 | 28,746 | 627 | 1,317 | $0.0380 | 1.0 | 2.0 | 14 | $0.0127 | n/a | n/a |

### By model

| Group | Arm | Runs | Correct | Input tokens | Uncached input tokens | Output tokens | Tool-output tokens (o200k) | Cost USD | Avg agent turns | Avg tool calls | Avg latency s | Cost per correct task | vs raw_json | vs fair_json_query |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| codex | jdogo_4_0_rc | 3 | 3 (100%) | 151,541 | 28,746 | 627 | 1,317 | $0.0380 | 1.0 | 2.0 | 14 | $0.0127 | n/a | n/a |

### By workload and task

| Group | Arm | Runs | Correct | Input tokens | Uncached input tokens | Output tokens | Tool-output tokens (o200k) | Cost USD | Avg agent turns | Avg tool calls | Avg latency s | Cost per correct task | vs raw_json | vs fair_json_query |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| h_fin / fin_top_category | jdogo_4_0_rc | 3 | 3 (100%) | 151,541 | 28,746 | 627 | 1,317 | $0.0380 | 1.0 | 2.0 | 14 | $0.0127 | n/a | n/a |

### Spread across repeats

Cost per correct task in each repeat. Records with `seeded_from` were reused from an earlier round, not run again.

| Model | Arm | Per repeat | Lowest | Highest | Reused repeats |
|---|---|---|---:|---:|---|
| codex | jdogo_4_0_rc | 1: 1/1, $0.0158; 2: 1/1, $0.0071; 3: 1/1, $0.0151 | $0.0071 | $0.0158 | none |

### Where jdogo_4_0_rc lost or tied

Per model and task, against the best other arm on accuracy, then cost per correct task.

- none in these runs

### jdogo_4_0_rc proxy routes and query checks

| Model | Task | Routes (summed) | jdogo_query verified | Tools called |
|---|---|---|---|---|
| codex | fin_top_category | lazy_handle=1, virtualToolCalls=1, virtualQueryVerified=1 | 1/1 | {"list_transactions": 1, "jdogo_ctx": 1} |
| codex | fin_top_category | lazy_handle=1, virtualToolCalls=1, virtualQueryVerified=1 | 1/1 | {"list_transactions": 1, "jdogo_ctx": 1} |
| codex | fin_top_category | lazy_handle=1, virtualToolCalls=1, virtualQueryVerified=1 | 1/1 | {"list_transactions": 1, "jdogo_ctx": 1} |

### Failed runs

- none
