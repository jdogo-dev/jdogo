# JDogo

**Half the tokens. Every value back.**

The token-efficient data layer for LLM apps. JDogo writes JSON as a table, each key once and then rows of values, so models read about half the tokens, agents get exact answers, and every byte decodes back exactly in Java, Python or TypeScript.

```text
JSON (121 tokens)                                          JDogo (69 tokens)
[{"id":1001,"name":"Ada Lovelace","role":"admin",...},     @id+,name,role,city,active
 {"id":1002,"name":"Grace Hopper","role":"editor",...},    1001,Ada Lovelace,admin,London,true
 ...]                                                      1,Grace Hopper,editor,New York,true
```

## Why

| Measured on the benchmark suite in this repository | |
|---|---|
| Prompt tokens, 60 production payloads | **−53.0% vs JSON, −30.3% vs TOON** |
| Gzipped size, same payloads | **−29.0% vs JSON**, smaller than TOON and binary Avro |
| Exact round trips, 200 cases incl. torture tests | **JDogo 200**, TOON 192, Avro 161 |
| Counting questions answered right with `ask()` | **150 of 150**, against 74 when models read rows |
| TOON's own published dataset, TOON's tokenizer | **−7.9% vs TOON**, with TOON's numbers reproduced exactly |

Every number comes from `scripts/build_studio_evidence.py` and is listed case by case on the website's Benchmarks page. Models read JDogo, JSON and TOON rows about equally accurately; JDogo's gain there is cost.

## Install

From a clone (registry packages arrive with the 2.1.0 release):

```bash
pip install ./sdk/python          # Python 3.9+, no dependencies
npm install ./sdk/typescript      # Node and browsers, no dependencies
mvn -q install -DskipTests        # Java 17+: com.jdogo:jdogo-core:2.1.0
```

## Use

```python
import jdogo

text = jdogo.dumps(rows)                    # JDogo text
assert jdogo.loads(text) == rows            # exactly the same value back

prompt = jdogo.format_query_prompt("Which orders are late?", rows)
answer = jdogo.ask("How many orders are late?", rows, llm=call_model).answer
```

```typescript
import { stringify, parse, ask } from "jdogo";
const back = parse(stringify(rows));
```

```java
String text = DocCodec.encode(orders);
Object back = DocCodec.decode(text);
```

Plain JSON, compact or indented, is valid JDogo, so every reader accepts both and you can switch one service at a time. Java, Python and TypeScript read each other's output; shared vectors and cross-language fuzzing check every pair on every build.

## Agents (MCP)

```bash
java -jar jdogo-cli/target/jdogo-cli-2.1.0.jar mcp start
java -jar jdogo-cli/target/jdogo-cli-2.1.0.jar mcp proxy [options] -- <server-cmd> [args...]
```

Add that command to Claude Desktop, Cursor or any MCP client to give agents eight tools, including `jdogo_compute` (exact counts and totals computed locally), `jdogo_schema_card` and `jdogo_prompt`. Use `mcp proxy` to transparently intercept and optimize tool results from any third-party stdio MCP server.

Also in all three languages:

- **Grounded compute**: `ask()` answers counts and totals by running an expression locally, returns the rows it used (`row_refs`) and a `check` from a second, independent evaluator.
- **`optimize()`**: sends JDogo or JSON, whichever costs fewer tokens once the instruction a model needs is counted, never a lossy format, and returns a receipt with the measurements.
- **Context sync (experimental)**: versioned snapshots and deltas of agent state, with a state hash and optional HMAC-SHA256 signatures; every SDK writes the same bytes.
- **Tool results for the OpenAI and Anthropic SDKs** (Python and TypeScript): `providers` runs a model's tool calls and returns the exact SDK messages, with results as JDogo.

## Website, docs and playground

One server hosts the site, the documentation and the interactive playground:

```bash
java -jar jdogo-playground/target/jdogo-playground-2.1.0.jar 8090
```

- `http://localhost:8090/`: overview
- `/playground`: paste JSON, CSV or JDogo, compare ten formats, see each column's cost linked cell by cell (Explain), encode, decode, try `ask()`, run queries, build prompts, diff, estimate cost, generate llama.cpp grammars
- `/docs/`: install, quick start, format guide, modes, AI and `ask()`, compute expressions, streaming, CLI, API reference, integrations, security, migration
- `/benchmarks`: every case and format, and how each was measured

Runnable demos are in `examples/`: a Spring Boot service and a Python client exchanging orders as JDogo (`data-exchange`), one tool response measured and answered with `ask()` (`ai-context`), and a Python and a TypeScript agent syncing one session through signed deltas (`context-sync`).

Docs sources live in `docs/site/`; rebuild the pages with `python3 scripts/build_docs_site.py`. Deployment: `docs/site/playground.html` and `docker compose up --build`.

## Repository

| Path | What |
|---|---|
| `spec/SPEC_2.0.md` | The format, normative |
| `spec/SPEC_2.1.md` | 2.1 rules (typed marker, context wire, standalone values, whitespace, numbers, reading), each citing its test |
| `jdogo-core` | Java codec (`DocCodec`), streaming, columnar reader |
| `jdogo-ai` | Prompt builder, `ask()`, compute evaluator, tokenizers |
| `jdogo-integrations` | Spring Boot, Spring AI, MCP, Jackson, Kotlin |
| `jdogo-cli` | Java CLI (`compact`, `decode`, `tokens`, `cost`, `mcp`, …) |
| `jdogo-playground` | Website and playground server |
| `sdk/python`, `sdk/typescript` | SDKs with the `jdogo` CLI |
| `scripts/` | Benchmarks, fuzzers, evidence and docs builders |
| `conformance_*.json` | Shared vectors every SDK must pass |

## License

Apache 2.0. See [LICENSE](LICENSE).
