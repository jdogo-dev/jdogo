# Round 9: Antigravity (`gemini-4-hydrogen-medium`), 4 arms x 20 tasks x 3 repeats (2026-12-22)

| Arm | Correct, runs 2-3 | Per correct, runs 2-3 | Correct, all | Per correct, all | Per correct, runs 1 / 2 / 3 |
|---|---:|---:|---:|---:|---|
| jdogo_4_0_rc (adaptive) | 38/40 | $0.2586 | 57/60 | $0.2672 | $0.2843, $0.2558, $0.2614 |
| json_unified_delta (handles as JSON) | 38/40 | $0.2641 | 57/60 | $0.2511 | $0.2253, $0.2674, $0.2607 |
| toon (whole table) | 39/40 | $0.6853 | 58/60 | $0.6998 | $0.7298, $0.7274, $0.6452 |
| raw_json (whole table) | 37/40 | $0.9656 | 57/60 | $0.9492 | $0.9189, $0.9674, $0.9637 |

Full tables (by workload and task, uncached input, spread across repeats, without the wording-fault task): `REPORT.md`.

## Shared notes (all three round 9 folders)

- **Design:** 20 held-out tasks (`heldout.py`) x 4 arms x 3 repeats = 240 scored runs per model. Arms run in a fixed
  order per task (`--rotate-arms` was added after this round, off by default).
- **Pin:** `vendor/jdogo-rc-6f2c65381dff` = jdogo-js da4aec7, the same adaptive engine as `@jdogo/mcp-proxy`
  4.0.0-rc.2 and 4.0.0. The group-by change in 4.0.1 is not measured here.
- **Seeded runs:** repeat 1 of the arms whose output does not depend on the proxy build (`toon`, `raw_json`) was reused
  from rounds 2, 4 and 8 (records carry `seeded_from`). Budgets counted the seeded cost.
- **Antigravity update:** agy updated itself to 1.6.2 on 2026-12-22, during this round. Its per-turn prompt grew from
  about 17.9k to 22.3k tokens, often with one extra turn, so every arm costs about 30% more than with the older
  release. Seeded Gemini runs are from the older release: compare Gemini on runs 2-3.
- **`shop_out_of_stock` wording:** turn 4 asks what changed "since your first check" without asking for a new check,
  and the data changes after check 3. Answering from the last snapshot is scored wrong. The reworded
  `shop_out_of_stock_v2` was answered correctly by every arm (round 5). REPORT.md has tables with and without it.
- **No-tool re-runs:** runs that made no tool call are re-run up to 3 times (`NO_TOOL_ATTEMPTS=3`); none happened here.
- **Costs:** Claude Code reports cost; Codex and agy are priced from tokens at `results/prices.json` list prices.
- The site summary is at https://jdogo.dev/docs/benchmarks#mcp-proxy-adaptive-mode-in-agent-clis-december-2026.
