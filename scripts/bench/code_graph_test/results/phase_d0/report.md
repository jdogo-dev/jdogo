# Phase D0: why native search beats JDogo Code on some models (offline)

Source: the Phase C locked runs' saved transcripts. No model was run for this analysis. Codex's CLI does not report model requests per run, so that column is n/a for Codex.

## 1. What each arm does per run (means)

| model | arm | runs | $/run | model requests | tool calls | native: search / read | piped shell cmds | graph calls | schema reads | uncached in | cached in | output |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| claude-haiku | native | 180 | $0.1001 | 9.9 | 9.5 | 5.7 / 5.0 | 2.8 | 0.0 | 0.0 | 81 | 459,665 | 3,163 |
| claude-haiku | graphify | 180 | $0.0853 | 6.9 | 6.9 | 1.7 / 2.2 | 0.4 | 3.1 | 0.0 | 57 | 308,442 | 3,097 |
| claude-haiku | jdogo_code | 180 | $0.0513 | 4.6 | 4.5 | 0.8 / 1.6 | 0.1 | 2.2 | 0.0 | 39 | 170,483 | 2,010 |
| codex | native | 180 | $0.0066 | n/a | 1.7 | 1.4 / 0.2 | 0.6 | 0.0 | 0.0 | 4,140 | 28,507 | 216 |
| codex | graphify | 180 | $0.0128 | n/a | 2.4 | 0.9 / 0.1 | 0.4 | 1.3 | 0.0 | 8,751 | 55,962 | 255 |
| codex | jdogo_code | 180 | $0.0083 | n/a | 3.0 | 0.8 / 0.1 | 0.4 | 2.0 | 0.0 | 4,559 | 49,102 | 256 |
| gemini-hydrogen | native | 180 | $0.0358 | 3.4 | 3.2 | 1.8 / 1.3 | 0.5 | 0.0 | 0.0 | 9,666 | 74,500 | 2,091 |
| gemini-hydrogen | graphify | 180 | $0.0556 | 4.9 | 8.3 | 1.2 / 1.9 | 0.2 | 2.9 | 2.3 | 15,035 | 114,899 | 3,260 |
| gemini-hydrogen | jdogo_code | 180 | $0.0478 | 4.5 | 6.7 | 0.8 / 2.2 | 0.2 | 2.9 | 0.9 | 12,564 | 100,325 | 2,859 |

## 2. Where JDogo Code's extra cost comes from (JDogo Code minus native, $ per run)

Cost split by token class at list price. Positive = JDogo Code pays more.

| model | total Δ | uncached input | cached input | cache writes | output | Δ model requests | Δ tool calls |
|---|---|---|---|---|---|---|---|
| claude-haiku | -0.0488 | -0.0000 | -0.0289 | -0.0140 | -0.0058 | -5.29 | -4.94 |
| codex | +0.0017 | +0.0004 | +0.0010 | +0.0000 | +0.0002 | n/a | +1.38 |
| gemini-hydrogen | +0.0120 | +0.0043 | +0.0019 | +0.0000 | +0.0058 | 1.18 | +3.54 |

## 3. Does the agent keep going after the graph already answered?

A graph answer counts as sufficient when every expected item appears in the graph output so far (retrospective, uses the key; number questions excluded).

| model | arm | runs with a checkable graph answer | graph output sufficient | of those, kept calling native tools | native calls after sufficient (mean) | $/run when it stopped | $/run when it kept going |
|---|---|---|---|---|---|---|---|
| claude-haiku | graphify | 135 | 92 (68%) | 66 (72%) | 3.3 | $0.0580 | $0.1075 |
| claude-haiku | jdogo_code | 121 | 84 (69%) | 37 (44%) | 1.5 | $0.0430 | $0.0722 |
| codex | graphify | 150 | 93 (62%) | 65 (70%) | 0.8 | $0.0096 | $0.0146 |
| codex | jdogo_code | 142 | 101 (71%) | 53 (52%) | 0.7 | $0.0068 | $0.0099 |
| gemini-hydrogen | graphify | 132 | 90 (68%) | 87 (97%) | 2.9 | $0.0667 | $0.0608 |
| gemini-hydrogen | jdogo_code | 130 | 106 (82%) | 84 (79%) | 2.7 | $0.0445 | $0.0524 |

## 4. By question kind: cost per correct answer, JDogo Code vs native

Δ = JDogo Code / native − 1, with a 95% interval from resampling the questions of that kind.

| kind | questions | claude-haiku Δ | codex Δ | gemini-hydrogen Δ |
|---|---|---|---|---|
| architecture | 2 | -65% [-70, -42] | +37% [+20, +46] | -9% [-27, +81] |
| callers | 8 | -45% [-69, -16] | -0% [-14, +16] | +39% [+14, +70] |
| callsites | 5 | +3% [-54, +136] | +54% [+42, +72] | +64% [+51, +83] |
| dependencies | 5 | -42% [-64, -19] | +31% [+25, +43] | +85% [+54, +112] |
| hierarchy | 6 | -57% [-68, -31] | +33% [-2, +85] | +16% [+5, +33] |
| impact | 6 | -75% [-91, -30] | +22% [+5, +59] | +6% [-36, +57] |
| literal | 9 | -22% [-36, +1] | +44% [+35, +57] | +61% [+29, +127] |
| multistep | 2 | -33% [-58, +1] | -1% [-3, +4] | +14% [-3, +36] |
| symbols | 7 | -1% [-12, +6] | +18% [-1, +45] | +41% [+22, +66] |
| tests | 10 | -22% [-39, +1] | +40% [+28, +55] | +66% [+42, +96] |

## 5. Wrong JDogo Code answers, by cause

Automatic first pass: graph output held the answer but the reply was wrong (agent error); graph output lacked it and the agent did not search (no fallback); lacked it and the agent searched but still missed (fallback failed); number questions cannot be checked this way.

| model | wrong | graph had it, agent wrong | graph lacked it, no fallback | graph lacked it, fallback failed | no graph call | number question |
|---|---|---|---|---|---|---|
| claude-haiku | 23 | 6 | 4 | 5 | 2 | 6 |
| codex | 2 | 1 | 0 | 1 | 0 | 0 |
| gemini-hydrogen | 4 | 0 | 0 | 3 | 0 | 1 |

Questions with the most wrong JDogo Code runs: `gson_troubleshooting_ids` (6), `javalin_findhttphandlerentries_rename_impact` (4), `gson_lazily_parsed_number_tests` (3), `gson_streams_tests` (3), `zod_core_error_subclasses` (3), `flask_config_impact` (3), `zod_finalizeissue_callsites` (3), `flask_ensure_sync_callsites` (2)

## 6. Choosing the arm per question: upper bound and a realistic router

Oracle: for each question, the arm with the lowest cost per correct answer, chosen after the fact (an upper bound, not achievable). Kind router: choose the arm per question kind from half the questions, score it on the other half (2-fold by question, 200 random splits); it uses only the question's kind, never the key.

| model | native $/correct | JDogo Code $/correct | oracle $/correct | kind router $/correct (mean of splits) |
|---|---|---|---|---|
| claude-haiku | $0.1106 | $0.0589 | $0.0564 | $0.0691 |
| codex | $0.0066 | $0.0084 | $0.0064 | $0.0067 |
| gemini-hydrogen | $0.0358 | $0.0489 | $0.0339 | $0.0368 |

## 7. Example traces

**claude-haiku, `javalin_plugin_direct_subclasses` rep 3**: the graph answered at step 3, then 13 native calls followed; $0.1148, correct=True.

```
{"op": "find", "name": "io.javalin.plugin.Plugin"}
{"op": "refs", "name": "io.javalin.plugin.Plugin", "direction": "in", "relation": "implements"}
{"op": "refs", "name": "Plugin", "direction": "in"}
{"op": "outline", "file": "javalin/src/main/java/io/javalin/plugin/PluginApi.kt"}
{"op": "outline", "file": "javalin/src/main/java/io/javalin/plugin/bundled/BasicAuthPlugin.kt"}
{"op": "outline", "file": "javalin/src/main/java/io/javalin/plugin/bundled/CorsPlugin.kt"}
{"op": "outline", "file": "javalin-micrometer/src/main/kotlin/io/javalin/micrometer/MicrometerPlugin.kt"}
{"op": "outline", "file": "javalin-ssl/src/main/kotlin/io/javalin/community/ssl/SslPlugin.kt"}
javalin/src/main/java/io/javalin/plugin/bundled/BasicAuthPlugin.kt
javalin/src/main/java/io/javalin/plugin/bundled/DevLoggerPlugin.kt
javalin/src/main/java/io/javalin/plugin/bundled/GlobalHeadersPlugin.kt
javalin/src/main/java/io/javalin/plugin/bundled/HttpAllowedMethodsPlugin.kt
```

**claude-haiku, native, cheapest correct run** (`express_tryrender_def`): 1 tool calls, $0.0204.

```
{"pattern": "function tryRender\\(", "path": "lib", "output_mode": "content"}
```

**codex, `flask_most_imported_module` rep 2**: the graph answered at step 3, then 4 native calls followed; $0.0163, correct=True.

```
"rg --files src/flask -g '*.py'"
{"op": "refs", "name": "src/flask/helpers.py", "direction": "in", "relation": "imports"}
{"op": "refs", "name": "src/flask/globals.py", "direction": "in", "relation": "imports"}
{"op": "refs", "name": "src/flask/typing.py", "direction": "in", "relation": "imports"}
{"op": "refs", "name": "src/flask/ctx.py", "direction": "in", "relation": "imports"}
{"op": "refs", "name": "src/flask/app.py", "direction": "in", "relation": "imports"}
{"op": "refs", "name": "src/flask/sansio/scaffold.py", "direction": "in", "relation": "imports"}
"rg --files src/flask -g '*.py'"
{"op": "refs", "name": "src/flask/__init__.py", "direction": "in", "relation": "imports"}
{"op": "refs", "name": "src/flask/blueprints.py", "direction": "in", "relation": "imports"}
{"op": "refs", "name": "src/flask/views.py", "direction": "in", "relation": "imports"}
{"op": "refs", "name": "src/flask/templating.py", "direction": "in", "relation": "imports"}
```

**codex, native, cheapest correct run** (`flask_collect_errors_def`): 1 tool calls, $0.0031.

```
"rg -n '"'^class _CollectErrors'"\\b' src/flask"
```

**gemini-hydrogen, `flask_config_impact` rep 1**: the graph answered at step 3, then 26 native calls followed; $0.1714, correct=True.

```
null
ls -la src/flask
{"name": "src/flask/config.py", "op": "impact"}
{"direction": "in", "name": "src/flask/config.py", "op": "refs", "relation": "imports"}
find src/flask -name "*.py" | sort
src/flask/__init__.py
src/flask/sansio/app.py
{"direction": "in", "name": "src/flask/__init__.py", "op": "refs", "relation": "imports"}
{"direction": "in", "name": "src/flask/sansio/app.py", "op": "refs", "relation": "imports"}
src/flask/app.py
src/flask/blueprints.py
src/flask/cli.py
```

**gemini-hydrogen, native, cheapest correct run** (`flask_signal_count`): 1 tool calls, $0.0146.

```
src/flask/signals.py
```

