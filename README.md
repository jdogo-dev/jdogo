<p align="center">
  <a href="https://jdogo.dev"><img src="docs/images/readme/hero.svg" alt="JDogo: the same five records cost 121 tokens as JSON, 83 as TOON and 67 as JDogo" width="100%"></a>
</p>

<p align="center">
  <a href="https://pypi.org/project/jdogo/"><img src="https://img.shields.io/pypi/v/jdogo.svg?label=PyPI" alt="PyPI"></a>
  <a href="https://www.npmjs.com/package/jdogo"><img src="https://img.shields.io/npm/v/jdogo.svg?label=npm" alt="npm"></a>
  <a href="https://github.com/jdogo-dev/jdogo-spec"><img src="https://img.shields.io/badge/spec-2.3.2-2e44d6.svg" alt="Spec 2.3.2"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-Apache--2.0-136a45.svg" alt="Apache-2.0"></a>
  <a href="https://jdogo.dev/playground"><img src="https://img.shields.io/badge/try%20it-playground-f5b700.svg" alt="Playground"></a>
</p>

# JDogo

JDogo is a compact, lossless text format for structured data, built for language models and for the services that exchange data with them. It writes JSON as a table, each key once and then rows of values, compresses columns that repeat or count up, and decodes every value back exactly, with the same bytes in eleven languages: Python, TypeScript, Java, Kotlin, Go, Rust, C#, Dart, Swift, PHP and Ruby.

- **Cheaper prompts:** −53% tokens against JSON and −30% against TOON on 60 production payloads (o200k).
- **Nothing lost:** 200 of 200 round trips exact, including 50-digit decimals and 200-bit integers.
- **Smaller on the wire:** two thirds fewer bytes than minified JSON on 200 test payloads, a third fewer after gzip, and smaller than Avro after gzip, with no schema to share.
- **Right answers:** with `ask()`, five current models got 250 of 250 counting questions right, against 222 when they read the rows.
- **No migration:** any JSON is valid JDogo, so you can switch one service at a time.

```bash
pip install jdogo      # Python 3.9+
npm install jdogo      # TypeScript / JavaScript
```

Java and Kotlin, Go, Rust, C#, Dart, Swift, PHP and Ruby: see [every SDK](https://jdogo.dev/docs/sdks).

**[Try it on your own data →](https://jdogo.dev/playground)** · [Docs](https://jdogo.dev/docs/) · [Benchmarks](https://jdogo.dev/benchmarks)

---

## Contents

- [How it works](#how-it-works)
- [Benchmarks](#benchmarks)
- [JDogo, JSON and TOON](#jdogo-json-and-toon)
- [Between services](#between-services)
- [Install and quick start](#install-and-quick-start)
- [Exact answers with `ask()`](#exact-answers-with-ask)
- [Agents and MCP](#agents-and-mcp)
- [When JDogo is not the best fit](#when-jdogo-is-not-the-best-fit)
- [Repositories](#repositories) · [Develop](#develop) · [License](#license)

## How it works

```text
@id+,name,role,city,active
1001,Ada Lovelace,admin,London,true
1,Grace Hopper,editor,New York,true
1,Alan Turing,viewer,London,false
```

| Part | What it does |
|---|---|
| `@id+,name,role,…` | One header names each column once, instead of repeating every key in every object. |
| `id+` | A step column: `1001`, then `+1`, `+1`. Sequences, timestamps and counters shrink to a digit. |
| Column forms | Shared prefixes and suffixes, constants, dictionaries of repeated values, and nested objects are written once per column, not once per row. |
| Plain values | Strings stay readable and types survive the trip: `"007"` stays text, `true` stays a boolean, `null` stays null. |
| JSON inside | Any JSON is also a valid JDogo document, so every reader accepts both. |

The rules are in the open [specification](https://github.com/jdogo-dev/jdogo-spec), and every rule is checked by shared fixtures that all three implementations run.

## Benchmarks

All numbers are recorded runs; each case, format and model call is on [jdogo.dev/benchmarks](https://jdogo.dev/benchmarks), and `scripts/build_studio_evidence.py` rebuilds the page from the recorded data. TOON is written by JToon 2.0.9 (TOON spec 4.4), whose output CI checks against the reference encoder `@toon-format/toon` 4.4.0: byte for byte on 192 of 200 cases, the other 8 not comparable.

### Tokens

<img src="docs/images/readme/tokens.svg" alt="Prompt tokens for 60 production payloads: JDogo 111,674, TOON 161,677, JSON 240,541" width="100%">

| 60 production payloads | o200k (GPT-4o and newer) | cl100k (GPT-4, GPT-3.5) | gzip bytes |
|---|---:|---:|---:|
| JSON, pretty | 397,764 | 399,832 | 107,294 |
| XML | 355,853 | 355,334 | 109,241 |
| YAML | 303,072 | 304,396 | 101,621 |
| JSON, minified | 240,541 | 241,937 | 101,099 |
| TOON 4.4 | 161,677 | 163,049 | 84,797 |
| **JDogo** | **111,674** (−53.6% vs JSON, −30.9% vs TOON) | **113,654** (−53.0%, −30.3%) | **71,784** (−29.0%, −15.3%) |

JDogo is also smaller than binary Avro once both are gzipped (−21.6%).

### Every value back

<img src="docs/images/readme/lossless.svg" alt="Exact round trips out of 200: JDogo 200, JSON 200, YAML 198, TOON 192, Avro 161" width="100%">

The 200 cases include the ones formats get wrong: number extremes, 50-digit decimals, 200-bit integers, IEEE-754 edge floats, recursive trees, strings that look like numbers, emoji, control characters and delimiter storms. Round trips run in Java; TOON's are decoded by JToon, which returns some very large numbers as text.

### Reading accuracy

In the December 2026 run, five current models answered the same 74 questions about tables, nested records and sparse data, once with the data in each format.

| Model | JDogo | JSON | TOON |
|---|---:|---:|---:|
| GPT-6 Luna | 72 | 74 | 73 |
| Claude Haiku 5.5 | 74 | 74 | 74 |
| Qwen3.8 Flash | 73 | 74 | 71 |
| Gemini 3.8 Flash | 72 | 73 | 74 |
| Claude Sonnet 5.5 | 73 | 74 | 73 |
| **All five, of 370** | **364** | **369** | **365** |
| **Input tokens per question** | **2,493 (−40% vs JSON)** | 4,194 | 3,414 (−18% vs JSON) |

Models read the three formats about equally well: neither difference is statistically significant (McNemar p = 0.125 against JSON, p = 1.0 against TOON). The gain is cost: the same accuracy for 40% fewer input tokens than JSON and 27% fewer than TOON.

### Exact answers

<img src="docs/images/readme/answers.svg" alt="Counting and totals questions answered right of 250: JDogo ask() 250, model reading JDogo 222, model reading TOON 222" width="100%">

Reading rows, any format, models miscount. With `ask()` the model only writes a short expression from a schema card, and JDogo computes the answer over every row: 250 of 250, from 94% fewer input tokens than the rows (513 per question against 8,546).

### Speed

| One 2,000-row table, Java | Size | Encode | Decode |
|---|---:|---:|---:|
| JSON, minified | 286,690 B | 1.42 ms | 1.97 ms |
| TOON 4.4 (JToon) | 152,706 B | 4.61 ms | 12.93 ms |
| **JDogo** | **98,011 B** | **1.41 ms** | **1.83 ms** |

Smaller output at JSON speed; a compiled schema encodes in 0.90 ms. Median of 3 runs in the jdogo.dev server (Java).

## JDogo, JSON and TOON

TOON pioneered a token-oriented notation for LLM prompts, and on uniform tables it is a large step over JSON. JDogo goes further on the same idea and adds what production pipelines need:

| | JSON | TOON 4.4 | **JDogo** |
|---|:---:|:---:|:---:|
| Tokens, 60 production payloads | 240,541 | 161,677 | **111,674** |
| Exact round trips, 200 cases | 200 | 192 | **200** |
| Keys written once per table | | ✓ | ✓ |
| Compresses step, prefix, constant and repeated-value columns | | | ✓ |
| Sends JSON when that is cheaper (`optimize()`) | | | ✓ |
| Computes answers locally and checks them (`ask()`) | | | ✓ |
| Official implementations | everywhere | TypeScript reference and many ports | Eleven languages, writing identical bytes |

## Between services

The text that saves tokens is also a compact wire format for APIs, queues, event streams and files. Bytes for the same 200 test payloads, measured on 3.0.1:

| | JSON | Avro (binary) | **JDogo** |
|---|---:|---:|---:|
| Raw | 3,331 KB | 1,577 KB | **1,133 KB** |
| After gzip | 480 KB | 417 KB | **332 KB** |
| Exact round trips | 200 | 161 | **200** |
| Schema both sides must share | no | yes | **no** |

- **No schema to agree.** A document carries its own header, so a new field is a new column. Avro, with an inferred schema, loses data whose shape changes from row to row.
- **Opt-in per client.** The FastAPI, Express and Spring Boot integrations answer `Accept: application/jdogo` with JDogo and every other client with JSON, so you switch one consumer at a time.
- **Any producer, any consumer.** All eleven languages write the same bytes and read each other's output, so a Go service can feed a Python one.
- **Speed.** On a 2,000-row table in Java, decoding takes 2.06 ms (JSON 1.88 ms) and encoding 2.93 ms (JSON 1.41 ms). Tables too large for memory stream row by row in Java, Python and TypeScript.

Setup, more payloads and the rollout: [Service-to-service transfer](https://jdogo.dev/docs/use-transfer).

## Install and quick start

| Language | Install | Repository |
|---|---|---|
| Python 3.9+ | `pip install jdogo` | [jdogo-python](https://github.com/jdogo-dev/jdogo-python) |
| TypeScript / JavaScript | `npm install jdogo` | [jdogo-js](https://github.com/jdogo-dev/jdogo-js) |
| Java 17+ and Kotlin | `dev.jdogo:jdogo-core:3.0.1` on [Maven Central](https://central.sonatype.com/artifact/dev.jdogo/jdogo-core) | [jdogo-java](https://github.com/jdogo-dev/jdogo-java) |
| Go 1.22+ | `go get github.com/jdogo-dev/jdogo-go/v3` | [jdogo-go](https://github.com/jdogo-dev/jdogo-go) |
| Rust 1.75+ | `cargo add jdogo` | [jdogo-rust](https://github.com/jdogo-dev/jdogo-rust) |
| C# / .NET 8+ | `dotnet add package JDogo` | [jdogo-csharp](https://github.com/jdogo-dev/jdogo-csharp) |
| Dart 3.5+ and Flutter | `dart pub add jdogo` | [jdogo-dart](https://github.com/jdogo-dev/jdogo-dart) |
| Swift 5.9+ | Swift Package Manager, `jdogo-swift` from 3.0.1 | [jdogo-swift](https://github.com/jdogo-dev/jdogo-swift) |
| PHP 8.1+ | `composer require jdogo/jdogo` | [jdogo-php](https://github.com/jdogo-dev/jdogo-php) |
| Ruby 3.1+ | `gem install jdogo` | [jdogo-ruby](https://github.com/jdogo-dev/jdogo-ruby) |

Python, TypeScript and Java are the full SDKs, with `optimize()`, `ask()`, streaming and the integrations below. The other eight are the codec: `encode` and `decode` with every mode and limit.

```python
import jdogo
text = jdogo.encode(rows)            # send this to the model
assert jdogo.decode(text) == rows    # every value back
```

```typescript
import { encode, decode } from "jdogo";
const back = decode(encode(rows));
```

```java
String text = JDogo.encode(rows);
Object back = JDogo.decode(text);
```

`optimize()` goes one step further: it counts the short instruction a model needs to read JDogo and sends plain JSON when that is cheaper, with a receipt of every measurement.

## Exact answers with `ask()`

```python
res = jdogo.ask("How many orders are pending?", orders, llm=call_model)
res.answer      # 3
res.expression  # count where status = "pending"
res.row_refs    # [1002, 1004, 1006]
res.check       # "passed": a second, independent evaluator agrees
```

The model writes the expression; JDogo runs it over every row, names the rows behind the answer and checks the result with a second evaluator. Group-by, top N, rank, percent, ratio and median are built in (opt-in). The same API exists in Java, Python and TypeScript.

## Agents and MCP

```bash
java -jar jdogo-cli-3.0.1.jar mcp start                              # an MCP server with eight tools
java -jar jdogo-cli-3.0.1.jar mcp proxy -- <command of any MCP server>   # shrink another server's results
```

`mcp start` gives Claude Desktop, Cursor or any MCP client eight tools, including `jdogo_compute` for exact counts and totals. `mcp proxy` sits in front of any stdio MCP server and rewrites only the model-facing text of large JSON results into JDogo, when that is cheaper with the instruction included; `structuredContent`, errors and every other message pass through byte for byte. The CLI jar is `dev.jdogo:jdogo-cli`, and it is attached to each [release of this repository](https://github.com/jdogo-dev/jdogo/releases).

Also included: tool helpers for the OpenAI and Anthropic SDKs, FastAPI, Flask, Express, Next.js and Spring Boot content negotiation (`application/jdogo`), streaming readers and writers, the Vercel AI SDK, pandas, and experimental context sync with signed snapshots and deltas.

## When JDogo is not the best fit

- **A single small object.** The instruction a model needs to read JDogo costs a few dozen tokens; for one row, JSON is cheaper. `optimize()` detects this and sends JSON.
- **Model output.** JDogo is for data you send to a model. For structured output, ask for JSON with your provider's schema support.
- **Latency-critical binary RPC.** When both sides already share a schema and encode time matters most, Protobuf or Avro with generated code encodes faster. JDogo trades some encode time for no schema, a readable payload and a smaller size after gzip.

## Repositories

| Repository | What |
|---|---|
| **[jdogo](https://github.com/jdogo-dev/jdogo)** (this one) | The playground API, benchmarks, demos, deployment and the cross-language fuzzers |
| [jdogo-website](https://github.com/jdogo-dev/jdogo-website) | jdogo.dev: the website, docs and playground |
| [jdogo-spec](https://github.com/jdogo-dev/jdogo-spec) | The specification and the shared fixtures every implementation runs |
| [jdogo-python](https://github.com/jdogo-dev/jdogo-python) | Python: `pip install jdogo` |
| [jdogo-js](https://github.com/jdogo-dev/jdogo-js) | TypeScript / JavaScript: `npm install jdogo` |
| [jdogo-java](https://github.com/jdogo-dev/jdogo-java) | Java, the reference: core, AI, Spring Boot, Jackson, Kotlin, MCP, CLI |
| [jdogo-go](https://github.com/jdogo-dev/jdogo-go), [jdogo-rust](https://github.com/jdogo-dev/jdogo-rust), [jdogo-csharp](https://github.com/jdogo-dev/jdogo-csharp), [jdogo-dart](https://github.com/jdogo-dev/jdogo-dart), [jdogo-swift](https://github.com/jdogo-dev/jdogo-swift), [jdogo-php](https://github.com/jdogo-dev/jdogo-php), [jdogo-ruby](https://github.com/jdogo-dev/jdogo-ruby) | The codec in Go, Rust, C#, Dart and Flutter, Swift, PHP and Ruby |

This repository includes the spec and all ten SDK repositories as git submodules (`spec/` and `sdk/<language>`), pinned to the versions it is tested with. CI checks that every implementation pins the same spec, fuzzes all ten SDKs against each other, and runs weekly against the latest `main` of each.

| Path | What |
|---|---|
| `jdogo-playground` | The api.jdogo.dev server: the playground's API (the website is in [jdogo-website](https://github.com/jdogo-dev/jdogo-website)) |
| `jdogo-benchmarks` | Benchmark harness |
| `examples/` | Runnable demos: Spring Boot data exchange, AI context, two-agent context sync |
| `docs/images/` | The README images, built from the benchmark evidence |
| `scripts/` | Cross-language fuzzers, evidence and README image builders, release script, CI checks |
| `deploy/`, `docker/`, `Jenkinsfile` | Kubernetes, Docker Compose with HTTPS, and the jdogo.dev pipeline |

## Develop

```bash
git clone --recurse-submodules https://github.com/jdogo-dev/jdogo
cd jdogo
mvn -q install                                   # the Java implementation, the server and their tests
npm ci --prefix sdk/typescript && npm run build --prefix sdk/typescript
python3 scripts/fuzz_codecs.py --count 200       # cross-language fuzzing (Python 3, Node 18+)
java -jar jdogo-playground/target/jdogo-playground-3.0.1.jar 8090   # the playground API at http://localhost:8090/api/health
```

See [CONTRIBUTING.md](CONTRIBUTING.md); releases follow [RELEASING.md](RELEASING.md). The website, docs and playground UI live in [jdogo-website](https://github.com/jdogo-dev/jdogo-website); this repository ships the playground API they call (`https://api.jdogo.dev`). To self-host both, see [jdogo.dev/docs/playground](https://jdogo.dev/docs/playground). Report vulnerabilities privately through [GitHub security advisories](https://github.com/jdogo-dev/jdogo/security/advisories/new).

## License

[Apache-2.0](LICENSE)
