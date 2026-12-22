# JDogo adaptive MCP proxy: live agent benchmark

Built 2026-12-09 05:02 from `results/raw_runs.jsonl` (8 runs). Every figure below is computed from that file by `report.py`.

Agents are the local CLIs on the user's own accounts (Claude Code, Codex, Gemini CLI), each answering through one MCP server. Multi-turn tasks resume the same CLI session, so earlier turns are re-sent and billed. One MCP stack per run stays alive across the CLI's invocations, as in an interactive session.

**Cost source per model:** claude-haiku: reported by the CLI

Input tokens include each CLI's own system prompt and tool definitions, re-sent every agent turn; they are large and the same in every arm. Tool-output tokens are what the MCP layer sent, counted with o200k_base (an estimate for Claude and Gemini).

### All runs

| Group | Arm | Runs | Correct | Input tokens | Output tokens | Tool-output tokens (o200k) | Cost USD | Avg agent turns | Avg tool calls | Avg latency s | Cost per correct task | vs raw_json | vs fair_json_query |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| all | jdogo_4_0_rc | 8 | 4 (50%) | 580,105 | 6,280 | 1,163 | $0.2276 | 2.4 | 1.0 | 17 | $0.0569 | n/a | n/a |

### By model

| Group | Arm | Runs | Correct | Input tokens | Output tokens | Tool-output tokens (o200k) | Cost USD | Avg agent turns | Avg tool calls | Avg latency s | Cost per correct task | vs raw_json | vs fair_json_query |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| claude-haiku | jdogo_4_0_rc | 8 | 4 (50%) | 580,105 | 6,280 | 1,163 | $0.2276 | 2.4 | 1.0 | 17 | $0.0569 | n/a | n/a |

### By workload and task

| Group | Arm | Runs | Correct | Input tokens | Output tokens | Tool-output tokens (o200k) | Cost USD | Avg agent turns | Avg tool calls | Avg latency s | Cost per correct task | vs raw_json | vs fair_json_query |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| h_auth / sec_top_failed_ip | jdogo_4_0_rc | 2 | 1 (50%) | 152,948 | 1,131 | 403 | $0.0465 | 2.5 | 1.5 | 15 | $0.0465 | n/a | n/a |
| h_fin / fin_avg_pending_usd | jdogo_4_0_rc | 2 | 2 (100%) | 245,435 | 1,829 | 637 | $0.0856 | 4.0 | 2.0 | 23 | $0.0428 | n/a | n/a |
| h_flags / small_flag | jdogo_4_0_rc | 2 | 1 (50%) | 122,167 | 2,075 | 123 | $0.0603 | 2.0 | 0.5 | 18 | $0.0603 | n/a | n/a |
| h_incidents / small_sev1 | jdogo_4_0_rc | 2 | 0 (0%) | 59,555 | 1,245 | 0 | $0.0352 | 1.0 | 0.0 | 13 | no correct run | n/a | n/a |

### Where jdogo_4_0_rc lost or tied

Per model and task, against the best other arm on accuracy, then cost per correct task.

- none in these runs

### jdogo_4_0_rc proxy routes and query checks

| Model | Task | Routes (summed) | jdogo_query verified | Tools called |
|---|---|---|---|---|
| claude-haiku | fin_avg_pending_usd | lazy_handle=1, virtualToolCalls=1, virtualQueryVerified=1 | 1/1 | {"list_transactions": 1, "jdogo_ctx": 1} |
| claude-haiku | sec_top_failed_ip | lazy_handle=1, virtualToolCalls=2 | 0/2 | {"list_auth_events": 1, "jdogo_ctx": 2} |
| claude-haiku | small_flag |  | 0/0 | {"get_feature_flags": 1} |
| claude-haiku | small_sev1 |  | 0/0 | {} |
| claude-haiku | fin_avg_pending_usd | lazy_handle=1, virtualToolCalls=1, virtualQueryVerified=1 | 1/1 | {"list_transactions": 1, "jdogo_ctx": 1} |
| claude-haiku | sec_top_failed_ip |  | 0/0 | {} |
| claude-haiku | small_flag |  | 0/0 | {} |
| claude-haiku | small_sev1 |  | 0/0 | {} |

### Failed runs

- claude-haiku / jdogo_4_0_rc / small_sev1: answer `ANSWER: Unable to determine—no incident management tools available.`
- claude-haiku / jdogo_4_0_rc / sec_top_failed_ip: answer `ANSWER: I cannot determine this without access to the data source.`
- claude-haiku / jdogo_4_0_rc / small_flag: answer `ANSWER: Unable to determine - no feature flag query tool available.`
- claude-haiku / jdogo_4_0_rc / small_sev1: answer `ANSWER: I cannot determine this without access to an incident management system or database query tool.`
