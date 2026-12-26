# L2c offline investigation (no model calls)

L2c is accepted as completed, with failed freshness criteria (C1, C6). The pre-registration, the results and that
negative verdict stay as they are. This note reads the existing traces only. Script: `l2c_offline.py`; output:
`l2c/l2c_offline.json` (one row per stale answer, with its cause). All numbers come from the 36 L2c sessions. Every
"could recover" figure is a retrospective estimate, not a demonstrated improvement.

## 1. Stale answers are a subset of wrong answers

This holds by definition: `ls_sessions.score` marks an answer stale only when it is wrong and equals the reference at
an earlier turn. So every answer is exactly one of correct, stale or other-wrong. Other-wrong splits into a wrong value
that was never right, and no parsable answer.

| 216 turns per arm | A raw JSON | D0 | D1 | D2 |
|---|---|---|---|---|
| Correct | 88 | 101 | 105 | **141** |
| Stale | **52** | 88 | 72 | 56 |
| Wrong value, never right | 76 | 24 | 34 | **19** |
| No answer | 0 | 3 | 5 | 0 |

Other-wrong per arm is wrong value plus no answer: A 76, D0 27 (24 + 3), D1 39 (34 + 5), D2 19.

**Why raw JSON has 76 other-wrong answers:** in 60 of the 76, Haiku called no tool in that turn. It answered by
working over raw rows already in its context, which were partly outdated, and got a value that was never right; for 33
numeric ones the median miss is 5. 16 had a tool call. Raw JSON gets 0 of 18 checkpoint questions right (15 wrong
values, 3 stale), against 12 of 18 for D2. 31 of its aggregate answers are wrong values.

**How the D arms answer:** they mostly answer through a deterministic `jdogo_ctx` query. On the aggregate, checkpoint,
repeat and two-version questions, D2's correct answers came from an in-turn query 96 times out of 103. For raw JSON,
34 of its 55 correct answers on those questions came from turns with no tool call at all.

**So most of the non-stale gain comes from computing over the data, not from fresher data.** The agent asks the proxy
to count or sum instead of doing it over rows in its context. D0, which never refreshes, already cuts other-wrong from
76 to 24. The definitions behind this are in `ls_sessions.score` and `answer_category` in the script; there is no
separate manual labelling.

One limit: an answer that miscounts outdated rows can also land on a value that was never right. So "never right" mixes
calculation errors with outdated data.

## 2. Before and after compaction

| Stale answers | A | D0 | D1 | D2 |
|---|---|---|---|---|
| Turns 1–15 (135 turns) | 25 (18.5%) | 41 | 35 | **21 (15.6%)** |
| Turns 16–24 (81 turns) | **27 (33.3%)** | 47 | 37 | 35 (43.2%) |

D2 beats raw JSON before compaction and loses after it. The late turns also hold the harder questions (changes,
two-version, argmax, a new column), so turn position and compaction cannot be separated here. Raw JSON's rate also
nearly doubles after turn 16.

What is different after compaction in D2 (35 stale answers):

| Cause, D2 | Turns 1–15 | Turns 16–24 |
|---|---|---|
| Answered with jdogo_ctx from a snapshot it didn't refresh | 9 | 13 |
| No tool call | 11 | 6 |
| Asked for an explicit older `version` ("historical") | 0 | **9** |
| Other: the turn-22 column that appeared later (`owner_team`) was not seen | 0 | 5 |
| Other, earlier | 1 | 0 |
| Called the source and still answered with an earlier value | 0 | 2 |

**The new behaviour after compaction is version pinning.** In 9 turns Haiku passed an explicit `version` it carried
through the compaction summary, and got a historical answer labelled "Historical version vN (latest retained: vM)". It
then reported that answer as current. No refresh policy may change this, because an explicit version is a legitimate
historical query. It needs a different fix (section 5).

## 3. The 56 D2 stale answers by cause

| Cause | Count | Question kinds |
|---|---|---|
| Unrefreshed snapshot via jdogo_ctx | 22 | changes 9, aggregate 6, checkpoint 4, argmax 3 |
| No tool call | 17 | two-version 8, changes 4, aggregate 3, checkpoint 1, lookup 1 |
| Explicit older version | 9 | aggregate 3, argmax 2, two-version 2, changes 1, checkpoint 1 |
| New column not seen (turn 22) and other | 6 | aggregate 5, changes 1 |
| Called the source, still earlier value | 2 | changes 2 |
| Refreshed, still stale | **0** | – |

No D2 answer was stale after a refresh. The same classifier gives these causes for the other arms:
- **Raw JSON:** 50 of its 52 are no tool call.
- **D0:** 38 unrefreshed, 27 no tool call, 14 historical, 9 other.
- **D1:** 30 unrefreshed, 28 no tool call, 6 historical, 8 other.

## 4. What an operator-controlled refresh policy could have recovered (estimate)

The policy tested on the traces: before any jdogo_ctx answer that is not an explicit historical query, refresh the
handle if it was last observed at an earlier turn. This uses a turn clock where one turn is one tick.

| | D0 | D1 | D2 |
|---|---|---|---|
| Stale answers | 88 | 72 | 56 |
| Recoverable, upper bound (unrefreshed-snapshot cause) | 38 | 30 | 22 |
| …of which after compaction | 23 | 16 | 13 |
| Confirmed by replaying the agent's own query over the true rows | 10 | 7 | 5 |
| Not replayable (answers built from several calls, diff and slice ops) | – | – | 17 |
| Also plausibly recoverable if the policy refreshed on `describe` (the new column) | 7 | 6 | 5 |
| Not recoverable by policy: no tool call | 27 | 28 | 17 |
| Not recoverable by policy: explicit historical version | 14 | 6 | 9 |

For D2, the stale count would fall to somewhere between 51 (confirmed only) and 34 (upper bound). The
pre-registered C1 threshold is 52 or fewer. After compaction it would fall to between 30 and 22, against the C6
threshold of 32 or fewer. Even the confirmed-only figure, 5, would close C1's gap of 4. These figures show where the
ceiling lies; they are not a result.

**What a policy can't reach:** no-tool answers (17 in D2) need an agent-side behaviour change. Version pinning (9 in D2)
needs the historical answer to say plainly that it isn't current.

## 5. Upstream cost of the policy (estimate) and measured refresh latency

| Policy on top of the run | D0 | D1 | D2 |
|---|---|---|---|
| Extra upstream calls (9 sessions) | 100 | 69 | 55 |
| …that would have seen changed data | 54 | 39 | 23 |
| …that would have seen unchanged data (wasted) | 46 | 30 | 32 |
| Bytes fetched (source rows as compact JSON) | 2.8 MB | 1.9 MB | 1.5 MB |

D2 already made 99 agent-requested refreshes. With the policy that becomes about 154 upstream calls across 9 sessions:
about 17 per 24-turn session, under one per turn.

Measured in D2 against the local benchmark server, a refreshed jdogo_ctx answer took a median 72 ms (90th percentile
120 ms). An unrefreshed one took 7 ms (90th percentile 43 ms). A real API or database would be slower, so a policy needs:
- a timeout;
- one refresh at a time per handle (deduplication);
- a per-tool rate limit.

Duplicate refreshes within one turn were not counted separately: the policy above refreshes a handle at most once per
turn.

## 6. Answers to the review's questions

| Question | Answer |
|---|---|
| Are stale answers a subset of wrong ones? | Yes, by the scoring definition. |
| Why did D2 cut non-stale errors from 76 to 19? | Mostly deterministic queries replacing calculation over rows in context. Raw JSON's never-right values come from no-tool turns 60 times out of 76. |
| Before vs after compaction? | 21 vs 25 before, 35 vs 27 after. Version pinning (9) and the new column (5) appear only after; turn difficulty is confounded with compaction. |
| What are the 56 D2 stale answers? | 22 unrefreshed, 17 no tool, 9 historical, 6 new column/other, 2 called source, 0 refreshed. |
| Maximum a policy could recover? | 22 (upper), 5 confirmed by replay, plus perhaps 5 via schema refresh. |
| Upstream cost? | +55 calls (23 useful), 1.5 MB across 9 sessions, about 70 ms per refresh locally. |
| Do local queries explain the non-stale drop? | Mostly yes (section 1), with the stated limit. |

The L2d proposal is in `PROPOSAL_L2D.md`.
