# Pre-registration L2d: agent-requested refresh (D2) vs operator-controlled refresh (D3)

Status: **frozen before any paid run** (2026-12-27). Paid execution starts only on the owner's explicit approval. No
merge, no release, and L3 stays frozen. Background: `results/l2/L2C_REPORT.md` (L2c failed C1 and C6),
`results/l2/L2C_OFFLINE.md` (offline causes) and `PROPOSAL_L2D.md`.

## 1. Question

L2c's D2 never gave a stale answer after a refresh, but Haiku often didn't ask for one. Does an operator refresh policy
(D3) bring stale answers to raw JSON's level or below, and cut post-compaction stale answers against D2, while keeping
D2's accuracy and cost advantage within bounded upstream load?

The result is reported as **the combined effect of D3**: policy refresh, refresh before `describe` (schema), and the
stronger historical wording. Each answer records which mechanism acted (`trigger`: policy, schema or agent; status
`historical`), so later offline analysis can separate them. That analysis will be labelled exploratory.

## 2. Arms (Claude Code `haiku` = claude-haiku-4-5-20251001)

| Arm | Build | Proxy flags |
|---|---|---|
| A | – | raw JSON, no proxy |
| D2 | `v431fix-fresh-5665f11` (frozen L2c build) | `--adaptive --refresh-tools list_pods,list_orders,list_inventory,list_service_stats` |
| D3 | `v431fix-policy-3ecbe0d` | the D2 flags plus `--refresh-policy <each tool>=max_age:30 --clock-file RUN_DIR/clock` |

**D3 build:** `jdogo-mcp-proxy` branch `feat/freshness-policy` commit 3ecbe0d, applied to v4.3.1. See
`vendor/jdogo-v431fix-policy-3ecbe0d/BUILD.txt`.

**Benchmark clock:** the harness writes `RUN_DIR/clock = session start + (turn − 1) × 60 s` before each turn. With a
30 s maximum age, any snapshot from an earlier turn is refreshed before a jdogo_ctx answer; one taken in the same turn
is not. Refresh timeouts stay on the wall clock (30 s). The rate limit is the default 6 refreshes per tool per minute,
which works out to 6 per tool per turn.

## 3. D3 rules (all covered by offline tests)

- **Off by default.** Without `--refresh-policy`, the D3 build answers byte for byte like D2:
  `l2d_parity.js`, 60 random sessions, 2,318 client-visible lines identical.
- **Authorization:** only tools named by the operator in both `--refresh-tools` and `--refresh-policy`, all read-only
  whole-table list tools. They are called with the session's own stored arguments, verbatim, and never with write tools.
- **When it refreshes:** before query, lookup, slice, snapshot, diff and describe answers, when the handle's last
  successful source observation is older than the maximum age. Querying a handle never resets that time; an UNCHANGED
  source reply does.
- **Explicit historical queries** (`version`, or a diff `toVersion`) are never refreshed. They are labelled
  "Historical version vN, NOT current: the latest retained is vM. Omit version for current data." The agent's
  `freshness: "snapshot"` is honoured.
- **Sharing:** concurrent asks for the same tool and arguments share one upstream call.
- **Never presented as current:** a refresh that fails, times out or hits the rate limit gives an answer labelled
  `refresh_failed`.
- **Counted per session** (insights): refreshes by trigger, deduplicated and rate-limited asks, unchanged replies,
  historical asks, upstream bytes and refresh latency.

Offline evidence:
- **Proxy tests** (`npm test`) pass: `freshness-policy` (14 scenarios), `freshness-policy-cli` (real process with the
  file clock), and all earlier suites.
- **Dry run** (`results/l2/l2d-dry`, $0): A, D2 and D3 on all three workloads, all 24/24.
  - D3 made 69 policy refreshes, every one checked against independent truth: 0 silent errors, 0 unauthorized, 0
    historical queries refreshed, 0 unlabelled.
  - The proxy's view check reports 0 errors.
  - D3 refresh latency p90 is 105 ms or less.

## 4. Design

- **Matrix:** 3 arms × Kubernetes, orders and statistics × seeds **204, 205, 206**. That is **27 sessions**, 24 turns
  each, 648 turns in total, with the same questions (`LS_QUESTIONS=2`) and the same compaction before turn 16 as L2c.
- **Order:** seed → workload → arm, so all arms of a cell run close together in time.
- **Command**, from the main checkout's `long_session` with the vendored builds:

```
PROXY_BUILD=v431fix-query-1fe4ffb LS_QUESTIONS=2 python3 ls_run.py --phase l2d --models claude-haiku \
  --arms A,D2,D3 --workloads k8s,orders,stats --seeds 204,205,206 --cap 25
```

- **Prices:** pinned in `results/l2/l2d/prices.json` (Haiku 4.5 list prices, as in L2c).

## 5. Measurements

All of L2c's metrics, per arm, pooled over complete sessions, with paired tables on cells all arms completed.

**Answers:**
- correct;
- stale, before and after compaction;
- other wrong (wrong value; no answer);
- recovery on changed-data turns.

**Cost and tokens:**
- tool-output tokens;
- model requests (`num_turns`), kept apart from tool calls;
- uncached, cache-write and cache-read input tokens; output tokens;
- actual cost, and the standardized cost under measured cache and under no cache.

**Freshness:**
- stale answers by cause (`l2c_offline.py`);
- refreshes by trigger;
- no-tool turns, which D3 cannot fix;
- historical answers.

**Upstream:**
- calls, unchanged share, bytes and refresh latency.

**Proxy correctness:**
- `l2c_check.py`: every refreshed answer recomputed from the generator's rows in a fresh store of the frozen D0 build
  (`l2d_ref.js`), independent of proxy retention;
- `l2_proxy_check.py`.

## 6. Acceptance criteria for D3 (frozen)

D3 passes only if every evaluable criterion holds. `l2d_report.py` computes them.

| | Criterion | Threshold |
|---|---|---|
| E1 | Freshness | D3 stale answers ≤ A's |
| E2 | Accuracy | D3 accuracy ≥ D2's − 5 points |
| E3 | Economics | D3 actual cost per correct answer ≤ 0.8 × A's |
| E4 | State correctness | zero silent proxy errors (refresh check and view check) |
| E5 | Authorization | zero refreshes of unlisted tools, and zero explicit historical queries answered as refreshed |
| E6 | Compaction recovery | D3 stale answers in turns 16–24 ≤ 0.7 × D2's (not evaluable if D2 has fewer than 5) |
| E7 | Operational overhead | mean upstream refreshes per D3 session ≤ 24, and the largest per-session refresh p90 ≤ 1,000 ms |

Reported but not gating:
- the share of refreshes that found unchanged data (the offline estimate was about 58% for the extra refreshes);
- upstream bytes;
- rate-limited and deduplicated asks;
- D3 vs D2 cost per correct answer;
- the bootstrap intervals over the 9 cells.

## 7. Budget and stopping rules

- **Estimate:** from L2c's actual per-session costs, A $0.89, D2 $0.67 and D3 about $0.75 (D2 plus refresh overhead).
  9 × (0.89 + 0.67 + 0.75) ≈ **$21**.
- **Cap:** **$25**, enforced by the ledger (`spend.json`): no session starts once the estimate would pass it.
- **Spend so far:** long-session total is about $108 of $225.
- **One rerun:** a session that fails for a harness or provider reason (not a model answer) may be rerun once, and
  this is reported.
- **Stop immediately and report** on any silent proxy error, unauthorized refresh or refreshed historical query found
  in a session.
- **Status note after seed 204** (9 sessions), as in L2c.
- **No changes to D2 or D3 during the run.** Conditional requests, upstream version checks and event-driven
  invalidation are out of scope.

## 8. Known limits

- **One model.** Codex and Gemini confirmation need their own approval.
- **Turn clock.** It makes the policy deterministic, but it is not a wall-clock deployment.
- **What D3 can't fix:** answers given without any tool call (17 of D2's 56 in L2c).
- **Confounding:** compaction and turn difficulty can't be separated (L2C_OFFLINE.md section 2).

## 9. Files

- **Harness:** `ls_stack.py` (D3 arm, POLICY_BUILD, @RUN_DIR@ clock path) and `ls_run.py` (turn clock, text-form
  refresh count, triggers and historical per turn).
- **Checks:** `l2c_check.py` (D3, independent reference, historical check), `l2d_ref.js` and `l2d_parity.js`.
- **Report:** `l2d_report.py`.
- **Dry results:** `results/l2/l2d-dry/`.

---

## Amendment 1 (post-start, 2026-12-27): classification of refreshed historical queries

**This amendment was written after the run started.** The text above (sections 1–9) is unchanged and is the
pre-registration as frozen in commit dd4b385. The final report will say that the original stop rule was triggered
and that the remaining sessions ran under this amendment. It will not describe the pre-registration as unchanged.

### What happened

- **Run state:** 5 sessions were complete when the checker found the events below. They were raw JSON, D2 and D3 on
  Kubernetes, and raw JSON and D2 on orders, all seed 204. Spend was $3.39, including the $0.07 harness-error turn.
- **Stop rule triggered twice:** section 7's rule ("refreshed historical query") was triggered by 2 events, both in
  **D2** (frozen L2c build), Kubernetes, seed 204:
  - turn 9: `{"op": "slice", "version": 1, "freshness": "latest", ...}`
  - turn 23: `{"op": "query", "version": 10, "freshness": "latest", ...}`
- **What D2 did:** in both events the agent combined an explicit historical version with `freshness: "latest"` in
  one call. D2 followed `latest` and labelled the answer "Freshness: refreshed … list_pods was called again".
- **What the checker found:** no silent state error, no unauthorized refresh, no historical data presented as current,
  and no automatic refresh of an explicit version.
- **Pause:** the run was paused by process id between sessions. A D3 orders session had started turn 1 with no turn
  finished. It is recorded in `spend.json` as aborted and is rerun in full.
- **Results at the time of the decision:**

| Seed 204 | Raw JSON | D2 | D3 |
|---|---|---|---|
| Kubernetes: correct / stale / cost | 13 / 3 / $0.82 | 20 / 3 / $0.72 | 19 / 2 / $0.53 |
| Orders: correct / stale / cost | 14 / 3 / $0.82 | 15 / 7 / $0.42 | not run |

- **D3 Kubernetes refreshes:** 17 in total (14 agent, 3 policy, 0 schema), all checked against independent truth,
  with 0 errors.

### Correction to section 3

"Explicit historical queries are never refreshed" holds for **automatic** refreshes (policy or schema). When the agent
itself asks for `freshness: "latest"` or `max_age` in the same call as a `version`, D3 behaves like D2 and refreshes,
labelling the answer refreshed with trigger `agent`. The proxy is not changed.

### Amended classification (applied to D2 and D3 alike)

**A refreshed answer to an explicit historical query** (a `version`, or a diff `toVersion`) is one of:
- **an agent-requested conflict:** the same call asks for `freshness` `latest` or `max_age`, and the answer's trigger is
  `agent` or absent (D2 has no trigger field). Counted and reported per arm; not a violation.
- **an automatic historical refresh:** any other refreshed historical query, i.e. the proxy refreshed on its own
  (trigger `policy` or `schema`, or no freshness ask). A violation.

**E5:**
- **Original E5** (zero unauthorized refreshes and zero refreshed historical queries) is computed and reported
  unchanged.
- **Amended E5** (zero unauthorized refreshes and zero automatic historical refreshes) decides the verdict.

`l2c_check.py` and `l2d_report.py` report both.

**Stop rule (amended):** stop on any unauthorized refresh, automatic historical refresh, silent state error or budget
violation.

### Unchanged

The proxy builds and behaviour, prompts, tool descriptions, questions, workloads, seeds, criteria E1–E4 and E6–E7, and
the $25 cap. Interrupted execution costs count toward the cap. All existing sessions are kept.

### Future protocol improvement (not part of L2d)

After L2d, reject contradictory freshness requests instead of resolving them. Test this separately.

| version | freshness | Behaviour |
|---|---|---|
| unspecified | latest | refresh |
| explicit | unspecified | return the historical snapshot |
| explicit | latest or max_age | reject: `CONFLICTING_FRESHNESS_REQUEST`, retryable |
| unspecified | max_age | apply the freshness policy |

## Amendment 2 (post-start, 2026-12-27): two-runner contamination and cap raised to $28

- **What happened:** the operator's pause before Amendment 1 killed the runner's shell wrapper, not the Python runner,
  so the run kept going while it was reported as paused. After the Amendment 1 resume, two runners ran at once in the
  same run directories and wrote to the same ledger.
- **Sessions excluded:** 5 sessions are contaminated and excluded from analysis. They are kept in `sessions.jsonl` and
  listed in `results/l2/l2d/excluded.json`:
  - D3 orders, twice;
  - A statistics, twice;
  - D2 statistics.

  All are seed 204. A partial D3 statistics session and a timed-out D2 statistics attempt are recorded as aborted.
- **Valid sessions:** the 5 sessions completed before the second runner started are valid: A, D2 and D3 on Kubernetes,
  and A and D2 on orders.
- **Reruns:** each contaminated cell is rerun once, under section 7's harness-failure rule.
- **Spend:** the true spend at the decision was $8.62, of which $5.23 was contaminated or interrupted.
- **Single-runner lock:** the harness now holds a lock (`run.lock`), so a second runner for the same phase is refused.
- **Cap:** the owner raised the cap from $25 to **$28** (2026-12-27), because the remaining 22 sessions were estimated
  at about $16.90 (total about $25.50). Interrupted and contaminated costs count toward it.
- **Nothing else changes.**
