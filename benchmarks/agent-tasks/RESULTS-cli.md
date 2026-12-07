# Agent tasks through local agent CLIs: results (2026-12-06/07)

Plan: `PLAN-cli.md` (tier A only; the change from the plan is recorded there). Raw records: `runs-cli/*.jsonl`;
tables: `runs-cli/analysis.md` (`python3 analyze_cli.py runs-cli`). No API key and no per-call spending: each CLI ran
on its own subscription.

## Setup

- **Models:** Claude Code (Sonnet), Codex (account default) and Antigravity (Gemini 4 Neon), each in its own harness.
- **Tasks:** the 24 tasks of run 6, in 4 formats, with 2 repeats: 576 task runs.
- **Format of each tool result:**
  - JSON: as the server sent it;
  - minified JSON and TOON 4.4.0: through a format proxy with the same detection and minimum size;
  - JDogo: through `@jdogo/mcp-proxy`.
- **Tools:** each CLI could use only the data server's tools.
- **Excluded runs:** a run where the data reached the model another way, or that ended in an error, would be left
  out. None were.
- **Scoring:** answers were regraded with the current scorer, which also accepts a date written out in words
  ("September 13, 2026 at 08:00 UTC"). 3 answers changed from wrong to right; all three were right in substance.

## Results

| Format | Solved | Input tokens | Tool-output tokens |
|---|---|---|---|
| JSON | 143/144 | 12,494,877 | 762,676 |
| minified JSON | 142/144 | 12,147,560 | 563,776 |
| TOON | 142/144 | 11,710,977 | 547,476 |
| **JDogo** | **144/144** | **11,498,722** | **425,873** |

Paired by model, task and repeat (144 pairs each):

| JDogo against | Accuracy, points (95% CI) | McNemar p | Input tokens (95% CI) | Tool-output tokens |
|---|---|---|---|---|
| JSON | +0.7 (-0.7 to +2.1) | 1.0 | **-8.0% (-12.4 to -3.3)** | -44.2% |
| minified JSON | +1.4 (-0.5 to +3.3) | 0.5 | **-5.3% (-10.0 to -0.7)** | -24.5% |
| TOON | +1.4 (-0.5 to +3.3) | 0.5 | -1.8% (-6.0 to +2.8) | -22.2% |

The 62 pairs where the result was large enough for every format to be applied are the runs where the format can
matter. All four formats solved all 62:

| JDogo against | Input tokens (95% CI) | Tool-output tokens |
|---|---|---|
| JSON | **-14.5% (-20.4 to -8.8)** | -48.9% |
| minified JSON | **-10.7% (-15.8 to -5.6)** | -25.5% |
| TOON | -7.9% (-14.7 to +0.3) | -25.3% |

Per model, JDogo had the fewest tool-output tokens for all three. Input tokens varied by model:

- **Antigravity:** JDogo had the fewest (-19% against JSON).
- **Claude:** JDogo had fewer than JSON (-7%) and slightly more than TOON (+1%).
- **Codex:** JDogo had the most of the four (+1.8% against JSON). Codex's input varies with how many steps it
  takes, and its tool output was still 45% smaller.

## Against the pre-registered criteria (`PLAN-run6.md`)

- **Accuracy:** the lower bound must be at least -3 points. It passes against all three formats (lowest bound
  -0.7).
- **Cost:** "cheaper" counts only when the whole interval is below 0.
  - Cheaper than JSON and than minified JSON, both overall and where the formats applied.
  - Against TOON, not shown: overall the interval straddles 0. Where the formats applied it is -7.9%, with an upper
    bound of +0.3.

## How to read it

- **Accuracy.** JDogo lost no task, but its edge is not real evidence: every failure in the other formats was the
  same plain-text file listing. That listing was never converted (240 tokens), so all four formats sent identical
  text, and Claude miscounted it in 5 of 6 runs. What the run shows is that JDogo costs no accuracy in these
  harnesses.
- **Cost.** The input tokens are diluted by each CLI's own system prompt: about 50,000-90,000 tokens per call,
  mostly cached. The tool data is about 5% of the input. That is why a 44% smaller tool output becomes an 8% smaller
  input. Where results are large, the difference roughly doubles.
- **Where JDogo should beat TOON clearly:** nested and sparse data (34-47% smaller in `SAVINGS.md`), several large
  results in one task, and long sessions. These are the next run (use-case scenarios).

## Failures and what the models said

Every failed run was resumed in the same session, and the model was asked why it missed (`analyze_cli.py --debriefs`).
Each answer was checked against the tool result.

| Task | Format | Runs | What happened | Model's account | Checked |
|---|---|---|---|---|---|
| `fs_test_files` | JSON, minified JSON, TOON | 5 (Claude) | Counted 28 of 29 `[FILE]` lines | 2 said "I miscounted"; 3 said the listing must have been truncated | The listing had all 29 lines: a counting error. The truncation claims were wrong. |
| `fetch_profile_login` | TOON, JDogo | 2 (Codex) | Wrote the timestamp as "September 13, 2026 at 08:00 UTC" | "Reformatted the timestamp; the format did not cause it" | Right in substance; fixed in the scorer, now solved |

No failure came from reading JDogo, or any other format, wrongly.
