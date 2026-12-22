# Round 10: the group-by fix in 4.0.1, Codex, `fin_top_category` x 3 (2026-12-22)

Pin `vendor/jdogo-v401-00fa59f7cadd` = `@jdogo/mcp-proxy` 4.0.1 as published on npm (jdogo-mcp-proxy tag `v4.0.1`).
One task, arm `jdogo_4_0_rc` (`--adaptive`), 3 repeats, $0.038 in all.

In round 9 (4.0.0 engine), a `group by` answer named only the winning category, so Codex fetched the whole
1,500-row table through `jdogo_ctx snapshot` to check it. 4.0.1 returns the leading groups with their values
(`groups`, `total_groups`) and recounts them (`verified: "passed"`).

| Build | Correct | Cost per run (avg) | Tool output per run (o200k) | Tool calls per run |
|---|---:|---:|---:|---|
| 4.0.0 engine (round 9, `jdogo_4_0_rc`) | 3/3 | $0.0181 | 94,013 | 1 list + 3-4 `jdogo_ctx` |
| **4.0.1 (this round)** | **3/3** | **$0.0127** | **439** | 1 list + 1 `jdogo_ctx` |
| handles as JSON (round 9, `json_unified_delta`) | 3/3 | $0.0112 | 348 | 1 list + 2-3 `json_ctx` |

Tool output fell by 99.5% and cost per run by 30%; 4.0.1 now matches the plain-JSON handles on this task. The
model's input still includes the CLI's own prompt, which is most of the remaining cost.
