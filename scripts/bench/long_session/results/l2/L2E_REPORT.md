# L2e report: D4 temporal snapshots on a time-phrased workload (final temporal cycle)

**Decision (frozen table, PREREGISTRATION_L2E.md section 9): stop temporal expansion.** F1 (historical accuracy
≥ 20 pp above D3) fails. F2 is not evaluable. F3–F7 pass.

L2e is a different workload from L2d: time-phrased questions, new seeds 207–209, question set 3, schedule "l2e". It
does not revisit L2d. **L2d's failed E6 outcome stands as reported in L2D_REPORT.md.** L2e was the last experimental
cycle for temporal functionality. No L2f or L2g follows from this result.

## 1. What ran

| | |
|---|---|
| Model | claude-haiku (claude-haiku-4-5-20251001) through the local Claude Code CLI |
| Arms | A (raw JSON), D3 (frozen freshness policy build), D4 (D3 plus `--temporal`, build v431fix-temporal-873461e) |
| Workloads × seeds | k8s, orders, stats × 207, 208, 209: 9 paired cells, 27 sessions, all complete |
| Turns | 24 per session: 13 current, 8 historical, 1 expired, 2 unavailable; compaction before turn 16 |
| Spend | **$25.05** of the $28 cap (estimate $23.7) |

Proxy builds, workloads, prompts and acceptance criteria were not changed during the run. Three checker corrections
were made and recorded as Amendments 1–3 in the pre-registration. Each fixed a refresh the checker had failed to detect.
None changed a criterion or excluded a session (section 6).

## 2. Acceptance criteria (pre-registered)

| | Criterion | Result | Pass |
|---|---|---|---|
| F1 | D4 historical accuracy ≥ D3 + 20 pp | D4 52.8% vs D3 44.4%: **+8.3 pp**, CI95 [−4.2, +19.4] | **no** |
| F2 | post-compaction stale, D4 ≤ 0.7 × D3 | D3 has 2 (D4 2, A 8); fewer than the 5 required | not evaluable |
| F3 | D4 accuracy ≥ D3 − 3 pp | 76.9% vs 75.5%: +1.4 pp, CI95 [−8.3, +11.6] | yes |
| F4 | D4 cost per correct ≥ 20% below A | $0.049 vs $0.099: −50%, CI95 [−63%, −34%] | yes |
| F5 | zero incorrect historical substitutions | 0 (l2e_check, 9 D4 sessions; silent errors 0) | yes |
| F6 | zero unauthorized refreshes | 0 (l2c_check: also 0 automatic historical refreshes, 0 unlabelled) | yes |
| F7 | zero storage violations | 0 (≤ 8 retained per handle; bytesInUse 194–251 KB) | yes |

Confidence intervals are 95% bootstrap intervals over the 9 paired cells (2000 resamples, seed 20261228).

## 3. D4's increment over D3 (the question that matters)

| Metric | D3 | D4 | D4 − D3 | CI95 |
|---|---|---|---|---|
| Overall accuracy | 75.5% | 76.9% | +1.4 pp | [−8.3, +11.6] |
| Historical accuracy (72 questions per arm) | 44.4% | 52.8% | +8.3 pp | [−4.2, +19.4] |
| Unavailable questions answered "unknown" (18 per arm) | 100% | 88.9% | **−11.1 pp** | [−27.8, 0] |
| Expired questions (9 per arm) | 100% | 100% | 0 | [0, 0] |
| Stale current answers after compaction | 5.6% | 0% | −5.6 pp | [−16.7, 0] |
| Cost per correct answer | $0.049 | $0.049 | 0% | [−28%, +53%] |
| Model requests per session | 60.4 | 67.4 | **+7.0** | [+0.1, +13.2] |
| Source refreshes per session | 13.8 | 14.4 | +0.7 | [−4.8, +6.0] |

- **Historical retrieval:** D4 is ahead on point estimate, but its CI includes zero and its upper bound is just below the
  +20 pp gate. The gain is concentrated in orders and stats (section 5). On k8s D4 is behind D3.
- **Exact historical observations retrieved:** D4 answers resolved 3 times as `exact`, 30 as `last_observed_before`
  and 62 by version or label. Every one that l2e_check could value-check against the reference recompute matched.
  Most historical questions were answered by version number, which D3 also offers.
- **Correct refusals when data was unavailable:** the proxy refused 4 times with NOT_RETAINED, all correct, and 2
  times with CONFLICTING_FRESHNESS_REQUEST, also correct. There were 0 false refusals.
  - D4's two wrong "unavailable" answers (k8s 208 and orders 208, turn 20, a half-minute nobody observed): the agent
    itself asked for `match: last_before`. The proxy returned the last earlier observation with class
    `last_observed_before` and the warning "the state at … itself was not observed".
  - The model ignored the warning and gave the number. This is a model error, not a proxy substitution, so F5 holds.
  - Still, the `last_before` option gave the model a plausible value where raw JSON and D3 answered "unknown" every
    time.
- **Temporal operation adoption:** D4 used a temporal selector or operation on 76 of its 99 time-phrased questions
  (77%), with 102 selector calls (`at`, `from`, `to`, `label`) and 38 `history`/`checkpoint` calls. In D3, the agent
  used the older `version` parameter 53 times.
- **Cost:** D4 makes 7 more model requests per session than D3 (CI above zero). Its cost per correct answer is the
  same as D3's because it gets slightly more answers right.

**Reading:** D4 does not show an incremental benefit over D3 large enough to justify the extra surface. That surface is
794 schema tokens against 357, two new operations, a selector grammar and ten new refusal codes. D3 already captures
most of what the proxy contributes.

## 4. Both proxies over raw JSON (separate from D4 vs D3)

| Metric | A | D3 | D4 | D3 − A | D4 − A |
|---|---|---|---|---|---|
| Accuracy | 41.7% | 75.5% | 76.9% | +33.8 pp [24.1, 42.1] | +35.2 pp [26.4, 42.1] |
| Historical accuracy | 12.5% | 44.4% | 52.8% | +31.9 pp [19.4, 45.8] | +40.3 pp [26.4, 55.6] |
| Cost per correct | $0.099 | $0.049 | $0.049 | −50% [−64, −32] | −50% [−63, −34] |
| Stale answers (all turns) | 25 | 5 | 3 | | |
| Total cost | $8.88 | $8.01 | $8.16 | | |

The proxy's improvement over raw JSON repeats on a new workload and new seeds. On Haiku, accuracy rises from about
42% to about 76%, and cost per correct answer halves. This holds for D3 and D4 alike.

## 5. By workload

| Workload | A acc | D3 acc | D4 acc | A hist | D3 hist | D4 hist | $/correct A / D3 / D4 |
|---|---|---|---|---|---|---|---|
| k8s | 45.8% | 86.1% | 80.6% | 20.8% | 58.3% | 50.0% | 0.080 / 0.027 / 0.030 |
| orders | 44.4% | 86.1% | 88.9% | 8.3% | 58.3% | 75.0% | 0.072 / 0.030 / 0.029 |
| stats | 34.7% | 54.2% | 61.1% | 8.3% | 16.7% | 33.3% | 0.157 / 0.114 / 0.105 |

Stats is hard for every arm, and its D3/D4 order reversed between seeds 207 and 208. That is why the gate needed all
three replicates.

## 6. Checks and amendments

All checks after each replicate:
- **l2c_check:** 18 proxy sessions, 0 silent errors, 0 unauthorized refreshes, 0 unlabelled answers, 0 automatic
  historical refreshes.
- **l2_proxy_check:** 0 errors.
- **l2e_check:** 0 substitutions, 0 storage violations, 0 false refusals.

These checks needed three corrections during the run (Amendments 1–3). Each time the proxy was right and the checker
had missed a refresh:

1. Text answers mark a refresh as plain text ("Freshness: refreshed, vN of …"). The proxy checker recognised only the
   JSON form.
2. JSON answers write `"status":"refreshed","source":…,"version":…`. l2e_check expected `version` before `source`.
3. A refresh can happen under a reply that then fails. A malformed query triggers the policy or agent refresh, and
   the error reply ("jdogo_query error on … (vN)") carries no refresh label. This happened 10 times in L2e (4 in D3,
   6 in D4) and once in L2d.

**Independent corroboration (review condition):** every refresh inferred from an error reply is backed by the proxy's
own store, not by reply text:
- **snapshot:** the retained version's `createdAt` equals that turn, and its rows equal the reference at that turn.
  This covers 9 of the 10.
- **store record:** D4's eviction record lists that turn. This covers 1.

The upstream mock server keeps no call log. The proxy's refresh counter does not reconcile exactly with labelled
replies, so it is reported for diagnosis only.

**Robustness:**
- Each corrected checker was re-run on the closed L2d phase: 0 errors before and after, and L2d's files are unchanged.
- One L2d refresh under an error (D2 stats, turn 22) cannot be corroborated, because its version was evicted and the
  D2 build keeps no eviction record. L2d's published result stands.
- After the last fix, a negative control tampered with two D4 answers (value +1; observed_at moved 3 minutes). Both
  were caught.

## 7. Future engineering items (not done in this experiment)

- **Structured internal refresh event log** for tests and observability. Every upstream call would be recorded with
  handle, version, trigger (agent/policy), turn time and outcome, independent of the model-facing formatting. All
  three checker bugs came from inferring refreshes from reply text.
- **Validate malformed queries before an upstream refresh** where the query can be parsed first. That avoids a refresh
  whose result the agent never sees.
- **Label refreshes in error replies**, so an error says that the store moved on ("refreshed to vN, then failed: …").
- If D4 is ever kept as an optional capability: make a `last_before` answer to a moment that was never observed
  harder to mistake for an exact answer. For example, add an explicit "this time was not observed" status, or require
  a tolerance. Turn 20 shows the model drops the warning.

## 8. What this means

- **D3 is the stronger product foundation.** It matches D4's accuracy and cost with a much smaller interface, and it
  never answered an unavailable moment with a number.
- **D4 stays experimental** on its unmerged branch (feat/temporal-snapshots), behind its disabled-by-default flag, as a
  possible optional capability for historical analysis. There is no expansion, retention increase, cross-model
  confirmation or further temporal experiment.
- The robust research finding is the proxy's effect over raw JSON: on Haiku, accuracy goes from about 42% to about 76%
  at half the cost per correct answer, now repeated across L2d and L2e workloads.
- No merge, release or L3 follows from this report. PR #27, PR #28, feat/freshness, feat/freshness-policy,
  fix/version-byte-accounting and feat/temporal-snapshots stay unmerged. Next steps (stabilization, documentation,
  integrations, adoption) need review first.

## Files

- **Records:** results/l2/l2e/: sessions.jsonl, spend.json, prices.json, l2c_check.json, proxy_check.json,
  l2e_check.json, l2e_report.json, l2e_breakdown.json. The run log is results/l2/l2e.log.
- **Scripts:** l2e_report.py (frozen criteria and decision), l2e_breakdown.py (descriptive, added after the run;
  not a criterion), and l2e_check.py and l2_proxy_check.py (as amended).
- **Pre-registration:** PREREGISTRATION_L2E.md, with Amendments 1–3.
- **Traces:** jdogo-trials-archive, traces/jdogo-long-session/l2.
