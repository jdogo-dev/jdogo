# Code-graph test: JDogo Code vs Graphify vs native tools

**Question:** Do coding agents answer code-structure questions more cheaply with a code graph? Does a small JDogo answer layer beat Graphify?

All arms read the same repositories. The two graph arms read the **same extracted graph**. So any difference between them comes from how the answers are given to the agent, not from the extraction.

**Short answer (December 2026, 540 runs in round 3, no errors):**

- JDogo Code is **31–48% cheaper than Graphify** per correct answer on all three models, with the same or better accuracy.
- Against plain native tools (search and read) it is cheaper on Codex (−19%) and Claude Haiku (−53%), but **6% more expensive on Gemini**.
- Graphify costs more than native tools on two of the three models.
- Putting the JDogo proxy in front of another graph server (codegraph) did not help: the agents never called codegraph's tools.

**On outside code (Phase C, 1,620 locked runs on 5 repos we did not write, no errors):**

- JDogo Code is still cheaper than Graphify on every model: −36% (Codex), −41% (Haiku), −12% (Gemini).
- Against native tools it is **47% cheaper on Claude Haiku**, but **26% more expensive on Codex and 37% on Gemini**.
- Accuracy stays within 3.3 points of native on every model.
- Pre-registered outcome: **keep as research** (see Phase C results for how the rules were applied).
- An offline look at the transcripts (Phase D0) shows why: Codex and Gemini answer in 2–3 cheap steps and re-check graph answers. Even choosing the best arm per question in hindsight would save them only 3–5% over native tools.

## Arms

| Arm | What the agent gets |
|---|---|
| `native` | Only the CLI's own read and search tools (read-only). |
| `graphify` | Graphify 0.9.133 MCP server (`python -m graphify.serve graph.json`, 10 tools; its 3 GitHub PR tools are hidden) plus native tools. |
| `jdogo_code` | `jdogo_code/server.mjs`: one MCP tool, `jdogo_code`, with op `find`, `refs`, `impact`, `path` or `outline`. It reads Graphify's `graph.json` and answers with jdogo 3.0.3 tables. Plus native tools. |
| `codegraph` | @lzehrung/codegraph 3.11.0 MCP server plus native tools (round 1 only). |
| `codegraph_jdogo` | The same, behind @jdogo/mcp-proxy 4.3.1 `--adaptive` (round 1 only). |

Graph arms get one extra prompt line (`GRAPH_HINT` in `tasks.py`) saying that a code graph is available. Without it, Codex never used the graph.

**How JDogo Code answers.** Every answer is one complete table with the line "all N rows (the complete result; nothing was left out)". It merges call sites that the extractor recorded twice. It groups imports into one row per file. Impact is the full transitive closure, folded to files, with a depth column. Its tool definition is 273 tokens; Graphify's 10 tools take 1,731 (o200k tokens of the `tools/list` JSON).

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

## Phase A: statistics, no hint, indexing cost

**Paired bootstrap (round 3).** `report` now resamples whole questions 10,000 times, keeping every arm and repeat of a question together, and recomputes cost per correct answer in each sample. The table gives JDogo Code's change in cost per correct answer, with 95% intervals:

| Model | vs native | vs Graphify | Cheaper than native, by question | Cheaper than Graphify, by question |
|---|---|---|---|---|
| Codex | −19.5% [−35.8%, +4.0%] | −47.6% [−55.9%, −37.7%] | 10/20 | 19/20 |
| Claude Haiku | −52.8% [−69.9%, −21.0%] | −41.7% [−52.6%, −28.9%] | 16/20 | 18/20 |
| Gemini | +6.0% [−8.6%, +23.3%] | −31.1% [−37.8%, −23.4%] | 6/20 | 20/20 |

- **Clear results:** the win over Graphify on all three models, and the win over native on Haiku.
- **Within noise:** native vs JDogo Code on Codex and on Gemini.
- **Outliers:** without its most expensive question, Haiku's JDogo Code is still 45% cheaper than native ($0.0320 against $0.0580).
- **Model requests per run:**

  | Model | native | Graphify | JDogo Code |
  |---|---|---|---|
  | Haiku | 7.5 | 5.2 | 3.6 |
  | Gemini | 3.0 | 8.3 | 4.8 |

  Codex reports one turn per run, so its request count is missing.

**No hint (`--no-hint`, `results/r4-nohint-*`).** The graph tools are there, but the prompt doesn't mention them; the agent decides alone. 3 repeats.

| Model | Arm | Correct | $/correct | Graph used (share of runs) | JDogo Code vs this arm |
|---|---|---|---|---|---|
| Codex | native (round 3) | 60/60 | $0.0070 | – | −5.5% [−18.2%, +9.3%] |
| Codex | graphify | 60/60 | $0.0066 | 0% | +0.3% [−14.8%, +18.9%] |
| Codex | jdogo_code | 60/60 | $0.0067 | 0% | |
| Claude Haiku | native (same round) | 60/60 | $0.0668 | – | **−51.4% [−66.3%, −27.4%]** |
| Claude Haiku | graphify | 58/60 | $0.0531 | 20% | **−38.9% [−59.1%, −15.9%]** |
| Claude Haiku | jdogo_code | 58/60 | **$0.0324** | 55% | |

- **Codex:** with no hint it never calls a graph tool. Having the tools available costs nothing measurable, and saves nothing.
- **Haiku:** it picks JDogo Code in 55% of runs and Graphify in 20%, and JDogo Code's savings hold.
- **Haiku accuracy:** JDogo Code was 3.3 points below native (two `java_jsoncodec_mentions` misses).
- **Baseline drift:** the Haiku native arm was rerun in the same round at $0.0668, against $0.0669 in round 3, so there was no drift. The Graphify arm's runs that skipped the graph cost less only because Haiku used the graph on the harder questions. The questions where Graphify was used cost native $0.136 per run on average; the questions where it was skipped cost native $0.050.

**Tool definitions** (o200k tokens of the `tools/list` JSON): `jdogo_code` 273; Graphify 1,731 (10 tools).

**Indexing cost** (`graphify extract --code-only`; no model calls; JDogo Code reads its output):

| Repo | Files | Wall time | CPU | Peak RSS | graph.json |
|---|---|---|---|---|---|
| proxy | 47 | 3.0 s | 4.1 s | 89 MB | 0.6 MB |
| java | 256 | 4.8 s | 8.0 s | 91 MB | 14 MB |

- **Startup:** the JDogo Code server starts and answers a first query in about 0.2 s.
- **Overhead:** indexing adds no model API cost. It does use local resources: about 5 s of wall time, about 90 MB of memory and up to 14 MB of disk per snapshot. No break-even is claimed. JDogo Code is cheaper per question than native only on Haiku, and on Codex only with the hint; on Gemini it is not cheaper. Incremental updates are not measured; Graphify rebuilds the whole graph.

## Earlier rounds (Claude Haiku, 1 run per task)

| Round | Arm | Correct | $/correct | Note |
|---|---|---|---|---|
| r1 | native | 20/20 | $0.0673 | |
| r1 | graphify | 18/20 | $0.0558 | |
| r1 | codegraph | 19/20 | $0.0583 | 0 codegraph tool calls |
| r1 | codegraph_jdogo | 19/20 | $0.0727 | 0 codegraph tool calls |
| r2 | graphify | 19/20 | $0.0544 | |
| r2 | jdogo_code | 18/20 | $0.0340 | first MVP; it counted import lines instead of files (fixed before r3) |

Total spend: about $23 for rounds 1–3, about $10 for Phase A, about $6 for Phase B, about $3 for B2, about $83 for Phase C.

**Proxy behind codegraph:** codegraph returns large JSON. The proxy shrank one Java search answer from 9,435 to 648 tokens, but agents never chose codegraph's tools. Graphify returns plain text, which the proxy passes through byte for byte.

## Phase B: ablation (`results/r5-ablation-*`)

**Question:** where do the savings come from: the JDogo table encoding, or the server-side computation (dedup, grouping, closure, counts)?

**Arms.** All four use the same `graph.json`, one tool with the same name and description, and the same ops (`find`, `refs`, `impact`, `path`, `outline`) with the same arguments and result coverage. Only two switches change, set by env vars on `jdogo_code/server.mjs`:

| Arm | `JDOGO_CODE_FORMAT` | `JDOGO_CODE_COMPUTE` | Answer |
|---|---|---|---|
| A | `json` | `raw` | Graph edges as a JSON array: one object per edge, extractor duplicates kept, impact as the edge list of the closure. |
| B | `jdogo` | `raw` | The same rows as a jdogo table. |
| C | `json` | `aggregated` | Today's rows (deduplicated sites, one row per file, closure folded to files with depth, counts) as a JSON array. |
| D | `jdogo` | `aggregated` | Today's `jdogo_code` arm. |

- **Held constant:** the "all N rows" completeness line in every arm, no truncation, the same hint wording, and the same tool description; only one sentence names the output form.
- **Questions:** 10 of the 20, chosen to cover each kind: `ts_record_importers`, `ts_tokens_impact`, `ts_most_imported`, `ts_counttokens_sites`, `ts_counttokens_callers`, `ts_cli_to_aggregate`, `java_formatcodec_impls`, `java_registry_get_sites`, `java_mcp_module_deps`, `java_mcpserver_users`.
- **Runs:** 10 questions × 4 arms × 2 repeats × 3 models (Codex, Claude Haiku, Gemini) = 240 runs. Estimated cost about $10, from round 3's cost per run.
- **Readout:** paired task-level bootstrap for B vs A (encoding, raw), C vs A (computation, JSON), D vs C (encoding, aggregated) and D vs B (computation, jdogo). If C ≈ D, the value is in the computation, not the encoding.
- **Rules:** the current server stays frozen as arm D. Both switches default to today's behavior; with neither set, the output is byte-identical to the frozen server on both repos. No new ops.
- **Description:** the tool description differs in two places, both needed to stay true. The JSON arms say "JSON arrays" instead of "tables", and the raw arms describe impact as edges. Tool definitions are 269–274 tokens in all four arms.

**Results** (80 runs per model, no errors, about $5.80):

| Model | A json+raw | B jdogo+raw | C json+agg | D jdogo+agg (today) |
|---|---|---|---|---|
| Codex | 20/20 $0.0057 | 20/20 $0.0055 | 20/20 $0.0054 | 20/20 $0.0056 |
| Claude Haiku | 20/20 $0.0323 | 18/20 $0.0354 | 19/20 $0.0310 | **20/20 $0.0271** |
| Gemini | 20/20 $0.0375 | 20/20 $0.0389 | 20/20 **$0.0342** | 20/20 $0.0361 |

| Effect (paired bootstrap, 95%) | Codex | Claude Haiku | Gemini |
|---|---|---|---|
| Encoding, raw (B vs A) | −4.2% [−7.4, −1.4] | +9.5% [−3.0, +31.1] | +3.6% [−7.4, +17.1] |
| Encoding, aggregated (D vs C) | +3.2% [−1.5, +8.5] | −12.6% [−30.1, +4.1] | +5.5% [−4.0, +16.4] |
| Computation, JSON (C vs A) | −5.7% [−11.6, −0.6] | −4.1% [−18.0, +15.8] | −8.8% [−17.4, +0.1] |
| Computation, jdogo (D vs B) | +1.5% [−0.8, +4.2] | −23.4% [−40.2, −4.1] | −7.2% [−18.5, +5.4] |
| Both (D vs A) | −2.7% [−5.1, +0.0] | −16.2% [−31.0, −1.6] | −3.8% [−15.5, +6.6] |

**What it shows:**
- **Small effects.** Neither the JDogo encoding nor the server-side computation explains the 31–48% gap to Graphify. Every effect is under about 10%, except on Haiku.
- **Encoding.** The JDogo table cuts tool output per run by 8–28%, but that doesn't reliably lower cost per correct answer on any model.
- **Computation.** Aggregation helps a little: −4% to −9% with JSON, significant only on Codex. On Haiku, D was the only arm with no misses. B missed `ts_counttokens_sites` and `java_mcp_module_deps` once each, and C missed `java_mcp_module_deps` once.
- **Haiku.** Only the full combination (D) is clearly cheaper than JSON + raw: −16%. Much of that comes from one question, `ts_record_importers`: $0.022 in D, about $0.049 in the other arms. With 2 repeats it is a hint, not proof.
- **What's left.** The large savings come from what all four arms share and Graphify lacks: one small tool (273 tokens against 1,731), and complete answers with exact row counts that end the search in a few calls. Tool count and description size are not separated yet; a small follow-up (B2: 1 or 5 tools × short or long description) would test that.

## Phase B2: tool count and description (`results/r6-iface-*`)

Today's answers (JDogo table, aggregated) behind four tool lists, switched by `JDOGO_CODE_TOOLS=1|5` and `JDOGO_CODE_DESC=short|long`. The 5-tool version is `code_find`, `code_refs`, `code_impact`, `code_path` and `code_outline`. Long descriptions add when to use each op instead of grep, plus an example. Same 10 questions × 2 repeats as Phase B; today's server is from Phase B. About 240 runs, no errors, about $3.

| Arm | Definition tokens | Codex | Claude Haiku | Codex, no hint: graph used |
|---|---|---|---|---|
| 1 tool, short | 151 | $0.0072 | $0.0400 (19/20) | 0/20 |
| 1 tool, long | 577 | $0.0058 | $0.0312 (19/20) | 0/20 |
| 5 tools, short | 293 | $0.0061 | $0.0289 | 0/20 |
| 5 tools, long | 914 | $0.0062 | $0.0281 | 0/20 |
| today's server | 273 | **$0.0056** | **$0.0271** | 0/60 (Phase A) |

- **Too terse costs more.** The 151-token single tool is the only clearly worse arm: today's server is 23% cheaper on Codex [−36%, −7%] and 32% cheaper on Haiku [−56%, −4%]. Codex makes more calls with bigger answers (695 tokens per run), and Haiku falls back to file search (1.2 native calls per run against 0.3).
- **Longer definitions cost nothing extra.** Once each op is clear, either as named tools or a longer description, more definition tokens don't raise cost: Haiku's 914-token 5-tool arm is $0.0281 against $0.0271.
- **Definition size doesn't explain the gap to Graphify.** Graphify's 1,731 definition tokens are not the main cause of its higher cost.
- **Adoption without a hint is a Codex trait, not a description problem.** No tool design got Codex to call the graph without the hint: 0 of 80 runs.

## Phase C: held-out outside repos (pre-registered before any run)

**Repos** (shallow snapshots of one pinned commit; parsed, never built or run; `setup.sh` fetches them):

| Repo | Commit | Language |
|---|---|---|
| google/gson | e44a74aa3147 | Java |
| javalin/javalin | 871827515017 | Kotlin, Java |
| expressjs/express | 43fca52d28a4 | JavaScript |
| colinhacks/zod | 43ef1883df72 | TypeScript |
| pallets/flask | 49943b5a9441 | Python |

**Questions.** 80 questions, 16 per repo, in `tasks_c.json`:
- **Kinds:** symbols, callers, call-site counts, dependencies, impact, hierarchy or architecture, tests, literal text (questions where plain search should win), and multi-step.
- **Answer keys** come from the source alone (search and reading), never from the code graph under test. A second, blind pass re-derives every answer; questions where the two disagree are fixed from the code or dropped.
- **Split:** 20 dev and 60 locked, by a fixed random seed, stratified by repo. Frozen on 2026-12-25 before any Phase C run: `tasks_c.json`, sha256 starting `89c288209848a4bb`. The blind pass agreed on 77 of 80 keys at first. One key was wrong (a file name given instead of `JavalinCommonmark`) and one question was reworded. The two remaining differences were mistakes in the blind pass. All are logged in `results/phase_c_key_adjudication.md`.
- **Scorer:** symbol names now accept a longer or shorter qualification (`Adapter.write` for `MapTypeAdapterFactory.Adapter.write`), or the bare name when no other expected item shares it. Rescoring all 1,501 earlier runs changed none. The file is frozen before any run. After that a key may change only when the code proves it wrong, and every such change is logged here.

**Arms and runs.** native, graphify and jdogo_code, with the same `GRAPH_HINT` as rounds 1–3 for the graph arms, on Codex, Claude Haiku and Gemini.
- **Dev set:** 20 questions × 3 arms × 3 models × 1 run, to find harness and scorer problems.
- **Locked set:** 60 questions × 3 arms × 3 models × 3 repeats = 1,620 runs.

**JDogo Code version.** The MVP, with one fix made before any Phase C run. File nodes whose label is a path suffix (`core/util.ts`, used when file names repeat) were not recognized as files. This affected the outside repos and 18 of the 224 file nodes in jdogo-java (version 0.0.2). After the dev set, only generic fixes are allowed, each logged here. No new ops or features.

**Dev-set fixes** (each generic, applied to every arm, logged here):
1. **Answer format.** The first dev runs showed agents answering a set question that mentions "count a call toward its class" with a number. Phase C prompts now end the question with one line for its answer type ("Answer with the names or paths, separated by commas.", "Answer with one integer.", and so on). The 18 runs made before this fix are kept in `results/c-dev-*-v1-noformat` and not scored.
2. **Scorer.** A leading declaration word is ignored (`type DeserializeParams` = `DeserializeParams`). All three arms on Codex and Gemini answered a zod question correctly in that form. `report` now scores every run again with the current scorer; no committed earlier round changes.
3. **Scorer, chains.** In a chain, a bare name is matched against its own position only (`download > sendFile > sendfile` for `res.download > res.sendFile > sendfile`). Before, the two names ending in `sendfile` made the bare form look ambiguous.
4. **Report.** A resample where an arm has no correct answer now counts as half a correct answer, instead of dividing by zero.

**Decision rules** (JDogo Code against native, on the locked set, per model; paired task-level bootstrap with 10,000 resamples and 95% intervals):

| Outcome | Rule |
|---|---|
| Ship as experimental | Cheaper than native by ≥15% with the interval below 0 on at least 2 models, accuracy within 2 points of native on every model, and cheaper than Graphify by ≥20% on every model |
| Optional integration | Cheaper than Graphify by ≥20% on every model, and the native rule met on exactly 1 model |
| Keep as research | Cheaper than Graphify, but the native rule met on no model |
| Stop expanding | Accuracy more than 5 points below native on any model |

The literal-text questions are also reported on their own; they are expected to favor native search.

## Phase C results: locked set (`results/c-locked-*`)

60 questions × 3 arms × 3 models × 3 repeats = 1,620 runs, no errors. JDogo Code 0.0.2 as frozen; questions as frozen (`tasks_c.json`, sha256 `89c28820…`). Codex hit its plan's usage limit after 303 runs; the 45 runs that failed on it were removed (they recorded no answer) and the run was resumed after the reset. The runner now stops at a usage limit instead of recording failures.

| Model | Accuracy: native / Graphify / JDogo Code | $/correct: native / Graphify / JDogo Code | JDogo Code vs native | JDogo Code vs Graphify |
|---|---|---|---|---|
| Codex | 100% / 98.3% / 98.9% | $0.0066 / $0.0130 / $0.0084 | **+26.2%** [+17.9, +35.4], −1.1 pt | **−35.7%** [−39.6, −31.5] |
| Claude Haiku | 90.6% / 85.0% / 87.2% | $0.1106 / $0.1003 / $0.0589 | **−46.8%** [−57.5, −32.1], −3.3 pt | **−41.3%** [−48.7, −33.2] |
| Gemini | 100% / 100% / 97.8% | $0.0358 / $0.0556 / $0.0489 | **+36.7%** [+20.8, +53.4], −2.2 pt | **−12.1%** [−17.7, −5.8] |

Paired task-level bootstrap, 10,000 resamples of the questions, 95% intervals. Compared with our own repos (round 3), the advantage over Graphify holds (smaller on Gemini) and the position against native tools moves against JDogo Code on Codex (−19% → +26%) and Gemini (+6% → +37%).

**Applying the decision rules:**

- *Stop expanding*: not triggered. The largest accuracy gap to native is 3.3 points (Haiku).
- *Ship as experimental*: not met. The native rule (≥15% cheaper, interval below 0) holds on 1 model, not 2; accuracy is within 2 points on Codex only.
- *Optional integration*: not met. It needs ≥20% cheaper than Graphify on every model; Gemini is −12%.
- *Keep as research*: cheaper than Graphify on every model holds, but its other condition (native rule met on no model) does not: Haiku meets it.

No row fits exactly: the table did not cover "native rule met on one model, Graphify margin under 20% on one model". The results fall short of *optional integration*, so the outcome is the next tier down: **keep as research**. The Haiku result (−47% against native) is the one strong positive.

**Literal-text questions** (9 of 60, reported separately as pre-registered): JDogo Code vs native is +44% on Codex, −22% on Haiku and +61% on Gemini, with 3 misses each on Haiku and Gemini (27 runs). Without them: +24%, −50%, +33%.

Spend for Phase C: about $83 ($10 dev set, $73 locked set).

## Phase D0: why native tools win on Codex and Gemini (`results/phase_d0`, offline)

`d0_analyze.py` reads the saved transcripts of the 1,620 locked runs; it runs no model. The full tables are in `results/phase_d0/report.md`, one record per run in `runs.jsonl`. Codex's CLI does not report model requests, so those cells are n/a.

| Model | native: requests, tool calls, $/run | JDogo Code: requests, tool calls, $/run |
|---|---|---|
| Codex | n/a, 1.7, $0.0066 | n/a, 3.0, $0.0083 |
| Claude Haiku | 9.9, 9.5, $0.1001 | 4.6, 4.5, $0.0513 |
| Gemini | 3.4, 3.2, $0.0358 | 4.5, 6.7, $0.0478 |

Findings:

1. **Codex and Gemini already search cheaply.** Codex usually answers with one or two `rg` commands, often piped. JDogo Code adds about 1.4 calls per run. Haiku's native search is long (about 10 requests, re-reading a large context each time), which is where its saving comes from: cached input and cache writes, not smaller tool output.
2. **Agents re-check graph answers.** When the graph output already held every expected item, the agent still called native tools in 79% of Gemini runs, 52% of Codex runs and 44% of Haiku runs, mostly re-reading source files. Gemini's JDogo Code runs that stopped still cost more than native ($0.0445 vs $0.0358), so re-checking explains part of the gap, not all of it.
3. **Gemini pays a fixed cost for any MCP tool.** agy reads the tool's schema file before use (0.9 times per JDogo Code run, 2.3 per Graphify run) and writes and thinks more; output tokens are about half of its extra cost.
4. **No question kind clearly favors JDogo Code on Codex or Gemini.** Literal text, tests and call-site counting are worst (+40% to +66%); callers and multistep are even on Codex. On Haiku JDogo Code is cheaper on most kinds.
5. **Per-question routing has little room on strong models.** Picking the cheaper of native and JDogo Code per question in hindsight (an upper bound) gives $0.0064 vs $0.0066 for always-native on Codex (−3%) and $0.0339 vs $0.0358 on Gemini (−5%). A router that picks by question kind, trained on half the questions and scored on the other half, is slightly worse than always-native on both.
6. **Wrong JDogo Code answers (29 of 540) are mostly graph limits:** string arguments the graph does not hold (gson troubleshooting ids), TypeScript classes extending the built-in `Error`, test files that reference a class without importing it, impact walks that include function-level and `TYPE_CHECKING` imports, and undercounted call sites. A few are agent errors on a correct graph answer.

The "graph answer sufficient" check uses the answer keys after the fact and only tests that the expected items are present; it cannot see answers that also include wrong extras.

## Limits

- Phase C: 5 outside repos and 80 questions written for this test, with keys checked by a blind second pass. Rounds 1–3 and Phases A–B2 used two of our own repositories and 20 questions written by us.
- Codex and Gemini costs are estimates from list prices.
- JDogo Code reuses Graphify's tree-sitter extraction. This tests the answer layer, not a JDogo extractor.

## Files

| File | Purpose |
|---|---|
| `setup.sh` | Builds the snapshots, Graphify graphs, the Graphify venv, codegraph and jdogo 3.0.3 under `~/.cache/jdogo-code-graph-bench`. |
| `code_graph_check.py` | Runner and report: `run --model {codex,claude-haiku,gemini-hydrogen} --arms … --repeats N --round R [--no-hint]`, then `report --round R [--compare-with ROUND:ARM]` (totals, requests, graph use, P95, without the top question, latency, paired bootstrap). |
| `tasks.py` | The 20 tasks, answer keys and scorer. Run it directly for a self-check. |
| `tasks_c.json` | The 80 frozen Phase C questions (20 dev, 60 locked) and keys. |
| `d0_analyze.py` | Phase D0 offline transcript analysis: `python3 d0_analyze.py [--rounds …] [--out …]`. |
| `jdogo_code/server.mjs` | The JDogo Code MCP server. |
| `tool_filter.py` | Stdio pass-through that hides named tools. |
| `mcp_probe.py` | Minimal MCP client for probing a server offline. |
| `results/<round>/` | `raw_runs.jsonl` (one line per run) and `report.txt`. |

Each MCP stack is wrapped by `../jdogo_4_0_live/arm_proxy.mjs` to log tool calls. The JDogo proxy build is `../jdogo_4_0_live/vendor/jdogo-v431-119288f`.

Not included: smoke runs, and two Gemini rounds that are invalid because a `command(*)` deny left agy with no search.
