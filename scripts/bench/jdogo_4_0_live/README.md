# JDogo 4.0 adaptive MCP proxy: live agent benchmark

Coding agents (Codex, Claude Code, Antigravity) answer questions by calling MCP tools that return large tables.
Each arm serves the same tools differently, and every run records tokens, cost, tool calls and whether the final
answer is exactly right. This is the evidence behind the adaptive-mode results on
[jdogo.dev/docs/benchmarks](https://jdogo.dev/docs/benchmarks#mcp-proxy-adaptive-mode-in-agent-clis-december-2026).

## Final result: round 9 (2026-12-22)

20 held-out tasks x 4 arms x 3 repeats per model, 720 runs. Cost per correct answer, runs 2-3:

| Agent (model) | jdogo_4_0_rc (adaptive) | json_unified_delta (handles as JSON) | toon (whole table) | raw_json (whole table) |
|---|---|---|---|---|
| Codex (`gpt-6.1-terra`) | $0.0367, 38/40 | $0.0354, 38/40 | $0.0609, 40/40 | $0.0681, 38/40 |
| Claude Code (`claude-haiku-4-5`) | $0.0523, 37/40 | $0.0790, 32/40 | $0.3914, 17/40 | $0.5059, 15/40 |
| Antigravity (`gemini-4-hydrogen-medium`) | $0.2586, 38/40 | $0.2641, 38/40 | $0.6853, 39/40 | $0.9656, 37/40 |

Records, reports and notes: `results/rounds/round9-x3-{codex,haiku,gemini}/`.

## Files

| File | What it does |
|---|---|
| `run_live_benchmark.py` | Runs tasks x arms x repeats through a local CLI and writes `raw_runs.jsonl` (`run`, `report`, `estimate`, `mock`) |
| `workloads.py`, `heldout.py` | Development and held-out tasks, data and expected answers |
| `data_server.py` | The MCP server the agents call (deterministic data per task and step) |
| `arm_proxy.mjs`, `stack_daemon.mjs` | Put each arm's proxy in front of the data server and keep one stack alive per run |
| `report.py` | Builds `REPORT.md` from the run records |
| `vendor/jdogo-rc-*` | Source of each proxy build measured (`BUILD.txt` names the jdogo-js commit) |
| `results/rounds/` | One folder per round, each with a README, `REPORT.md` and the raw records |
| `results/prices.json` | List prices used to price Codex and Antigravity token counts |

## Running it

Needs the agent CLIs signed in locally (`codex`, `claude`, `agy`) and Node 20 to build the pinned proxy.

```bash
python3 run_live_benchmark.py estimate --set heldout --models codex --repeats 3
python3 run_live_benchmark.py run --set heldout --models codex --arms jdogo_4_0_rc,json_unified_delta,toon,raw_json \
  --repeats 3 --round my-round --budget-usd 20
python3 run_live_benchmark.py report --round my-round
```

Model keys: `codex`, `claude-haiku`, `gemini-hydrogen`. `RC_BUILD` selects the `vendor/` pin (round 9 used
`RC_BUILD=rc-6f2c65381dff`). The runner removes provider API keys from the CLI environment, so the CLIs
use their own sign-in. `--rotate-arms` changes the arm order per task and repeat, so prompt caching does not favour
the arm that runs after another.
