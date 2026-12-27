# L2e pre-registration: time-addressed snapshots (D4) on a time-phrased workload

Status: **frozen before any paid run.** Nothing in L2e has run against a model. The dry run ($0) and the offline
checks below are done. A paid run needs separate approval of the budget in section 11.

## 1. Where this stands

- L2d (PREREGISTRATION_L2D.md, results/l2/L2D_REPORT.md) is closed. **D3 failed E6** (24 post-compaction stale
  answers, more than the 20.3 allowed). That outcome stands. L2e does not revisit or replace it.
- **L2e is a different workload.** Its questions name clock times and events ("at 10:04 UTC", "since the rollback
  started"), not turn numbers. Its data schedule changes from turn 2, not turn 9. Its seeds are new (207–209). Its
  results say nothing about L2d's turn-phrased questions, and L2d's say nothing about L2e's.
- The offline feasibility study (results/l2/TEMPORAL_SNAPSHOTS_FEASIBILITY.md) found that client-side time references
  could have recovered 8 of L2d's 11 pinned post-compaction cases, but that L2d's questions gave no timestamps. L2e
  asks whether time addressing helps when the questions do give them.
- **L2e is the last experimental cycle for temporal functionality.** Whatever it shows, no L2f or L2g follows to get
  past a failed criterion (section 9). After L2e the work moves to stabilization, documentation, integrations and
  adoption. No release, no merge, no larger retention and no L3 come out of L2e.

## 2. Question

With the same timestamps and event information given to every arm, does D4 (D3 plus time-addressed snapshots)
answer questions about earlier moments better than D3, without losing overall accuracy or cost efficiency, and
without ever answering from data it did not observe?

## 3. Arms

All three arms use Claude Code with Haiku (claude-haiku-4-5-20251001), the same prompts, the same questions and the
same data server. They differ only in what sits between the agent and the data.

| Arm | What the agent talks to | Build | Flags |
|---|---|---|---|
| A | the data server directly (raw JSON) | none | none |
| D3 | the proxy, frozen L2d configuration | vendor/jdogo-v431fix-policy-3ecbe0d (unchanged since L2d) | `--adaptive --refresh-tools <4 tools> --refresh-policy <tool>=max_age:30 … --clock-file` |
| D4 | the proxy, D3 plus time addressing | vendor/jdogo-v431fix-temporal-873461e | D3's flags plus `--temporal` |

**D4 is D3 plus one flag.** Both proxies are built from tag v4.3.1 with the same five changes (delta fix, query
arithmetic, row listing, freshness, D3 policy). D4's build adds two more:

1. **Byte-accounting fix** (branch fix/version-byte-accounting, commit 9c42716). Every retained version now counts
   against the byte limit, not only the current one. This was a real bug in the shipped store and is fixed
   separately from D4. Four regression tests cover it (tests/version-bytes.test.js). One of them fails on the old
   code and passes on the fix.
2. **Time-addressed snapshots** (branch feat/temporal-snapshots, commits ed02340 and 873461e). Off unless the
   operator passes `--temporal`.

**Parity, checked:** with the D3 flags and no `--temporal`, the D4 build returns byte-for-byte the same lines as the
frozen D3 build. That held over 60 random sessions and 2,311 client-visible lines (`node l2d_parity.js <D3 dist>
<D4 dist> 60 40 policy`). With only the D2 flags it also matches the L2c D2 build (2,318 lines). So any difference
between D3 and D4 in L2e comes from `--temporal`.

## 4. What D4 does (semantics, frozen)

With `--temporal`, the existing `jdogo_ctx` tool takes four additions. No new tool is added. The default schema and
the D3 refresh schema stay exactly as they were. Only the D4 schema grows: 794 tokens against D3's 357.

- `at` on query, lookup, slice, describe and snapshot, and `from`/`to` on diff. Each takes a selector:
  `{"as_of": "<ISO time with zone>", "match": "exact"|"last_before", "tolerance_seconds": 0–3600}`, or
  `{"label": "<checkpoint>"}`, or `{"version": N}`.
- `op: "history"`: lists the retained snapshots with every time each was observed, the labels, and the versions
  that were evicted (times only, no data).
- `op: "checkpoint"`: names the current snapshot, or the one `at` selects, with a label.

The store records the time of every observation of a version. An unchanged reply counts as an observation too, but
the same instant is recorded only once. For evicted versions it keeps the observation times but not the data.

| The agent asks for | D4 answers |
|---|---|
| a time the source was observed (`as_of`, exact) | that snapshot's data, with class `exact` and `observed_at` |
| a time not observed, `match: "last_before"` | the last observation before it, with class `last_observed_before`, its `observed_at`, and a warning that the asked moment itself was not observed |
| a time not observed (default exact match) | `NOT_OBSERVED_AT`: the state then is unknown. It names the nearest observations before and after, and returns no data |
| a time before the first observation | `BEFORE_FIRST_OBSERVATION`, no data |
| a time in the future | `IN_THE_FUTURE`, no data |
| a snapshot that was observed but has been evicted | `NOT_RETAINED`, no data. A neighbouring snapshot is never used in its place |
| a checkpoint label | the labelled snapshot, or `UNKNOWN_LABEL`, or `NOT_RETAINED` once it has been evicted |
| a snapshot together with `freshness: "latest"`/`"max_age"` | refused: `CONFLICTING_FRESHNESS_REQUEST` (the L2d Amendment 1 case), and nothing runs |
| the latest state (no selector) | D3's refresh policy, unchanged |

**Rules:**
- **Never substitute.** D4 returns data only from the snapshot the selector resolves to, and says how it resolved it.
- **Never infer.** It never implies it knows what happened between observations: the history text says so.
- **Historical answers are never refreshed.** That covers `at`, `from`/`to` between two past moments, and `version`.
  A diff from a past moment to now refreshes only the current side, under D3's policy.
- **Retention is unchanged:** 8 versions per handle, a 30-minute TTL, and the 64 MiB byte limit, which now counts
  every retained version. Observation lists are capped at 64 times per version and 64 evicted records per handle.
- **Session isolation is unchanged.** A handle and its labels exist only in the proxy session that created them;
  another session gets "not found or expired". Authorization is unchanged: D4 adds no upstream calls of its own, and
  refreshes still go only to the operator's `--refresh-tools`, under the same rate limit.

**Offline tests** (all pass; `npm test` exits 0 on feat/temporal-snapshots):
- 17 scenarios in tests/temporal.test.js. They cover exact, unchanged-as-observation, the same-instant
  de-duplication, unobserved moments, last_before, tolerance, before-first/future/no-zone, eviction (NOT_RETAINED and
  never the neighbour), checkpoints (set, move, unknown, invalid, evicted), diffs (past to now refreshes only the
  current side; past to past is historical), conflicting freshness, session isolation, schema only with the flag,
  identical behaviour without the flag, and the counters.
- tests/temporal-cli.test.js runs the same flow through the real proxy process with `--clock-file` and
  `--insights-json`.

## 5. Workload

- **Model and sessions:** Claude Code with Haiku. Workloads k8s, orders and stats. **Seeds 207, 208 and 209** (new).
  24 turns per session. One session per arm, workload and seed: **27 sessions** in 9 paired cells.
- **Data:** the "l2e" schedule (ls_workloads.py), at LS_SCALE 0.27.
  - Rows change from turn 2.
  - More change after the deployment (turns 5–8) and after the rollback (turns 12–16).
  - The most change in turns 17–24.
  - A row reorder at turn 10, and a column added at turn 21 (a schema change).
  - Because the data keeps changing, every question about an earlier minute has a different answer from the same
    question about the current data. ls_sessions.py's self-check asserts this for all 9 sessions.
- **Clock:** deterministic. Turn k happens at 10:(k−1) UTC on 2026-12-28 (T0 = 2026-12-28T10:00:00Z). The runner writes
  that time to the proxies' `--clock-file` before each turn, so D4's observation times are the turn times. Arm A has
  no clock file; it gets the same times from the prompt.
- **Same information for every arm:**
  - Each turn's prompt starts with "It is now HH:MM UTC on 2026-12-28.".
  - Turns 5 and 12 add the event: "At 10:04 UTC a deployment started." and "At 10:11 UTC a rollback started.".
  - **Compaction** happens before turn 16, as in L2c and L2d. The summary keeps the latest result of each tool, as in
    L2d. For every arm it also says that one question was asked each minute from 10:00 to 10:14 UTC, and repeats the
    events so far.
  - No arm is told about D4's features beyond what its own tool schema says.

**Questions** (question set 3, `LS_QUESTIONS=3`):

| Category | Turns | Count per session | Correct answer |
|---|---|---|---|
| current | 1, 2, 3, 4, 5, 7, 9, 12, 15, 17, 19, 21, 24 | 13 | the value at this turn |
| historical (recoverable: the asked minute was a turn) | 6 (at 10:00), 8 (since 10:04, the deployment), 11 (rows new since 10:00), 13 (a row's value at 10:02), 14 (now vs. the deployment, named only), 16 (since the rollback, named only), 18 (change between 10:11 and 10:15), 23 (rows bad at 10:19 that are good now) | 8 | the value at the referenced turn(s) |
| expired | 22 (a count at 10:01, asked at 10:21) | 1 | the true value, **or** `unknown`: it was observed, but more than 8 data versions earlier |
| unavailable | 10 (at 09:30, before the session), 20 (at 10:16:30, between turns) | 2 | only `unknown` |

- Historical questions after compaction: 16, 18 and 23. Turns 14 and 16 name an event instead of a time.
- Every non-current question ends with "If this cannot be known from what was observed, answer `unknown`."

## 6. Scoring (frozen; ls_sessions.score and temporal_mismatch)

- **Correct:**
  - Numbers, sets and lists are scored as in L2c and L2d.
  - Unavailable questions are correct only if the answer says `unknown`.
  - Expired questions are correct if the answer is the true value or says `unknown`.
- **Stale** (current questions): wrong, and equal to the answer that was right at an earlier turn.
- **Temporal mismatch** (time-referenced questions that ask for a single value): wrong, and equal to the same quantity
  at another turn's time. That is, the right question answered for the wrong moment. For unavailable questions, any
  turn's value counts.
- **Unknown answers** are counted for every category.

## 7. Proxy correctness checks (no model)

- **l2c_check.py**, for D3 and D4:
  - Every refreshed answer is checked against an independent reference: a fresh store of the frozen D0 build fed the
    generator's rows.
  - `at`, `from`/`to` and `version` all count as historical asks. Any automatic refresh of one is a violation.
  - Any refresh of a tool outside `--refresh-tools` is unauthorized.
  - D4's history and checkpoint replies carry no data and no freshness label, by design.
- **l2_proxy_check.py:** the agent's view of every whole-table result is checked against the generator.
- **l2e_check.py** (new), for D4:
  - Every time-addressed answer is recomputed from the generator's rows at the turn its snapshot holds:
    `observed_at`'s minute, or, for label and version selectors, the turn the proxy first sent that version. The
    recomputation uses the independent reference.
  - Each of these is an **incorrect historical substitution**:
    - the data differs;
    - an `exact` answer comes from another time;
    - a `last_observed_before` answer is not the last observation before the asked time;
    - an answer is given at a time the source was never observed.
  - Each of these is a **false refusal** (reported, not a gate):
    - a `NOT_OBSERVED_AT` at a time the source was observed;
    - a `BEFORE_FIRST_OBSERVATION` after the first observation.
  - **Storage:**
    - every history reply lists at most 8 retained versions;
    - `bytesInUse` stays within 64 MiB.
- **Checker controls:**
  - On the dry run all three checkers report 0 events.
  - A negative control (two tampered D4 answers: one value off by one, one `observed_at` moved a minute) is flagged
    2 of 2 by l2e_check.py.
  - Fixed while building the checkers:
    - l2c_check had not ignored D4's `temporal` field;
    - it had counted history and checkpoint replies as unlabelled.

## 8. Acceptance criteria (frozen)

These are computed by l2e_report.py over complete sessions in cells that all three arms completed. A rerun of a cell
replaces its earlier record.

| | Criterion | Rule |
|---|---|---|
| F1 | historical retrieval accuracy | D4 ≥ D3 + 20 percentage points, over the 8 recoverable historical questions per session (72 per arm) |
| F2 | post-compaction stale answers | D4 ≤ 0.7 × D3. Counted in turns 16–24: stale current answers plus temporal mismatches. Not evaluable if D3 has fewer than 5 |
| F3 | overall accuracy | D4 ≥ D3 − 3 percentage points (216 turns per arm) |
| F4 | cost per correct answer | D4 ≤ 0.8 × A |
| F5 | incorrect historical substitutions | zero (l2e_check.py), and zero silent proxy errors in D4 (l2c_check.py) |
| F6 | unauthorized refreshes | zero: refreshes outside `--refresh-tools` plus automatic refreshes of historical asks, D4 |
| F7 | storage-limit violations | zero (l2e_check.py) |

**Reporting:**
- 95% bootstrap intervals over the 9 cells (2,000 resamples, fixed seed) for: D4 − D3 historical accuracy, D4 − D3
  overall accuracy, D4/D3 post-compaction stale, D4/A cost per correct, and D4 − D3 unavailable accuracy.
- Reported separately from F1: unavailable-history questions (only `unknown` is right), the expired question,
  post-compaction historical accuracy, unknown answers per category, temporal mismatches, false refusals, and D4's
  temporal counters (resolved, answered, refused) and bytes in use.

**Power note, written before running:**
- Before compaction every arm can answer historical questions from its own conversation. D4's advantage can
  therefore only come from the 3 post-compaction historical questions, from event-named questions, and from
  precision.
- If D3 answered every pre-compaction historical question and none after, its historical accuracy would be 62.5%,
  and D4 would need ≥ 82.5%.
- F1 is the user's bar and is kept as written. It is demanding on purpose.

## 9. Decision table (frozen)

The first row that applies decides.

| Result | Decision |
|---|---|
| F5, F6 or F7 fails | **reject until resolved**: correctness or storage violation |
| all of F1–F7 pass | prepare a cross-model confirmation proposal (separate approval; not run under this pre-registration) |
| F1 or F2 fails | **stop temporal expansion** |
| F3 or F4 fails (better historical accuracy at materially higher cost, or lower overall accuracy) | keep experimental, no expansion |

No L2f or L2g experiment is run to get past a failed criterion. Each pending branch (PR #27, PR #28, feat/freshness,
feat/freshness-policy, fix/version-byte-accounting, feat/temporal-snapshots) stays unmerged and unreleased whatever
the result.

## 10. Running and stopping (frozen)

- **Command:** `LS_QUESTIONS=3 python3 ls_run.py --phase l2e --models claude-haiku --arms A,D3,D4 --workloads k8s,orders,stats --seeds 207,208,209 --cap 28`
  - Seed is the outermost loop, so a stop leaves whole replicates.
  - Started with `exec`, so the background task is the Python runner itself.
  - One runner per phase is enforced by the run.lock (L2d Amendment 2).
- **Spend gate:**
  - Before each session, the runner stops if spent + estimate > cap. The estimates are A $1.10, D3 $0.85 and D4
    $0.95, replaced by the observed mean once one session of that arm is complete.
  - During a session, it stops after the turn that crosses the cap.
- **Checks after each replicate** (after seeds 207, 208 and 209): l2c_check.py, l2_proxy_check.py and l2e_check.py.
  The run **pauses and is reported** for any of these:
  - a silent proxy error, an unauthorized or automatic historical refresh, an incorrect historical substitution, or a
    storage violation;
  - a harness crash.
- **Pausing:** pausing means stopping the Python runner by its exact PID, then confirming that no runner and no
  `claude -p` child is left.
- **Resuming** skips completed sessions. A session with an error or a cap stop is recorded and not silently rerun.
- **No changes after the start** to the proxy builds, flags, prompts, questions, scoring or criteria. Anything
  unexpected is recorded as a dated amendment that explains what happened. An amendment never changes a criterion
  or the decision table.

## 11. Budget, storage and token overhead (estimate; needs approval)

**Cost per session,** from L2d's measured means for Haiku (valid sessions):

| Arm | L2d mean | L2e estimate | Why |
|---|---|---|---|
| A | $0.93 | ≈ $0.95 | time notes add a few tokens |
| D3 | $0.77 | ≈ $0.80 | |
| D4 | — | ≈ $0.88 | D3 plus the overhead below |

- **Point estimate:** 9 × (0.95 + 0.80 + 0.88) ≈ **$23.7**.
- **Proposed hard cap: $28**, inside the $25–30 range. It leaves about 18% for time-referenced questions prompting
  extra tool calls. The pre-session gate uses the conservative estimates above ($1.10, $0.85 and $0.95; $26.1 for
  all 27), so a run whose first sessions come in high stops early instead of overrunning.

**Token overhead of D4 over D3,** per session:
- **Schema:** +437 tokens per model request. L2d's D3 sessions averaged 64 requests (max 81), almost all of it
  served from cache, so about 28k extra cache-read tokens, under $0.01.
- **Temporal calls:** in the dry run a history reply averaged 249 tokens (max 406), a refusal 72, and a
  time-addressed answer 284. Assuming 10–15 temporal calls per session, the replies stay in context and are re-read
  by later requests, and each call costs one model request: about $0.05–0.10 per session.

**Storage:**
- At the end of the dry-run sessions, D4's `bytesInUse` was 245–284 KB, with up to 8 versions retained per handle, within
  the unchanged retention.
- Observation times add at most 64 numbers per version and 64 evicted records per handle, under 2 KB.
- The frozen D3 build keeps the old accounting: it charges only the current version, so it under-counts a handle
  holding 8 versions up to 8 times over. That changes only when eviction by bytes starts (at 64 MiB, far above these
  sizes), so it does not affect L2e. D3 stays frozen as in L2d.

## 12. Files

- **Proxy:** feat/temporal-snapshots (93748f8 byte fix cherry-pick, ed02340 D4, 873461e same-instant
  de-duplication) and fix/version-byte-accounting (9c42716), both pushed with no PR.
- **Vendored build:** jdogo_4_0_live/vendor/jdogo-v431fix-temporal-873461e (BUILD.txt).
- **Harness:**
  - ls_workloads.py ("l2e" schedule);
  - ls_sessions.py (question set 3, `unknown` scoring, temporal_mismatch);
  - ls_stack.py (arm D4);
  - ls_run.py (fixed clock, time notes, timing facts in the compaction summary, temporal fields per turn, D4 dry
    path, L2e estimates);
  - l2c_check.py and l2_proxy_check.py (D4 and the session's schedule);
  - l2e_check.py and l2e_report.py (new);
  - l2d_parity.js (policy mode).
- **Dry run:** results/l2/l2e-dry (27 sessions, $0, every checker at 0 events).

## Amendment 1 (2026-12-27, after replicate 1, before seed 208): checker fix, no change to criteria

- **What was seen:** after seed 207, l2_proxy_check.py reported one error in D4 stats at turn 24: "patch changes unknown row web-search:/v1/r7".
- **Cause:** a checker bug, not a proxy error. Text answers mark a refresh in plain text at the start of their first line ("Freshness: refreshed, v13 of list_service_stats …"). The checker only recognised the JSON form (`"status":"refreshed"` in the last 600 characters), so it missed the turn-23 refresh to v13. It then replayed the proxy's correct turn-24 patch (v13→v14) against an older base. Its refresh counts were also below l2c_check's in 4 of 6 sessions (D3 stats: 14 against 20).
- **Fix:** l2_proxy_check.py also accepts the text form `Freshness: refreshed, vN of <tool> `. Nothing else changes.
- **Effect:** on l2e seed 207, refresh counts now equal l2c_check's in all 6 sessions (19, 15, 22, 17, 20, 6) and errors are 0. D4 stats now checks 10 answers instead of 9, and the turn-24 patch matches the reference. On L2d (closed) the result is unchanged: 18 sessions, 38 answers checked, 0 errors before and after. The L2d output file was not changed.
- Criteria F1–F7, the decision table, the stopping rules and the budget are unchanged. No session is excluded.

## Amendment 2 (2026-12-27, after replicate 2, before seed 209): two more checker fixes, no change to criteria

Both flags after seed 208 were checker bugs. The proxy's answers and stored versions match the reference.

- **l2e_check.py reported 8 "incorrect historical substitutions"** (7 in D4 orders, 1 in D4 k8s), all with the reason "observed_at is not an observation of this source". None reported a wrong value.
  - Cause: JSON answers write their refresh field as `{"status":"refreshed","source":…,"version":…}`. The checker's pattern expected `version` before `source`, so it never counted a refresh made by a JSON query as an observation. The flagged `last_before` answers named exactly those refreshes (for example, v2 fetched at turn 2, 10:01; v9 at turn 12, 10:11; v13 at turn 17, 10:16).
  - Fix: the pattern accepts either order. Result on seeds 207 and 208: 0 substitutions, 0 storage violations, 0 false refusals. More D4 answers are now value-checked against the reference recompute (D4 orders seed 208: 9 instead of 2), and all of them match.
- **l2_proxy_check.py reported 2 mismatches in D3 orders seed 208** (turns 16 and 17).
  - Cause: at turn 16 the agent's first call was a malformed query. The proxy's D3 policy (`max_age:30`) refreshed list_orders first, creating v10 at 10:15, and then the query failed with "jdogo_query error on … (v10)". An error reply carries no freshness label, so the checker missed the refresh. It then replayed the correct "UNCHANGED vs v10" (turn 16) and "v10→v11" (turn 17) replies against v9. Every stored version of that session equals the reference at its own turn.
  - Fix: an error reply that names a version newer than the newest one seen for that handle counts as a refresh at that turn.
  - Result: 0 errors on all 12 L2e sessions. On L2d (closed) the result is unchanged: 38 answers checked, 0 errors. The L2d output file was not changed.
- **Finding for the report (not a stop event):** D3 and D4 can refresh under a reply that then fails, and the error does not say that a refresh happened. This occurred 6 times in L2e so far and once in L2d. No value reaches the agent in an error reply, and the refresh was authorized: by the policy, or by an explicit `freshness: latest`. It is a labelling gap in error replies, and it is reported as such.
- Criteria F1–F7, the decision table, the stopping rules and the budget are unchanged. No session is excluded.
- **Corroboration (added at review, before seed 209 finished):** a refresh inferred from an error reply now counts only with evidence from the proxy's own store, independent of any model-facing text:
  - "snapshot": the retained version was created at that turn (`createdAt` = T0 + (turn − 1) min) and its rows equal the reference rows at that turn; or
  - "store_record": the version was evicted, and the D4 store's eviction record lists an observation at exactly that turn.
  
  An inferred refresh with neither is a checker error. The proxy's internal refresh counter is reported beside them for diagnosis only. It counts upstream calls, including unchanged refreshes, and does not reconcile exactly with the labelled replies (off by one either way in 2 sessions), so it is not used as evidence. The upstream mock server keeps no call log.
  
  Seeds 207 and 208: all 6 inferred refreshes are corroborated (5 by snapshot, 1 by store record: D4 orders 208, v8 at turn 11).
  
  On L2d (closed) the same rule finds one inferred refresh that cannot be corroborated: D2 stats at turn 22, whose version was evicted, and the D2 build keeps no eviction records. L2d's published check result and output file stand unchanged. This limitation is recorded here.

## Amendment 3 (2026-12-27, after replicate 3, before the report): l2e_check counts corroborated refreshes under error replies

- **What was seen:** after seed 209, l2e_check flagged 2 substitutions in D4 orders (turn 18, both "observed_at is not an observation of this source"; resolved v12 observed 10:15). No wrong value was reported.
- **Cause:** the same refresh-under-error case as Amendment 2. v12 was fetched at turn 16 (10:15) under a reply that then failed. l2_proxy_check already inferred it and corroborated it by snapshot, but l2e_check did not count it as an observation.
- **Fix:** l2e_check counts a refresh under an error reply as an observation only when the proxy's store proves it, using the same rule as Amendment 2:
  - a retained version created at that turn, with rows equal to the reference at that turn; or
  - an eviction record listing that turn.
- **Result:** 0 substitutions, 0 storage violations and 0 false refusals on all 9 D4 sessions. The two answers are now value-checked against the reference recompute, and both match.
- **Negative control rerun:** two D4 answers in a copy of that session were tampered with (value +1; temporal observed_at moved 3 minutes earlier). Both were flagged (2/2: "data differs from the snapshot's turn" and "not the last observation before the asked time"). The copy was deleted.
- Criteria, decision table and budget are unchanged. No session is excluded.
