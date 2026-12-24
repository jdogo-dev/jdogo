# Round 11: Codex on a real MCP server, the official SQLite server (2026-12-22)

Six questions about `shop.db` (orders, events, audit history, sensor readings), asked through `mcp-server-sqlite`
2025.4.25, directly or behind `@jdogo/mcp-proxy` 4.0.1 `--adaptive`. Codex `gpt-6.1-terra`, 3 repeats, 36 runs,
$0.42 in all, list prices. Harness: `real_server_check.py`; answers computed from the database.

| Arm | Correct | Cost per correct answer | Tool output per run (o200k) | Prompt tokens per run |
|---|---:|---:|---:|---:|
| Server directly | 18/18 | $0.0106 | 658 | 76,903 |
| Proxy `--adaptive` (4.0.1) | 18/18 | $0.0127 | 609 | 84,324 |

**Adaptive mode cost 20% more here and saved nothing.** Codex wrote SQL that aggregated in the database
(`SUM`, `GROUP BY`, `json_each` for the audit history), so no result came near the 4,000-token threshold and no
handle was made. What remained was the cost of the extra tool: `jdogo_ctx` adds 295 tokens to the tool list
(268 → 563), which the CLI sends with every model request, about 4 per question.

What this means:
- On a server that can aggregate (SQL), a capable agent already keeps results small; adaptive mode helps where the
  server returns whole tables and the agent cannot ask it for less (list APIs, logs, fetch, k8s, many SaaS tools).
- The fixed cost could be removed by advertising `jdogo_ctx` only once the first handle exists
  (`notifications/tools/list_changed`); client support for that has to be checked first.

The no-agent replay of the same server (`benchmarks/mcp-dogfood`, whole-table queries included) shows what happens
when an agent does fetch whole tables: 43,246 → 2,654 tokens.
