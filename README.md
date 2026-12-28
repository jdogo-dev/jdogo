<p align="center">
  <a href="https://jdogo.dev">
    <picture>
      <source media="(prefers-color-scheme: dark)" srcset="docs/images/readme/hero-dark.svg">
      <source media="(prefers-color-scheme: light)" srcset="docs/images/readme/hero-light.svg">
      <img alt="JDogo: 67 tokens vs TOON 83 and JSON 121 for the same five records" src="docs/images/readme/hero.svg" width="100%">
    </picture>
  </a>
</p>

<p align="center">
  <a href="https://pypi.org/project/jdogo/"><img src="docs/images/readme/badges/pypi.svg" alt="PyPI v3.1.1"></a>
  <a href="https://www.npmjs.com/package/jdogo"><img src="docs/images/readme/badges/npm.svg" alt="npm v3.1.1"></a>
  <a href="https://central.sonatype.com/artifact/dev.jdogo/jdogo-core"><img src="docs/images/readme/badges/maven.svg" alt="Maven Central 3.1.1"></a>
  <a href="https://github.com/jdogo-dev/jdogo-spec"><img src="docs/images/readme/badges/spec.svg" alt="Spec 2.3.2"></a>
  <a href="LICENSE"><img src="docs/images/readme/badges/license.svg" alt="License Apache-2.0"></a>
  <a href="https://jdogo.dev/playground"><img src="docs/images/readme/badges/playground.svg" alt="Playground Try Live"></a>
  <a href="https://youtu.be/r4_eN3yPzdk"><img src="docs/images/readme/badges/youtube.svg" alt="YouTube Watch Film"></a>
</p>

<p align="center">
  <strong>Stop paying for punctuation.</strong><br>
  A compact, lossless, JSON-compatible data format for LLMs, MCP agents, and high-transfer services—byte-identical across 11 languages.
</p>

<p align="center">
  <a href="https://jdogo.dev/playground"><strong>Playground</strong></a> ·
  <a href="https://youtu.be/r4_eN3yPzdk"><strong>▶ Watch Film (1:47)</strong></a> ·
  <a href="https://jdogo.dev/docs">Docs</a> ·
  <a href="https://jdogo.dev/benchmarks">Benchmarks</a> ·
  <a href="https://jdogo.dev/docs/sdks">All 11 Languages</a> ·
  <a href="https://jdogo.dev/docs/mcp">MCP Proxy</a>
</p>

<p align="center">
  <a href="https://youtu.be/r4_eN3yPzdk">
    <img src="docs/images/readme/launch-film-thumb.jpg" alt="Watch JDogo 3.0 Official Launch Film on YouTube (−53.6% tokens, smaller than Avro, zero code changes)" width="88%">
  </a><br>
  <sub><a href="https://youtu.be/r4_eN3yPzdk">▶ Watch the official JDogo 3.0 launch film on YouTube (1:47)</a></sub>
</p>

<p align="center">
  <sub>Jump to: <a href="#try-it-in-10-seconds">Quick start</a> · <a href="#how-it-works">How it works</a> · <a href="#measured-not-promised">Benchmarks</a> · <a href="#jdogo-vs-json-vs-toon">vs TOON</a> · <a href="#11-languages-byte-identical">11 Languages</a> · <a href="#when-not-to-use-jdogo">When NOT to use</a></sub>
</p>

---

### Why JDogo?

- **Half the LLM tokens:** **−53.6%** prompt tokens vs. minified JSON and **−30.9%** vs. TOON 4.4 across 60 production payloads (`o200k`).
- **Exact answers with `ask()`:** Models miscount rows in any format. `ask()` computes answers locally over every row—**250/250** exact (vs. 222 reading rows) with **94% fewer tokens**.
- **Smaller than gzipped Avro between services:** **−66.0%** raw bytes and **−30.8%** after gzip vs. minified JSON, and **20.5%** smaller than gzipped Avro, with **no schema registry**.
- **200/200 lossless & zero migration:** Every key, order, 50-digit decimal, and 200-bit integer round-trips exactly. Any valid JSON is valid JDogo, so you can adopt one endpoint at a time.
- **Exact and current for agents:** the MCP proxy keeps big tool results as handles the agent queries for checked answers, sends only changes, and (opt-in) refreshes data in long sessions: 316 of 432 correct against 182 with raw JSON for Claude Haiku over 24-turn sessions.
- **Zero-code for agents:** put `npx -y @jdogo/mcp-proxy` in front of an MCP server. With the data in one message, written as the proxy writes it, coding agents answered every question in every format, and JDogo cost **29.0% less** than minified JSON in Claude Code and used **18.6%** and **12.1%** fewer input tokens in Codex and Antigravity.

### What's in JDogo

| Part | What it gives you | Where |
|---|---|---|
| **Smaller:** the format | Lossless, JSON-compatible, about half the tokens; the same bytes from 11 languages | [SDKs](https://jdogo.dev/docs/sdks), [format guide](https://jdogo.dev/docs/format) |
| **Exact:** compute | The model writes a one-line query; JDogo computes it over every row, names the rows and checks the result | Every SDK; [grounded compute](https://jdogo.dev/docs/grounded-compute) |
| **Current:** deltas and fresh answers | Later calls send only what changed; in long agent sessions, answers say how old their data is and can be refreshed (opt-in) | [Context sync](https://jdogo.dev/docs/context), [fresh answers](https://jdogo.dev/docs/mcp#fresh-answers-in-long-sessions-44-opt-in) |
| **MCP proxy:** all of it, no code | One command in front of any MCP server: compact results, handles with exact `jdogo_ctx` answers, delta sync, `lens` for data files, `init` / `doctor` / `report` | [jdogo-mcp-proxy](https://github.com/jdogo-dev/jdogo-mcp-proxy), [official MCP registry](https://registry.modelcontextprotocol.io) |
| **Evidence** | Token and round-trip tests, model and agent benchmarks, long agent sessions, one-command reproduction, a browser playground | [Benchmarks](https://jdogo.dev/benchmarks), [reproduce](https://jdogo.dev/docs/reproduce), [playground](https://jdogo.dev/playground) |

---

## Try it in 10 seconds

**Zero-code MCP proxy** (Claude Code, Cursor, Claude Desktop, Codex):

```bash
npx -y @jdogo/mcp-proxy -- <your MCP server command>
npx -y @jdogo/mcp-proxy --adaptive -- <server>   # 4.0: large tables stay in the proxy, the model asks for exact answers
```

**Or in your codebase** (Python · TypeScript · Java · Kotlin · Go · Rust · C# · Dart · Swift · PHP · Ruby):

```python
import jdogo

text = jdogo.encode(rows)            # send this to your LLM or service
assert jdogo.decode(text) == rows    # every value back, byte-exact
```

```typescript
import { encode, decode } from "jdogo";

const text = encode(rows);
const back = decode(text);           // deep-equal to rows
```

```java
String text = JDogo.encode(rows);
Object back = JDogo.decode(text);
```

---

## How it works

<p align="center">
  <img src="docs/images/readme/demo-compress.gif" alt="Animated demo: JSON collapsing into compact JDogo from 121 tokens down to 67 tokens" width="100%">
</p>

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/images/readme/how-it-works-dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="docs/images/readme/how-it-works-light.svg">
    <img alt="How JDogo works: JSON to column-compressed JDogo for LLMs and services" src="docs/images/readme/how-it-works.svg" width="100%">
  </picture>
</p>

Instead of repeating every key, quote, and brace on every object, JDogo writes the shape once in a header and compresses repetitive columns automatically. Five records, as `encode` writes them:

```text
@id+,name,role,city,active
1001,Ada Lovelace,admin,London,true
1,Grace Hopper,editor,New York,true
1,Alan Turing,viewer,London,false
1,Katherine Johnson,editor,Hampton,true
1,Edsger Dijkstra,viewer,Austin,false
```

| Feature | What it does |
|---|---|
| `@id+,name,…` | Writes every key once per table instead of once per object. |
| `id+` / `ts+t3` | Delta-encodes sequences (from five rows on) and UTC timestamps (`+t` seconds, `+t3` milliseconds) into tiny steps. |
| Column forms | Hoists constants (`env=prod`), dictionaries (`level[INFO\|WARN]`), shared prefixes/suffixes, and nested objects into the header. |
| Lossless values | Preserves exact types and precision: `"007"` stays text, `true` stays boolean, `null` stays distinct from missing. |
| JSON-compatible | Any valid JSON is already valid JDogo—every decoder accepts both. |

---

## Measured, not promised

Every chart below is generated directly from recorded 3.0.1 runs ([inspect every case](https://jdogo.dev/benchmarks); check them yourself with one command: [`benchmarks/REPRODUCE.md`](benchmarks/REPRODUCE.md)).

### 1. Prompt tokens (60 production payloads)

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/images/readme/tokens-dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="docs/images/readme/tokens-light.svg">
    <img alt="Prompt tokens across 60 production payloads: JDogo 111,674 vs TOON 161,677 vs JSON 240,541" src="docs/images/readme/tokens.svg" width="100%">
  </picture>
</p>

### 2. Between services: wire size & lossless round trips

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/images/readme/wire-dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="docs/images/readme/wire-light.svg">
    <img alt="Wire size after gzip across 200 payloads: JDogo 332 KB vs Avro 417 KB vs JSON 480 KB" src="docs/images/readme/wire.svg" width="100%">
  </picture>
</p>

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/images/readme/lossless-dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="docs/images/readme/lossless-light.svg">
    <img alt="Exact round trips across 200 torture cases: JDogo 200, JSON 200, YAML 200, TOON 192, Avro 161" src="docs/images/readme/lossless.svg" width="100%">
  </picture>
</p>

Serve JDogo to clients that ask for it and JSON to everyone else, one endpoint at a time:

| Framework | Setup |
|---|---|
| FastAPI | `app.add_middleware(FastAPIMiddleware)` from `jdogo.integrations` |
| Express | `app.use(expressMiddleware())` from `jdogo/integrations` |
| Spring Boot | add `dev.jdogo:jdogo-spring-boot-starter` |

Clients send `Accept: application/jdogo`; full guide: [jdogo.dev/docs/use-transfer](https://jdogo.dev/docs/use-transfer).

### 3. Exact answers with `ask()`

Models read JDogo about as accurately as JSON and TOON (**364 vs. 369 and 365 of 370**, no significant difference) from **40% fewer input tokens** than JSON. For counting and totals, `ask()` lets the model write a short expression from a schema card and evaluates it locally:

<p align="center">
  <img src="docs/images/readme/demo-ask.gif" alt="Animated demo: jdogo.ask() using a schema card and local compute to get 250/250 exact answers at 94% fewer tokens" width="100%">
</p>

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/images/readme/answers-dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="docs/images/readme/answers-light.svg">
    <img alt="Counting and totals answered right: JDogo ask() 250/250 vs models reading rows 222/250" src="docs/images/readme/answers.svg" width="100%">
  </picture>
</p>

```python
res = jdogo.ask("How many orders are pending?", orders, llm=call_model)
res.answer      # 3
res.expression  # count where status = "pending"
res.row_refs    # [1002, 1004, 1006]
res.check       # "passed" (verified by a second independent evaluator)
```

### 4. Coding agents (supporting evidence)

With the data in one message, written exactly as `@jdogo/mcp-proxy` writes it, every format solved every question in all three agents, and JDogo cost or used less than every other format. Records and method: [`benchmarks/agent-tasks/RESULTS-chat.md`](benchmarks/agent-tasks/RESULTS-chat.md).

With real MCP tools that return large tables, the proxy's 4.0 adaptive mode cost 40% to 90% less per correct answer than returning the whole table as TOON or JSON in Codex, Claude Code (Claude Haiku) and Antigravity (Gemini), 720 runs ([results](https://jdogo.dev/docs/benchmarks#mcp-proxy-adaptive-mode-in-agent-clis-december-2026)).

In 24-turn sessions where the data changed every turn, agents using the proxy's handles with the 4.4 refresh policy answered 316 of 432 questions correctly against 182 with raw JSON (Claude Haiku, about half the cost per correct answer) and 90 of 96 against 76 (Codex, about the same cost). Simulated workloads; one pre-registered goal was missed and Gemini was not tested ([results](https://jdogo.dev/benchmarks#lsTitle), [data](https://github.com/jdogo-dev/jdogo/tree/bench/long-session/scripts/bench/long_session/results/l2)).

<p align="center">
  <img src="docs/images/readme/demo-mcp-proxy.gif" alt="Animated demo: @jdogo/mcp-proxy rewriting MCP tool results into JDogo with live savings report" width="100%">
</p>

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/images/readme/agents-dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="docs/images/readme/agents-light.svg">
    <img alt="Chat benchmark in coding agents, JDogo against minified JSON: Claude Code -29.0% cost, Codex -18.6% and Antigravity -12.1% input tokens; every format solved every question" src="docs/images/readme/agents.svg" width="100%">
  </picture>
</p>

---

## JDogo vs. JSON vs. TOON

| Capability | JSON | TOON 4.4 | **JDogo 3.0** |
|---|:---:|:---:|:---:|
| Tokens (60 production payloads, `o200k`) | 240,541 | 161,677 | **111,674** |
| Exact round trips (200 torture cases) | 200 | 192 | **200** |
| Keys written once per table | — | ✓ | **✓** |
| Step, timestamp (`+t3`), prefix, constant & dict columns | — | — | **✓** |
| Auto-fallback to JSON when cheaper (`optimize()`) | — | — | **✓** |
| Exact local compute with double-check (`ask()`) | — | — | **✓** |
| Drop-in MCP proxy (`npx @jdogo/mcp-proxy`) | — | — | **✓** |

---

## 11 languages, byte-identical

Every SDK implements **Spec 2.3.2** (including expansion-bomb limits) and is cross-fuzzed against every other SDK on every build.

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/images/readme/sdk-speed-dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="docs/images/readme/sdk-speed-light.svg">
    <img alt="JDogo 3.0.1 codec throughput across all 10 SDKs" src="docs/images/readme/sdk-speed.svg" width="100%">
  </picture>
</p>

| Language | Install | Scope | Repo |
|---|---|---|---|
| **Python** 3.9+ | `pip install jdogo` | Full (`encode`, `decode`, `optimize`, `ask`, stream, pandas, FastAPI/Flask) | [jdogo-python](https://github.com/jdogo-dev/jdogo-python) |
| **TypeScript / JS** | `npm install jdogo` | Full (`encode`, `decode`, `optimize`, `ask`, stream, Express, Vercel AI) | [jdogo-js](https://github.com/jdogo-dev/jdogo-js) |
| **Java 17+ / Kotlin** | `dev.jdogo:jdogo-core:3.1.1` | Full (Core, AI, Spring Boot, Jackson, Kotlin, MCP, CLI) | [jdogo-java](https://github.com/jdogo-dev/jdogo-java) |
| **MCP Proxy** 4.0 | `npx -y @jdogo/mcp-proxy` | Zero-code proxy for Claude Code, Cursor, Claude Desktop, Codex; `--adaptive` keeps large tables in the proxy | [jdogo-mcp-proxy](https://github.com/jdogo-dev/jdogo-mcp-proxy) |
| **Rust** 1.75+ | `cargo add jdogo` | Codec + `serde` + limits | [jdogo-rust](https://github.com/jdogo-dev/jdogo-rust) |
| **C# / .NET** 8+ | `dotnet add package JDogo` | Codec + limits | [jdogo-csharp](https://github.com/jdogo-dev/jdogo-csharp) |
| **Go** 1.22+ | `go get github.com/jdogo-dev/jdogo-go/v3` | Codec + limits | [jdogo-go](https://github.com/jdogo-dev/jdogo-go) |
| **Dart / Flutter** | `dart pub add jdogo` | Codec + limits | [jdogo-dart](https://github.com/jdogo-dev/jdogo-dart) |
| **Swift** 5.9+ | SPM `jdogo-swift` `3.1.1` | Codec + limits | [jdogo-swift](https://github.com/jdogo-dev/jdogo-swift) |
| **PHP** 8.1+ | `composer require jdogo/jdogo` | Codec + limits | [jdogo-php](https://github.com/jdogo-dev/jdogo-php) |
| **Ruby** 3.1+ | `gem install jdogo` | Codec + limits | [jdogo-ruby](https://github.com/jdogo-dev/jdogo-ruby) |

---

## When NOT to use JDogo

- **Single tiny objects (< ~100 tokens):** The one-line prompt instruction costs more than the keys saved. Use `optimize()`—it measures both and automatically sends JSON when JSON is cheaper.
- **Structured LLM output:** Use JDogo for data you send *to* models. For model responses, keep your provider's native JSON Schema mode.
- **Schema-governed binary RPC:** If both sides already share `.proto` / Avro schemas and sub-millisecond encode latency matters more than wire size or readability, stick with Protobuf or Arrow.

---

<details>
<summary><strong>Contributing, hub layout & local development</strong></summary>

This hub repository pins [jdogo-spec](https://github.com/jdogo-dev/jdogo-spec) and all 10 SDK repositories as git submodules, and houses the cross-language fuzzers, benchmark harnesses, playground API (`api.jdogo.dev`), and README image generator.

```bash
git clone --recurse-submodules https://github.com/jdogo-dev/jdogo
cd jdogo
mvn -q install
npm ci --prefix sdk/typescript && npm run build --prefix sdk/typescript
python3 scripts/fuzz_codecs.py --count 200
python3 scripts/build_readme_images.py --check
```

- Website, docs, and playground UI: [jdogo-website](https://github.com/jdogo-dev/jdogo-website)
- Format specification & conformance vectors: [jdogo-spec](https://github.com/jdogo-dev/jdogo-spec)
- Contributing & releases: [CONTRIBUTING.md](CONTRIBUTING.md) · [RELEASING.md](RELEASING.md)
- Security advisories: [Report a vulnerability](https://github.com/jdogo-dev/jdogo/security/advisories/new)

What is in this repository:

| Path | What |
|---|---|
| `spec/`, `sdk/<language>` | The spec and all ten SDKs as submodules, pinned to the versions CI tests together |
| `jdogo-playground` | The api.jdogo.dev server behind the website's playground |
| `jdogo-benchmarks`, `benchmarks/` | Benchmark harness and every recorded result |
| `examples/` | Runnable demos: Spring Boot data exchange, AI context, two-agent context sync |
| `scripts/` | Cross-language fuzzers, evidence and README image builders, release script, CI checks |
| `deploy/`, `docker/`, `Jenkinsfile` | Kubernetes, Docker Compose with HTTPS, and the jdogo.dev pipeline |

</details>

## License

[Apache-2.0](LICENSE)
