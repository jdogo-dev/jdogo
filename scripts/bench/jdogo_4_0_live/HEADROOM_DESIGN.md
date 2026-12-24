# Headroom as a benchmark arm: integration design (draft, 2026-12-08)

Nothing installed or run yet. Facts below are from the PyPI page of `headroom-ai` 0.45.0 (released 2026-11-22,
Apache-2.0, Python 3.11+, "4 - Beta") and the README of github.com/headroomlabs-ai/headroom. Not verified by running it.

## What it is, and why it is a different kind of arm

Every arm so far sits between the CLI and the MCP server: it changes what one tool returns. Headroom sits between
the CLI and the model provider: a local proxy (`headroom proxy --port 8787`, or `headroom wrap claude|codex`) that
rewrites the whole request before each model call. "Tool and assistant messages are compressed; user messages are
left alone." JSON goes through SmartCrusher, which keeps "error lines, stack traces, first and last items and
statistical outliers" and drops "repeated and low-information items". So it is lossy in the prompt; the originals
are cached locally and the model can get them back with `headroom_retrieve` (CCR).

The fair comparison is therefore: **raw_json MCP + Headroom proxy in front of the model** ("headroom" arm), and
optionally **jdogo_4_0_rc + Headroom** to see whether they stack.

## Per CLI

| CLI | Supported by Headroom | Open question |
|---|---|---|
| Claude Code | `headroom wrap claude` | Works with a subscription login (OAuth) through a base-URL proxy? Not stated. |
| Codex | `headroom wrap codex`, `/v1/responses` | Codex here logs in with ChatGPT, not an API key; whether that traffic can go through a local proxy is not stated. |
| Antigravity / Gemini | Not in the wrap list | No documented way. Gemini would be left out. |

If neither login works through the proxy, Headroom can only be measured with API keys, which this benchmark
does not use (user rule: local CLIs and own logins only). That would need a decision from you.

## Risks to decide on

- **Your login tokens pass through it.** In proxy mode the CLI's auth header goes through Headroom's local process
  to the provider. It is open-source and local, but it is third-party code handling those credentials.
- **Telemetry is on by default:** an "anonymous usage beacon" (ratios, counters, provider and model IDs, OS); it
  "never sends prompts, completions, code or file paths". Off with `HEADROOM_BEACON=off` (or `HEADROOM_OFFLINE=1`,
  which also blocks the model and pricing downloads).
- **Downloads on first run:** a text model from huggingface.co and ONNX Runtime from cdn.pyke.io. The base +
  `[proxy]` install should be enough for JSON (SmartCrusher); `[ml]` pulls PyTorch and is not needed.

## Proposed steps (each needs your OK)

1. Install `headroom-ai[proxy]` pinned to 0.45.0 into its own venv under `~/.cache/jdogo-live-bench/headroom`,
   with `HEADROOM_BEACON=off` and `HEADROOM_UPDATE_CHECK=off`. Read the proxy source for where requests and
   credentials go before the first run.
2. One smoke run per CLI (Claude Code, Codex) on fin_sum_travel: does the login pass through, does compression
   happen (Headroom's own stats), does the reported usage reflect the compressed prompt.
3. If both work: a "headroom" arm (raw_json + proxy) on the 21 held-out tasks for Codex and Haiku, about 42 runs.
   Gemini only if a supported route exists.

## On `op: "batch"` for jdogo_ctx (from the round 2c and round 4 records)

The 20-poll task is not where a batch op helps: the RC made **one** jdogo_ctx call there. Its cost (Codex $0.62,
Gemini $2.85) comes from 21 user turns, each a new model call that resends the conversation, which no proxy can
batch away. Where the RC does chain jdogo_ctx calls is the one-turn analysis tasks: on Gemini 12 of 20 tasks used
3–9 calls, but those tasks cost $0.04–0.09 each and the calls are mostly exploratory (each depends on the last
answer). A batch op might trim 10–25% off those tasks, a few percent of the RC's total. Worth having for 4.1;
the 50–75% figure does not hold on this data.

## Installed and smoke-tested (2026-12-08, with the user's OK)

- `headroom-ai[proxy]` 0.45.0 in its own venv (`~/.cache/jdogo-live-bench/headroom/venv`, 910 MB; no `[ml]`).
  The wheel was unpacked and read first: the proxy forwards only to api.anthropic.com, api.openai.com and
  chatgpt.com; the beacon goes to headroom-beacon.headroom-beacon.workers.dev and the update check to PyPI; the native
  core contains no URLs.
- Started as `headroom proxy --host 127.0.0.1 --port 8787 --no-cache --no-memory-tools --no-memory-context --no-learn
  --no-subscription-tracking --no-telemetry` with `HEADROOM_OFFLINE=1 HEADROOM_BEACON=off DO_NOT_TRACK=1
  HEADROOM_TELEMETRY=off HEADROOM_UPDATE_CHECK=off`. Log: beacon and telemetry disabled. Still on: "OpenAI Codex quota
  tracking", and a savings file in `~/.headroom/`. Default compression (cache mode, CCR) is what is measured.
- `headroom wrap` is not used: it writes the Codex config (and Claude hooks). Instead the harness sets
  `ANTHROPIC_BASE_URL` for Claude Code and passes the same provider block to Codex as `-c` overrides for each call.
  `~/.codex/config.toml` checksum unchanged before and after.
- Both subscription logins work through it: Claude Code over HTTPS, Codex (ChatGPT login) over the WebSocket
  Responses API.
- Smoke runs (`results/rounds/round6-headroom/`, fin_sum_travel): Codex correct, $0.057 (raw_json without Headroom
  was $0.026 in round 2: Codex already trims the 46k-token table, Headroom saved little and the prompt cache hit less;
  one run). Haiku wrong (59594.82; it paged the data again, as in round 3), $0.39; Headroom cut its requests by
  about 24% (92k → 71k tokens).
