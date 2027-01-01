# Round 21: the 4.5A lens against each model's own shell, on the round 19 set and a held-out twin (2026-12-28)

The Data Lens (`jdogo-mcp-proxy` branch `feat/lens-union`, draft PR #36) against each CLI's own shell tools, on the
round 19 logs set (7 daily JSONL files, 22,533 rows, 8 questions) and a held-out twin generated and frozen before
the first run (`lens_logs_heldout/`, seed 4521, 22,351 rows, 8 matching questions). Claude Haiku and Claude Sonnet
through Claude Code, Gemini (`gemini-4-hydrogen-medium`) through agy. 3 repeats per question and arm unless marked
as a probe (1 repeat). Costs per correct answer, retries included; Claude costs as the provider reports them, Gemini
and Codex at list prices.

The round started as one measurement and became a tuning loop: each build below was made from what the runs before
it showed. The last build is **cd216fa**; it was run on Haiku only, and Sonnet and Gemini's results are from
e9836d9 (cd216fa changes only group-bys without `top N`, below).

## Result on the last builds (Haiku: cd216fa; Sonnet and Gemini: e9836d9)

| Model | Set | Shell: correct, cost per correct | Lens: correct, cost per correct | Lens vs shell | Lens calls per question |
|---|---|---|---|---:|---:|
| Haiku | round 19 set | 23/24, $0.0623 | 24/24, $0.0236 | **−62%** | 1.0 |
| Haiku | held-out | 24/24, $0.0518 | 24/24, $0.0238 | **−54%** | 1.1 |
| Sonnet | round 19 set | 24/24, $0.2075 | 24/24, $0.0934 | **−55%** | 1.1 |
| Sonnet | held-out | 24/24, $0.1621 | 24/24, $0.0953 | **−41%** | 1.2 |
| Gemini | round 19 set | 24/24, $0.0433 | 24/24, $0.0415 | **−4%** | 1.4 |
| Gemini | held-out | 24/24, $0.0388 | 24/24, $0.0342 | **−12%** | 1.2 |

The shell runs are the same ones in every comparison (see "Shell runs" below). On e9836d9 Haiku took 2.6 calls per
question on the round 19 set, all from `logs_rising_service` (18, 1 and 23 calls; all three right). That question
needs 6 services x 5 days, 30 groups, and the answer listed the 10 largest, so Haiku asked for each service on its
own. cd216fa lists every group up to 50 when there is no `top N`, and the lens server gives two group columns as a
table (`table_by_service`); the question then took 1, 1 and 1 calls.

## The criteria fixed before the round (ROUND_21_PLAN.md §4), as measured

| Criterion | First build (44b08e4) | Last builds (cd216fa, Haiku; e9836d9, Sonnet and Gemini) |
|---|---|---|
| Accuracy: lens correct ≥ shell on each model | Haiku 23/24 = 23/24 (pass); Sonnet and Gemini lens runs incomplete | pass on all three models and both sets |
| 0 wrong answers marked `passed` | 1 wrong lens answer (below) | 0 wrong answers |
| Codex: lens cost ≤ shell | not measured (usage limit, below) | not measured |
| Haiku: lens ≥ 30% below shell | fail (+6%) | **pass** (−62%, −54%) |
| Calls: ≤ 2.5 per question on average | Haiku 4.7 (fail) | **pass**: Haiku 1.0 and 1.1; Sonnet and Gemini 1.1–1.4 (Haiku on e9836d9: 2.6 on the round 19 set, a fail by 0.1) |
| Held-out set goes the same direction | not run | same direction on all three models |

The one wrong lens answer (first build, Haiku, `logs_payments_5xx_hour` repeat 3): the model's query left out the
`service = "payments"` filter and opened one day's file. The lens answered the query it was given correctly; the
question asked something else.

## How the lens got there

| Build | What changed | Haiku (r19 / held-out) | Sonnet | Gemini |
|---|---|---|---|---|
| 44b08e4 | as approved for the round | +6% / – | −18% / – (19 runs) | +30% / – (17 runs) |
| 2e13aa2 | the query spellings models wrote in the first runs (`hour(ts) = 14`, `like "p%"`, `in (...)`, aggregate or where before group by) | −27% / −13% | −32% / −1% | +15% / +24% |
| 6d88187 | several aggregates in one query, `order by`, one-call instructions; a disk misread fixed | – | – | probe |
| 1bcb8d9 | harness waits for MCP servers on Claude (below); no `lens_list` when the files are named; previews (`head 5`, `schema`); three row refs | −50% / −39% | −53% / −41% | +24% / +27% |
| 515a42b | a one-line grammar on `query`, example queries on cards, shorter answers | – | – | probe |
| 4ab89f9 | the files' columns in `lens_open`'s description; "your first call should carry the query" | −47% / −48% | −54% / −41% | −5% / −2% |
| 4dcb128 | instructions enough alone; a short card when the query is answered | – | – | probe |
| e9836d9 | one tool (`lens_open` takes a `handle`); a plain answer line | −49% / −51% | −55% / −41% | −4% / −12% |
| cd216fa | every group up to 50 without `top N` (proxy and lens); two group columns as a table in the lens server | −62% / −54% | not run | not run |

Every change was checked offline before a paid run: the proxy suite, both round 19 replays (8/8, 0 wrong) and 12
checks of the queries that had failed. Each build was pinned from a clean clone in `vendor/jdogo-v45a-<commit>`.

What moved Gemini, from its traces: with no columns in the tool description it opened the files without a query in
13 of 16 runs just to learn them, then queried. Naming the columns made 13 of 16 runs answer in one call. The plain
answer line (`Answer: payments (213), search (71) (exact, checked)`) cut its thinking from about 880 to 650–730
tokens a run. What the lens cannot change: agy runs `ls -la` and reads `instructions.md` and the tool's schema file
before any tool call, in nearly every run, and the query still has to be worked out.

## What a reader should know

- **Gemini costs hold thinking twice.** Counted once, Gemini's lens is -9% (round 19 set) and -17% (held-out)
  against its shell on build cd216fa (round 21l), against -4% and -10% as recorded. See the last section of
  [round 22](../round22/README.md#gemini-costs-thinking-counted-twice-found-2027-01-01).

- **The held-out set is no longer held out.** It was frozen before the first run and first used on build 2e13aa2.
  From build 1bcb8d9 on, changes were made from the runs on both sets, held-out included. The last build was tuned
  on both, so a claim about unseen questions needs a new set.
- **The harness changed during the round.** Claude Code starts in print mode before its MCP servers connect; the
  lens tools then arrive late and the prompt cache is rewritten (20–27k tokens). From build 1bcb8d9 on, the harness
  sets `MCP_CONNECTION_NONBLOCKING=false`. Claude lens costs on builds 44b08e4 and 2e13aa2 are biased high by this.
  The shell arm has no MCP server and is not affected.
- **Shell runs.** One shell run per question and repeat, reused for every lens build: the round 19 set from the
  first build's folders (`round21-logs-lens45a-*`), the held-out set from `round21b-heldout-*`. The shell arm does not
  use the lens, so its build does not matter.
- **Codex** ran out of its account's usage limit after 5 runs per arm (lens $0.0128, shell $0.0113 per correct on
  those 5). The 26 failed runs are in `round21-logs-lens45a-codex/usage_limit_failures.jsonl` and their trace folders
  are renamed `-usage-limit`. Codex was then left out; no later build was run on it.
- **Two held-out Haiku runs** (one per arm) were made on the first build before the stop, in
  `round21-heldout-lens45a-haiku`. They are kept and are not part of any table.
- **The scorer** now also accepts a number answer followed by words ("ANSWER: 167 distinct users"). All 606 saved
  runs were rescored; one score changed (a Sonnet held-out run, now correct; its record keeps `scored_first`).
- **Probes** (1 repeat) are 8 runs per set. The same build varied by up to 8 points between a probe and a full run,
  so the probes guided the work and the full runs are the result.
- Answers of the lens server are shorter than `Lens.call`'s own (no handle or version, one time zone, a tie told
  once, a short card when the query is answered); the replays and tests check the full answers.

## Spend

$59.43 recorded in this round's folders (`SUMMARY.txt` lists every folder), plus about $0.55 in Claude diagnostic
runs outside them. By model: Sonnet $33.12, Gemini $13.95, Haiku $12.21, Codex $0.15. Caps approved during the
round: Codex $3, Haiku $13.70, Sonnet $35, Gemini $15.

## Files

- `SUMMARY.txt`: every round 21 folder with its build, spend, correct answers, cost per correct and calls.
- Folders, by build: `round21-*-lens45a-*` and `round21-smoke-*` (44b08e4), `round21b-*` (2e13aa2), `round21c-*`
  (6d88187), `round21d-*` (1bcb8d9), `round21e-*` (515a42b), `round21f-*` and `round21g-*` (4ab89f9), `round21h-*`
  (4dcb128), `round21i-*` and `round21j-*` (e9836d9), `round21k-*` (cd216fa). Each has `raw_runs.jsonl` and, where a run had no tool call,
  `no_tool_attempts.jsonl`.
- Data: `lens_logs/` and `logs_tasks.json` (round 19 set), `lens_logs_heldout/` and `logs_heldout_tasks.json`
  (`make_lens_logs.py --set heldout`).
- Traces: `~/.cache/jdogo-live-bench/lens-check/<folder>/`, which is `jdogo-trials-archive/traces/jdogo-live-bench/lens-check/`.
- Proxy changes: draft PR #36, commits 2e13aa2 to cd216fa, each with its CHANGELOG entry.

Not published. The site, the hub evidence and any release are separate decisions.
