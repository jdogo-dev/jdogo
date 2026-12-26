# L2b dev results (seed 102, questions v2, fixed proxy build v431fix-078baab)

Stage L2b of Amendment 2. These are dev results (seed 102), not locked ones. Costs are
API-equivalent estimates: Codex at list price, Haiku as reported by the provider.
Phase spend: $18.30 of the $30 cap. G0 (Gemini D rerun): $10.48. Spend so far across the pilot, G0 and L2b: $74.64.

## 1. Arms A-D, three workloads (k8s, orders, stats), 24 turns each

| Model | Arm | Correct / 72 | Stale | Cost | Cost per correct | Snapshots |
|---|---|---|---|---|---|---|
| Codex | A raw JSON | 63 | 0 | $2.72 | $0.0431 | 0 |
| Codex | B encoding only | 50 | 2 | $2.16 | $0.0432 | 0 |
| Codex | C handles, no delta | 62 | 7 | $2.40 | $0.0387 | 17 |
| Codex | D handles + delta | 66 | 2 | $2.45 | $0.0371 | 26 |
| Haiku | A raw JSON | 31 | 17 | $2.33 | $0.0753 | 0 |
| Haiku | B encoding only | 32 | 22 | $2.66 | $0.0830 | 0 |
| Haiku | C handles, no delta | 30 | 30 | $1.75 | $0.0584 | 3 |
| Haiku | D handles + delta | 34 | 30 | $1.72 | $0.0505 | 7 |

D compared with A, per workload:

| | k8s | orders | stats | All three | Per correct |
|---|---|---|---|---|---|
| Codex | −34% | −4% | +8% | −10% | −14% |
| Haiku | −49% | +2% | −27% | −26% | −33% |

Cumulative D/A after N turns (all three workloads):

| N | 1 | 3 | 5 | 10 | 15 | 20 | 24 |
|---|---|---|---|---|---|---|---|
| Codex | −1% | −2% | −3% | −4% | −2% | −9% | −10% |
| Haiku | −59% | −45% | −46% | −42% | −45% | −39% | −26% |

Turns 1-15 vs 16-24 (after compaction): Codex −2% / −20%; Haiku −45% / +2%.

## 2. Proxy correctness

`l2_proxy_check.py l2b` rebuilt every whole-table result agents received in C, D and F
sessions: 90 results checked, 0 errors (26 handles had aged out of the 8-version store; the
reference stood in so later patches were still checked).

## 3. Failure categories

- **Harness (rate limit).** Codex returned 429 "exceeded retry limit" from 06:45. Arms E
  (k8s, orders: 5 turns each) and F (all three workloads: 0 turns) and E stats (0 turns) are
  incomplete. They are excluded; nothing about E or F can be concluded from L2b.
- **Query language cannot express ratios.** stats questions ask for error rate
  (errors / requests). `jdogo_ctx query` rejects `count where errors / requests > 0.01`
  ("Unexpected character '/' at pos 19"). Codex then took a full snapshot: 13 in C and 18 in D
  on stats alone, which is the L1 worst case. This is why D costs more than A on stats for
  Codex. k8s, whose questions all fit the query language, saved 34%.
- **Haiku does not re-fetch.** Haiku answered from earlier tool output on most refresh turns
  in every arm, as in the pilot. Stale answers: A 17, D 30 of 72. Handles make stale answers
  cheaper but not rarer; D's stale rate is 18 points above A's.
- **Codex calculation errors with encoding only (B).** On k8s Codex computed over the encoded
  table without re-fetching and miscounted on turns 4, 5, 7 and 8 (14/24).

## 4. Against the Amendment 2 promotion rule (for orientation only; the rule applies to L3)

| Condition | Codex | Haiku |
|---|---|---|
| D ≥ 25% cheaper per correct turn | No (−14%) | Yes (−33%) |
| Accuracy within 2 points of A | Yes (+4 correct) | Yes (+3 correct) |
| Stale ≤ +2 points | No (+2.8 pts: 2 vs 0 of 72) | No (+18 pts) |
| 0 proxy errors | Yes | Yes |

On these dev numbers neither model would pass (Codex misses the cost bar and, narrowly, the stale bar; Haiku misses the stale bar). The two causes are a query-language gap
(Codex) and the model not re-fetching (Haiku), not a proxy error.

## 5. Options for the owner before L3

1. **Run L3 as frozen.** Expect "do not promote" on present evidence; the locked result
   would confirm it with seeds 201-202 and two more workloads.
2. **Pause L3, fix the ratio gap first** (arithmetic between columns in `jdogo_ctx query`)
   in a separate proxy PR, then rerun L2b with a new build. That is a change to a frozen
   component and needs an Amendment 3 with a new freeze.
3. **Stop the long-session benchmark here** and report the pilot, G0 and L2b as dev evidence.

E and F need a rerun once Codex quota recovers (about $1 estimated) if they stay in scope.
