# Round 19: a week of logs, `lens` 4.3.1 vs Codex's own shell (2026-12-25)

The 4.4 multi-file / time-window question, measured before building anything. Data: `lens_logs/app/`, seven daily
JSONL files (22,533 requests, 3.3 MB), written by `make_lens_logs.py` (seed 4401, held out); questions and answers in
`logs_tasks.json` (`TASKSET=logs`). Codex `gpt-6.1-terra`, codex-cli 0.160, 3 repeats, list prices, build
`vendor/jdogo-v431-119288f`. Total $0.52.

| Arm | Correct | Cost per correct answer, retries included | Tool output per run | Calls per run |
|---|---:|---:|---:|---:|
| shell | 24/24 | **$0.0066** | 441 | 3.3 |
| lens | 24/24 | $0.0154 (+133%) | 19,979 | 15.8 |

`lens` loses on every question. With one handle per file, a week-wide question means opening and querying each day
(4.5 files and about 10 `jdogo_ctx` calls per question), while Codex answers with one `jq`/`awk` line over `app/*.jsonl`.
There is no way to group by hour: for `logs_peak_hour` the agent grouped by the full timestamp (10,898 tokens), then
used lookups and a 107,573-token snapshot.

Against the 4.4 stop rule ("agents open files one by one and add up results themselves"): met. Multi-file handles and
time functions (`hour(ts)`, `day(ts)`) are what `lens` lacks here. Codex's shell is so cheap on these files ($0.0066)
that a two-call `lens` answer (round 20: $0.0076 per question) would at best tie it on Codex; the gain would be
against agents whose own tools are expensive (Claude Code: $0.0809 per answer in round 18).
