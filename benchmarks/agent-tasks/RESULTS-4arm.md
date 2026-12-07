# Agent tasks, run 4: JSON vs minified JSON vs TOON vs JDogo

Run 2026-12-06 under the criteria fixed beforehand in `PLAN.md`. 864 task runs (24 tasks x 4 arms x 3 models x 3
repeats), billed $1.05, one network error (DNS, JDogo arm). Full tables: `runs-4arm/analysis.md`.

## Size (deterministic mock run, no model)

| Format | Tool-output tokens | vs JSON |
|---|---|---|
| JSON as sent | 178,767 | |
| Minified JSON | 128,312 | -28.2% |
| TOON 4.4.0 | 114,435 | -36.0% |
| **JDogo** | **89,850** | **-49.7%** |

JDogo is smallest on 20 of the 21 tasks where any format applied. In the paid run, where the models choose their own
tool calls, JDogo also had the least tool output: 776k tokens against 807k (TOON), 833k (minified) and 1,055k (JSON).

## Paid run: solved tasks and billed cost

| Arm | Solved (strict) | Billed | Cost per solved task |
|---|---|---|---|
| JSON as sent | 211/216 | $0.280 | $0.00133 |
| Minified JSON | 203/216 | $0.260 | $0.00128 |
| TOON | 210/216 | $0.249 | $0.00119 |
| JDogo | 203/216 | $0.259 | $0.00128 |

## Pass criteria (JDogo against each arm, paired)

| Against | Accuracy, points (95% CI) | Criterion 1 (>= -3) | Billed (95% CI) | Criterion 2 |
|---|---|---|---|---|
| JSON | -3.7 (-6.8 to -0.6) | fail | -7.4% (-14.9 to +1.5) | no significant difference |
| Minified JSON | +0.0 (-3.6 to +3.6) | fail (narrowly) | -0.3% (-9.5 to +9.9) | no significant difference |
| TOON | -3.2 (-6.5 to +0.0) | fail | +4.1% (-4.9 to +14.4) | no significant difference |

Large-result subgroup (16 tasks): against JSON, JDogo is **13.4% cheaper (95% CI -21.0 to -4.4, significant)**, but
accuracy is -4.9 points (-9.3 to -0.4). Against TOON: -1.5% cost (not significant), -4.2 points.

## Why JDogo lost accuracy

- Most of the gap is one model. Qwen3.8 Flash solved 65/72 with JDogo against 69-70 with the others. On the SQLite
  tasks it ran an unfiltered `SELECT * FROM <table>` in 8 of 24 JDogo runs and in 0 of 72 runs with the other
  formats, after reading `describe_table` output written as JDogo's CSV table. It then spent its 8 steps (6 step-limit
  failures against 2-3 for the others) and up to 6x the prompt tokens. Claude Haiku and GPT-6 never did this.
- The rest are failures every format shares: a task with conflicting data (fetch_audit_opened), answers in the wrong
  form, GPT-6 Luna refusing to call the fetch tool, and the one DNS error.
- Exploratory, not pre-registered: without Qwen, JDogo against JSON is -2.8 points (-6.1 to +0.5) and **-15.7% billed
  (-21.9 to -9.2, significant)**; against TOON -1.4 points and -5.3% billed (not significant).

## Verdict

JDogo gives the smallest tool output of the four formats, and on large results it cuts billed cost against JSON
significantly. This run does not show that it is better than TOON or minified JSON: the cost differences are within
noise, and the pre-registered accuracy criterion fails against JSON and TOON, mostly through one model's behaviour on
SQLite. Runs 2 and 3 (same verbatim format, 12 tasks) had JDogo even with JSON on accuracy (209 vs 208 of 216).

## Fix under test (after run 4)

Every block Qwen misread was small: table schemas and short query results, all under 1,450 characters. Over the
run-4 tool outputs, blocks under 1,000 JSON tokens carry 3.7% of the proxy's savings; blocks of 3,800 characters and
more carry 96%. The proxy's default `minChars` is raised from 400 to 2,000 (TypeScript and Java proxies, spec 2.4
rule 3.1), and the minified-JSON and TOON arms use the same minimum. Mock run after the change: JDogo -49.4%, TOON
-35.7%, minified JSON -28.0% (before: -49.7%, -36.0%, -28.2%). Run 5 reruns the 8 SQLite tasks on all three models to
check the change; it is a targeted check, not a replacement for the pre-registered comparison above.

## Run 5: the SQLite tasks with the fix

288 task runs (8 SQLite tasks x 4 arms x 3 models x 3 repeats), billed $0.17, no errors. Full tables:
`runs-sqlite2000/analysis.md`.

| Qwen3.8 Flash, SQLite tasks | Run 4: JDogo | Run 5: JDogo | Run 5: JSON / minified / TOON |
|---|---|---|---|
| Solved | 17/24 | 22/24 | 21 / 24 / 21 |
| Whole-table `SELECT *` | 8 | 0 | 0 / 0 / 0 |
| Hit the 8-step limit | 7 | 2 | 3 / 0 / 3 |
| Prompt tokens | 535,411 | 224,127 | 178,267 / 237,726 / 207,498 |

All models, SQLite tasks: JDogo 69/72, JSON 69, minified JSON 71, TOON 69. Paired against JSON: +0.0 points
(-3.8 to +3.8), billed +10.6% (-2.7 to +27.8, not significant). Against TOON: +0.0 points, +0.9% billed. The SQLite
results are mostly small, so after the fix the proxy rarely rewrites them; the large-result savings are unchanged
(mock run above).
