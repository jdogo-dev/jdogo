# L2d report: agent-requested refresh (D2) vs operator refresh policy (D3)

Date: 2026-12-27.
- **Design:** `PREREGISTRATION_L2D.md`. Sections 1–9 are frozen in dd4b385. Amendment 1 (37f2ddd) and Amendment 2
  (e0743bd) were written after the start.
- **Model:** Claude Code `haiku` (claude-haiku-4-5-20251001).
- **Matrix:** raw JSON (A), D2 and D3 on Kubernetes, orders and statistics, seeds 204–206. 27 valid sessions, 648
  turns, all 9 cells complete for all three arms.
- **Spend:** $27.09 of the $28 cap. $5.30 of it was spent on contaminated or interrupted runs.

## Verdict

**D3 fails the pre-registered acceptance test**, on E6 only. It passes the other six criteria, including E1 and both
versions of E5.

| | Criterion | Result | |
|---|---|---|---|
| E1 | D3 stale ≤ A stale | 41 ≤ 44 | **pass** (narrow) |
| E2 | D3 accuracy ≥ D2 − 5 pts | 70.8% vs 57.4% | **pass** |
| E3 | D3 cost per correct ≤ 0.8 × A | $0.045 vs $0.091 (−50%) | **pass** |
| E4 | zero silent proxy errors | 0 (148 refreshes checked; view check 0) | **pass** |
| E5 original | zero unauthorized and zero refreshed historical queries (D3) | 0 and 0 | **pass** |
| E5 amended | zero unauthorized and zero automatic historical refreshes (D3) | 0 and 0 | **pass** |
| E6 | D3 stale after compaction ≤ 0.7 × D2 | 24 vs 20.3 (D2: 29) | **fail** |
| E7 | ≤ 24 refreshes per session; largest p90 ≤ 1,000 ms | 16.4; 356 ms | **pass** |

**About E1 and E5:**
- **E1** was failing narrowly at 21 of 27 sessions on matched cells. It passes on the complete matched set (all 9
  cells), with a bootstrap interval that includes zero.
- **E5 as originally written was breached during the run, but by D2, not D3.** The stop rule fired twice on D2 agent
  requests that combined `version` with `freshness: "latest"`. Amendment 1 then split the classification, and the rest
  of the run used the amended rule. In D3 both definitions give 0. In D2 the original count is 2, both agent-requested
  conflicts, and the automatic count is 0.

## Results (pooled = paired; all 9 cells complete in every arm)

| | A raw JSON | D2 | D3 |
|---|---|---|---|
| Correct (of 216) | 92 (42.6%) | 124 (57.4%) | **153 (70.8%)** |
| Stale | 44 | 58 | **41** |
| Stale before / after compaction | 23 / **21** | 29 / 29 | **17** / 24 |
| Other wrong (wrong value or no answer) | 80 | 34 | **22** |
| Recovery on changed-data turns | 10.6% | 28.5% | **50.4%** |
| Actual cost | $8.34 | **$6.53** | $6.91 |
| Cost per correct, actual | $0.091 | $0.053 | **$0.045** |
| Cost per correct, standardized, no cache | $0.245 | $0.215 | **$0.193** |
| Tool-output tokens | 412,676 | **234,719** | 311,620 |
| Model requests / tool calls | **357 / 140** | 511 / 295 | 575 / 359 |

Actual cost equals the standardized cost under the measured cache split, because the CLI's cost uses the same
pinned prices.

**Paired bootstrap over the 9 cells** (10,000 resamples, 95%):

| | Correct | Stale | Stale after compaction | Cost per correct |
|---|---|---|---|---|
| D3 vs A | +61 [+44, +76] | −3 [−19, +15] | +3 [−11, +19] | −50% [−60%, −40%] |
| D3 vs D2 | +29 [+13, +46] | −17 [−37, 0] | −5 [−22, +10] | −14% [−29%, +3%] |

**By workload** (correct / stale / stale after compaction, 72 turns per arm):

| | A | D2 | D3 |
|---|---|---|---|
| Kubernetes | 31 / 15 / 8 | 54 / 12 / 3 | **56 / 8** / 4 |
| Orders | 32 / **14 / 6** | 40 / 25 / 16 | **51** / 18 / 12 |
| Statistics | 29 / 15 / 7 | 30 / 21 / 10 | **46 / 15** / 8 |

Kubernetes is D3's strongest workload. Orders is the only one where raw JSON has fewer stale answers.

## D3 operations

| Counter (9 D3 sessions) | Value |
|---|---|
| Refreshes, all successful | 148: 80 agent-requested, 62 policy, 6 schema (before `describe`) |
| Failed, timed out, rate-limited, deduplicated | 0, 0, 0, 0 |
| Refreshes that found unchanged data | 68 (46%) |
| Explicit historical asks (kept historical, never refreshed) | 128 |
| Upstream bytes for refreshes | 4.9 MB |
| Refreshes per session | mean 16.4, max 22 |
| Refresh latency (largest per-session p90) | 356 ms |

**Independent refresh check.** Every refreshed answer was recomputed from the generator's rows in a fresh store of
the frozen D0 build (`l2d_ref.js`):
- **D3:** 148 of 148 checked, 0 errors (117 query, 11 lookup, 7 snapshot, 6 slice, 6 describe, 1 diff).
- **D2:** 59 of 59 checked, 0 errors. The D2 proxy counted 60 refreshes against 59 visible in its answers. The
  difference of one is reported, not explained.
- **View check** (`l2_proxy_check.py`): 0 errors. 9 handles could not be resolved to a view, which is not an error.

## Why D3 still has stale answers (offline analysis, exploratory: `l2d_pinning.py`)

| Stale cause (first match) | A | D2 | D3 | D3 after compaction |
|---|---|---|---|---|
| No tool call | 43 | 20 | 17 | 8 |
| Explicit version pinned | 0 | 22 | 22 | 15 |
| Unrefreshed handle answer | 0 | 16 | 1 | 0 |
| Refreshed, still stale | 0 | 0 | 1 | 1 |
| Called the source itself | 1 | 0 | 0 | 0 |

**What D3 fixed and what it didn't:**
- **Fixed:** D3 removes D2's unrefreshed-handle stale answers almost entirely (16 → 1). That is the problem it was
  designed for.
- **Left:** what remains is answers without any tool call (no proxy can help) and **explicitly pinned versions**.

**What the 22 pinned D3 turns needed**, classified by question type (15 after compaction):

| Need | D3 all | D3 after compaction | A live reference would fix it? |
|---|---|---|---|
| Current data, answered from an old version (lookup, aggregate, checkpoint) | 4 | 4 | yes |
| "Since turn 1 until now": a diff whose end version was not the latest | 6 | 0 | yes |
| "Since turn N / in turn 20 / since the previous turn": the agent picked the wrong version for turn N | 12 | 11 | **no**, it needs the version that was current at turn N |

**Answer to the review's question:**
- **A live handle would have fixed at most 10 of 22 pinned stale answers**, and only **4 of the 15 after
  compaction**.
- **The main post-compaction failure is temporal addressing.** After compaction the agent no longer knows which
  version number corresponds to "turn 16", and guesses: for example "query version 4 vs version 3" when turn 16 was
  version 6.
- **Live/historical split:** separating live and historical handles helps the first two rows. The third row needs
  snapshots addressed by observation time or label (for example "as of 10:15" or "as of turn 16"), which the proxy
  already records per version as `observedAt`.
- **Replay check:** replaying the pinned calls without their pin confirms only 1 turn per arm by exact value. This is a
  strict lower bound: most of these questions need a derived answer (an ID list or a difference) that an automatic
  value comparison does not credit.

These are hypotheses for a later offline design, not changes to D3.

## Audit of the run

**Interruptions** (all recorded in `spend.json` and the amendments):

| Event | Cost | Treatment |
|---|---|---|
| Harness crash after D2 Kubernetes 204, turn 1 (`UnboundLocalError`) | $0.07 | session rerun once |
| Pause (Amendment 1): the operator killed the shell wrapper, not the runner, so the run continued while reported as paused | – | disclosed in Amendment 2 |
| Two runners at once in the same run directories | $4.48 | 5 sessions excluded (D3 orders ×2, A statistics ×2, D2 statistics; all seed 204) |
| Partial D3 statistics 204 (stopped at turn 18) and a timed-out D2 statistics attempt | $0.75 | rerun |

**Overwritten traces.** Each cell reuses one run directory, so the reruns overwrote these:
- **Excluded sessions' traces:** the per-turn outputs (`turn*.out`) and `tool_log.jsonl` of the 5 excluded sessions
  and the partial D3 statistics session. Their tool logs are shorter than their recorded offsets. This corrects an
  interim message that said the tool logs stayed intact.
- **What remains of them:** only their summary records in `sessions.jsonl`: per-turn answers, scores, tool names,
  token counts and costs.
- **Earlier check results:** the checks run on them before they were overwritten (in the f0f2865 history) showed 13
  refresh mismatches, all in the two contaminated D3 orders sessions. Two runners shared one fake data server, so data
  was served at the wrong turns.

**Valid sessions are independently checkable.** All 27 valid sessions have their own 24 turn outputs (every file is
newer than the session's start) and a tool log covering their recorded offsets.
- **The 5 sessions completed before the overlap:** A, D2 and D3 Kubernetes, and A and D2 orders, all seed 204. Their
  last turn files are from before the second runner started at 00:01:18, and each used its own directory, not shared
  with any other session. The checker found 0 events in them.
- **The 4 reruns of contaminated cells:** they ran with a single runner. A lock (`run.lock`) now refuses a second
  runner per phase.

**No excluded session contributes to any metric.** `l2d_report.py`, `l2c_check.py`, `l2_proxy_check.py` and
`l2d_pinning.py` all drop the sessions listed in `results/l2/l2d/excluded.json` by (arm, workload, seed, start time).

## Limits

- **One model.**
- **Benchmark clock:** a turn clock with a 30 s maximum age, so every later turn's handle is older than the limit.
- **Workloads:** synthetic, with fixed question templates.
- **Combined effect:** D3's result is the combined effect of policy refresh, schema refresh and the stronger
  historical wording. The trigger counts show which acted, but the effect is not attributed per mechanism.
- **Not tested here:** the conflicting-freshness validation (Amendment 1) and time-addressed snapshots.

## Files

- **Results directory** (`results/l2/l2d/`):
  - `sessions.jsonl`, `spend.json`, `excluded.json`, `prices.json`
  - `l2c_check.json`, `proxy_check.json`, `l2d_report.json`, `l2d_pinning.json`
- **Scripts:** `l2d_report.py`, `l2c_check.py`, `l2d_ref.js`, `l2d_pinning.py`, `ls_run.py`, `ls_stack.py`.
- **Traces:** `~/.cache/jdogo-long-session/l2`, plus the run log `~/.cache/jdogo-long-session/l2d_run.log`. Both are
  archived in jdogo-trials-archive.
