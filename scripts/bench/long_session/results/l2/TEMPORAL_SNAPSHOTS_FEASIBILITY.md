# Time-addressed snapshots: offline feasibility report

Date: 2026-12-27.
- **Scope:** offline design and analysis only. No paid run, no proxy change, no merge, no release.
- **Verdict stands:** L2d's verdict is unchanged. D3 failed E6, and nothing here alters it.
- **Status of the numbers:** every recovery figure below is retrospective, from replaying recorded sessions. None is
  a live result, and none was tuned against L2d's questions.
- **Scripts:** `l2d_temporal.py` and `l2d_pinning.py`, with outputs in `results/l2/l2d/l2d_temporal.json` and
  `l2d_pinning.json`.

## 1. Answer in brief

**Recommendation: implement, as a small experimental extension behind a flag.** Do it only if one design question is
settled first (section 6). Otherwise stop and keep D3 as an experimental capability.

**Replay of the 11 post-compaction time-addressing failures** (D3, pinned version, "since / in turn N"):
- **8** are **exactly recoverable from snapshots the proxy really held.** The source was observed during turn N, that
  version was still retained when the question came, and where the retained rows survive in the store dump (7 of 8)
  they equal the generator's state at turn N.
- **3** are **not established.** The proxy never observed the source during turn N. Substituting the closest earlier
  snapshot would have been **wrong in all 3**, which supports the rule "never substitute silently".
- **Theoretical recovery** with benchmark ground truth is 11 of 11, but no deployed proxy has ground truth.

**Replay of the 4 live-handle candidates** (orders 204, current data asked from a pinned old version):
- The same call without its pin gives the expected answer in **3**: turn 19 tier "pro", turn 20 count 89, turn 24
  checkpoint "189, 130, EU-CENTRAL".
- The fourth (turn 22, `describe`) would only reveal the new `owner_team` column, so it needs one more query.

**Retrospective effect on E6** (exploratory, not a result):
- D3 had 24 stale answers after compaction, and E6 needed 20 or fewer.
- The 8 exact cases plus the 3 live cases are more than the 4 recoveries E6 needed.
- That holds only if the agent had used the feature correctly every time, which is exactly what is unproven.

**The catch: how the agent names "turn N"** (section 6):
- **With actual information and timestamps only:** 0 of the 8 are reachable in this benchmark. After compaction the
  agent keeps no turn-to-time map (the summary holds only each tool's latest result), and the questions say "turn
  16", not a time.
- **Named checkpoints:** 0. The agent would have needed to label turn 16 before knowing it would be asked about it.
- **Turn references:** 8 of 8 need snapshots annotated with the client's turn or request reference, which the proxy
  does not see by itself.

## 2. Storage audit (existing snapshot store, `src/context.ts`)

| Question | Finding |
|---|---|
| What is kept per version? | full rows, fingerprint, `createdAt`, and `confirmedAt` (last time an UNCHANGED reply confirmed it). No labels and no client reference. |
| How many versions? | the last 8 per handle (`DEFAULT_MAX_VERSIONS_PER_HANDLE`), oldest evicted first, plus the 30-minute TTL. A changed reply creates a version; an unchanged one only moves `confirmedAt`. |
| Were the needed snapshots retained? | yes, for every exact case. No needed version had been evicted in D3: sessions reached v7–v12, and the referenced versions were within the last 8. |
| Does the store know what the source was between observations? | no. A version is known to be the state at `createdAt` and at `confirmedAt`. Between `confirmedAt` and the next version's `createdAt`, the source state is unknown. |
| Byte accounting | `totalBytes` charges only the current version; older versions are not counted against `maxBytes`. This needs fixing before retention grows. |

**Measured size** (D3, 9 sessions): one version is 23–31 KB of rows. Eight retained versions take 160–250 KB per
handle; a whole 24-turn session (up to 12 versions) would take about 370 KB. Storing row-level deltas instead of full
rows would cut this further; that was not measured.

**Why D3 helps temporal addressing:** under D3 the source is observed in every turn that touches the handle, because
of the policy refresh. That is why 24 of 28 D3 time-reference cases have an exact snapshot at turn N, against 19 of 27
in D2. After compaction the gap is wider: 9 of 12 against 1 of 7.

## 3. Replay of the 11 cases (D3, after compaction)

| Cell | Turn → reference turn | Class | Version at reference turn / latest | Retained rows = truth at reference turn |
|---|---|---|---|---|
| k8s 204 | 18 → 16 | not established (closest: turn 15, wrong) | – / v5 | – |
| orders 204 | 16 → 12 | exact, retained | v3 / v4 | yes |
| orders 204 | 23 → 20 | not established (closest: turn 18, wrong) | – / v6 | – |
| stats 204 | 16 → 12 | exact, retained | v3 / v5 | not in the final dump |
| stats 204 | 23 → 20 | exact, retained | v8 / v10 | yes |
| k8s 205 | 18 → 16 | exact, retained | v6 / v7 | yes |
| orders 205 | 18 → 16 | exact, retained | v6 / v6 | yes |
| orders 205 | 23 → 20 | exact, retained | v7 / v9 | yes |
| stats 205 | 18 → 16 | not established (closest: turn 15, wrong) | – / v6 | – |
| k8s 206 | 18 → 16 | exact, retained | v6 / v6 | yes |
| orders 206 | 18 → 16 | exact, retained | v5 / v5 | yes |

A 12th post-compaction time-reference case (stats 204, turn 18) had no tool call at all; no proxy feature can help it.

**What happened in practice:** in several exact cases the agent compared the wrong versions. For example it queried
v4 against v3 when turn 16 was v6, or v5 against v6 when turn 16 was v5. The data was there; the mapping from "turn
16" to a version was lost.

## 4. Interface design (backward compatible, same `jdogo_ctx` tool)

**A snapshot selector `at`** replaces the bare `version` where a historical answer is wanted. `version` keeps working.
The selector is exactly one of:

```json
{"version": 6}
{"as_of": "2026-12-27T10:05:00Z"}
{"label": "before-deployment"}
{"ref": "turn-16"}
```

`ref` is an opaque client reference (a turn or request id) that the client attached when the snapshot was taken.

**New and extended operations:**

| op | Purpose | Example |
|---|---|---|
| `history` | compact timeline of retained snapshots | `{"op":"history","handle":"…"}` → `v4 observed 10:05:02 (confirmed until 10:07:40) label=before-deployment ref=turn-16` |
| `checkpoint` | attach a stable label to the current (or a given) snapshot | `{"op":"checkpoint","handle":"…","label":"before-deployment"}` |
| query / lookup / slice / describe / snapshot | accept `at` | `{"op":"query","handle":"…","expr":"count where status != \"Running\"","at":{"label":"before-deployment"}}` |
| diff | `from` and `to` selectors; `to` defaults to the current data, under the freshness policy | `{"op":"diff","handle":"…","from":{"as_of":"10:05Z"}}` |

`history` answers about 12 tokens per retained snapshot, so 8–12 snapshots cost about 100–150 tokens.

## 5. Semantics

**`as_of` T resolves to the latest version observed at or before T** (`createdAt` ≤ T), and the answer always reports
what is known:
- **`exact`:** T lies within that version's observed interval [`createdAt`, `confirmedAt`].
- **`last_observed_before`:** T lies after the version's last confirmation and before the next version (or now). The
  answer says "the latest snapshot observed before T was vN at 10:03; the source state at 10:05 itself is unknown".
  It is **never labelled as the state at T.** A strict mode (`"exact": true`) turns this into an error.
- **`not_retained`:** the version that would answer was evicted, or the TTL expired. The answer is an error naming the
  oldest retained snapshot and its time. **No nearest-snapshot substitution.**
- **`before_first_observation`:** T precedes every snapshot. Error.

**Rules for every request:**
- **Ambiguity:** times are compared in UTC milliseconds. A T without a time zone is rejected. Two snapshots with the
  same `createdAt` cannot occur for one handle (versions are strictly ordered), so ordering is by version number.
- **Labels:** unique per handle, at most 64 characters, `[\w.:-]`. Relabelling moves the label (the move is
  reported). A label on an evicted snapshot resolves to `not_retained`. Labels are retained with their snapshot and
  never extend its retention, unless the operator opts in with `--pin-labelled N` (bounded).
- **Historical requests are never refreshed.** Combining `at`, or a `version`, with `freshness: latest` or `max_age`
  is rejected as `CONFLICTING_FRESHNESS_REQUEST` (the improvement recorded in Amendment 1).
- **Authorization:** selectors resolve only within the calling session's own handles. A `ref` or `label` from another
  session or client is unknown, not an error that leaks existence. No upstream call is ever made for a historical
  answer.
- **Labelling of answers:** every historical answer carries `Historical: vN observed <time>, NOT current` plus the
  resolution class above.
- **Recovery after compaction:** the agent, or the compaction summary, needs only the handle. `history` restores the
  timeline, and `label` or `ref` restore the reference points without remembering version numbers.

**Possible new errors and their guard:**

| Risk | Guard |
|---|---|
| Wrong snapshot for a vague time | resolution class in every answer; strict mode; no nearest substitution |
| Historical answer read as current | mandatory "NOT current" label; historical requests never refreshed |
| A label pointing at data the agent did not mean | `checkpoint` answers which version and time it labelled |
| Memory growth | byte accounting for all versions (audit fix); version cap; bounded label pinning |

## 6. The deciding question: how does the agent name the past?

| Mechanism | Needs | Recoverable of 8 here |
|---|---|---|
| Timestamps (`as_of`) | the agent knows the time of the moment it means | 0: the compaction summary keeps no times, and the questions say "turn N" |
| Named checkpoints | the agent labels a moment before it is asked about it | 0: questions about turn 16 come unannounced at turn 18 |
| Client references (`ref`) | the client attaches a turn or request id to each tool call, and the proxy stores it per snapshot | 8 |
| Ground truth | – | 8 of 8 exact cases, 11 of 11 overall |

**Real use differs:** questions name times or events, such as "since the deployment began at 10:05" or "before the
rollback". There `as_of` and labels fit, and turn references are not needed, matching the review's preference.

**L2d's questions are phrased in turns.** Any validation therefore has to choose one of:
- **(a) Turn references:** the harness passes a turn reference, the way a client could (for example a `_meta` field on
  each call). This tests the mechanism in its best case.
- **(b) Time phrasing:** a fresh pre-registered workload whose questions name times or labelled events (new seeds and
  new question texts). This tests the production path, but it is not comparable with L2d.

Either way, the result would not re-score L2d.

## 7. Overhead estimates

| Item | Estimate |
|---|---|
| Storage | +50% per handle to keep a whole 24-turn session (about 370 KB instead of 250 KB at 30 KB per version); labels and refs negligible |
| Latency | resolution is an in-memory scan of 8–12 versions (microseconds). A historical answer costs what a `version` answer costs today (median 7 ms in L2c), and never makes an upstream call. |
| Tool definition | about 150–250 more tokens in the `jdogo_ctx` description (the `at` selector, two ops, the rules), on every request |
| Responses | `history` about 100–150 tokens; a resolution line about 20 tokens per historical answer |
| Implementation | about 1–2 days in `context.ts`, `proxy.ts` and `freshness.ts`, plus offline tests (the resolution classes, eviction, labels, conflicts, authorization), behind a disabled-by-default flag |

## 8. Recommendation and stopping rule

**Implement it behind a flag**, offline, with tests and no paid run, only if the owner picks a validation path from
section 6. Then make **one final pre-registered validation** on fresh seeds.

**Pre-commit to stopping** and keeping D3 as an experimental capability if either:
- the owner rejects both validation paths; or
- that one validation does not reduce D3's post-compaction stale answers by the pre-registered margin.

No further iterations after that.

**Why not stop now:**
- The data needed was really retained in 8 of 11 cases.
- The live replays fix 3 of 4.
- The "never substitute" rule would have prevented 3 wrong answers.
- The remaining uncertainty is behavioural: whether the agent uses the selector and a reference it can actually name.
  Only a live test can answer that.
