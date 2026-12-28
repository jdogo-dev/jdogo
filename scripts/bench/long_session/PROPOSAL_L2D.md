# L2d proposal: agent-requested refresh (D2) vs operator-controlled refresh (D3)

Status: **proposal only.** No code has been written. No paid runs, merges or releases are planned until the owner
approves, and L3 stays frozen. It is based on `results/l2/L2C_OFFLINE.md`.

## Why

In L2c, D2 never gave a stale answer after a refresh, but Haiku often didn't ask for one:
- **Unrefreshed snapshots:** 22 of D2's 56 stale answers came from answering a retained snapshot without refreshing it.
- **Ceiling:** a refresh policy could have recovered at most those 22. Replaying the agent's own query over the true
  data confirms 5 of them; 17 could not be replayed.
- **Out of reach:** two causes need other fixes, no-tool answers (17) and pinning an explicit older version after
  compaction (9).

L2d tests whether taking the decision away from the agent closes the freshness gap without losing D2's accuracy and
cost.

## Arms (Haiku first)

| Arm | What it is |
|---|---|
| A | raw JSON (reference for C1) |
| D2 | the L2c build `v431fix-fresh-5665f11`, `--refresh-tools`, unchanged |
| D3 | D2 plus an operator refresh policy (below) |

New seeds 204–206 on Kubernetes, orders and statistics: 27 sessions of 24 turns, with the same harness, questions and
compaction as L2c. Running a new D2 alongside D3 avoids comparing against a run from another day.

## D3 behaviour (to build on `feat/freshness`, off by default)

- **Policy per tool, set only by the operator:**
  `--refresh-policy list_pods=max_age:30,list_orders=max_age:15,…`. A tool without a policy keeps D2's behaviour.
  Only tools that are also in `--refresh-tools` are allowed, and the operator lists them as read-only.
- **When it refreshes:** before any `jdogo_ctx` answer (query, slice, snapshot, diff, **and describe**, so new columns
  are seen), if the handle's observation is older than `max_age`. It uses the stored verbatim arguments, as D2 does, and
  never touches write tools.
- **Explicit historical queries are unchanged:** `version` is never refreshed. The answer's first line becomes
  "Historical vN, not current: latest retained is vM; omit version for current data". This targets the version pinning
  seen after compaction, without changing the semantics.
- **One refresh at a time per handle:** concurrent asks share one refresh. There is a per-tool rate limit (default
  6/min) and the existing timeout. If a refresh is skipped, fails or times out, the answer says so ("refresh_failed" or
  "rate_limited") and is never presented as current.
- **Benchmark clock:** a deterministic clock (`--clock-file`, written by the harness at each turn: turn × 60 s). The
  policy then depends on turns, not on how fast the model replies. The production default is the system clock.
- **Same safeguards as D2:** session isolation, original arguments, and nothing the operator didn't list.

Offline work before any paid run, at $0:
- unit and CLI tests for every rule above, the L2c offline scenarios included;
- the differential check that D3 with no policy is byte-identical to D2;
- a dry run of all three arms through the harness.

## Metrics

All of L2c's metrics, plus:
- stale answers by cause, using the `l2c_offline.py` classifier;
- policy refreshes vs agent refreshes;
- refreshes that saw unchanged data (wasted);
- upstream calls, bytes and refresh latency per session;
- rate-limited and failed refreshes;
- no-tool turns, reported separately, since D3 cannot fix them.

## Acceptance criteria (to freeze in a pre-registration before the run)

| | Criterion |
|---|---|
| E1 | D3 stale answers ≤ A's |
| E2 | D3 stale answers after compaction at least 30% below D2's |
| E3 | D3 accuracy not below D2's by more than 5 points |
| E4 | D3 cost per correct answer not above D2's by more than 15% |
| E5 | zero silent proxy errors, zero unauthorized or write refreshes |
| E6 | no explicit historical query answered with current data (historical semantics unchanged) |
| E7 | upstream calls per session reported; wasted-refresh share ≤ 60% |

## Budget

The estimate from L2c's actual costs per session is A $0.89, D2 $0.67 and D3 about $0.75, so 9 × (0.89 + 0.67 + 0.75)
≈ **$21**. The proposed cap is **$25**. That fits the review's $20 Haiku line plus part of the contingency. Long-session
spend so far is about $108 of $225.

Codex and Gemini confirmation come only after this, each with its own estimate and approval. The review's lines are
$20 and $45.

## Stop before spending

Stop at the offline stage if either of these happens:
- any offline test shows D3 refreshing a tool outside the list, refreshing a historical query, or changing a D2 answer
  with no policy set;
- a dry run shows the policy adding more than 2 upstream calls per turn.
