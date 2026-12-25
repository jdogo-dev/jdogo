# Round 18: `lens` 4.3.1 vs Claude Code's own tools, Claude Haiku (2026-12-25)

Round 15 again on build `vendor/jdogo-v431-119288f`. Total $3.06. The run stopped once at 13 runs when the machine's
disk filled; the harness resumed from the records (no run was repeated or dropped).

| Arm | Correct | Cost per correct answer | Tool output per run | Calls per run |
|---|---:|---:|---:|---:|
| shell (Claude Code's own tools) | 24/24 | $0.0809 | 10,546 | 6.9 |
| lens | 24/24 | **$0.0464 (−43%)** | 475 | 3.6 |

Round 15 (4.3.0): −30%, lens $0.0624. `k8s_oom_namespace` on lens: $0.0458 per run (round 15: $0.099); tool output
per lens run fell from 2,468 to 475 tokens. The shell arm still beats lens on that one question ($0.0384), where
Haiku's own `grep | sort | uniq -c` is short.
