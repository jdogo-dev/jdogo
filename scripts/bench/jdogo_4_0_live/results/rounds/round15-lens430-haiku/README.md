# Round 15: `lens` 4.3.0 vs Claude Code's own tools, Claude Haiku (2026-12-25)

The round 14 questions and data (`lens_data/`), 3 repeats, arm order rotated, list prices. Build
`vendor/jdogo-v430-59a8da5` (the published `@jdogo/mcp-proxy` 4.3.0). Harness: `lens_check.py`. Total $3.65.

| Arm | Correct | Cost per correct answer | Tool output per run | Calls per run |
|---|---:|---:|---:|---:|
| shell (Claude Code's own tools) | 24/24 | $0.0897 | 15,030 | 6.5 |
| lens | 24/24 | **$0.0624 (−30%)** | 2,468 | 4.2 |

Round 14 had shown −52%. Most of the gap is `k8s_oom_namespace` ($0.099 per run on lens): Haiku asked for counts per
namespace with spellings like `count group by namespace` or `count()`, and 4.3.0 answered those with the winning name
only and "not checked". In one run Haiku then fetched a 26,533-token snapshot over 20 calls ($0.17). Only the spelling
`top 1 group by namespace with count` returned every group's count and a check. Fixed in 4.3.1: see rounds 16 and 18.
