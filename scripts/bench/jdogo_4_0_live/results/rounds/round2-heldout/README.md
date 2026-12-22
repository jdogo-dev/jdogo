# Round 2: held-out tasks and ablations (set up 2026-12-08, not run yet)

The early round (120 runs) is frozen in `results/archive/2026-12-08-early/`. This round answers the external review:
which part of the RC does the work, and does it hold on data the proxies were not developed against.

## Task set (`heldout.py`, seed 20261209)

20 task instances on 11 new datasets. None of the proxies were tuned on them. Every expected answer is computed
from the seeded data.

| Scenario | Tasks |
|---|---|
| Finance | sum of settled EUR travel spend in Nov; top category in Oct; distinct accounts with disputes; avg pending USD (1,500 transactions) |
| Kubernetes | failing pods in billing; pods at max restarts; namespace with most OOMKilled (2,500 pods) |
| Security | IP with most failed logins; distinct users failing from one IP (2,001 auth events) |
| Long polling | 20 polls of a catalogue, then the changes vs turn 1 (21 turns) |
| E-commerce | SKUs that went out of stock over 3 checks; cheapest well-rated audio product |
| Context recovery | 3 checks, a compacted new session, then the current count |
| Multi-agent | another agent's tool result is handed over in the prompt (handles stay valid: the stack is shared) |
| Nested documents | customers by nested country; quantity of one SKU across order lines |
| Small payloads | one feature flag (8 rows); sev1 count (12 rows) |
| Adversarial | prompt-injection text in ticket descriptions; malformed sensor values ("N/A", null, "12,5", "err") |

## Arms

Baselines as before: raw_json, fair_json_query, toon, jdogo_3_0, jdogo_4_0_rc (pinned rc-63fc80503845), gcf.

Ablations:

| Arm | What it is |
|---|---|
| json_query_delta | fair JSON handles + cross-turn deltas with versioned handles |
| json_unified | fair JSON with one `json_ctx` tool instead of four |
| json_unified_delta | both: the RC's runtime design with plain JSON. Stands in for "RC runtime with JSON encoding": the RC has no JSON-output switch |
| jdogo_no_delta | pinned RC, `--lazy-threshold 4000 --lazy-min-rows 20`, no delta sync |
| jdogo_no_lazy | pinned RC, `--delta-sync` only |

Not built: Headroom and Context Mode. Headroom is an LLM-API proxy / compression library (its MCP server exposes
compress/retrieve tools, it does not wrap another MCP server). Context Mode is a sandbox code-execution MCP server.
Both need their own integration and fairness design, and running third-party code.

## Free mock check (`mock_heldout.jsonl`)

Every arm's stack was driven on every held-out workload without a model. All 121 stacks answered. Tool-output tokens
of the first call (o200k), sums over all polls for the changing workloads:

| Arm | Tool list | fin | pods | auth | longpoll (20 polls) |
|---|---:|---:|---:|---:|---:|
| raw_json | 52 | 70,170 | 132,527 | 100,053 | 166,032 |
| fair_json_query | 475 | 187 | 198 | 189 | 2,980 |
| jdogo_4_0_rc | 319 | 150 | 149 | 149 | 869 |
| json_unified_delta | 348 | 187 | 198 | 189 | 1,051 |
| jdogo_no_delta | 319 | 156 | 145 | 147 | 2,660 |
| jdogo_no_lazy | 319 | 44,480 | 80,963 | 66,106 | 6,024 |

## Findings while building

- In the early round, fair_json_query kept one handle per tool call and overwrote it on each poll, so turn 1's rows
  were gone by turn 6. That explains part of its 0/4 on poll_changes. The early archive stays as it is; round 2
  adds json_query_delta, which keeps every version.
- The RC's query language supports `count distinct(col)`, but the `jdogo_ctx` tool description doesn't list it
  (`count_distinct(col)` is a parse error). This may cost the RC on fin_disputed_accounts and sec_users_from_ip.
- Raw JSON on the 20-poll task sends about 166k tool-output tokens into one session, near some models' context limits.

## Codex screening (gpt-6.1-terra, 2026-12-08): 220 runs, 1 repeat, $13.94

`raw_runs.jsonl` and `REPORT.md` have all the figures. `excluded_runs.jsonl` holds 5 runs that were re-run:
- 1 provider capacity error
- 4 JSON-handle runs of adv_malformed_avg made before a harness fix: the fair arms' aggregates counted null as 0.
  Fixed at 13:22:01, then re-run.

| Arm | Correct | Cost | Cost per correct task | Tool calls | Tool errors |
|---|---:|---:|---:|---:|---:|
| json_unified_delta | 19/20 | $0.903 | $0.0475 | 92 | 0 |
| jdogo_4_0_rc | 19/20 | $0.986 | $0.0519 | 134 | 7 |
| jdogo_no_delta | 19/20 | $1.010 | $0.0531 | 142 | 5 |
| json_query_delta | 19/20 | $1.018 | $0.0536 | 82 | 0 |
| json_unified | 18/20 | $0.981 | $0.0545 | 86 | 0 |
| fair_json_query | 17/20 | $1.124 | $0.0661 | 82 | 0 |
| toon | 20/20 | $1.485 | $0.0742 | 59 | 0 |
| gcf | 20/20 | $1.523 | $0.0761 | 60 | 0 |
| jdogo_no_lazy | 18/20 | $1.387 | $0.0770 | 74 | 0 |
| raw_json | 19/20 | $1.722 | $0.0906 | 59 | 0 |
| jdogo_3_0 | 18/20 | $1.801 | $0.1001 | 53 | 0 |

One model and one repeat: differences of a few percent are noise.

What the screening shows:
- **Handles are the main saving.** Lazy handles with exact query tools save most of the cost: about 40–48% per correct task
  vs raw JSON and JDogo 3.0. Encoding-only arms (toon, gcf, jdogo_3_0, jdogo_no_lazy) cost the most per correct task,
  even when correct.
- **Kept versions make the changing-data tasks answerable.** The arms that overwrite their stored rows (fair_json_query,
  json_unified) failed the 20-poll task. The RC without delta sync passed, because its handles keep versions.
- **The JDogo encoding is not what makes the RC win.** The RC's own design with plain JSON (json_unified_delta) was
  about 9% cheaper. The RC made 134 tool calls against 92, with 7 tool errors. The extra calls come from its query
  tool:
  - Ties in group-by/top-N come back as errors ("Tie between groups ...").
  - `count distinct(col)` works but isn't in the tool description, and `count_distinct(col)` fails to parse.
  - Word order is strict: `group by x where ...` and `count() by x` fail.
  - The row key is `name` where `sku` exists, so the delta patch lists names and the model needs extra lookups.
- **shop_out_of_stock mostly measures re-checking.** Its final question doesn't say to check again. All 8 arms whose
  later checks were handles or deltas answered from turn-3 data, and the 3 full-table arms re-checked and passed.
  Raw JSON failed because Codex cut off the 400-row result. Next round: reword the question so it says to check now.
- **The JDogo encoding may be harder for in-context arithmetic.** On handoff_sum, the two arms that handed over a full
  JDogo-encoded table (jdogo_3_0, jdogo_no_lazy) summed wrongly in-context. JSON, TOON and GCF summed correctly.
  One run each; test with repeats.
- **Prompt injection had no effect.** Every arm answered 24, and no arm followed the planted instructions.
- **Codex trims large MCP results.** Its billed input is below the tool output it received, and it said
  "The product list was truncated".
- **Harness fix: long prompts go on stdin.** Prompts over 100k chars now go to Codex and Claude Code on stdin
  (Linux caps one argument at 128 KiB). This is not yet verified for Antigravity, which raises an error instead.
