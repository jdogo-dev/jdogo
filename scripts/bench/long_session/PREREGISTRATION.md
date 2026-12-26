# Long-session benchmark: pre-registration (draft for review)

Status: **draft, not frozen.** Written 2026-12-26 after the code-graph study closed (JDogo Code kept as research,
jdogo-dev/jdogo#88). Nothing here has been run. No production code changes, no paid runs and no release until the
owner approves this document and each paid phase.

## 1. Question

Over a working session of 20–30 related questions on structured data that changes, does the JDogo MCP proxy lower the
**total cost of a session** without giving wrong or stale answers? Which mechanism carries the saving: the encoding,
the handles, or the deltas?

Single-question benchmarks cannot answer this: handles and deltas pay off only when the same data is asked about again.

## 2. What is already known (so this is a confirmation, not a discovery)

| Evidence | Result |
|---|---|
| Round 9 (720 runs), `poll_changes`: one 21-turn polling session, 3 repeats | Adaptive vs raw JSON per session: Codex $0.47 vs $0.92 (−49%), Haiku $0.20 vs $0.92 (−78%), Gemini $3.63 vs $11.62 (−69%). JSON with the same handles and deltas costs about the same as adaptive. |
| Round 2 (Codex, 220 runs) | The saving comes from handles and kept versions, not from the JDogo encoding. |
| Round 13 (4 polling tasks × 3) | Delta on vs off: Codex $0.185 (9/9) vs $0.294 (6/9); Haiku $0.187 vs $0.170, both 6/9. Delta kept on by default. |
| Round 12 | On `shop_out_of_stock`, all three models answered from stored patches instead of calling again (0/4 in every arm). Recorded as ambiguous wording, but it is the one observed **stale-answer** pattern. |
| Round 11 (official mcp-server-sqlite, Codex) | Adaptive +20% cost: SQL tools already return only the rows asked for. |

The open questions are therefore: does round 9's single task generalize to realistic workloads, longer sessions and
more change patterns? Where is the break-even change rate? Do deltas cause stale answers at scale?

## 3. What the proxy does today (audit of `@jdogo/mcp-proxy` main, 4.3.1 + #24–#26)

| Capability | Today |
|---|---|
| Encoding only | Default mode (no flags): rewrites a result to JDogo only when that is cheaper; otherwise passes JSON through. |
| Lazy handles | `--lazy-threshold N` (with `--lazy-min-rows`, default 20): a tabular result of ≥ N tokens is kept, and the model gets a `ctx_…` handle with schema and sample. `jdogo_ctx` answers query, lookup, slice, diff, describe, snapshot, release. |
| Delta sync | `--delta-sync`: a repeated call with the **same tool and arguments** returns `UNCHANGED` or a keyed patch (+added, ~changed, −removed). |
| When a delta is not sent | A patch needs a unique id-like column (id, sku, key, code, `*_id`, then name/title/email) on both versions; otherwise the full result is sent. A delta is used only when it is smaller than the full result, so a high change rate falls back to the full result by token count. |
| Versions | Up to 8 versions per handle; `diff` compares any two kept versions. |
| Expiry | A handle unused for 30 minutes expires. |
| Restart | Handles are per process. With `--context-dir` and the same `--session-id` they survive a restart. |
| Not converted | Tools that declare a strict MCP `outputSchema`. |
| `--adaptive` | `--lazy-threshold 4000 --lazy-min-rows 20` plus `--delta-sync`. |

Not present, so not tested here: a change-rate switch-off (beyond the token comparison), a schema-change notice, an
explicit "handle expired" message to the model, and cross-tool deltas (a delta needs the same tool and arguments).

## 4. Arms

All arms use the same data server, the same questions and the same CLI versions. Arms A–D are primary.

| Arm | Harness name | Setup | Isolates |
|---|---|---|---|
| A | `raw_json` | No proxy: the server's JSON | Baseline |
| B | `jdogo_3_0` | Proxy, default (encoding only) | Encoding |
| C | `jdogo_no_delta` | `--lazy-threshold 4000 --lazy-min-rows 20` | Handles |
| D | `jdogo_4_0_rc` | `--adaptive` (handles and deltas) | Deltas on top of handles |
| E (diagnostic) | `json_unified_delta` | The same handle and delta design with plain JSON output | Format vs mechanism |
| F (diagnostic) | `jdogo_no_lazy` | `--delta-sync` alone | Deltas without handles |

E and F run in the dev phase on Codex only, and in the locked phase only if the dev phase shows a difference they
could explain. The harness already has all six arms (`jdogo_4_0_live/run_live_benchmark.py`).

## 5. Workloads

Each workload is a deterministic data server (seeded generator) whose state advances one step per turn. Ground truth
for every turn is computed by a separate Python reference from the generator's state at that step, never from proxy
output.

| Workload | Tools | Rows | Role |
|---|---|---|---|
| Kubernetes pods during a rollout | `list_pods` (whole table), `get_pod(name)` | 600 (live: 162) | Primary |
| Orders and inventory | `list_orders`, `list_inventory`, `get_order(id)` | 700 + 400 (live: 189 + 108) | Primary |
| Service errors and latency (per-minute rollups) | `list_service_stats`, `list_errors(service)` | 700 (live: 189) | Primary |
| CI pipeline (jobs, tests) | `list_jobs`, `list_failed_tests(job)` | 700 (live: 189) | **Held out**: locked phase only |
| SQL control | `read_query(sql)` on SQLite (the same orders data) | rows asked for | Negative control: expected not to benefit |

Full size (offline only): a whole-table result is about 30,000–40,000 JSON tokens. **Live size** (Amendment 1):
`LS_SCALE=0.27`, about 3,000–9,000 tokens per table, close to round 9's 8,300-token table, because round 9's raw-JSON
arm already cost $11.44 for one Gemini session at that size.

## 6. Sessions

Each session is **24 turns**, one user question per turn, in one CLI conversation (resumed per turn; the harness keeps
one proxy stack alive for the whole session). The data changes between turns in three phases inside the session, so
every session measures several change rates:

| Turns | Phase | Rows changed per step |
|---|---|---|
| 1–8 | Static | 0% |
| 9–16 | Low change | 1% (updates, plus 1 insert and 1 delete per step) |
| 17–24 | High change | 25% |

Per-phase cost answers "where is the break-even" for live agents. A finer sweep (0, 0.1, 1, 10, 50, 100%) runs
offline in L1, where it costs nothing.

**Question mix per session** (the same 24 templates for every workload, filled from a per-workload profile and the
seed; `ls_sessions.py`):

- 10 aggregate questions on the current state (count, sum, average, group with the most);
- 4 "what changed" questions (since the previous turn, since turn 12, new since turn 1, recovered since turn 20);
- 3 lookups of one row;
- 2 questions comparing two versions (change since turn 1, since turn 16);
- 1 argmax over a number (highest value, ties named);
- 2 checkpoint summaries (turns 12 and 24) scored on named facts;
- 2 repeats whose answer did not change since an earlier turn (does the agent re-fetch needlessly?).

**Edge events, scheduled at fixed turns in every session:** inserted, deleted and updated rows (throughout); reordered
rows with no value change (turn 10); a duplicate id introduced and removed (turns 18–19, so no unique key exists for
one step); a new column added (turn 21); **context compaction** at turn 16 (the conversation is replaced by a summary,
using the harness's `compact_after`, while the proxy keeps running). Handle expiry and a proxy restart with
`--context-dir --session-id` are tested in L1, plus one live dev session each.

## 7. Correctness and stale answers

- **Turn correct:** the answer matches the reference for the state at that turn (the existing exact and semantic
  scorers; numbers exact, sets order-free).
- **Stale answer:** a wrong answer that equals the reference answer for an **earlier** state of the data. This is
  measurable because every earlier state is known. Stale answers are counted for every arm. Arm A can also be stale,
  when the agent answers from memory instead of calling again.
- **Proxy state error:** the proxy gives the model a result that does not match the server's current data once its
  patch is applied to the version it names. Checked mechanically in L1 replay and on every live tool call (from the
  stack's tool log). **The requirement is zero.**
- **Session success:** both checkpoint turns correct and at least 20 of 24 turns correct. A wrong intermediate turn
  does not end the session (the next question is asked anyway), so sessions stay comparable.

## 8. Metrics

Primary: **cost per correct turn**, **total cost per session**, **turn accuracy**.

Also reported per arm, model, workload and phase: session success rate; stale answers; proxy state errors; model
requests; uncached, cached and output tokens; tool-output tokens; handles created and reused; deltas sent
(`UNCHANGED` vs patch) and fallbacks to a full result; `jdogo_ctx` calls; end-to-end latency per turn; cumulative cost
by turn (does the saving grow with session length?); proxy memory and disk at session end. Codex and Gemini costs are
list-price estimates; Haiku costs are Claude Code's reported cost.

**Statistics:** paired by session (same seed, workload and model across arms); the resampling unit is the session,
10,000 bootstrap resamples, 95% intervals. Turns within a session are not treated as independent.

## 9. Phases and spend limits

| Phase | Work | Model spend |
|---|---|---|
| L0 | This document; owner review | $0 |
| L1 | Build the workloads and references; **offline replay**: a scripted caller (no model) calls each tool every turn through each arm; checks proxy state errors, measures tool-output tokens per change rate (0–100%), duplicate-id, schema-change, expiry and restart behavior | $0 |
| L2a | **Pilot**: 1 workload (Kubernetes) × arms A–D × 3 models × 1 session | Cap $25 |
| L2b | **Dev**: 3 primary workloads × A–D × 3 models × 1 session, plus E and F on Codex; harness and scorer fixes only (logged); the frozen questions do not change | Cap from the pilot, expected $60–120 |
| L3 | **Locked**: new seeds for all workloads, plus the held-out CI workload and the SQL control; 5 workloads × A–D × 3 models × 2 sessions = 120 sessions (2,880 turns) | Estimated from L2b; owner approval needed |
| L4 | Failure analysis from transcripts (like Phase D0); release decision | $0 |

**Freeze:** question templates, edge-event schedule and scoring are frozen and committed (with a hash) before L2a.
Dev and locked use different seeds. L3 uses one workload never seen in L1–L2.

## 10. Decision rules (fixed before L2a)

Measured on the locked set, arm D against arm A, on the three primary workloads plus the held-out one:

| Outcome | Rule |
|---|---|
| **Promote long-session savings** (site claim, default `--adaptive` in `init`) | D cheaper than A per correct turn by ≥25% with the interval below 0 on at least 2 of 3 models; D's accuracy within 2 points of A's on every model; D's stale-answer rate not above A's by more than 2 points on any model; zero proxy state errors |
| **Keep as opt-in** | D cheaper than A with the interval below 0 on at least 1 model, the accuracy and stale rules met, zero proxy state errors |
| **Rework deltas** | Any proxy state error, or D's stale-answer rate above A's by more than 2 points on any model |
| **No long-session claim** | None of the above |

Also reported, without pass/fail thresholds:

- **Mechanism split:** B vs A (encoding), C vs B (handles), D vs C (deltas), each with intervals.
- **Break-even:** per-phase cost of D vs A (0%, 1%, 25%) and the L1 token sweep.
- **SQL control:** D vs A cost. A result above +5% is expected from round 11. It becomes an engineering item
  (switch adaptive off for SQL-style tools), not a reason to stop.
- **Latency:** D vs A per turn. Above +10% is reported as a cost of the mechanism.

**Stop rules:** any proxy state error in L1 stops the work until fixed (no paid run). During L2 or L3, a proxy state
error stops the run.

## 11. Limits known in advance

- Synthetic data servers, not production systems. The workloads imitate real tool shapes; real-server replays
  (round 11 style) remain a separate check.
- Three CLIs and three models. CLI behavior (Codex's tool catalog, agy's schema reads) affects cost as much as the
  proxy, as Phase D0 showed.
- Session length is fixed at 24. The cumulative-cost curve shows the trend within that length, not beyond.
- A delta needs a unique key. Data without one falls back to full results, as designed, and is tested only at turns
  18–19.

## 12. Changes from the reviewer's proposal, and why

- **Change rate inside each session instead of six separate rates:** six live rates × workloads × arms would cost
  several times more. The full sweep runs offline, where tokens can be counted without a model.
- **No separate session-length factor:** the cumulative cost by turn within each 24-turn session gives the same answer.
- **Proxy state errors and agent stale answers are counted apart:** the first is a proxy bug and must be zero. The
  second also happens without a proxy (round 12), so it is compared with arm A.
- **E (JSON with handles and deltas) kept as diagnostic:** round 9 already suggests format matters little here; E
  confirms or refutes that cheaply on Codex.
- **"≤5% cost regression on unsuitable workloads" is reported, not required:** today's proxy has no automatic switch-off
  for SQL-style tools, and round 11 already measured +20%.

## 13. Amendment 1 (after L1, before any paid run)

Written after the offline replay and before any model call. Nothing below changes the questions, scoring or decision
rules.

1. **Proxy state error found and fixed.** The replay found one state error in published `@jdogo/mcp-proxy` 4.3.1: a
   property that disappeared from a row reached the client as `null` through a delta patch (a patch cannot say
   "removed"). Missing and `null` are different JSON, so this counts as a state error, as the stop rule says; no
   exception is made. Fix: such a change gets a full result (branch `fix/delta-removed-fields`, unmerged and
   unreleased). The paid phases run a pinned build of 4.3.1 plus only that fix (`vendor/jdogo-v431fix-<sha>`); every
   report names the build, and L1 results on 4.3.1 and on the fix are reported apart.
2. **Live table size.** Live phases (L2–L3) use `LS_SCALE=0.27` (table above). The full-size tables stay in the
   offline correctness replay.
3. **Gemini baselines.** Arms A and B stay on Gemini in the pilot, so the cross-model comparison is paired. If the
   pilot shows Gemini A or B over budget for L2b/L3, their exclusion is recorded here before L2b, and Gemini
   conclusions are then limited to C vs D.
4. **Pilot cap and order.** Estimated from round 9 (21 turns, 8,300-token table) scaled to 24 turns and 9,000 tokens:
   Codex about $4, Haiku about $3, Gemini about $36 (A $16, B $11, C and D about $5 each); about $43 in all. Proposed
   cap $50 (owner authorization needed before any run). Order: Codex and Haiku, all four arms (about $7); then Gemini
   A and D; then Gemini B and C if the spend so far plus their estimate stays under the cap. The runner checks the
   running total before each session and stops before a session that could cross the cap.
5. **Failure categories.** Every wrong or wasteful turn in L2–L3 is put in exactly one category, from the transcript
   and the replay of that turn's proxy output, and the counts are reported apart:

   | Category | Owner | How it is decided |
   |---|---|---|
   | Proxy patch error | proxy | the patch applied to the previous state differs from the server's rows |
   | Proxy snapshot or handle error | proxy | a snapshot, query or lookup answer differs from the server's rows at that version |
   | Outdated handle or version used | agent / interface | the agent queried an older handle or version than the latest one it was given |
   | Update ignored (stale answer) | agent / interface | the answer matches an earlier turn's reference (section 7) and the latest result had the change |
   | Wrong calculation | reasoning | the data the agent had was right and current, the answer is still wrong |
   | Redundant retrieval | efficiency | a snapshot or full re-fetch of data the agent already had in this turn's context |

   Proxy categories count as proxy state errors for the stop rule; the others do not.
6. **Also reported for the pilot and later phases (no change to the section 10 rules):** tool-output reduction vs A;
   end-to-end cost of D vs A and of **D vs C** (what deltas add beyond handles); `jdogo_ctx` calls per session by op,
   with full snapshots counted apart (L1 showed handles alone save almost nothing if the agent snapshots every turn);
   models with a meaningful saving. A reviewer's guide for reading the pilot, not a rule: promising is ≥25% session
   cost reduction and ≥80% tool-output reduction, excellent ≥50% and ≥95%.
7. **Deferred:** choosing the cheapest lossless form per call (patch, new handle card or full result) by cost. L1
   shows the current rule (patch unless more than 50% of rows changed) sends patches that a handle card would beat at
   about 20–50% change. Not changed before the live runs: the fix build stays the frozen baseline.
8. **Runner and freeze.** Live sessions run with `ls_run.py` (spend gate: refuses a session whose estimate would
   cross the cap; stops after the turn that crosses it). A dry run with reference answers in place of a model scored
   24/24 on every arm for k8s and orders. Frozen at these SHA-256 prefixes (any later change is logged here with its
   reason):

   | File | SHA-256 (first 16) |
   |---|---|
   | ls_sessions.py (questions, references, scoring) | 326d2263eb29c167 |
   | ls_workloads.py (generators, schedule, edge events) | ea39789fbd0ccd6f |
   | ls_run.py (live runner, compaction, spend gate) | c20e3dbbc93fe791 |
   | ls_data_server.py | 3eff4cad38b86298 |
   | ls_stack.py | de6d7010e03a2d44 |
   | Question texts, seed 1, all workloads (live size) | af04dae2698030cc |

   Pilot seed: 101 (dev seeds 101–199, locked seeds 201+; L1 used 1–2).
9. **Pilot (L2a) findings, logged before L2b.** Spend $45.86. Gemini B and C were not run (budget), as item 3 allows;
   the Gemini pilot compares A and D only. Harness fix: agy's MCP allow list was built from the old benchmark's tool
   names and refused this benchmark's lookup tools (`get_pod`, `list_inventory`, ...); `ls_run.py` now adds them
   (new hash 3d2c1609ebd05fbb). Turn 9's wording is ambiguous (a deleted pod "left the group"); not changed without
   the owner's decision. Results: `results/l2/PILOT_REPORT.md`.

## 14. Amendment 2 (after the pilot, before L2b; approved by the owner on 2026-12-26)

Written after L2a. The proxy build, workloads, schedule, references and scoring do not change.

1. **Questions v2.** Turns 9 and 16 add: "Any <row> that was added or deleted while <in the group> counts as entering
   or leaving. Give their <key> values." References are identical to v1 (checked for every workload, seeds 101 and
   201). The pilot keeps v1 (`LS_QUESTIONS=1` reproduces it); L2b and L3 use v2. `ls_sessions.py` 330a989fb4dd28d4,
   `ls_run.py` 85165665fc7af774, question texts (seed 1, live size) b7b07ac7b3222d20.
2. **Primary models: Codex and Claude Haiku**, all four arms (A–D), plus E and F on Codex in L2b. **Gemini: a
   separate, smaller paired study** (A and D only), because one Gemini raw-JSON session costs about $29.
3. **Stages, each with its own cap (the runner's spend gate), in this order:**

   | Stage | Runs | Cap |
   |---|---|---|
   | G0 | Gemini D rerun, k8s seed 101, questions v1 (paired with the pilot's A); fixed allow list; the pilot's D session is kept as diagnostic only | $15 |
   | L2b | Codex and Haiku × A–D × k8s, orders, stats × seed 102; E and F on Codex for the same three | $30 |
   | — | Owner review of L2b (harness and scorer fixes only, logged) | — |
   | L3 | Codex and Haiku × A–D × k8s, orders, stats, CI (held out), SQL × seeds 201, 202 | $65 |
   | G1 | Gemini A and D, paired, CI (held out) seeds 201 and 202 | $90 |
   | Contingency | Only with the owner's approval of the specific use | $25 |
   | **Total** | | **$225** |

   Estimates from pilot cost per session (Codex A–D $3.46, Haiku A–D $1.94, Gemini A $28.93, D $11.54), +30% for
   the orders workload's two tables: L2b about $25, L3 about $60, G1 about $81, G0 about $12.
4. **Decision rules (replace section 10's first rows for L3):**

   | Outcome | Rule |
   |---|---|
   | **Promote long-session savings** | On **both** Codex and Haiku: D cheaper than A per correct turn by ≥25% with the interval below 0 (paired bootstrap over sessions); accuracy within 2 points; stale rate not above A's by more than 2 points; zero proxy state errors. **And** G1: D cheaper than A per correct turn in both Gemini pairs, each with at most one fewer correct turn. |
   | **Keep as opt-in** | The rule met on one of Codex and Haiku, or on both without G1 |
   | **Rework deltas** | Any proxy state error, or the stale rule failed on either primary model |
   | **No long-session claim** | None of the above |

   Gemini results are reported as a confirmation study (two pairs), not with intervals. D vs C (what deltas add) is
   reported for Codex and Haiku.
5. **Reported for every phase:** cost per correct turn; cumulative cost, accuracy, stale rate and tool output at
   turns 1, 3, 5, 10, 15, 20, 24; the three separate analyses (proxy correctness with `l2_proxy_check.py`, agent
   freshness, harness failures).
6. **Not changed during the benchmark:** freshness information in `jdogo_ctx` answers and choosing between patch and
   handle by cost. Both are candidates for afterwards.


## 15. Amendment 3 (after L2b, before L3; approved by the owner on 2026-12-26)

Written after the L2b owner review. The owner chose to close the query gaps before L3: first arithmetic between
columns, then (after the first replay) filtered row listing. Workloads, schedule, questions v2, references, scoring
and the Amendment 2 decision rules do not change.

1. **Why.** In L2b Codex asked `count where errors / requests > 0.01` on the stats workload and got a parse error:
   `jdogo/compute`'s grammar has no arithmetic between columns. From then on it fetched the whole table with
   `op=snapshot` on every error-rate turn (13 snapshots in C, 18 in D), and D cost 8% more than A on stats. Turns
   that ask *which* rows meet a condition need a list of keys; the grammar needs an aggregate in every query and
   `lookup` matches one exact value, so those turns led to snapshots too (6 of the 14 turns in which D took a
   snapshot on stats; the other 8 were error-rate counts).
2. **New proxy build `v431fix-query-1fe4ffb`:** tag v4.3.1 + the delta fix (jdogo-mcp-proxy PR #27) + PR #28:
   arithmetic between columns (derived columns for `+ - * /` over columns and for comparisons between two columns)
   and filtered row listing (`<columns> where <condition>`, `all where ...`, a bare condition; 100 rows by default,
   200 at most, `limit`/`offset`). Both run through the normal query path; a listing is checked against the
   grammar's own count with the same filter. Neither PR is merged or released.
   - The tool schema the agent sees is byte-identical to `v431fix-078baab` (sha1 of `VIRTUAL_TOOLS` 96eb88c4…), so
     agents are not told about the new forms; they get answers where they got parse errors.
   - Replay (`l2_query_replay.js`) of every recorded `jdogo_ctx` query from the pilot, G0 and L2b that could be
     matched to its stored handle version (217): the 199 that worked give byte-identical answers; 14 of the 18 that
     failed now get an answer, all with the check `passed` (3 error-rate counts, 11 listings); 4 still fail (`max`
     in a group by, an unknown column, `max requests`).
3. **Stage L2b′ (rerun on the new build):**

   | Runs | Paired with | Cap |
   |---|---|---|
   | Codex and Haiku × C, D × k8s, orders, stats × seed 102, questions v2 | L2b's A and B, which use no handles and are unaffected | $12 |
   | Codex × E, F × k8s, orders, stats (harness rerun: Codex rate limit, 429, in L2b) | — | (within the $12) |

   Estimate from L2b cost per session: C and D about $8.30, E and F about $1.20. The $12 comes from the unspent G0
   and L2b caps ($16.22); the $225 total does not change. L2b's C and D on the old build are kept and reported next
   to L2b′. The proxy check (`l2_proxy_check.py`) runs on L2b′ before any summary.
4. **After L2b′:** a second owner review before L3. If L3 runs, it uses the new build (and nothing else changes).
