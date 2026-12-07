# Chat benchmark: the data in the message (2026-12-07)

One message per run: a question, then the data in one of four formats. No tools and no files, so a run is one turn.
JDogo is written exactly as `@jdogo/mcp-proxy` sends it (its instruction sentence, then the table); the model is told
nothing else about any format. Three CLIs, each with its tools off: Claude Code (claude-sonnet-5), Codex (gpt-6.1-terra) and Antigravity
(gemini-4-neon-medium). 12 questions, 3 repeats, 4 formats: 144 runs per CLI. Antigravity takes the message as one
command-line argument, so the one message above 120,000 characters (590 shipments as indented JSON) could not be sent
and that question is left out of its comparison.
A warm-up call pays the one-time cache write of Claude Code's own prompt, so no format's run carries it.

Reproduce: `python3 chat_bench.py run --out runs-chat --cli claude-sonnet` (or `codex`, `agy-gemini-4-neon`), then
`python3 chat_bench.py report runs-chat`. Records: `runs-chat/`, and `results/benchmark.json` under `chat`, each run
with the model that was called. Questions and answers come from `scenarios.py` (computed from the data).

Only Claude Code reports a cost. "Input tokens" is all input of the run, the CLI's own prompt included; "not from
cache" is the part the provider did not read from its cache.


## Antigravity (gemini-4-neon-medium)

Complete sets: 33 (task and repeat, all 4 formats); runs: 141

| Format | Solved | Message characters | Input tokens | Not from cache | Output tokens | Seconds | Cost |
|---|---|---|---|---|---|---|---|
| JSON | 33 of 33 | 1,875,453 | 1,215,419 | 1,185,317 | 86,401 | 507 | not reported |
| Minified JSON | 33 of 33 | 1,315,752 | 895,298 | 825,060 | 73,503 | 483 | not reported |
| TOON | 33 of 33 | 964,200 | 846,465 | 806,329 | 75,757 | 484 | not reported |
| JDogo | 33 of 33 | 752,808 | 786,523 | 746,387 | 73,986 | 482 | not reported |

| JDogo against | Solved (JDogo / other) | Input tokens | Cost | Output tokens | Time |
|---|---|---|---|---|---|
| JSON | 33 / 33 | -35.3% (-38.2 to -32.4) | n/a | -14.4% (-29.5 to +0.8) | -5.0% (-13.8 to +3.7) |
| Minified JSON | 33 / 33 | -12.1% (-15.5 to -8.8) | n/a | +0.7% (-13.1 to +14.3) | -0.2% (-10.1 to +9.9) |
| TOON | 33 / 33 | -7.1% (-8.4 to -5.7) | n/a | -2.3% (-9.1 to +4.9) | -0.5% (-6.9 to +6.2) |

## Claude Code (claude-sonnet-5)

Complete sets: 36 (task and repeat, all 4 formats); runs: 144

| Format | Solved | Message characters | Input tokens | Not from cache | Output tokens | Seconds | Cost |
|---|---|---|---|---|---|---|---|
| JSON | 36 of 36 | 2,344,719 | 2,438,405 | 1,347,569 | 10,256 | 309 | $8.566 |
| Minified JSON | 36 of 36 | 1,667,811 | 2,151,189 | 1,060,353 | 9,884 | 283 | $6.837 |
| TOON | 36 of 36 | 1,118,421 | 1,903,450 | 812,614 | 9,934 | 288 | $5.352 |
| JDogo | 36 of 36 | 893,400 | 1,825,152 | 734,316 | 8,143 | 282 | $4.855 |

| JDogo against | Solved (JDogo / other) | Input tokens | Cost | Output tokens | Time |
|---|---|---|---|---|---|
| JSON | 36 / 36 | -25.1% (-28.8 to -21.3) | -43.3% (-47.0 to -38.9) | -20.6% (-57.4 to +26.2) | -8.7% (-21.5 to +3.9) |
| Minified JSON | 36 / 36 | -15.2% (-18.4 to -11.7) | -29.0% (-33.3 to -23.8) | -17.6% (-44.9 to +15.5) | -0.3% (-8.9 to +8.5) |
| TOON | 36 / 36 | -4.1% (-4.6 to -3.7) | -9.3% (-10.5 to -8.1) | -18.0% (-48.5 to +22.5) | -1.9% (-11.9 to +7.6) |

## Codex (gpt-6.1-terra)

Complete sets: 36 (task and repeat, all 4 formats); runs: 144

| Format | Solved | Message characters | Input tokens | Not from cache | Output tokens | Seconds | Cost |
|---|---|---|---|---|---|---|---|
| JSON | 36 of 36 | 2,344,719 | 1,224,135 | 962,247 | 1,236 | 157 | not reported |
| Minified JSON | 36 of 36 | 1,667,811 | 933,207 | 663,383 | 1,103 | 159 | not reported |
| TOON | 36 of 36 | 1,118,421 | 826,701 | 541,005 | 1,263 | 158 | not reported |
| JDogo | 36 of 36 | 893,400 | 759,654 | 497,766 | 1,334 | 159 | not reported |

| JDogo against | Solved (JDogo / other) | Input tokens | Cost | Output tokens | Time |
|---|---|---|---|---|---|
| JSON | 36 / 36 | -37.9% (-41.6 to -34.1) | n/a | +7.9% (+0.3 to +17.7) | +1.2% (-2.4 to +5.4) |
| Minified JSON | 36 / 36 | -18.6% (-22.3 to -14.7) | n/a | +20.9% (+10.6 to +35.5) | +0.3% (-5.1 to +5.4) |
| TOON | 36 / 36 | -8.1% (-9.6 to -6.6) | n/a | +5.6% (-0.6 to +13.7) | +0.7% (-3.8 to +5.5) |

## Per question, Claude Code (mean cost of the repeats)

| Question | Data | JSON | Minified JSON | TOON | JDogo |
|---|---|---|---|---|---|
| `lg_shipments_190` | shipments_190 | $0.201 | $0.163 | $0.112 | $0.106 |
| `lg_shipments_400` | shipments_400 | $0.374 | $0.294 | $0.186 | $0.172 |
| `lg_shipments_590` | shipments_590 | $0.529 | $0.412 | $0.253 | $0.232 |
| `lg_tickets_80` | tickets_80 | $0.185 | $0.147 | $0.144 | $0.128 |
| `lg_tickets_120` | tickets_120 | $0.271 | $0.210 | $0.205 | $0.179 |
| `ne_first_comment` | tickets_60 | $0.157 | $0.128 | $0.125 | $0.113 |
| `ne_internal_count` | tickets_60 | $0.157 | $0.127 | $0.126 | $0.112 |
| `ne_plan_of_breach` | tickets_60 | $0.158 | $0.128 | $0.125 | $0.113 |
| `wh_row_count` | shipments_200 | $0.209 | $0.169 | $0.115 | $0.108 |
| `wh_returned` | shipments_200 | $0.231 | $0.182 | $0.134 | $0.113 |
| `wh_delayed_parcels` | shipments_200 | $0.225 | $0.189 | $0.132 | $0.129 |
| `wh_urgent` | tickets_60 | $0.158 | $0.128 | $0.126 | $0.113 |

## Reading it

- Every run in every format was solved, on all three CLIs.
- JDogo had the least input on all three, and the intervals against each format exclude zero.
- Output tokens and time do not separate the formats: the differences are small and change sign between CLIs.
- Limits: 12 questions over two kinds of data (flat shipments, nested tickets).
