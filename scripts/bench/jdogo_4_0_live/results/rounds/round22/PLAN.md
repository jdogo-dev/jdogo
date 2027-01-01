# Round 22: the 4.6 lens joins against each model's own shell, on reconciliation questions (PLAN, needs approval)

Written 2026-12-31. Nothing in this plan has been run. Paid steps start only after approval.

## 1. The question

Can a model reconcile three exports (customers, invoices, payments) more cheaply through the lens's joins than
with its own shell (Python and pandas allowed), and without getting more answers wrong? This is §9 of
DESIGN_4_5_MULTIFILE_LENS.md and gate 8 of §10 for the 4.6 release.

## 2. Setup

- **Build:** the head of draft PR #39 (76ef7bd), copied from a clean clone into `vendor/jdogo-v46-76ef7bd`, frozen
  for the scored runs.
- **Harness:** `lens_check.py` with a new `TASKSET=recon`, as in round 21. Claude Code runs with
  `MCP_CONNECTION_NONBLOCKING=false`. agy's `mcp_config.json` stays empty between runs. Local CLIs only.
- **Models:** Claude Haiku 4.5 and Claude Sonnet 5 through Claude Code, and Gemini through agy, the same as round 21.
  Codex stays out: it hit its usage limit in round 21, and you asked to leave it out.
- **Arms:**
  - `shell`: the CLI's own tools. Claude Code gets Read, Grep, Glob and the read-and-compute Bash list, Python and
    pandas included. agy gets its own shell.
  - `lens`: the lens on the data folder, with no shell.
  - Design §9 also named a raw JSON arm. I propose to drop it. Pasting about 60k rows into the prompt costs far more
    than either other arm, and it shows nothing about 4.6. It can come back as a one-question probe if you want it.

### Data (new, generated and frozen before any paid run)

`make_recon_data.py` with a fixed seed writes `lens_recon/`:

| File | Rows | Traps planted (counts fixed by the seed) |
|---|---:|---|
| `customers.csv` | ~2,000 | a few duplicated customer ids, regions, tiers |
| `invoices/2026-*.csv` (12 monthly files) | ~20,000 | cents amounts, some invoices whose customer is missing |
| `payments.jsonl` | ~24,000 | partial and split payments, overpayments, payments with no invoice (orphans) |

The files are big enough that reading them whole is costly, and small enough that pandas handles them in a second.

### Questions: two sets of 8, written before any run

- **Dev set (8):** used for the pilot and for any fix the pilot shows is needed.
- **Test set (8):** a matching twin on a second seed. It is used once, on the frozen build, and the build is not
  changed after it runs. Round 21's held-out set was tuned on, which is why this rule is new.

Each set covers the same eight kinds of question:

1. total invoiced per region (inner join, exact cents)
2. outstanding balance of the top 5 customers (invoices minus payments, the fan-out trap)
3. how many invoices have no customer (`unmatched`)
4. which payments have no invoice, and their total (orphans)
5. which customer ids are duplicated (`duplicates`)
6. overpaid invoices: how many, and by how much in total
7. payments per month for one tier (join plus month bucket)
8. the region with the most unpaid invoices among enterprise customers (join, filter, group by)

The expected answers come from DuckDB, not from the lens. The DuckDB harness is the same as the CI oracle's. The
scorer gets two new answer types: money to the cent, and lists of ids in any order.

## 3. Steps

| Step | What | Cost |
|---|---|---|
| 0 | Data generator, both question sets, DuckDB answers, scorer types, `TASKSET=recon` in the harness | free |
| 1 | Offline checks: every question answered by a scripted lens query (no model), then a `mock` run of the harness | free |
| 2 | Paid pilot: dev set, 1 repeat, both arms, all three models (48 runs) | about $5 |
| 3 | If the pilot shows a lens problem: fix it on the PR, re-run the offline checks, then re-pin the build. No paid re-pilot unless you approve one | free |
| 4 | Scored run: test set, 3 repeats, both arms, all three models (144 runs) | about $15 |
| 5 | Write-up in `results/rounds/round22/`, traces archived in jdogo-trials-archive with an INDEX.md entry | free |

I stop after step 2 and report before step 4.

## 4. Budget (requested)

Estimated from round 21's cost per run, raised 1.5× for the shell and 1.3× for the lens, because joins take more
work than single-table questions:

| Model | shell per run | lens per run | Pilot (8 × 2 arms) | Scored (24 × 2 arms) |
|---|---:|---:|---:|---:|
| Haiku | $0.08 | $0.03 | $0.93 | $2.78 |
| Sonnet | $0.27 | $0.12 | $3.15 | $9.46 |
| Gemini | $0.06 | $0.05 | $0.90 | $2.69 |
| **Total** | | | **~$5** | **~$15** |

**Cap requested: $25**, enforced by `--budget-usd` on each run: about $5 for the pilot, $15 for the scored run and
$5 of margin for retries. Any run past the cap needs a new OK.

## 5. What counts as a result (fixed before running)

| Criterion | Pass, on each model, on the test set |
|---|---|
| Accuracy | lens correct ≥ shell correct; **0** wrong answers marked `passed` |
| Fan-out | a fanned-out total is never marked `passed` |
| Data problems | when a question touches orphans or duplicates, the lens answer reports them |
| Cost | lens cost per correct answer ≤ shell (design §9) |
| Calls | lens ≤ 2.5 calls per question on average |

Each criterion is reported as measured, failures included. If a criterion fails, 4.6 is not released on that
basis. What happens next is your decision.

## 6. Not in this round

Codex, the raw JSON arm, files over 1M rows, and publishing any result (that needs its own OK).

## 7. Approval asked

1. The plan as written, including dropping Codex and the raw JSON arm.
2. Steps 0 and 1 now (free).
3. A $25 cap for steps 2 and 4, with a stop to report after step 2.
