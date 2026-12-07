# Agent tasks through local agent CLIs: plan (draft, before any run)

Same 24 tasks and the same 4 formats as run 6, run through the agent CLIs people use with MCP: Claude Code, Codex,
Antigravity (`agy`) and opencode. No API key is used: each CLI runs on its own account or plan.

## Formats

| Arm | What the CLI's MCP server is |
|---|---|
| `direct` | the real server |
| `minjson`, `toon` | the real server behind a format proxy built from `format_helper.mjs` (same detection, same 2,000-character minimum, rewrite only when fewer tokens, TOON decode check) |
| `proxy` | the real server behind `@jdogo/mcp-proxy` (readable, minimum 2,000 characters) |

## Models

All were checked on 2026-12-06 with the SQLite MCP question ("how many orders used a coupon?", answer 30).
`codecraft` and `codecraft-all` are not used.

| Tier | CLI | Model | Why | Check |
|---|---|---|---|---|
| A | Claude Code | `sonnet` | frontier model in its own harness; Sonnet spares the Max limits | 30 (Opus 4.8) |
| A | Codex | account default | frontier model in its own harness | 30 |
| A | Antigravity | `gemini-4-neon-medium` | Gemini in its own harness (Gemini CLI no longer signs in) | 30 |
| B | opencode | `opencode-go/gpt-6-luna` | OpenAI family, fast (3 s) | 30 |
| B | opencode | `opencode-go/claude-haiku-5-5` | Anthropic small model | 30 |
| B | opencode | `opencode-go/glm-5.4` | Zhipu | 30 |
| B | opencode | `opencode-go/kimi-k3.1-pro` | Moonshot | 30 |
| B | opencode | `opencode-go/qwen4-max` | Alibaba | 30 |
| B | opencode | `opencode-go/minimax-m4` | MiniMax | 30 |
| B | opencode | `opencode-go/grok-4.7` | xAI | 30 |
| C | opencode | `opencode/nemotron-3.5-super-vl-free` | NVIDIA, free | 30 |
| C | opencode | `opencode/hy4-flash-free` | Tencent, free | 30 |
| C | opencode | `opencode/mimo-v2.6-flash-free` | Xiaomi, free | 30 |
| C | opencode | `opencode/deepseek-v4.1-flash-free` | DeepSeek, free (the Go plan's DeepSeek is blocked in this region) | 30 |

Tier C models are small and the most likely to trip over a format, which is where the format improvements come from.

Not used: the Go plan's DeepSeek v4 Pro and v4.1 Flash and LongCat (hosted outside Europe and the US), the
`*-contributor` models (their providers train on request data), `tidepool-alpha-free` (unavailable),
`tinsel-alpha-free` (not available in this country), `subq-savant` (100-130 s per question), `gemini-4-argon` and
`hy4` (38-41 s), and duplicates of a family already in the list.

## Runs

24 tasks x 4 formats x 14 models x 2 repeats = 2,688 task runs (3 repeats for tier A if time allows). The arm order
rotates per task and repeat. Each CLI has its built-in file, shell and web tools off where it allows, and a run where
the agent reached the data another way than the MCP tool is dropped and counted.

| CLI | Headless call | MCP and permissions |
|---|---|---|
| Claude Code | `claude -p --output-format json --model sonnet` | `--mcp-config` + `--strict-mcp-config`, `--allowedTools mcp__<server>__*`, built-in tools disallowed |
| Codex | `codex exec --json -s read-only` | `-c mcp_servers.<name>...`, `approval_policy="never"`, `default_tools_approval_mode="approve"` |
| Antigravity | `agy -p --output-format stream-json --model ...` | global `~/.gemini/config/mcp_config.json` set for the run and emptied after; `--settings` allow rules `mcp(<server>/<tool>)` |
| opencode | `opencode run --format json -m ...` | `opencode.json` in the run folder, `"codemode": false` per server |

## Measures

Solved (strict and by value, same scorer as run 6), input tokens as each CLI reports them (with cache reads apart),
tool-output tokens, steps and time. There is no per-call bill, so cost is compared in tokens. Pass criteria as in
`PLAN-run6.md`, per tier and overall.

## Asking the model why it failed

For every failed run, in every format (so JDogo's failures can be compared with the others'), the same conversation
is resumed in the same CLI (`opencode run -s`, `claude -p -r`, `codex exec resume`, `agy --conversation`) with one
fixed question:

> Your final answer was "<answer>". The correct answer is "<expected>". Look again at the tool results you received
> in this conversation. 1) Quote the exact line that holds the correct answer, or say that you cannot find it.
> 2) Say what made you miss it: how the data was written, its length, the question, or something else. 3) If the data
> format made it harder, name the exact part and suggest one change to the format that would have helped.

The replies are stored with the run. Each is checked against the transcript (a model's explanation of its own
mistake is not always right: a claim like "the row was missing" is checked against the tool result), then grouped
into causes. Every cause that points at JDogo, with its count and examples, goes into `ENHANCEMENTS.md` as a
proposed change to the format, the instruction line or the proxy.

## Change after the start (2026-12-06)

Tiers B and C (opencode) were dropped: the opencode Go plan stops after about 100 task runs per 5 hours and the free
models after a few dozen, so they could not finish. The run is tier A only: Claude Code (Sonnet), Codex and
Antigravity (Gemini 4 Neon), 24 tasks x 4 formats x 2 repeats = 576 task runs. The opencode runs finished before the
stop are kept apart in `runs-cli-opencode/` and are not part of the analysis.

Harness fixes made during the run, before any result was kept: opencode got an allowlist (only the data server's
tools; a deny list missed its other built-ins); the filesystem server is installed once and mounted, not started
with npx in the container (a CLI could start before it was ready); a run where no call reached the server is run
once more; a call refused by the CLI's permissions is not counted as a bypass.
