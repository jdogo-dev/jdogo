# JDogo adaptive MCP proxy: live agent benchmark

Built 2026-12-09 05:02 from `results/raw_runs.jsonl` (16 runs). Every figure below is computed from that file by `report.py`.

Agents are the local CLIs on the user's own accounts (Claude Code, Codex, Gemini CLI), each answering through one MCP server. Multi-turn tasks resume the same CLI session, so earlier turns are re-sent and billed. One MCP stack per run stays alive across the CLI's invocations, as in an interactive session.

**Cost source per model:** claude-haiku: reported by the CLI

Input tokens include each CLI's own system prompt and tool definitions, re-sent every agent turn; they are large and the same in every arm. Tool-output tokens are what the MCP layer sent, counted with o200k_base (an estimate for Claude and Gemini).

### All runs

| Group | Arm | Runs | Correct | Input tokens | Output tokens | Tool-output tokens (o200k) | Cost USD | Avg agent turns | Avg tool calls | Avg latency s | Cost per correct task | vs raw_json | vs fair_json_query |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| all | jdogo_4_0_rc | 8 | 3 (38%) | 650,269 | 7,216 | 2,038 | $0.2412 | 2.6 | 1.2 | 19 | $0.0804 | n/a | n/a |
| all | json_unified_delta | 8 | 3 (38%) | 520,135 | 6,533 | 2,099 | $0.3581 | 2.1 | 0.8 | 16 | $0.1194 | n/a | n/a |

### By model

| Group | Arm | Runs | Correct | Input tokens | Output tokens | Tool-output tokens (o200k) | Cost USD | Avg agent turns | Avg tool calls | Avg latency s | Cost per correct task | vs raw_json | vs fair_json_query |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| claude-haiku | jdogo_4_0_rc | 8 | 3 (38%) | 650,269 | 7,216 | 2,038 | $0.2412 | 2.6 | 1.2 | 19 | $0.0804 | n/a | n/a |
| claude-haiku | json_unified_delta | 8 | 3 (38%) | 520,135 | 6,533 | 2,099 | $0.3581 | 2.1 | 0.8 | 16 | $0.1194 | n/a | n/a |

### By workload and task

| Group | Arm | Runs | Correct | Input tokens | Output tokens | Tool-output tokens (o200k) | Cost USD | Avg agent turns | Avg tool calls | Avg latency s | Cost per correct task | vs raw_json | vs fair_json_query |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| h_auth / sec_top_failed_ip | jdogo_4_0_rc | 2 | 2 (100%) | 378,398 | 3,054 | 1,718 | $0.1096 | 6.0 | 4.0 | 30 | $0.0548 | n/a | n/a |
| h_auth / sec_top_failed_ip | json_unified_delta | 2 | 1 (50%) | 187,488 | 2,588 | 1,769 | $0.1181 | 3.0 | 1.5 | 22 | $0.1181 | n/a | n/a |
| h_fin / fin_avg_pending_usd | jdogo_4_0_rc | 2 | 1 (50%) | 152,753 | 1,456 | 320 | $0.0601 | 2.5 | 1.0 | 17 | $0.0601 | n/a | n/a |
| h_fin / fin_avg_pending_usd | json_unified_delta | 2 | 1 (50%) | 152,057 | 1,540 | 207 | $0.1052 | 2.5 | 1.0 | 16 | $0.1052 | n/a | n/a |
| h_flags / small_flag | jdogo_4_0_rc | 2 | 0 (0%) | 59,559 | 1,423 | 0 | $0.0361 | 1.0 | 0.0 | 14 | no correct run | n/a | n/a |
| h_flags / small_flag | json_unified_delta | 2 | 1 (50%) | 121,039 | 1,333 | 123 | $0.1005 | 2.0 | 0.5 | 15 | $0.1005 | n/a | n/a |
| h_incidents / small_sev1 | jdogo_4_0_rc | 2 | 0 (0%) | 59,559 | 1,283 | 0 | $0.0354 | 1.0 | 0.0 | 14 | no correct run | n/a | n/a |
| h_incidents / small_sev1 | json_unified_delta | 2 | 0 (0%) | 59,551 | 1,072 | 0 | $0.0343 | 1.0 | 0.0 | 13 | no correct run | n/a | n/a |

### Where jdogo_4_0_rc lost or tied

Per model and task, against the best other arm on accuracy, then cost per correct task.

- claude-haiku / small_flag: vs json_unified_delta: lower accuracy (RC 0/2, n/a; json_unified_delta 1/2, $0.1005)
- claude-haiku / small_sev1: vs json_unified_delta: both had no correct run (RC 0/2, n/a; json_unified_delta 0/2, n/a)

### jdogo_4_0_rc proxy routes and query checks

| Model | Task | Routes (summed) | jdogo_query verified | Tools called |
|---|---|---|---|---|
| claude-haiku | fin_avg_pending_usd |  | 0/0 | {} |
| claude-haiku | sec_top_failed_ip | lazy_handle=1, virtualToolCalls=1 | 0/1 | {"list_auth_events": 1, "jdogo_ctx": 1} |
| claude-haiku | small_flag |  | 0/0 | {} |
| claude-haiku | small_sev1 |  | 0/0 | {} |
| claude-haiku | fin_avg_pending_usd | lazy_handle=1, virtualToolCalls=1, virtualQueryVerified=1 | 1/1 | {"list_transactions": 1, "jdogo_ctx": 1} |
| claude-haiku | sec_top_failed_ip | lazy_handle=1, virtualToolCalls=5, virtualQueryVerified=2 | 2/4 | {"list_auth_events": 1, "jdogo_ctx": 5} |
| claude-haiku | small_flag |  | 0/0 | {} |
| claude-haiku | small_sev1 |  | 0/0 | {} |

### Failed runs

- claude-haiku / jdogo_4_0_rc / fin_avg_pending_usd: answer `ANSWER: Unable to determine - no access to transaction data sources with available tools.`
- claude-haiku / json_unified_delta / sec_top_failed_ip: answer `Without knowing where this data exists or how to access it, I can't retrieve it.`
- claude-haiku / jdogo_4_0_rc / small_flag: answer `ANSWER: Unable to determine - no tool available to query feature flag data`
- claude-haiku / jdogo_4_0_rc / small_sev1: answer `ANSWER: I cannot determine this without access to an incident management system query tool.`
- claude-haiku / json_unified_delta / small_sev1: answer `ANSWER: Unable to determine - no incident management tool available.`
- claude-haiku / json_unified_delta / fin_avg_pending_usd: answer `ANSWER: Unable to determine - no data query tools available.`
- claude-haiku / jdogo_4_0_rc / small_flag: answer `ANSWER: Unable to determine - no feature flag query tool available`
- claude-haiku / json_unified_delta / small_flag: answer `ANSWER: Unable to determine - no feature flag query tool available`
- claude-haiku / jdogo_4_0_rc / small_sev1: answer `ANSWER: I cannot determine this without access to an incident querying tool or system.`
- claude-haiku / json_unified_delta / small_sev1: answer `ANSWER: Unable to determine—no tool available for querying incidents.`
