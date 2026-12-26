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
