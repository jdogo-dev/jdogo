# Round 6: Headroom arm (2026-12-08/09)

raw_json MCP stack with the CLI's model traffic through a local Headroom 0.45.0 proxy (setup and source review:
`../../HEADROOM_DESIGN.md`). 21 held-out tasks (incl. shop_out_of_stock_v2), Codex and Claude Haiku, one run each,
$6.56 total. No Gemini: Antigravity has no route through a local proxy. `~/.codex/config.toml` unchanged
(checksum logged before and after).

## Codex: 20/21 correct, $1.66

On the 20 original tasks, against the round 2 / 2c arms (RC on 67e0344):

| Arm | Correct | Per correct | Without the 20-poll task |
|---|---:|---:|---:|
| jdogo_4_0_rc | 19/20 | $0.047 | $0.016 |
| json_unified_delta | 19/20 | $0.048 | $0.017 |
| toon | 20/20 | $0.074 | $0.027 |
| **headroom** | 19/20 | $0.083 | $0.028 |
| raw_json | 19/20 | $0.091 | $0.031 |

Headroom cut Codex's requests by 10.7% (its own log, 3.77M → 3.36M tokens) and cost per correct task by about 8%
against raw_json. Codex already trims large tool results itself. The 20-poll task: $1.07, against $0.62 for the RC.

## Claude Haiku: 11/21 correct, $4.89

Headroom cut Claude Code's requests by 17.2% (10.42M → 8.63M tokens). Ten misses. Some are Haiku's own habit
(passing `limit` and answering from one page, as in round 3), but several answers show the model working from a
partial table: k8s_billing_failing answered 5 (expected 89), fin_disputed_accounts 10 (55), handoff_sum 19684.20
(23190.22), and three replies said the data or the tools to process it were not available. Headroom's JSON
compressor keeps first/last items and outliers and drops the rest; the originals are meant to come back through
`headroom_retrieve`, but in all 209 checks the proxy logged "headroom_retrieve is resident but this request carries
no redeemable marker, so server-side retrieval cannot fire". With Claude Code in this setup the dropped rows never
came back. That may be an integration limit of proxy mode with Claude Code rather than of Headroom as such.

Round 3 (Haiku, other arms) is not finished, so the Haiku comparison waits for it.
