# Reproduce the figures

Every published JDogo figure comes from a record in this repository: call logs, raw runs and seeded generators. One
command rebuilds them and compares the result with the committed files. It needs no API key and calls no model.

```bash
git clone https://github.com/jdogo-dev/jdogo && cd jdogo
scripts/reproduce.sh            # needs git, python3 with venv, node 18+ and npm
scripts/reproduce.sh --docker   # or only Docker: the same in a clean node:22-bookworm container
```

It clones the repository again into a temporary folder, so your checkout is not touched. About a minute, plus three
for step 4. It exits with 0 only if every check passes.

| Step | What is rebuilt | Compared with |
|---|---|---|
| 1 | Timestamps and nulls: tokens (o200k, cl100k), raw and gzipped bytes and round trips of JDogo, JSON and TOON 4.4.0 on six seeded datasets, written by today's Python and TypeScript SDKs | `benchmarks/results/3.0.1/time-nulls/results.json` |
| 2 | Model benchmark, December 2026: every prompt, rebuilt on jdogo 2.4.0 (the SDK of that run), and the website file from the call logs | the SHA-256 of every prompt in `cases/prompts.jsonl`; `results/site/models-2026-12.json` and its copy in `benchmarks/evidence/`, byte for byte |
| 3 | Agent and lens rounds: every `REPORT.txt`, from its `raw_runs.jsonl` and `no_tool_attempts.jsonl` | the committed `REPORT.txt` |
| 4 | The headline: the 200 built-in cases encoded in every format by a JDogo playground; prints the totals of the 60 production payloads | `benchmarks/results/3.0.1/evidence/evidence.json`, the file the website renders |

Step 4 asks `https://api.jdogo.dev` by default. To use your own playground instead:

```bash
docker run -d -p 8080:8080 ghcr.io/jdogo-dev/jdogo-studio:3.1.1
scripts/reproduce.sh --playground http://localhost:8080
```

`--offline` skips step 4.

## What it does not check

- **Timings.** They depend on the machine; the speed figures say which machine they were measured on.
- **Model answers.** Running models again costs money and models change. The call logs are the record; step 2
  re-scores them with the published scorers. To run a model benchmark again, see the README of its folder
  (`benchmarks/2026-12/`, `scripts/bench/jdogo_4_0_live/`); each needs its own key or local CLI and a spend cap.
- **Prompt lengths in step 1** are printed, not checked: 3.1 made one instruction 10 tokens longer than in 3.0.1.
