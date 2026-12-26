# L2b′ dev results (Amendment 3: build v431fix-query-1fe4ffb, seed 102, questions v2)

This stage reruns the handle arms (C, D) on the build with arithmetic between columns and filtered row listing
(jdogo-mcp-proxy PR #28, with the PR #27 delta fix). Arms A and B come from L2b; they use no handles, so the new
build does not affect them. These are dev results, not locked ones.

- **Costs:** API-equivalent estimates. Codex is at list price; Haiku cost is as reported by the provider.
- **Phase spend:** $7.89 of the $12 cap. Total for the pilot, G0, L2b and L2b′: $82.53.
- **Comparisons:** `l2_matched.py` (`results/l2/l2b2/matched.json`) compares each pair only on turns that both
  sessions completed without a harness error.

## 1. Harness failures (excluded, listed)

OpenAI returned "Selected model is at capacity" and 429 "exceeded retry limit" errors through the afternoon:

- **Ended early:** 10 of 14 Codex session records, from 1 to 23 turns in.
- **Rerun once:** the four primary Codex C/D sessions. Only C on k8s completed. D on k8s, orders and stats failed
  again within 1 to 6 turns.
- **Not yet run:** E on orders and on stats (failed on turn 1), and F on orders and on stats.
- **Kept:** the longest partial session for each combination, used on matched turns only. The shorter duplicates
  are listed in `matched.json` → `excluded`.
- **Haiku:** no harness failures.

## 2. Proxy correctness

`l2_proxy_check.py l2b2`: 65 whole-table results checked across all session records, 0 errors.

## 3. Haiku: complete, 24 matched turns per workload

| Haiku | k8s | orders | stats | All three | Correct (of 72) | Stale |
|---|---|---|---|---|---|---|
| A raw JSON (L2b) | $0.73 | $0.60 | $1.01 | $2.33 | 31 | 17 |
| D old build (L2b) | $0.38 | $0.61 | $0.73 | $1.72 | 34 | 30 |
| **D new build** | **$0.34** | **$0.37** | $0.90 | **$1.61** | **33** | 28 |
| C new build | $0.39 | $0.68 | $0.79 | $1.86 | 32 | 26 |

- **D new vs A:** −31% cost, −35% per correct answer ($0.0488 vs $0.0753), 2 more correct.
- **Stale answers:** 28 vs 17, 15 points above A. This breaks the Amendment 2 stale rule, as on the old build.
- **D new vs D old:** −6% cost overall. Orders −40% (row listing, 0 snapshots); stats +23%.
- **New query forms, used without being advertised:** 9 row listings and 6 arithmetic queries across the four
  orders and stats sessions, all answered.

## 4. Codex: partial

| Codex, matched turns | Turns | Cost | Correct | Change |
|---|---|---|---|---|
| D new vs A, k8s | 9 | $0.160 vs $0.233 | 9 vs 8 | −32% |
| D new vs A, orders | 9 | $0.156 vs $0.211 | 9 vs 9 | −26% |
| D new vs A, stats | 7 | $0.216 vs $0.171 | 7 vs 7 | **+26%** |
| D new vs D old, stats | 7 | $0.216 vs $0.221 | 7 vs 7 | −2% |
| C new vs A, k8s / orders / stats | 22 / 24 / 22 | | 21/20, 21/21, 18/19 | −45% / −5% / +10% |
| C new vs C old, stats | 22 | $0.971 vs $0.962 | 18 vs 16 | +1% (stale 2 vs 5) |

- **Stats is still not fixed for Codex.**
  - **C session:** Codex fetched the whole table from turn 1 without trying a query (14 snapshots), and used ratio
    queries only after compaction (turns 17, 18 and 22).
  - **D session:** it used ratio queries from turn 1 (4 queries, 1 snapshot), but over its 7 completed turns it
    still cost 26% more than raw JSON.
  - **Why:** the new forms are not in the tool description, so whether Codex uses them is luck. An earlier remark
    that D was "roughly even" with A on these turns was wrong: it counted a failed turn at $0.

## 5. Generic JSON deltas (arm E): one complete comparison

| Codex, k8s, turns 1–22 | Cost | Correct |
|---|---|---|
| A raw JSON | $0.818 | 20 |
| **E JSON + unified deltas (no JDogo)** | $0.622 (−24% vs A) | 21 |
| **D handles + deltas, old build** | $0.513 (−37% vs A, **−17% vs E**) | 21 |
| D new build (turns 1–9 only) | +4% vs E | 9 vs 9 |
| F JDogo deltas, no handles (turns 1–23) | +10% vs A | 18 vs 20 |

- **Deltas alone** give most of the saving on k8s: −24% of D's −37%.
- **Handles and exact queries** add about 17 points on top of generic deltas there.
- **Caveats:** this is one workload and one session. On the nine turns the new build completed, D was level with E.
  E on orders and stats never ran.
- **Decision weight:** the D-vs-E comparison is the most important open question for JDogo's positioning, and it
  needs orders and stats before it carries weight.

## 6. What this says

1. Handles + deltas stay cheaper than raw JSON for Haiku on every workload (−11% to −53%). For Codex they are
   cheaper wherever the questions fit the query language, and not on stats.
2. The query fixes help when used: Haiku used them unprompted, and orders improved 40%. Discovery is the gap for
   Codex. A small, separately pre-registered description test is the next step there, not a frozen-benchmark change.
3. Stale answers are the largest accuracy problem (Haiku: 28 of 72). Freshness handling is the main design item for
   afterwards: read-only refresh, `latest` / `max_age` / `as_of` modes, and versions shown in answers.
4. Whether JDogo beats generic JSON deltas has one encouraging but thin data point (−17% on k8s).

## 7. Open, needing a decision

- **Codex quota:** the missing Codex sessions (D × 3, E on orders and stats, F on orders and stats) need Codex quota
  and a second rerun.
- **Budget:** $4.11 remains of the $12 cap, enough for D × 3 and E × 2 at L2b costs (about $3.70). F would not fit.
- **L3:** has not started.
