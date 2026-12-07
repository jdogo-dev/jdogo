# Agent tasks, run 6: JSON vs minified JSON vs TOON vs JDogo, with every fix

Run 2026-12-06 under `PLAN-run6.md`, fixed before the run. 1,440 task runs (24 tasks x 4 formats x 3 models x 5
repeats), billed $1.63, no errors. Full tables: `runs-6/analysis.md` and `runs-6/analysis-big.md`.

## Results

| Format | Solved | Tool-output tokens | Billed | Cost per solved task |
|---|---|---|---|---|
| JSON as sent | 356/360 | 1,739,171 | $0.437 | $0.00123 |
| Minified JSON | 353/360 | 1,357,343 | $0.396 | $0.00112 |
| TOON 4.4.0 | 353/360 | 1,387,459 | $0.403 | $0.00114 |
| JDogo | 348/360 | **1,229,323** | $0.400 | $0.00115 |

## Pass criteria (JDogo against each format, paired by model, task and repeat)

| Against | Accuracy, points (95% CI) | Criterion 1 (>= -3) | Billed (95% CI) | Criterion 2 |
|---|---|---|---|---|
| JSON | -2.2 (-4.2 to -0.2) | fail | **-8.4% (-15.3 to -1.3)** | **cheaper** |
| Minified JSON | -1.4 (-3.5 to +0.7) | fail (narrowly) | +1.1% (-5.9 to +8.2) | no difference |
| TOON | -1.4 (-3.6 to +0.9) | fail (narrowly) | -0.6% (-7.1 to +5.8) | no difference |

Large-result subgroup (16 tasks): against JSON -9.1% billed (-16.9 to -0.9, cheaper) and -3.3 points (-6.4 to -0.3);
against TOON -0.8% billed and -2.1 points (-5.4 to +1.3), neither significant.

## Per model

- Claude Haiku 5.5 and GPT-6 Luna: every format solves 118-120 of 120; JDogo is the cheapest format for Claude Haiku.
- Qwen3.8 Flash: JDogo 110/120, against 114-116 for the others. In 4 of its 10 failures nothing was rewritten, so Qwen
  read the same text as with JSON; those differences are model noise.

## Verdict

JDogo gives the smallest tool output of the four formats (29% less than JSON, 11% less than TOON, 9% less than
minified JSON) and cuts the billed cost against JSON significantly (-8.4%). Against TOON and minified JSON the billed
cost is the same within noise: the smaller output does not show in the bill, where prompt caching and the number of
steps weigh as much. Accuracy is 1.4 to 2.2 points lower; the differences against TOON and minified JSON are not
significant, but the pre-registered non-inferiority bar of -3 points is missed narrowly against all three formats.
The run-4 failure (whole-table queries after schemas written as JDogo) did not recur.
