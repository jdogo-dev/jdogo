# Round 2b: first RC fix pin, partial (2026-12-08) — superseded by round2c

Pin rc-584923892b45 (jdogo-js f62c3eb). 3 RC arms on Codex; stopped after 50 runs when Codex hit its account usage limit.
36 valid runs in `raw_runs.jsonl`; the 14 runs that failed on the quota are in `excluded_runs.jsonl` with the reason.

Found here: a tied `top 5` returned only the 82 IPs tied at the cut-off, dropped the real top 3 and marked the result
verified "passed"; the model answered wrongly (sec_top_failed_ip). Fixed in be8f36a, then 67e0344; see `../round2c-rc-67e0344/`.
