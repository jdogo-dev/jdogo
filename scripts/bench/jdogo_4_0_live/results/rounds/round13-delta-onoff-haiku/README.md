# Round 13: delta sync on vs off (2026-12-23)

Does `--adaptive` need delta sync on by default? Both arms run `@jdogo/mcp-proxy` 4.0.2 as published
(`vendor/jdogo-v402-da8040b`): `jdogo_4_0_rc` = `--adaptive` (handles + delta), `jdogo_no_delta` = handles only
(`--lazy-threshold 4000 --lazy-min-rows 20`). The four held-out tasks that call a tool more than once, 3 repeats,
arm order rotated. Codex results here; Claude Haiku in `round13-delta-onoff-haiku`.

Cost per correct answer, leaving out `shop_out_of_stock` (0 correct in every arm, the ambiguous wording found in
round 5 and round 12):

| Agent | Delta on | Delta off |
|---|---:|---:|
| Codex `gpt-6.1-terra` | **$0.185 (9/9)** | $0.294 (6/9) |
| Claude Code `claude-haiku-4-5` | $0.187 (6/9) | $0.170 (6/9) |

| Task | Codex on | Codex off | Haiku on | Haiku off |
|---|---|---|---|---|
| `longpoll_changes` (21 polls) | 3/3, $0.483 | 2/3, $0.510 | 3/3, $0.214 | 3/3, $0.193 |
| `recover_stock_count` | 3/3, $0.030 | 1/3, $0.035 | 0/3, $0.072 | 0/3, $0.070 |
| `shop_out_of_stock_v2` | 3/3, $0.040 | 3/3, $0.044 | 3/3, $0.088 | 3/3, $0.078 |
| `shop_out_of_stock` | 0/3 | 0/3 | 0/3 | 0/3 |

- **Codex:** delta on was cheaper on every task and more accurate; with it off Codex missed one long-polling run and
  two of three recovery runs.
- **Haiku:** the same answers right either way; delta on cost 9% more per correct answer. The difference is a few
  large reads the model chose, not the delta messages: two `snapshot` calls of about 8,300 tokens in one long-polling
  run and `slice` calls of about 4,200 tokens in two v2 runs. With 9 runs per arm this is within run-to-run spread.

Decision: **delta stays on by default in `--adaptive`.** `--lazy-threshold` without `--delta-sync` remains the
handles-only option. $6.19 in all (Codex $3.67, Haiku $2.53).
