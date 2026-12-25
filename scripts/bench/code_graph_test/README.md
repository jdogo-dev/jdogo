# Code-graph test: JDogo Code vs Graphify vs native tools

**Question:** Do coding agents answer code-structure questions more cheaply with a code graph? Does a small JDogo answer layer beat Graphify?

All arms read the same repositories. The two graph arms read the **same extracted graph**. So any difference between them comes from how the answers are given to the agent, not from the extraction.

**Short answer (December 2026, 540 runs in round 3, no errors):**

- JDogo Code is **31–48% cheaper than Graphify** per correct answer on all three models, with the same or better accuracy.
- Against plain native tools (search and read) it is cheaper on Codex (−19%) and Claude Haiku (−53%), but **6% more expensive on Gemini**.
- Graphify costs more than native tools on two of the three models.
- Putting the JDogo proxy in front of another graph server (codegraph) did not help: the agents never called codegraph's tools.

## Arms

| Arm | What the agent gets |
|---|---|
| `native` | Only the CLI's own read and search tools (read-only). |
| `graphify` | Graphify 0.9.133 MCP server (`python -m graphify.serve graph.json`, 10 tools; its 3 GitHub PR tools are hidden) plus native tools. |
| `jdogo_code` | `jdogo_code/server.mjs`: one MCP tool, `jdogo_code`, with op `find`, `refs`, `impact`, `path` or `outline`. It reads Graphify's `graph.json` and answers with jdogo 3.0.3 tables. Plus native tools. |
| `codegraph` | @lzehrung/codegraph 3.11.0 MCP server plus native tools (round 1 only). |
| `codegraph_jdogo` | The same, behind @jdogo/mcp-proxy 4.3.1 `--adaptive` (round 1 only). |

Graph arms get one extra prompt line (`GRAPH_HINT` in `tasks.py`) saying that a code graph is available. Without it, Codex never used the graph.

**How JDogo Code answers.** Every answer is one complete table with the line "all N rows (the complete result; nothing was left out)". It merges call sites that the extractor recorded twice. It groups imports into one row per file. Impact is the full transitive closure, folded to files, with a depth column. The tool definition is about 237 tokens; Graphify's tools are about 1,440.

## Tasks

`tasks.py` has 20 questions with exact answer keys:

- 12 questions on jdogo-mcp-proxy at a278e5f (TypeScript).
- 8 questions on jdogo-java at a933bc0 (Java). These skip the unpublished modules.

Question types: importers, transitive impact, most imported file, callers, call-site counts, definitions, exports, test files, dependency paths, interface implementations, module dependencies.

The scorer accepts a basename, a name without its extension, or a qualified name (`Class.method`).

## Method

- **Models:** Codex 0.160 (`gpt-6.1-terra`); Claude Code 2.1.197 (`haiku` = claude-haiku-4-5); agy 1.6.2 (`gemini-4-hydrogen-medium`).
- **Metric:** cost per correct answer, which is total cost divided by correct answers.
- **Cost source:** Claude Code reports its own cost. Codex and agy costs are list price × tokens.
- **Runs:** each (task, arm) runs 3 times, and the arm order rotates. A run that makes no tool call is retried, up to 3 attempts.
- **Codex:** read-only sandbox; the graph server is set as required.
- **agy:** gets a blocklist of write, delete, install, interpreter and network commands, so search and read still work. The harness writes agy's global MCP config for each call and empties it afterwards.

## Results: round 3, 3 repeats (`results/r3-x3-*`)

| Model | Arm | Correct | Cost | $/correct | Tool output tokens per run |
|---|---|---|---|---|---|
| Codex | native | 60/60 | $0.42 | $0.0070 | 2,995 |
| Codex | graphify | 60/60 | $0.65 | $0.0108 | 3,641 |
| Codex | **jdogo_code** | 60/60 | $0.34 | **$0.0057** | 237 |
| Claude Haiku | native | 59/60 | $3.95 | $0.0669 | 6,607 |
| Claude Haiku | graphify | 54/60 | $2.93 | $0.0542 | 7,915 |
| Claude Haiku | **jdogo_code** | 58/60 | $1.83 | **$0.0316** | 932 |
| Gemini | **native** | 60/60 | $1.82 | **$0.0303** | 1,085 |
| Gemini | graphify | 60/60 | $2.80 | $0.0466 | 3,602 |
| Gemini | jdogo_code | 60/60 | $1.93 | $0.0322 | 264 |

| Model | JDogo Code vs native | JDogo Code vs Graphify |
|---|---|---|
| Codex | −19% | −48% |
| Claude Haiku | −53% | −42% |
| Gemini | +6% | −31% |

**JDogo Code's misses:** two Haiku runs of `java_jsoncodec_mentions`. One of that question's answers is reached only through a class name written as a string, which the graph doesn't link.

**Graphify's misses on Haiku:** `ts_counttokens_sites` (0/3) and `ts_counttokens_callers` (1/3). For sites, Haiku answered 3 instead of 7: Graphify's text lists one edge per caller, not every call line. For callers, it also listed callers of callers.

**Why Gemini differs:** Gemini already searches efficiently with `rg` (3.0 native calls per run). A graph call doesn't save it model requests.

## Earlier rounds (Claude Haiku, 1 run per task)

| Round | Arm | Correct | $/correct | Note |
|---|---|---|---|---|
| r1 | native | 20/20 | $0.0673 | |
| r1 | graphify | 18/20 | $0.0558 | |
| r1 | codegraph | 19/20 | $0.0583 | 0 codegraph tool calls |
| r1 | codegraph_jdogo | 19/20 | $0.0727 | 0 codegraph tool calls |
| r2 | graphify | 19/20 | $0.0544 | |
| r2 | jdogo_code | 18/20 | $0.0340 | first MVP; it counted import lines instead of files (fixed before r3) |

Total spend over all five rounds: about $23.

**Proxy behind codegraph:** codegraph returns large JSON. The proxy shrank one Java search answer from 9,435 to 648 tokens, but agents never chose codegraph's tools. Graphify returns plain text, which the proxy passes through byte for byte.

## Limits

- Two of our own repositories and 20 questions, all written by us.
- Codex and Gemini costs are estimates from list prices.
- JDogo Code reuses Graphify's tree-sitter extraction. This tests the answer layer, not a JDogo extractor.

## Files

| File | Purpose |
|---|---|
| `setup.sh` | Builds the snapshots, Graphify graphs, the Graphify venv, codegraph and jdogo 3.0.3 under `~/.cache/jdogo-code-graph-bench`. |
| `code_graph_check.py` | Runner and report: `run --model {codex,claude-haiku,gemini-hydrogen} --arms … --repeats N --round R`, then `report --round R`. |
| `tasks.py` | The 20 tasks, answer keys and scorer. Run it directly for a self-check. |
| `jdogo_code/server.mjs` | The JDogo Code MCP server. |
| `tool_filter.py` | Stdio pass-through that hides named tools. |
| `mcp_probe.py` | Minimal MCP client for probing a server offline. |
| `results/<round>/` | `raw_runs.jsonl` (one line per run) and `report.txt`. |

Each MCP stack is wrapped by `../jdogo_4_0_live/arm_proxy.mjs` to log tool calls. The JDogo proxy build is `../jdogo_4_0_live/vendor/jdogo-v431-119288f`.

Not included: smoke runs, and two Gemini rounds that are invalid because a `command(*)` deny left agy with no search.
