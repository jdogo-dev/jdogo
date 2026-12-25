# Round 17: `lens` 4.3.1 vs Codex's own shell (2026-12-25)

The round 14 setup again (Codex `gpt-6.1-terra`, codex-cli 0.160, 3 repeats, arm order rotated, list prices) with
build `vendor/jdogo-v431-119288f`. Total $0.61.

| Arm | Correct | Cost per correct answer | Including the retries | Tool output per run (mean) | Calls per run |
|---|---:|---:|---:|---:|---:|
| shell | 24/24 | $0.0130 | $0.0130 | 30,456 | 3.5 |
| lens | 24/24 | $0.0122 | **$0.0133 (+2.1%)** | 742 | 3.2 |

**Headline: with the retries counted, lens costs 2.1% more than Codex's own shell here**, although it cuts tool output
by 97.6%. Codex offered the model no lens tools in 5 first attempts (4 questions; one twice); those cost $0.0258 and
are part of what a user pays. The cost without them (−6%) is shown for comparison with older rounds only.
Round 14 (lens prototype): −24% without retries, −13% with them.

Prompt size per run: shell 61,091 tokens, lens 77,239 (+16,148). Part is the lens tool definitions; part is how Codex
builds the session with MCP servers (the shell arm has no MCP server). See the 4.4 plan for the measurement. Same model and CLI; the lens arm's cost per run rose from $0.0094 to $0.0122
while its tool output did not change (716 → 742). Two causes in the records:
- fewer cached prompt tokens on the provider's side: 7,452 uncached tokens per lens run, against 4,707 in round 14
  (not under our control);
- about 5,000 more prompt tokens per lens run (72,152 → 77,239), most likely the longer tool descriptions of 4.3.
  That one is ours to trim.

As in round 14, lens wins where the shell prints a file into the context (`k8s_billing_failing` 170,739 tokens,
`sec_top_failed_ip` 70,168) and loses where Codex writes a good one-liner. Codex hid the lens tools in 5 first
attempts (round 14: 7); following the harness rule those were run again and are kept in `no_tool_attempts.jsonl`.
Their cost is in the "including the retries" column (the harness report shows it since this round).
