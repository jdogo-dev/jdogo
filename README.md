# JDogo

**Half the tokens. Every value back.**

JDogo writes JSON as a table: each key once in a header, then rows of values. Models read it, services decode it exactly, and prompts get a lot cheaper.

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

Every number comes from `scripts/build_studio_evidence.py` and is listed case by case on the website's Benchmarks page. Models read JDogo, JSON and TOON rows about equally accurately; JDogo's gain there is cost.

## Install

From a clone (registry packages arrive with the 2.1.0 release):

```bash
pip install ./sdk/python          # Python 3.9+, no dependencies
npm install ./sdk/typescript      # Node and browsers, no dependencies
mvn -q install -DskipTests        # Java 17+: com.jdogo:jdogo-core:2.0.0-SNAPSHOT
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

Plain JSON is valid JDogo, so every reader accepts both and you can switch one service at a time.

## Website, docs and playground

One server hosts the site, the documentation and the interactive playground:

```bash
java -jar jdogo-playground/target/jdogo-playground-2.0.0-SNAPSHOT.jar 8090
```

- `http://localhost:8090/`: overview
- `/playground`: paste JSON, compare ten formats, encode, decode, try `ask()`, run queries, build prompts, diff, estimate cost, generate llama.cpp grammars
- `/docs/`: install, quick start, format guide, modes, AI and `ask()`, compute expressions, streaming, CLI, API reference, integrations, security, migration
- `/benchmarks`: every case and format, and how each was measured

Docs sources live in `docs/site/`; rebuild the pages with `python3 scripts/build_docs_site.py`. Deployment: `docs/site/playground.html` and `docker compose up --build`.

## Repository

| Path | What |
|---|---|
| `spec/SPEC_2.0.md` | The format, normative |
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
