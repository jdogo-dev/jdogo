# 4.4 release-candidate check with Codex: results (2026-12-27)

Plan: [RC44_CODEX_PLAN.md](../../RC44_CODEX_PLAN.md) (commit 3f41dc7, written before the run). Codex CLI 0.160.0,
`gpt-6.1-terra`, L2e harness, k8s and orders, seeds 210–211, raw JSON (A) vs D3 on the 4.4 candidate (D3RC, build
`rc44-b2fa620`). 8 of 8 sessions complete, no quota errors, none stopped. **Spend: $7.70 of the $15 cap.**

## Sessions

| Workload | Seed | Raw JSON | D3RC | Accuracy check | Cost per correct check |
|---|---|---|---|---|---|
| k8s | 210 | 19/24, $1.106 ($0.058) | 21/24, $1.109 ($0.053) | pass | pass |
| orders | 210 | 19/24, $0.839 ($0.044) | 21/24, $0.894 ($0.043) | pass | pass |
| k8s | 211 | 19/24, $0.848 ($0.045) | 22/24, $0.947 ($0.043) | pass | pass |
| orders | 211 | 19/24, $0.796 ($0.042) | 23/24, $1.165 ($0.051) | pass | **fail (+21%)** |
| **All** | | **76/96, $3.59 ($0.047)** | **87/96, $4.11 ($0.047)** | 4/4 | 3/4 |

No stale answers in either arm.

## The three checks

1. **Correctness: pass.** 0 proxy state errors (l2_proxy_check.py, 58 whole-table views checked), 0 silent errors,
   0 unauthorized refreshes, 0 unlabelled answers, 0 automatic refreshes of historical questions (l2c_check.py).
2. **Accuracy: pass in every pair.** D3RC +11 correct answers over 96 questions (+2 to +4 per session).
3. **Cost per correct answer: fails in one pair** (orders 211: $0.051 vs $0.042). Over all four pairs the two arms
   are equal ($0.0473 vs $0.0472).

Per the plan, the failed check blocks the release until it is understood.

## What explains the cost result

- D3RC put 50–70% fewer tool-output tokens into context in three sessions (37k–72k vs 109k–149k), but each D3RC
  session had more input (9.2M–11.8M prompt tokens, 95–96% cached, vs 7.2M–8.4M) and about 1.7× the output tokens
  (26k–32k vs 15k–17k): Codex makes extra `jdogo_ctx` calls (up to 12 in one turn), and every call re-sends the
  conversation. Codex's cached-input price ($0.05/M) makes the saved tool output worth little against that.
- orders 211 is the outlier: 144k tool-output tokens (Codex fetched whole tables more often) plus the most requests.
- With Codex, raw JSON had **no stale answers** (Codex calls the list tools again in about 60% of turns), so the
  problem D3's refresh addresses for Haiku barely appears; D3RC's accuracy gain comes from exact `jdogo_ctx` queries.
  This matches the earlier real-server finding that Codex gains little in cost from adaptive mode.

## Finding: the refresh policy never refreshed in this harness

Every D3RC session had **0 refreshed answers** and exactly 3 `refresh_failed` answers ("the original call is not
known in this session"). Cause: the harness keeps one proxy alive for the whole session, and Codex reconnects on every
turn (`codex exec resume`), sending a new MCP `initialize`. The 4.4 hardening (#32) deliberately forgets the calls
it may repeat on a new `initialize`. In turns where Codex answered from a handle without calling the list tool
(turns 10, 20, 22 of k8s 210), the proxy could not refresh and said so; it never labelled old data current. The frozen
D3 build in L2d/L2e kept those calls across reconnects, which is why Haiku's D3 sessions refreshed.

- In a normal stdio setup the client starts its own proxy, so a reconnect is a new process and nothing carries over
  anyway; within one interactive client session (one connection) the policy works as in L2d/L2e.
- The offline RC replay did not catch this: it sends one `initialize` per session, not one per turn.
- So this run checks the candidate's correctness and compatibility with Codex, but **not** the refresh policy's
  benefit across reconnects. Whether a re-initialize from the same client should keep the repeatable calls (after the
  tool list is checked again) is a design decision for the user, not changed here.

## Limits

One model, two seeds, two simulated workloads; API-equivalent costs from pinned prices. Descriptive, not a statistical
test. No rescue runs.

## Follow-up (same day): calls kept across reconnects

The user chose to keep repeatable calls when the client reconnects. #32 commit 1211bef: a new `initialize` no longer
clears them; automatic refresh still waits until the server's tool list has been checked again (so a tool now
declared writing or destructive is not repeated). Offline checks, no model:

- `l2_rc_replay.py --reconnect` now sends `initialize` + `tools/list` at every turn, as the live CLIs did. The frozen
  research build's replay still matches the live logs exactly (0 differences over 687 calls).
- All 18 L2d/L2e D3 sessions through b2fa620 with reconnects: 576 of 687 replies differ from the research build
  (`rc_replay_reconnect_b2fa620.json`); the earlier replay with one `initialize` per session had hidden this.
- The same through 1211bef: 682 identical, 3 intended H2 refusals, 2 resulting later refreshes, 0 regressions
  (`rc_replay_reconnect.json`).
- The 4 Codex D3RC sessions of this run through 1211bef (`rc_replay_codex_1211bef.json`): 0 `refresh_failed` answers
  remain (12 in the run) and 13 answers are `refreshed` (3, 3, 4, 3 per session; the extra one in k8s 211 is a knock-on). Later replies differ as a knock-on: version numbers move, so the recorded later
  arguments name other versions (4 replies then find no such version), which a replay cannot avoid.
- Combined RC check (`rc-4.4-check.sh`) with 1211bef: passes on Node 20 and 22, pack and clean install.

Not measured: the effect of working refresh on Codex accuracy and cost. That would need a new paid run, which needs
separate approval. The cost-per-correct failure in orders 211 stands as recorded above.

## Rerun on 1211bef (Amendment 1, same day): $7.67 of $15

8 of 8 sessions complete, none stopped. Raw JSON rerun in the same time window.

| Workload | Seed | Raw JSON | D3RC (1211bef) | Refreshed answers | Accuracy | Cost per correct |
|---|---|---|---|---|---|---|
| k8s | 210 | 19/24, $1.046 ($0.055) | 22/24, $1.281 ($0.058) | 8 | pass | fail (+6%) |
| orders | 210 | 19/24, $0.808 ($0.043) | 23/24, $1.137 ($0.049) | 2 | pass | fail (+16%) |
| k8s | 211 | 19/24, $0.939 ($0.049) | 22/24, $0.629 ($0.029) | 17 | pass | pass (−42%) |
| orders | 211 | 19/24, $0.789 ($0.042) | 23/24, $1.044 ($0.045) | 3 | pass | fail (+9%) |
| **All** | | **76/96, $3.58 ($0.0471)** | **90/96, $4.09 ($0.0455)** | 30 | 4/4 | 1/4 |

- **Correctness: pass.** 0 proxy state errors, 0 silent errors (all 30 refreshed answers checked against the source
  at their turn), 0 unauthorized refreshes, 0 unlabelled answers, 0 automatic refreshes of historical questions, no
  stale answers. k8s 211 has 0 whole-table views to check because Codex called `list_pods` once; its 17 refreshed
  answers are checked.
- **Accuracy:** D3RC 90/96 vs 76/96 (first run 87/96), better in every pair.
- **Cost per correct answer:** 3% lower overall, but higher in 3 of 4 pairs, so the pre-set check still fails.

### Why the cost varies so much

The cost depends on how Codex uses the handle, not on the proxy:

- **k8s 211, the cheapest session of both runs ($0.63):** Codex called `list_pods` once and then asked `jdogo_ctx`
  every turn; the policy refreshed the data 17 times. Tool output into context: 15k tokens (raw JSON: 159k).
- **The other three D3RC sessions:** Codex called the list tool again in most turns (12–16 times) *and* queried the
  handle (47–54 `jdogo_ctx` calls), so it paid for both: more model requests, more cached input and about 1.8× the
  output tokens of raw JSON. Tool output was close to raw JSON (101k–163k).
- Run-to-run noise is large: the same D3RC cell cost $0.95 in one run and $0.63 in the other (k8s 211), $1.11 and
  $1.28 (k8s 210). Two seeds cannot separate a 5–15% cost difference from that noise.

Raw JSON never had stale answers with Codex, in either run: Codex re-reads the list tools on its own. So for Codex,
D3's value here is accuracy (+14 to +11 correct answers per 96) at about the same cost, and much lower cost when the
agent relies on the handle instead of re-listing.

Per the plan, the failed cost check blocks the release until the user decides how to treat it.

## Decision (user, 2026-12-27)

"Accept, document it": the failed per-pair cost check does not block 4.4, on condition that the result is
documented. Done in proxy #32 commit e271630 (README "Measured, with limits", CHANGELOG, PR description). Correctness
and accuracy checks passed in both runs.
