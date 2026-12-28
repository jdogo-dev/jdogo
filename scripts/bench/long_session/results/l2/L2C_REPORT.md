# L2c: freshness and state awareness (Haiku)

Pre-registration: `PREREGISTRATION_L2C.md`. 36 sessions ran with no reruns and no failed sessions: arms A, D0, D1 and D2,
on Kubernetes, orders and statistics, seeds 201–203, 24 turns each. The run was Claude Code `haiku`
(claude-haiku-4-5-20251001) on 2026-12-26, with builds D0 `v431fix-query-1fe4ffb` and D1/D2 `v431fix-fresh-5665f11`.
Spend was **$24.40 of the $30 cap**, as Claude Code reported it.

## Verdict under the pre-registered criteria

**Neither D1 nor D2 passes.** Both fail the same two criteria: C1 (stale answers no higher than raw JSON) and C6 (at least
30% fewer stale answers than D0 after compaction). Both pass C2, C3, C4, C5 and C7.

| Criterion | D1 labels | D2 refresh |
|---|---|---|
| C1 stale ≤ raw JSON (52) | ✗ 72 | ✗ 56 |
| C2 cost per correct ≥20% below raw JSON | ✓ −43% | ✓ −53% |
| C3 accuracy within 5 points of raw JSON (40.7%) | ✓ 48.6% | ✓ 65.3% |
| C4 zero silent proxy errors | ✓ 0 | ✓ 0 |
| C5 zero unauthorized refreshes | ✓ 0 | ✓ 0 |
| C6 post-compaction stale ≥30% below D0 (47) | ✗ 37 (−21%) | ✗ 35 (−26%) |
| C7 trap recovery not below D0 − 5 points (7.4%) | ✓ 15.7% | ✓ 38.8% |

## Pooled results (9 sessions, 216 questions per arm)

| | A raw JSON | D0 frozen | D1 labels | D2 refresh |
|---|---|---|---|---|
| Correct | 88 (40.7%) | 101 (46.8%) | 105 (48.6%) | **141 (65.3%)** |
| Stale answers | **52** | 88 | 72 | 56 |
| Stale before compaction | 25 | 41 | 35 | **21** |
| Stale after compaction (81 turns) | **27** | 47 | 37 | 35 |
| Trap recovery (121 trap turns) | 11.6% | 7.4% | 15.7% | **38.8%** |
| Actual cost (Claude Code) | $8.02 | **$4.87** | $5.46 | $6.05 |
| Actual cost per correct | $0.091 | $0.048 | $0.052 | **$0.043** |
| Standardized cost, no cache | $21.65 | $21.23 | $23.96 | $26.74 |
| Standardized cost per correct, no cache | $0.246 | $0.210 | $0.228 | **$0.190** |
| Tool-output tokens | 336,927 | **130,899** | 180,827 | 251,655 |
| Model requests (`num_turns`) | **420** | 455 | 500 | 557 |
| Tool calls | **204** | 239 | 284 | 340 |
| Uncached input tokens | **2,584** | 3,988 | 4,334 | 4,584 |
| Cache-write tokens | 1,398,414 | 759,439 | **750,847** | 990,158 |
| Cache-read tokens | **16.7 M** | 19.0 M | 21.4 M | 24.1 M |
| Output tokens | 710,964 | **290,110** | 361,736 | 330,221 |
| Upstream refreshes (proxy count) | – | – | – | 99 |

The standardized cost with measured cache equals the actual cost: the pinned Haiku 4.5 prices in `l2c/prices.json`
reproduce the CLI's figures. Model requests and tool calls are counted separately; one model request can make several
tool calls.

## Paired comparison with raw JSON (bootstrap over the 9 workload × seed cells, 95% intervals)

| vs A | Extra correct | Extra stale | Cost per correct |
|---|---|---|---|
| D0 | +13 [0, +26] | +36 [+29, +43] | −47% [−61%, −30%] |
| D1 | +17 [+1, +33] | +20 [+12, +29] | −43% [−57%, −27%] |
| D2 | **+53 [+30, +77]** | **+4 [−15, +22]** | **−53% [−62%, −41%]** |

D2's accuracy gain and its cost advantage are clear even at 9 sessions per arm. Its stale count is statistically level
with raw JSON (the interval spans zero), but it is still 4 higher, which the pre-registered C1 counts as a fail.

## By workload

| Workload | A | D0 | D1 | D2 |
|---|---|---|---|---|
| Kubernetes, correct / stale | 30 / 20 | 35 / 30 | 40 / 24 | **54 / 14** |
| Orders, correct / stale | 28 / 14 | 36 / 28 | 39 / 24 | **50** / 16 |
| Statistics, correct / stale | 30 / 18 | 30 / 30 | 26 / 24 | **37** / 26 |

## Why D2 fails the stale criteria: Haiku often does not ask for a refresh

D2 only helps when the agent passes `freshness: "latest"`. How often it did that varied a lot between sessions:

| D2 session | Refreshes | Correct | Stale |
|---|---|---|---|
| k8s 201 / 202 / 203 | 16 / 8 / 21 | 19 / 14 / 21 | 3 / 9 / 2 |
| orders 201 / 202 / 203 | 17 / 10 / 18 | 18 / 13 / 19 | 3 / 9 / 4 |
| stats 201 / 202 / 203 | 7 / 0 / 2 | 14 / 11 / 12 | 7 / 11 / 8 |

The 4 sessions with 16 or more refreshes (k8s and orders, seeds 201 and 203) had 2–4 stale answers each, against 3–7
for raw JSON in the same cells. The sessions with few refreshes, all of statistics and seed 202, look like D1. So the stale-answer failures come from the
agent not using the refresh, not from refreshes that returned wrong data. This is an observation after the run, not a
pre-registered result.

## Proxy correctness

- `l2c_check.py`: zero silent errors, zero unauthorized refreshes, zero unlabelled answers in all 18 D1/D2 sessions.
- The proxy logged 99 refresh requests: 99 refreshed, 0 failed, 0 timed out, 0 refused. 94 refreshed answers were checked
  against a recomputation over the source's true data, and all matched. 5 could not be checked, because the version they
  used had already dropped out of the proxy's 8 retained versions.
  `l2c_check.json` has the per-session counts.
- `l2_proxy_check.py` (the agent's view of the data against the generator's truth): 0 errors for D0, D1 and D2.
- Known gap: the harness's per-turn attribution counted 101 refresh asks and 88 refreshes, while the proxy's own counters
  give 99 and 99. The difference comes from how turns are attributed; it doesn't affect correctness. The proxy counters
  are the authoritative figure.

## Not measured in L2c

- **Upstream cost of refreshes:** D2 made 99 extra source calls across 9 sessions, about 11 per session. Refresh latency,
  bytes fetched and duplicate refreshes were not recorded. Add them before any further refresh experiment.
- **Independent reference snapshots for the checker:** the check still relies on versions the proxy kept.
- **Other models:** Codex or Gemini confirmation was not part of L2c.

## Files

`results/l2/l2c/`: sessions.jsonl, spend.json, prices.json, l2c_check.json, proxy_check.json, l2c_report.json. The raw
run folders are kept in the trials archive (see `jdogo-trials-archive/INDEX.md` in the workspace).

## Addendum (2026-12-27): independent check of every refresh

The L2d checker (`l2c_check.py` with `l2d_ref.js`) recomputes every refreshed answer from the generator's rows in a
fresh store of the frozen D0 build, so it no longer depends on versions the proxy kept. Rerun on L2c: all 99 refreshes
checked (88 query, 4 snapshot, 4 lookup, 3 slice), 0 silent errors, 0 unchecked. The 5 previously unchecked refreshes
are now covered. The harness's own per-turn refresh count (88) missed text answers labelled "Freshness: refreshed";
`ls_run.py` now counts both forms.
