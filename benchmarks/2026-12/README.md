# Model benchmark, December 2026

The evidence behind the December 2026 figures on [jdogo.dev/benchmarks](https://jdogo.dev/benchmarks) and in release 2.4.0:
5 current models answered 1,009 questions each, and 6 models answered a held-out set, through OpenRouter.

- **[REPORT.md](REPORT.md):** results and what they mean. The final table is at the top.
- **[STATUS.md](STATUS.md):** every step, decision and dollar, in order, including the runs that were stopped and why.
- **[PLAN_V2.md](PLAN_V2.md):** what the run tests and the rules fixed before it. **[GAPS_AND_ENHANCEMENTS.md](GAPS_AND_ENHANCEMENTS.md):** everything the benchmark found, and what happened to it.

## What is here

| Folder | Contents |
|---|---|
| `scripts/` | Build the cases (`build_cases.py`, `build_power.py`), run them (`run.py`), score and summarize (`summarize.py`, `holdout_*.py`, `power_report.py`, `model_report.py`), export the site file (`export_site.py`) |
| `config/models.json` | Models, providers and budgets; left-out models carry `exclude: true` and the reason |
| `cases*/` | Every case and the SHA-256 of every prompt: the main set, the held-out set, the row-numbering test, and the run 2 variants |
| `datasets/` | The data each question is asked about |
| `runs*/` | Every API call: prompt hash, parameters, answer, score, tokens and billed cost (gzipped JSON lines) |
| `results/` | `summary.json`, `SUMMARY.md`, and `site/models-2026-12.json`, the file the website renders (also in `../evidence/`) |
| `offline/` | Token and size measurements that need no API |

No API key is recorded anywhere. Prompts are not kept (30 MB): `build_cases.py` rebuilds them byte for byte, and `results/prompt_kinds.json` records which JDogo prompts had numbered rows.

## Rebuild the site figures

```bash
python3 scripts/unpack.py          # gunzip the run logs and source items
python3 scripts/export_site.py     # writes results/site/models-2026-12.json from the logs
```

Use the Python SDK of this run, jdogo 2.4.0 (3.0 renamed the functions these scripts call): `pip install --target /tmp/jdogo240 jdogo==2.4.0`, then `JDOGO_PY=/tmp/jdogo240`. The output matches the committed file byte for byte, and `build_cases.py` (with `TOON_MODULE` pointing at `@toon-format/toon` 4.4.0) rebuilds every prompt with its recorded SHA-256. [`../REPRODUCE.md`](../REPRODUCE.md) does all of this in one command.
Running models again needs an OpenRouter key in `OPENROUTER_API_KEY` (never in a file) and a spend cap: `python3 scripts/run.py --cap <usd>`.
