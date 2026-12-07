# Agent tasks, run 6: plan and pass criteria (fixed before the paid run)

Written 2026-12-06, after runs 4 and 5 and the free mock run, before any paid model call of run 6. The results are
published whatever they show.

## Question

Same as run 4 (`PLAN.md`): when an agent solves tasks with MCP tools, which format of the tool results gives the same
answers for the least cost: JSON as the server sends it, minified JSON, TOON 4.4.0, or JDogo?

## Changes since run 4 (all arms alike)

1. The proxy's minimum block size is 2,000 characters (was 400); the minified-JSON and TOON arms use the same
   minimum. Smaller results pass as they came.
2. Clearer questions: the two "when was the account opened" tasks say "according to its opened_at field"; the sensor
   task asks for the timestamp (date and time); the six fetch tasks say "Use the fetch tool to get <url>".
3. Scoring: a UTC timestamp counts in any common spelling (2026-11-03 09:15:16 UTC = 2026-11-03T09:15:16Z).
4. Network errors (DNS, reset, timeout) are retried like HTTP errors.

Mock run after these changes: all 96 scripted runs solve; tool-output tokens direct 178,767, minjson 128,750
(-28.0%), toon 115,022 (-35.7%), proxy 90,387 (-49.4%); JDogo is smallest on all 18 tasks where the formats differ.

## Runs

24 tasks x 4 arms x 3 models (Claude Haiku 5.5, GPT-6 Luna, Qwen3.8 Flash, each pinned to one provider) x 5 repeats =
1,440 task runs. Temperature 0, at most 8 steps, the arm order rotates per task and repeat. Hard cap $2.10. If the cap
stops the run early, only complete pairs are compared.

## Pass criteria (unchanged from run 4; JDogo against each other arm, paired by model, task and repeat)

1. Accuracy (non-inferiority): the lower end of the 95% interval of the paired difference in tasks solved is -3
   points or better.
2. Cost: JDogo is called cheaper only when the whole 95% bootstrap interval of the billed-cost difference (2,000
   resamples, seed 1) is below zero.
3. Both reported for all 24 tasks and for the 16 large-result tasks of `PLAN.md`.
4. Also reported: tokens, cost per solved task, per model and per task, and every error.
