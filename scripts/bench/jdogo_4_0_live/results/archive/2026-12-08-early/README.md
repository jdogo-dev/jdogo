# Early live agent benchmark, 2026-12-08 (frozen)

Kept as run for documentation. Nothing here is edited after the fact; later rounds go in their own folders.

- `REPORT.md`: the 120-run early comparison (4 models × 5 tasks × 6 arms, one run per cell), built by `report.py`
  from the runs in `raw_runs.jsonl` that match that scope.
- `REPORT-smoke.md`: the first smoke run (Claude Haiku and Codex, 5 arms, before GCF and before the RC was pinned).
- `raw_runs.jsonl`: every counted run, including Claude Sonnet and other tasks from the stopped full matrix.
- `superseded_rc_runs.jsonl`: 27 RC runs on the earlier RC build (seven `jdogo_*` tools), replaced by the pinned
  build `rc-63fc80503845`.
- `excluded_runs.jsonl`: one run lost to a harness fault, re-run.
- `adapter_checks.jsonl`: the first single runs that checked each CLI adapter.
- `logs/`: the runner's console logs. `run_dirs.tar.gz`: every run's CLI transcripts, MCP tool logs and proxy insights.
- The harness code and `package.json` (pinned TOON and GCF) as they were for these runs.

Headline (one run per cell; read REPORT.md's caveats): the pinned RC solved 20/20 at $0.146 per correct task;
fair JSON + query 16/20 at $0.186; JDogo 3.0 18/20 $0.387; GCF 19/20 $0.391; TOON 18/20 $0.405; raw JSON 16/20 $0.686.
All four fair-JSON failures were on `poll_changes`. 95% interval for 20/20: 83.2–100%; McNemar vs fair JSON 4–0,
p = 0.125 (not significant).

`external_review.md` is a review of these results the user received from ChatGPT; it drives the next round.
