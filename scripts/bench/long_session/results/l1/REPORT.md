# Long-session benchmark — L1 offline replay report

Date: 2026-12-26. No model was called. Spend: $0.

A scripted caller (no model) called every whole-table tool once per turn for 24 turns, through each arm's real MCP
stack. After every call the replay rebuilt what an agent would know (full result, handle snapshot, applied patch or
`UNCHANGED`) and compared it with the seeded generator's rows, property presence included. Arm E (JSON handles and
deltas) is measured for tokens only; its JSON patches are not state-checked.

Builds:

- **4.3.1**: published `@jdogo/mcp-proxy` 4.3.1 (`vendor/jdogo-v431-119288f`).
- **fix**: 4.3.1 plus only the removed-property fix (`vendor/jdogo-v431fix-078baab`; branch
  `fix/delta-removed-fields` of jdogo-dev/jdogo-mcp-proxy, unmerged, unreleased).

Sizes: **large** = the full tables (600–700 rows, about 30,000–40,000 JSON tokens a table); **small** =
`LS_SCALE=0.27` (108–189 rows, about 3,000–9,000 tokens), the live size from Amendment 1.

## 1. Proxy state errors

| Suite | Build | Calls | State errors |
|---|---|---|---|
| Edge cases, small (arms B, C, D, F) | 4.3.1 | 2,880 | **200**, all `unset_some` (D 100, F 100) |
| Edge cases, large (arms D, F) | 4.3.1 | 1,440 | **200**, all `unset_some` (D 100, F 100) |
| Session + sweep, small (A, B, C, D, F) | 4.3.1 | 4,104 | 0 |
| Session (+ part of static), large (A–F) | 4.3.1 | 1,008 checked of 1,152 | 0 |
| Edge cases + session + sweep, small (D, F) | fix | 3,120 | **0** |
| Edge cases + session + static, large (D, F) | fix | 1,920 | **0** |

**The one defect:** when a row lost a property between two calls, 4.3.1 sent the change in a patch as that property
with no value, which the encoder writes as `null`. The client's row then said `"image_tag": null` where the server
had no `image_tag`, for every later turn. Missing and `null` are different JSON, so this is a state error (no
exception made). Explicit nulls (`null_some`), a column dropped from every row (`drop_col`), a duplicate id and its
removal, a new column (`add_col`) and reordered rows reconstructed exactly in both builds. Full results and handle
snapshots never lost a property; only patches did.

**The fix** (proxy only; no format, client or SDK change): a change in which a row loses a property is not sent as
a patch. The proxy uses its existing fallback (a new handle card with `--lazy-threshold`, otherwise the full
result), as it already did when too many rows changed. `jdogo_ctx diff` between two such versions points to
`op=snapshot` in place of a lossy patch. New proxy test `tests/delta-roundtrip.test.js`: 14 edge cases in two
modes, the 4.3.1 fixture, restart, 1,920 randomized steps (970 of them patches); it fails on 4.3.1 and passes with
the fix.

## 2. Cost of the fallback, and recovery

`unset_some` session (a property disappears from a few rows at turn 5), all four workloads:

| Arm | Size | Turn 5, 4.3.1 | Turn 5, fix | Turn 6 (fix) | Session tokens, 4.3.1 → fix |
|---|---|---|---|---|---|
| D handles + deltas | small | 733 (lossy patch) | 2,180 (handle cards) | patches | 16,115 → 17,492 (+8.5%) |
| F deltas only | small | 724 | 21,059 (full tables) | patches | 34,773 → 55,218 (+59%) |
| D handles + deltas | large | — | handle cards | patches | 20,506 → 20,076 (−2.1%) |
| F deltas only | large | — | full tables | patches | 96,969 → 173,484 (+79%) |

Patches resume on the next turn in every workload. With handles the fallback costs one handle card (for large
tables the card is even shorter than the patch it replaces); without handles it costs a whole table.

## 3. Tool output by change rate (small tables, whole 24-turn session, four workloads)

A, B, C from the 4.3.1 replay (the fix does not touch them); D and F from the fix build.

| Rows changed per turn | A raw JSON | B encoding | C handles | D handles + deltas | F deltas only | D / A | D / C |
|---|---|---|---|---|---|---|---|
| 0% | 884,112 | 505,056 | 51,960 | 6,111 | 25,184 | 0.7% | 0.12 |
| 1% | 884,139 | 505,390 | 51,937 | 15,778 | 34,659 | 1.8% | 0.30 |
| 10% | 887,119 | 508,759 | 51,948 | 34,558 | 53,529 | 3.9% | 0.67 |
| 25% | 888,953 | 510,766 | 51,715 | 63,335 | 82,170 | 7.1% | 1.22 |
| 50% | 890,455 | 512,435 | 52,142 | 44,066 | 327,924 | 4.9% | 0.85 |
| 100% | 891,503 | 513,562 | 51,970 | 53,375 | 415,924 | 6.0% | 1.03 |
| Session schedule | 908,118 | 519,763 | 53,482 | 20,511 | 184,351 | 2.3% | 0.38 |

Large tables, session schedule: A 3,367,218; B 1,912,080; C 17,443; D 43,348 (1.3% of A).

- **Encoding alone** (B) is about 57% of raw JSON at every rate and both sizes.
- **D stays at or below about 7% of raw JSON at every change rate.**
- **Deltas vs handles alone:** patches are cheaper than re-sending a handle card up to about 10–20% of rows changed
  per turn. At 25% a patch costs more than a new handle card. The proxy compares a patch only with the full result,
  never with a handle card, and switches to a new handle only above 50% of rows touched, so between about 20% and
  50% it sends patches a handle card would beat. At 50% and 100% most turns already fall back to handles.
  Candidate improvement (not implemented): choose the cheaper of patch and handle card.
- **Caveat:** C's figures leave out the `jdogo_ctx` queries an agent needs to find out what changed, and D's leave
  out queries the agent makes anyway. Only the live phases measure that, and only they turn tokens into cost.

Arm D routes (small, fix build): 0% → `UNCHANGED` 115, handle 4, full 1; 1–25% → patch 115, handle 4, full 1;
50% → handle 58, patch 60, full 2; 100% → handle 74, full 24, patch 22. (`full` is the 108-row inventory table at
turn 1, below the 4,000-token handle threshold.)

## 3b. What an agent must still fetch (agent-visible bound)

The replay rebuilds the rows after a handle card with `jdogo_ctx snapshot` (format json, up to 2,000 rows): an op the
agent has, sent through the same stack, so no privileged access. Section 3 leaves those snapshot tokens out. They
bound what the agent-visible cost can be:

| Small tables, whole session | Card / patch tokens only | + one JSON snapshot per handle card | Snapshots | Share of raw JSON (908,118) |
|---|---|---|---|---|
| C handles | 53,482 | 889,671 | 96 | 5.9% → **98.0%** |
| D handles + deltas | 20,511 | 313,303 | 32 | 2.3% → **34.5%** |

At 0–25% change, D takes 4 snapshots a session (one per table, at turn 1) against C's 96 (one per table per turn).

- A model that answers through `query`, `lookup` and `slice` pays close to the left column; one that pulls a full
  snapshot after every handle pays the right one. **Handles alone save almost nothing if the agent snapshots every
  turn; deltas keep the agent's copy current without that.** This is the reason D vs C matters in the live runs.
- The live phases count every `jdogo_ctx` call and its tokens per turn (the "redundant retrieval" category), so the
  live cost includes them; the offline 98% reduction is a best case, not a forecast.

## 4. Restart (arm D, `--context-dir`)

A second proxy process (with and without `--session-id`) starts a new handle on its first call (one handle card)
and then sends patches; never stale. With the same `--session-id`, an old handle is still readable after the
restart (`describe` works), and calling the tool again after the agent used that handle continues it (`UNCHANGED`
on the old handle).

## 5. Not covered offline

- Handle expiry (30 minutes unused, no flag to shorten it) cannot be simulated in a replay.
- Arm E (JSON patches) is not state-checked.
- Whether an agent uses this state correctly: that is the live phases' job (Amendment 1, failure categories).

## 6. Before the pilot

- Pre-registration Amendment 1: live size, pinned fix build, Gemini baselines kept, pilot order, failure categories.
- Pilot estimate about $43 (Codex ~$4, Haiku ~$3, Gemini ~$36); proposed cap $50, needs the owner's authorization.
- To do before L2a: the runner's spend check (stop before a session that could cross the cap); freeze and hash the
  question templates.

Per-file tables: `APPENDIX_tables.md`.
