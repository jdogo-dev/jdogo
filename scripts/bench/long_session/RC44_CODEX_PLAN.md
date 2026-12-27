# 4.4 release-candidate check with Codex (written before the run, 2026-12-27)

Approved by the user on 2026-12-27 ("Approve the $15 Codex run"). A release-candidate check for compatibility,
accuracy regressions and cost regressions, not a research gate. No rescue runs follow.

## Design

- Model: Codex CLI 0.160.0, `gpt-6.1-terra` (prices pinned in `jdogo_4_0_live/results/prices.json`: $1.00 input,
  $0.05 cached input, $5.00 output per million tokens; API-equivalent cost).
- Harness: L2e (`LS_QUESTIONS=3`, time-phrased questions, deterministic clock T0 = 2026-12-28T10:00Z + 1 min per
  turn, compaction before turn 16, `LS_SCALE=0.27`).
- Arms: A (raw JSON) and D3RC: D3's flags on the 4.4 candidate, which also needs the operator's confirmation:
  `--adaptive --refresh-tools T --refresh-read-only T --refresh-policy T=max_age:30 --clock-file`, T = the four
  whole-table list tools of the mock servers.
- Candidate build: `vendor/jdogo-rc44-b2fa620`, built by `rc-4.4-check.sh` from origin/main 763c79e merged with
  #27 cb9058a, #29 9c42716, #28 1fe4ffb, #30 5665f11, #31 3ecbe0d, #32 b2fa620 (Node 20.20.2).
- Workloads k8s and orders, new seeds 210 and 211; 8 sessions, seed outermost.
- Command: `LS_QUESTIONS=3 python3 ls_run.py --phase rc44-codex --models codex --arms A,D3RC --workloads k8s,orders
  --seeds 210,211 --cap 15 --stop-ratio 1.5`

## Spend rules

- Phase cap $15 (ledger `results/l2/rc44-codex/spend.json`); estimates A $1.60, D3RC $1.40 per session (~$12 total).
- Stop the whole run after any session that costs more than 1.5x its estimate.
- Codex quota errors (429) can end sessions early: incomplete sessions are reported, not rerun silently.

## Before the paid run

- $0 dry run of all 8 cells: all completed (`results/l2/rc44-codex-dry`).
- Refresh path: the dry run makes no `jdogo_ctx` calls, so two recorded L2e D3 sessions (k8s and orders, seed 207)
  were replayed through the vendored candidate with the D3RC flags: 84/84 replies identical to the frozen D3 build,
  including its policy refreshes.

## Checks (descriptive, per pair)

1. 0 proxy state errors, 0 silent errors and 0 unauthorized refreshes (refreshes only of the four confirmed tools).
2. D3RC accuracy no lower than raw JSON.
3. D3RC cost per correct answer no higher than raw JSON.

Any failure blocks the release until it is understood. All sessions and failures are reported as they are.

## Amendment 1: rerun on 1211bef (approved by the user, 2026-12-27, "Approve rerun (≤ $15)"), written before the run

- Same design, both arms again (raw JSON is rerun so each pair runs in the same time window), seeds 210–211, k8s and
  orders, phase `rc44b-codex`, cap $15, same stop rule (1.5x estimate; estimates are the first run's per-arm means).
- Candidate build `vendor/jdogo-rc44-1211bef` (#32 at 1211bef: calls kept across reconnects), `RC44_BUILD=rc44-1211bef`.
- Same three checks per pair. Also reported: refreshed / refresh_failed answers per session (expected: refreshes in
  turns where Codex answers from a handle without calling the list tool), and the first run next to this one.
- Command: `RC44_BUILD=rc44-1211bef LS_QUESTIONS=3 python3 ls_run.py --phase rc44b-codex --models codex --arms A,D3RC
  --workloads k8s,orders --seeds 210,211 --cap 15 --stop-ratio 1.5`
