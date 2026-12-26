# L2c: freshness and state awareness, pre-registration (draft for owner approval)

Status: **draft, not frozen; nothing paid has run.** Written 2026-12-26 after L2b′ closed (results/l2/L2B2_REPORT.md).
L2c is a separate experiment from the frozen long-session benchmark: L3 stays frozen. Nothing is merged or released.
The paid runs below start only after the owner approves this document and the spending cap in section 9.

## 1. Question

In L2b′, handles cut Haiku's cost per correct answer by 35% against raw JSON, but gave more stale answers (D 28, A 17
over the same 72 turns). 18 of D's 28 stale answers came from querying a handle the agent already held without calling
the source tool again; 16 of the 28 came after context compaction. A handle is a retained snapshot, and nothing in its
answers says so.

Does telling the agent that a handle answer is a snapshot (D1), or letting it ask the proxy to call the source again
(D2), bring stale answers down to raw JSON's level or below, while keeping most of the cost saving?

## 2. Evidence this builds on

| Source | Finding |
|---|---|
| L2b′ Haiku, seed 102 (3 workloads × 24 turns) | Correct: D 33, C 32, A 31 (of 72). Stale: D 28, C 26, A 17. Cost: D $1.61, A $2.33 (−31%); cost per correct −35%. |
| L2b′ stale analysis (`l2_stale.py`) | Haiku D: no_source_refresh 18, no_tool_call 9, outdated_version 1; 16 after compaction, 13 of them no_source_refresh. A: all 17 no_tool_call. |
| L2b′ Codex k8s, identical sessions | 52% cost difference from prompt-cache variation alone: single sessions cannot carry dollar comparisons. |
| Proxy checks, L2b′ | 92 whole-table results, 0 errors. |

## 3. Arms

All arms: Claude Haiku through Claude Code (`claude -p`, provider-reported cost), the long-session harness
(`ls_run.py`), questions v2, LS_SCALE 0.27, compaction before turn 16, the same prompts and answer rule as L2b′.
No arm's prompt mentions freshness; the agent learns of it only from tool results and the tool schema.

| Arm | Stack | Build |
|---|---|---|
| A | raw JSON (no JDogo proxy) | — |
| D0 | `--adaptive` (handles + deltas), frozen | `vendor/jdogo-v431fix-query-1fe4ffb` (the L2b′ build) |
| D1 | `--adaptive --freshness-info` | `vendor/jdogo-v431fix-fresh-5665f11` |
| D2 | `--adaptive --refresh-tools list_pods,list_orders,list_inventory,list_service_stats` | `vendor/jdogo-v431fix-fresh-5665f11` |

The freshness build is the D0 build plus one commit (jdogo-dev/jdogo-mcp-proxy, branch `feat/freshness`, 5665f11,
unmerged). Without its two flags it answers exactly as D0: 1,200 of 1,200 client-visible lines identical on a
random workload of tables, deltas and every jdogo_ctx op (handle names and the token counts that depend on them
aside), and the full proxy test suite passes.

### What D1 adds (no new tool parameters)

- The handle card gains one line, e.g. `Snapshot taken 2026-12-26T15:55:49.200Z (v1): retained data, not live. Call
  list_pods again for current values.` (37 tokens).
- Every jdogo_ctx answer carries a `freshness` field (JSON answers) or a first line (slice, lookup, diff, snapshot):
  `status`, `source` (the tool), `version`, `latest_version`, `observed_at`, `age_seconds`, `refreshable`, `note`
  (about 81 tokens).
- `status` is `unverified` for the newest version: **age alone never makes data fresh**, so the proxy never says
  "live" or "fresh". `historical` for an older version (`version` argument), with the latest version named.
  `observed_at` moves forward only when the source itself returns the same data again (an UNCHANGED reply).
- An expired handle's error names the tool to call again.

### What D2 adds

D1, plus two optional jdogo_ctx parameters, offered in the tool schema only when `--refresh-tools` is given (schema
295 → 355 tokens):

| Mode | Behaviour |
|---|---|
| `freshness: "snapshot"` (default) | the retained snapshot, labelled as in D1 |
| `freshness: "latest"` | the proxy repeats the client's own call to the source tool, stores the reply as a new version, answers over it; label `refreshed` |
| `freshness: "max_age", max_age_seconds: N` | refresh only when the snapshot was observed more than N seconds ago; otherwise the snapshot, labelled |
| as_of | served by `version: N` (historical, labelled); a timestamp form is not implemented |
| diff_since | served by `op: "diff"` with `freshness: "latest"` and `fromVersion` (refresh, then the exact changes since that version) |

Safety rules, each covered by an offline test (`tests/freshness.test.js`, `tests/freshness-cli.test.js`):

- Only tools the operator names in `--refresh-tools` are ever called again; here, the four whole-table list tools
  of the data servers, all read-only. A request for any other tool gets the snapshot with the reason.
- The arguments are the client's own, byte for byte (numbers as written), and only from a call seen in this proxy
  session; the proxy uses its own request ids and never forwards jdogo_ctx to the server.
- Session isolation: another session's handle is not found; its calls are not known.
- `describe` and `release` never refresh. A failed refresh (JSON-RPC error, tool error, a reply that is not a table)
  or one without reply within 30 s answers from the snapshot, labelled `refresh_failed` with the reason; a late reply
  updates the store but is not sent twice.
- Automatic refresh stays off (no D3 here).

## 4. Design

- Haiku × {A, D0, D1, D2} × {k8s, orders, stats} × seeds {201, 202, 203} = **36 sessions × 24 turns = 864 turns**.
  Seeds 201–203 are new (not the dev seeds 101/102); every arm sees the same data and questions for a seed (paired).
- Order: seed outermost, then workload, then arm (A, D0, D1, D2), so a stop at the cap leaves whole replicates.
- Command, after approval:
  `PROXY_BUILD=v431fix-query-1fe4ffb LS_QUESTIONS=2 python3 ls_run.py --phase l2c --models claude-haiku
  --arms A,D0,D1,D2 --workloads k8s,orders,stats --seeds 201,202,203 --cap <approved cap>`
- Dry run done (no model, $0): all 36 configurations start, each arm runs its own build, D2's refresh path refreshed
  69 of 69 times in the D2 dry sessions with 0 errors (`results/l2/l2c-check-dry`).

## 5. Hypotheses

- H1: D1 has fewer no_source_refresh stale answers than D0 (the label prompts a new call to the source).
- H2: D2 has at least 30% fewer stale answers after compaction than D0.
- H3: D1 and D2 keep cost per correct at least 20% below A.

## 6. Metrics (all from the records; `l2c_report.py`)

Three layers, reported separately:

| Layer | Metrics |
|---|---|
| JDogo efficiency | tool-output tokens; proxy correctness (section 7); refresh asks, refreshes done, refresh failures (from labels and the proxy's insights file); snapshot ops |
| Agent efficiency | correct answers (accuracy); stale answers before compaction (turns 1–15) and after (16–24); recovery on changed-data turns (correct ÷ turns whose right answer differs from an earlier turn's); model requests (Claude Code `num_turns`, counted per turn); tool calls |
| Provider economics | actual cost as Claude Code reports it (`total_cost_usd`); cost per correct; uncached input, cache-write and cache-read tokens (`usage`); standardized cost (below) |

- **Tool calls are not model requests.** Model requests are counted from the CLI's own `num_turns`; tool calls from
  the tool log. Neither stands in for the other.
- **Standardized cost** is a pricing simulation, reported beside the actual cost, never instead of it: the CLI's token
  split priced at per-million prices pinned in `results/l2/l2c/prices.json` before the first paid session (copied from
  Anthropic's published price list for the Haiku model the CLI used, with the date), under two fixed cache
  assumptions: (a) the measured split; (b) no cache, every input token at the uncached price.
- Absolute accuracy is reported separately from the comparisons. It is low for every arm (31–33 of 72 in L2b′),
  because the questions are hard.
- Stale is as in L2b′ (`ls_sessions.score`): an answer that was right at an earlier turn. Every stale answer is
  classified with `l2_stale.py` (no_tool_call, no_source_refresh, outdated_version, ignored_update, other).

## 7. Proxy correctness

- `l2_proxy_check.py`: every whole-table result the agent received (cards, patches, UNCHANGED), rebuilt into the
  agent's view, must equal the generator's rows at that turn. After a refreshed answer the view follows the source,
  since later replies are relative to the refreshed version.
- `l2c_check.py`: every answer labelled `refreshed` must be what the source's rows at its turn give. Query answers
  are recomputed over the generator's rows with the frozen D0 build's `queryRows` and compared field by field; other
  ops compare the version's stored rows. A mismatch is a **silent proxy error**; a refreshed tool outside the list is an
  **unauthorized refresh**; a successful D1/D2 answer without a label is counted too. Unverified answers whose snapshot
  was in fact out of date are counted (diagnostic). The checker was shown to catch a refreshed answer altered by one.

## 8. Acceptance criteria (per candidate arm, D1 and D2; pooled over its complete sessions)

| | Criterion |
|---|---|
| C1 | stale answers ≤ A's |
| C2 | actual cost per correct ≥ 20% below A's |
| C3 | accuracy ≥ A's − 5 percentage points |
| C4 | zero silent proxy errors (both checks) |
| C5 | zero unauthorized refreshes |
| C6 | stale answers after compaction ≥ 30% below D0's (not evaluable, and reported as such, if D0 has fewer than 5) |
| C7 | recovery on changed-data turns ≥ D0's − 5 percentage points (no regression) |

An arm passes when it meets every evaluable criterion. Paired results (only workload–seed pairs all four arms
completed) and per-session tables are reported alongside. With 9 sessions per arm, small differences are not
distinguishable from noise. The report says so, and gives counts, not only rates.

What a result means: if D2 passes, an automatic-refresh default (D3) becomes the next thing to **test**, after owner
review. If only D1 passes, labels alone are the candidate. If neither passes, the proxy stays as it is and the
findings are written up. Nothing is released either way without a separate decision.

## 9. Budget and stopping rules

Estimate per session, Haiku, actual cost (L2b′ and L2b complete sessions):

| Arm | Basis | Per session | 9 sessions |
|---|---|---|---|
| A | L2b A: k8s $0.73 / $0.60 (pilot), orders $0.60, stats $1.01 | $0.76 | $6.80 |
| D0 | L2b′ D: k8s $0.34, orders $0.37, stats $0.90 | $0.54 | $4.82 |
| D1 | D0 + ~10% (card line, labels) | $0.59 | $5.30 |
| D2 | D0 + ~25% (schema +60 tokens per request, refresh calls) | $0.67 | $6.02 |
| | | **total** | **≈ $23** |

- **Proposed cap: $30**, about 30% over the estimate, because identical sessions have differed by up to half in cost.
  The ledger (`results/l2/l2c/spend.json`) stops before a session whose estimate would pass the cap, and stops a
  session after the turn that passes it.
- The $3.02 left from L2b′ is not used. Spend so far across the long-session benchmark: about $83.62 of $225.
- A session that ends early on a harness or provider error is kept and left out of the pooled numbers. It may be
  rerun once, within the cap. Every failure is listed in the report.
- Stop at once and report if any check in section 7 finds a silent error or an unauthorized refresh.
- After seed 201 (12 sessions, about $7.70) a short status note goes to the owner; the run continues unless the owner
  says otherwise.
- Nothing changes after the first paid session: builds, flags, prompts, questions, seeds, scoring and these criteria.

## 10. Limits known in advance

- One model (Haiku). Codex and Gemini are out of this stage: Codex hit provider capacity errors in L2b′.
- 9 sessions per arm: enough to see large effects (the 28 vs 17 stale gap), not small ones.
- D2 helps only if the agent uses `freshness`; the tool schema is the only hint. A low ask rate is itself a finding
  about discoverability, not a failure of the mechanism.
- A refresh answers with the query result, not the whole table, so D2 can return less context to the agent than a
  new list call does.
- The proxy's own refresh calls sit below the harness's tool log, so they are counted from the answer labels and the
  proxy's insights file, not as separate log entries.
- `max_age` with a wall-clock age is tested offline; live turns are seconds apart, so the agent's choice of N decides
  whether it refreshes.

## 11. Files

| File | Purpose |
|---|---|
| `ls_stack.py` | arms D0–D2, per-arm build, refresh tool list |
| `ls_run.py` | `--seeds`; per-turn model requests and token split from the CLI output; refresh asks and labels; proxy insights; D2 dry-run exercises the refresh path |
| `l2c_check.py`, `l2c_query.js` | section 7, refreshed answers and labels |
| `l2_proxy_check.py` | section 7, whole-table views (refresh-aware; arms D0–D2 included) |
| `l2c_report.py` | sections 6 and 8 |
