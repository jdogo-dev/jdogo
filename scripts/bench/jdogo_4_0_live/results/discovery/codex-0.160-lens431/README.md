# Codex tool discovery on a cold start (2026-12-25)

Does Codex offer the `lens` tools to the model when a session starts? Measured apart from answer accuracy, as the
third external review asked (target: at least 99 of 100 cold starts).

Setup: `discovery_check.py`. Each trial is a fresh `codex exec` (codex-cli 0.160, `gpt-6.1-terra`) with the `lens`
server attached exactly as in rounds 14 and 17 (build `vendor/jdogo-v431-119288f`, through the harness's logging
wrapper), asked only: is there a tool whose name contains `lens_list`? YES or NO. Variants alternate trial by trial,
so machine load hits both equally. Total $0.62.

| Variant | Found | Median time per start |
|---|---:|---:|
| default (as in the benchmark) | **14/100** | 5.9 s |
| `mcp_servers.data.required = true` | **100/100** | 6.6 s |

Why (from Codex's own session logs of round 17's failed attempts): Codex 0.160 runs the model in a code mode where MCP
tools are in an `ALL_TOOLS` catalog the model reads from a small program, and it builds that catalog without waiting
for MCP servers still starting. In one failed attempt the model printed `ALL_TOOLS` 1.0 s after `lens` had answered
`tools/list` and no `mcp__data__*` tool was in it; in the retry it looked 2.6 s after and the tools were there. `lens`
answers `tools/list` in 0.24–0.6 s on its own; the rest of the 2–5 s is Codex starting its servers. A required server
is waited for before the first turn.

This test fails far more often than the benchmark (5 of 29 first attempts in round 17) because its question makes the
model look at the tools at once; in the benchmark the model usually writes a sentence first, which gives the server
time. Fix in the proxy: `init --client codex` writes `required = true`, `doctor` warns without it
(jdogo-dev/jdogo-mcp-proxy PR #24).
