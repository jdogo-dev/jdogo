# JDogo

**Half the tokens. Every value back.**

[![CI](https://github.com/jdogo-dev/jdogo/actions/workflows/ci.yml/badge.svg)](https://github.com/jdogo-dev/jdogo/actions/workflows/ci.yml)
[![PyPI](https://img.shields.io/pypi/v/jdogo.svg?label=PyPI)](https://pypi.org/project/jdogo/)
[![npm](https://img.shields.io/npm/v/jdogo.svg?label=npm)](https://www.npmjs.com/package/jdogo)
[![Spec](https://img.shields.io/badge/spec-2.1-blue.svg)](https://github.com/jdogo-dev/jdogo-spec)
[![License](https://img.shields.io/badge/license-Apache--2.0-green.svg)](LICENSE)
[![Website](https://img.shields.io/badge/jdogo.dev-website%20%26%20playground-orange.svg)](https://jdogo.dev)

JDogo is a compact, lossless text format for structured data, built for language models. It writes JSON as a table, each key once and then rows of values, so models read about half the tokens, agents get exact answers, and every value decodes back exactly in Java, Python or TypeScript.

```text
JSON (121 tokens)                                          JDogo (69 tokens)
[{"id":1001,"name":"Ada Lovelace","role":"admin",...},     @id+,name,role,city,active
 {"id":1002,"name":"Grace Hopper","role":"editor",...},    1001,Ada Lovelace,admin,London,true
 ...]                                                      1,Grace Hopper,editor,New York,true
```

**Try it in the browser: [jdogo.dev/playground](https://jdogo.dev/playground)**

## Results

| Measured | |
|---|---|
| Prompt tokens, 60 production payloads (o200k) | **−53.0% vs JSON, −30.3% vs TOON** |
| Gzipped size, same payloads | **−29.0% vs JSON**, smaller than TOON and binary Avro |
| Exact round trips, 200 cases including torture tests | **JDogo 200**, TOON 192, Avro 161 |
| Counting questions answered right with `ask()` | **150 of 150**, against 74 when models read rows |
| TOON's own published dataset, TOON's tokenizer | **−7.9% vs TOON**, with TOON's numbers reproduced exactly |

Every case and format, and how each was measured, is on [jdogo.dev/benchmarks](https://jdogo.dev/benchmarks); `scripts/build_studio_evidence.py` computes the page from the recorded runs. Models read JDogo, JSON and TOON rows about equally accurately; JDogo's gain there is cost.

## Install

| Language | Package | Repository |
|---|---|---|
| Python 3.9+ | `pip install jdogo` ([PyPI](https://pypi.org/project/jdogo/)) | [jdogo-python](https://github.com/jdogo-dev/jdogo-python) |
| TypeScript / JavaScript | `npm install jdogo` ([npm](https://www.npmjs.com/package/jdogo)) | [jdogo-js](https://github.com/jdogo-dev/jdogo-js) |
| Java 17+ | `dev.jdogo:jdogo-core:2.1.0` (Maven Central, coming soon) | [jdogo-java](https://github.com/jdogo-dev/jdogo-java) |

No runtime dependencies in Python or TypeScript. All three implement [spec 2.1](https://github.com/jdogo-dev/jdogo-spec) and write identical bytes for the same value.

## Use

```java
String text = DocCodec.encode(orders);
Object back = DocCodec.decode(text);             // exactly the same value back
```

```python
import jdogo
text = jdogo.dumps(rows)
answer = jdogo.ask("How many orders are late?", rows, llm=call_model).answer
```

```typescript
import { stringify, parse, ask } from "jdogo";
const back = parse(stringify(rows));
```

Plain JSON, compact or indented, is valid JDogo, so every reader accepts both and you can switch one service at a time.

In all three languages:
- **`ask()` and grounded compute**: the model writes a short expression, JDogo computes the answer locally, names the rows it used and checks the result with a second, independent evaluator.
- **`optimize()`**: sends JDogo or JSON, whichever costs fewer tokens once the model's instruction is counted, never a lossy format, with a receipt of the measurements.
- **Context sync (experimental)**: versioned snapshots and deltas of agent state with HMAC-SHA256 signatures, byte for byte across languages.

## Agents (MCP)

```bash
java -jar jdogo-cli-2.1.0.jar mcp start
java -jar jdogo-cli-2.1.0.jar mcp proxy -- <command that starts any MCP server>
```

The CLI jar is `dev.jdogo:jdogo-cli`, published to Maven Central with the other Java modules and attached to each [release of this repository](https://github.com/jdogo-dev/jdogo/releases). `mcp start` gives Claude Desktop, Cursor or any MCP client eight tools, including `jdogo_compute` (exact counts and totals computed locally). `mcp proxy` sits in front of any stdio MCP server and rewrites only the model-facing text of large JSON results into JDogo, when that is cheaper with the instruction included; `structuredContent`, errors and every other message pass through byte for byte.

## The JDogo repositories

| Repository | What |
|---|---|
| **[jdogo](https://github.com/jdogo-dev/jdogo)** (this one) | The hub: the jdogo.dev website and playground, docs, benchmarks, demos, deployment, and the cross-language fuzzers |
| [jdogo-spec](https://github.com/jdogo-dev/jdogo-spec) | The specification and the shared fixtures every implementation runs |
| [jdogo-java](https://github.com/jdogo-dev/jdogo-java) | The Java implementation (the reference): core, AI, integrations (Spring Boot, Jackson, Kotlin, MCP), the CLI |
| [jdogo-python](https://github.com/jdogo-dev/jdogo-python) | The Python implementation |
| [jdogo-js](https://github.com/jdogo-dev/jdogo-js) | The TypeScript / JavaScript implementation |

This repository includes the other four as git submodules (`spec/`, `sdk/java`, `sdk/python`, `sdk/typescript`), pinned to the versions it is tested with, so the fuzzers can check all three languages together. CI checks that every implementation pins the same spec, and runs weekly against the latest main of each.

## This repository

| Path | What |
|---|---|
| `jdogo-playground` | The jdogo.dev server: website, docs, playground and its API |
| `jdogo-benchmarks` | Benchmark harness |
| `examples/` | Three runnable demos: Spring Boot data exchange, AI context, two-agent context sync |
| `docs/site/` | Sources of the documentation pages |
| `scripts/` | Cross-language fuzzers, docs and evidence builders, CI checks |
| `deploy/`, `docker/`, `Jenkinsfile` | Kubernetes, Docker Compose (with HTTPS), and the jdogo.dev deployment pipeline |
| `spec/`, `sdk/java`, `sdk/python`, `sdk/typescript` | The spec and the three implementations (submodules) |

## Develop

```bash
git clone --recurse-submodules https://github.com/jdogo-dev/jdogo
cd jdogo
mvn -q install                                   # the Java implementation, the server and their tests
npm ci --prefix sdk/typescript && npm run build --prefix sdk/typescript
python3 scripts/fuzz_codecs.py --count 200       # cross-language fuzzing (Python 3, Node 18+)
java -jar jdogo-playground/target/jdogo-playground-2.1.0.jar 8090   # the site at http://localhost:8090
```

See [CONTRIBUTING.md](CONTRIBUTING.md); releases follow [RELEASING.md](RELEASING.md). To self-host the website and playground, see [jdogo.dev/docs/playground](https://jdogo.dev/docs/playground) (Docker Compose with HTTPS, Kubernetes, or the published container image).

## Security

Report vulnerabilities privately through [GitHub security advisories](https://github.com/jdogo-dev/jdogo/security/advisories/new). See the [security policy](https://github.com/jdogo-dev/.github/blob/main/SECURITY.md).

## License

[Apache-2.0](LICENSE)
