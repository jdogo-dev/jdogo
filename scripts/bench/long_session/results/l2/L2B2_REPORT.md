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

---

## 8. After the second retry (owner-approved, once)

The owner approved one more retry of the five missing Codex sessions within the remaining $4.11, with F skipped. A
one-word probe showed Codex answering again. Results:

- **Completed:** D on k8s, 21/24 correct, $0.88.
- **Failed again on 429 / capacity errors:** D on orders after 8 turns, E on orders after 1, D on stats after 1, and
  E on stats after 6. Their completed turns are used on matched turns only.
- **Phase spend:** $8.98 of $12, all of it in the ledger, failed turns included. The per-turn figures leave failed
  turns out.
- **Not run:** F on orders and on stats (skipped by the owner), and complete Codex D or E sessions on orders and stats.

## 9. Proxy check counts (75 vs 65)

"75" was an arithmetic slip in a chat update; it never appeared in a committed file. `l2_proxy_check.py l2b2` checks
every session record, interrupted ones included:

- **Before the second retry:** 65 whole-table results; 62 in the kept sessions and 3 in the interrupted duplicates.
- **After the second retry:** 92 whole-table results across all session records.
- **Errors:** 0 throughout.

## 10. Consolidated Codex comparison (`l2_consolidated.py` → `consolidated.json`)

Only turns that all four sessions of a workload completed without a harness error count. E uses no proxy, so the
better of its L2b and L2b′ sessions counts. Model requests are estimated as tool calls + 1 per turn.

| Codex | Turns | Cost | Correct | Cost per correct | Snapshots | Requests | Tool-output tokens | Uncached prompt tokens |
|---|---|---|---|---|---|---|---|---|
| **k8s** A raw JSON | 22 | $0.818 | 20 | $0.0409 | 0 | 46 | 193,856 | 369,143 |
| k8s E generic JSON deltas | 22 | $0.622 | 21 | $0.0296 | 0 | 82 | 39,813 | 195,081 |
| k8s D old build | 22 | $0.513 | 21 | $0.0244 | 0 | 63 | 6,817 | 140,179 |
| k8s D new build | 22 | $0.781 | 20 | $0.0391 | 0 | 73 | 7,867 | 312,840 |
| **orders** A / E / D old / D new | 5 | $0.091 / $0.054 / $0.098 / $0.060 | 5 each | | 0 / 0 / 0 / 1 | 11 / 15 / 11 / 14 | 37,626 / 1,038 / 969 / 1,256 | |
| **stats** A / E / D old / D new | 5 | $0.108 / $0.083 / $0.140 / $0.138 | 5 each | | 0 / 0 / 2 / 0 | 11 / 16 / 16 / 13 | 52,266 / 7,163 / 18,227 / 10,185 | |

No arithmetic or listing queries fall in these matched turns. Codex used them on later turns: 4 arithmetic queries in
D's stats session.

### What the table shows

1. **Single sessions are not enough to compare dollar cost.**
   - **Two identical setups:** D old and D new on k8s are the same arm, seed and questions. The build difference cannot
     matter on k8s, because every k8s query parsed on both builds and neither session used the new forms.
   - **The gap:** they differ by 52% in cost on the same 22 turns ($0.513 vs $0.781).
   - **Where it comes from:** not what the proxy sent (6,817 vs 7,867 tool-output tokens). It comes from the
     provider's prompt cache (140k vs 313k uncached prompt tokens; turn 1 already 3.5k vs 13.6k uncached) and from the
     agent taking 10 more requests.
   - **Consequence:** the earlier D-vs-E k8s figure (D old 17% cheaper than E) falls within this noise. With D new, D
     is 26% *more* expensive than E on the same turns.
   - **So:** there is **no reliable dollar difference between JDogo D and generic JSON deltas** from one session per
     cell.
2. **Tool-output tokens are stable and favour JDogo.**
   - **k8s:** JDogo D sends 6.8–7.9k tool-output tokens, generic deltas 39.8k, raw JSON 194k.
   - **Why it doesn't show in dollars:** the extra requests and re-sent conversation context outweigh tool output in
     total cost.
3. **Generic deltas made Codex take more requests** on k8s (82 vs 63–73 for D and 46 for A). Each request resends the
   context, so this costs money; it is one session, though.
4. **orders and stats** have only 5 matched turns with all four arms, too few to conclude anything.

## 11. Haiku stale answers (`l2_stale.py` → `stale.json`)

| Haiku | Stale | Queried its handle, no source call | No tool call | Older handle version | Fetched an update, answered old | After compaction |
|---|---|---|---|---|---|---|
| A raw JSON | 17 | — | 17 | — | — | 9 |
| D old build | 30 | 16 | 12 | 1 | 1 | 15 |
| D new build | 28 | 18 | 9 | 1 | 0 | 16 |
| C new build | 26 | 17 | 8 | 1 | 0 | 16 |

- **Raw JSON** goes stale by answering from the conversation.
- **Handles** go stale mostly by being queried as if live, without calling the source tool again. The proxy answers
  exactly, but over the last data it was given.
- **Compaction:** after the turn-16 compaction, 13 of D new's 16 stale answers are of that kind.
- **Proposal:** `FRESHNESS_PROPOSAL.md` (age and version in every answer; opt-in refresh through read-only tools
  only; evaluation plan).

## 12. Status

- **Benchmark:** L2b′ is closed at $8.98 of $12. L3 is on hold; the proxy, tool descriptions and budget are
  unchanged.
- **Method for whatever runs next:** at least 3 sessions per cell before comparing dollar costs, with tool-output and
  uncached-prompt tokens reported next to dollars.
- **Two open questions:**
  - JDogo vs generic deltas in dollars;
  - whether freshness handling brings stale answers back to raw JSON's level.
