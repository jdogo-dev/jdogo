# Long-session benchmark — L2a pilot report

Date: 2026-12-26. Workload k8s (162 pods, live size), seed 101, one 24-turn session per model and arm, proxy build
4.3.1 + removed-property fix (`v431fix-078baab`). Spend **$45.86** of the $50 cap. One session per cell: these are
signals for planning, not results.

## Results

| Model | Arm | Correct | Stale | Cost | vs A | Tool output (tokens) | `jdogo_ctx` calls | Snapshots |
|---|---|---|---|---|---|---|---|---|
| Codex | A raw JSON | 20/24 | 2 | $1.09 | — | 214,683 | 0 | 0 |
| Codex | B encoding | 20/24 | 1 | $0.80 | −27% | 95,707 | 0 | 0 |
| Codex | C handles | 23/24 | 0 | $0.88 | −19% | 14,429 | 34 | 0 |
| Codex | **D handles + deltas** | **23/24** | **0** | **$0.69** | **−37%** | 27,992 | 29 | 2 |
| Haiku | A raw JSON | 11/24 | 9 | $0.60 | — | 27,243 | 0 | 0 |
| Haiku | B encoding | 11/24 | 8 | $0.60 | 0% | 20,580 | 0 | 0 |
| Haiku | C handles | 13/24 | 10 | $0.43 | −28% | 14,006 | 29 | 1 |
| Haiku | **D handles + deltas** | 12/24 | 11 | **$0.31** | **−48%** | 6,087 | 23 | 0 |
| Gemini | A raw JSON | 22/24 | 1 | $28.93 | — | 213,415 | 0 | 0 |
| Gemini | **D handles + deltas** | 21/24 | 0 | **$11.54** | **−60%** | 13,196 | 49 | 0 |

Gemini B and C were not run: after A and D the remaining budget ($4.14) was below their estimates. D vs C (what
deltas add beyond handles): Codex −22%, Haiku −28%; not measured on Gemini.

Proxy state errors: **0**.

## What went wrong, by failure category (Amendment 1, item 5)

| Category | Where |
|---|---|
| Proxy patch / snapshot error | none |
| Harness | Gemini turns 3 (A, D) and 19 (D): agy refused `get_pod` (not on its allow list); empty answers. Fixed for L2b (item 9). |
| Question wording | Turn 9, all Codex arms and every Haiku arm: the reference counts a deleted non-Running pod as "left the group"; models read "changed status". Arm-neutral. |
| Update ignored / outdated handle | Haiku, every arm: it re-fetched only at turns 1, 6, 8, 10 (and a few later), and otherwise answered from data it already had (9–11 stale answers per arm). On C and D it queried the stored handle without fetching the current data. |
| Lost to compaction | Turn 16 ("since turn 12", right after compaction): A and B answered "unknown"; C, D on Codex and D on Gemini tried `jdogo_ctx diff` but gave the wrong list. |
| Wrong calculation | Codex A turn 18, B turn 18; Codex A, B turn 23 ("unknown"/"unavailable" after compaction). |
| Redundant retrieval | Rare: 3 snapshots in 6 handle sessions. |

## What the pilot says

- **Handles + deltas was the cheapest arm on every model** (−37%, −48%, −60% vs raw JSON) with accuracy within one
  turn of raw JSON (Codex +3, Haiku +1, Gemini −1, the Gemini miss being a harness refusal).
- **Agents used queries and diffs, not snapshots.** The L1 worst case (a snapshot after every handle card) did not
  happen.
- **Haiku's accuracy is limited by its own behaviour** (it seldom calls the tool again), the same on every arm. A
  freshness note in `jdogo_ctx` answers (how old the data is; call the tool for current rows) is a candidate proxy
  improvement for after the benchmark.
- **Budget:** Gemini raw JSON cost $28.93 per session, 1.8× the estimate. As designed, L2b would cost about $235
  (Gemini about $215 of it) and L3 about $775 (Gemini about $720).

## Options for L2b and L3 (owner decision; rough, from k8s pilot costs per session)

| Option | L2b | L3 | What is lost |
|---|---|---|---|
| 1. As designed | ~$235 | ~$775 | nothing |
| 2. Gemini A and D only | ~$145 | ~$470 | Gemini's encoding/handles/deltas split |
| 3. Gemini A and D in L2b, Gemini D only in L3 with A from L2b's sessions | ~$145 | ~$170 | Gemini A on held-out data (Gemini claim limited) |
| 4. No Gemini after L2b | ~$145 | ~$55 | Gemini in the locked decision (rule needs 2 of 2 remaining models) |

Before L2b: fix the turn-9 wording? (The pre-registration freezes questions for L2b; changing it means a logged
amendment and new hashes.)
