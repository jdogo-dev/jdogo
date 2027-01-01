# Round 22: joins and reconciliation (lens vs shell)

**Outcome.** On the first test set (build 2969d7c) the lens met accuracy and safety on all three models and cost less
per correct answer on Haiku (-30%) and Sonnet (-40%), but not on Gemini (+14%), and missed the 2.5-calls bar. After
three rounds of fixes found on test sets 1-3 (ad89eb7, ce9dbf7), a fourth, unseen test set met every criterion on all
three models: lens vs shell -64% Haiku, -53% Sonnet, -6% Gemini per correct answer, 1.2-2.2 lens calls per question.
See the last section. One set of 8 questions, 3 repeats.

Plan: [PLAN.md](PLAN.md), written and approved before the pilot. Build: jdogo-mcp-proxy `2969d7c` (feat/lens-join, PR #39),
pinned as `vendor/jdogo-v46-2969d7c`. Data: `make_recon_data.py`; expected answers recomputed by DuckDB
(`recon_answers.py`, 8/8 agree on both sets). Local CLIs only: Claude Code (Haiku, Sonnet), agy (Gemini).

## Scored test set (seed 2242, 8 questions x 3 repeats, run once, no tuning after)

| Model | Lens correct | Shell correct | Lens $/correct | Shell $/correct | Lens vs shell | Lens calls/q | Shell calls/q |
|---|---|---|---:|---:|---:|---:|---:|
| Haiku  | 23/24 | 22/24 | $0.0727 | $0.1035 | -30% | 4.7 (median 3) | 10.0 |
| Gemini | 24/24 | 24/24 | $0.0603 | $0.0528 | +14% | 4.6 (median 4) | 4.6 |
| Sonnet | 24/24 | 24/24 | $0.1851 | $0.3081 | -40% | 3.1 (median 2) | 10.4 |

Lens calls are corrected (2026-12-31): `arm_proxy.mjs` logged one entry per text block, and a lens answer to a
handle query has two (JSON and a one-line answer), so raw_runs.jsonl counts those calls twice (6.8 / 6.2 / 3.8).
Recounted as one per tools/call from tool_log.jsonl; cost and correctness are unaffected. Fixed in arm_proxy.mjs.

## Pass criteria (plan section 5)

| Criterion | Haiku | Gemini | Sonnet |
|---|---|---|---|
| lens correct >= shell correct | pass | pass | pass |
| 0 wrong lens answers marked `passed` | pass (the one miss was `not checked: group-by`) | pass | pass |
| fanned-out total never `passed` | pass | pass | pass |
| orphans and duplicates reported | pass | pass | pass |
| lens $/correct <= shell | pass | **fail** (+14%) | pass |
| lens <= 2.5 calls per question | **fail** | **fail** | **fail** |

Fan-out notes appeared on 13 lens calls, all counts over `... left join payments ... where payments.x is missing`
(rows without a payment cannot repeat, so `passed` there is right) and one Sonnet group-by (`not checked`).
No sum over a repeated table was marked `passed`.

## Misses
- Haiku lens, top outstanding r1: 4 of 5 right (5th CUS-01758 instead of CUS-01051); built balances from two
  separate group-bys and subtracted them itself; verdict `not checked: group-by`.
- Haiku shell, top outstanding r3: 4 of 5 (CUS-00620). Haiku shell, tier paid in month r2: 570400.02.
- Haiku lens, orphan payments r3: right answer after 46 calls ($0.31; 81 log entries), repeating counts on single invoice ids.

## Spend
Pilot (dev, 76ef7bd) $5.94; lens re-pilot (dev, 2969d7c) $2.95; test set $18.50 (Haiku $3.95, Gemini $2.72,
Sonnet $11.84). Total $27.39 of the $30 cap, plus one Haiku run lost when the first session ended (cost not recorded).

## Notes
- Scorer fix after the pilot: money answers accept a leading exact amount followed by words/brackets; hedges rejected.
- The plan's "pandas allowed" was wrong: python3 had only the stdlib in the shell arm.
- Test set seed: 2202 and 2222 failed the fan-out trap check before any run; 2242 used.
- Traces: `jdogo-trials-archive/traces/jdogo-live-bench/lens-check/round22*`.

## Gemini follow-up (2026-12-31 to 2027-01-01)
- b4f147a (duplicate keys `matched`, `Dates:` on the card), test set 2 (seed 2303), Gemini only, stopped by the user
  after 28 of 48 runs ($1.26 + the run in flight): 28/28 correct, lens $/correct about +28% vs shell.
- Cause, from the traces: output tokens (lens 3.0k vs shell 2.0k per run) and four lens answers:
  a `top 20` tie answer naming 200 groups (4,400 tokens, duplicate customers question); overpayment totals
  `not checked` (where compares two columns), so Gemini summed each side again; `having count > 1`, a bare
  `count` on several tables and a grouped `count distinct` were errors.
- Fixed in ad89eb7 (pushed to draft PR #39). Test set 2 was read to find these, so it is tuning data now;
  test set 3 (seed 2424, EU-CENTRAL / 2026-11 / enterprise, DuckDB 8/8) is ready, with vendor/jdogo-v46-ad89eb7.
- Test set 3 (seed 2424), ad89eb7, Gemini, 3 repeats, full run: lens 24/24, shell 24/24; $/correct lens $0.0540 vs
  shell $0.0450 (+20%); calls/q lens 4.3 vs shell 4.2 (one entry per call now). By repeat: +3%, +13%, +50%.
  Tool output is now about even (lens 1,652 vs shell 1,514 tokens per run); the gap is Gemini's output
  (lens 3,096 vs shell 2,070 tokens per run), not the lens's answers. Spend $2.38.
- After test set 3 (2027-01-01): agy transcripts show Gemini thinks 2.5x as long with the lens (1,237 vs 472
  thinking tokens/run) after reading the server instructions and lens_open's schema (agy saves them as files;
  5,400 characters, twelve monthly files listed one by one). ce9dbf7: files grouped as patterns, join grammar in
  the instructions (neutral names), `passed` needs no second query. Test set 4 (seed 2525, LATAM / 2026-07 / pro,
  DuckDB 8/8) and vendor/jdogo-v46-ce9dbf7 ready.
- Thinking counted once (see the last section): +5% (set 1), +16% (set 2), +8% (set 3).
- Test set 4 (seed 2525), ce9dbf7, Gemini, 3 repeats: lens 24/24, shell 24/24; $/correct lens $0.0412 vs shell
  $0.0437 (-6% as recorded; -16% with thinking counted once); calls/q lens 1.9 vs shell 4.2 (5 of 8 questions in
  one call); thinking/run 1,026 vs 523. By repeat: +1%, -4%, -13%. Spend $2.04. Still before the first call:
  one denied `ls` and the two agy schema reads.

## Confirmation on all three models: test set 4, ce9dbf7 (2027-01-01)

| Model | Lens correct | Shell correct | Lens $/correct | Shell $/correct | Lens vs shell | Lens calls/q | Shell calls/q |
|---|---|---|---:|---:|---:|---:|---:|
| Haiku  | 24/24 | 22/24 | $0.0462 | $0.1283 | -64% | 2.2 | 12.6 |
| Gemini | 24/24 | 24/24 | $0.0412 | $0.0437 | -6% (-16% thinking once) | 1.9 | 4.2 |
| Sonnet | 24/24 | 24/24 | $0.1064 | $0.2274 | -53% | 1.2 | 6.8 |

Round 22 on the test set (2969d7c, lens calls corrected): Haiku -30% at 4.7 calls, Gemini +14% at 4.6, Sonnet -40%
at 3.1. Every plan criterion holds on all three models (lens >= shell correct, 0 wrong `passed`, no fanned-out sum
`passed`, orphans and duplicates found, lens $/correct <= shell, lens <= 2.5 calls per question). Shell misses: Haiku
invoices with no customer r3 (10, not 23) and tier paid in month r3. Spend: Haiku $3.93, Sonnet $8.01.
Caveat: the fixes after round 22 were found by reading test sets 1-3; test set 4 was unseen by every model and
the build was frozen before it ran, but this is one set of 8 questions, 3 repeats.

## Gemini costs: thinking counted twice (found 2027-01-01)

agy's `output_tokens` already includes `thinking_tokens`: in a probe with no tools, "OK" was 29 output tokens of which
27 thinking, and a counted answer 2,052 of which 2,049 (`total_tokens` = input + output). The harness added
`thinking_tokens` to `output_tokens` from rounds 2-9 on, so every recorded agy cost holds its thinking twice, in both
arms. Claude costs are not affected. `raw_runs.jsonl` is left as recorded; `../../restate_agy_thinking.py` subtracts
each run's thinking once, from its trace, and the harness counts it once from now on (`lens_check.py`,
`run_live_benchmark.py`). Gemini, lens vs shell per correct answer:

| Set | Recorded | Thinking counted once |
|---|---:|---:|
| Round 21, round 19 log week | -4% | -9% |
| Round 21, held-out week | -10% | -17% |
| Round 22, test set 1 (2969d7c) | +14% | +5% |
| Round 22, test set 2 (b4f147a, stopped) | +27% | +16% |
| Round 22, test set 3 (ad89eb7) | +20% | +8% |
| Round 22, test set 4 (ce9dbf7, unseen) | -6% | -16% |

The lens arm thinks more than the shell arm, so counting thinking once favours the lens everywhere, but no
verdict changes: sets 1-3 stay dearer with the lens, set 4 and round 21 cheaper. Gemini results of rounds 2-9
have the same double count and are not restated here.
