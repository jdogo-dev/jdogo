# Round 20: `lens_open` with `query` (one call per question) vs Codex's own shell (2026-12-25)

The round 17 setup on a prototype (`vendor/jdogo-v44lens-b6cf211`, proxy branch `feat/lens-one-call`): `lens_open`
names the files in its description and takes an optional `query`, so a question can be answered in one call. Both
arms run fresh (round 17's shell arm is not reused). Codex `gpt-6.1-terra`, codex-cli 0.160, 3 repeats, list prices.
Total $0.47.

| Arm | Correct | Cost per correct answer, retries included | Tool output per run | Calls per run | Prompt per run |
|---|---:|---:|---:|---:|---:|
| shell | 24/24 | $0.0118 | 23,459 | 3.5 | 59,381 |
| lens | 24/24 | **$0.0076 (−36%)** | 663 | 2.0 | 48,533 |

Round 17 (4.3.1, three calls per question): lens $0.0133, +2% against the shell. Every lens run here took exactly two
tool calls and none needed a retry. Why it works: round 17's lens prompt per run was 77,239 tokens, not because of the
tool definitions (443 tokens) but because each tool call is a model request that resends about 12,000 tokens of
context; removing `lens_list` and the separate `jdogo_ctx` removes two requests.

No run here set `required = true`; that none of the 24 lost the tools is chance (round 17: 5 of 29).
