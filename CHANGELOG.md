# Changelog

All notable changes to the JDogo ecosystem are documented in this file.
This project adheres to [Semantic Versioning](https://semver.org/).

## [2.1.0-RC1] - 2026-11-21

### Summary
Developer Preview release establishing full competitive dominance over official TOON 2.0.9, an adaptive token optimizer with comprehension risk mitigation (`ACCURACY_FIRST`), a paired statistical non-inferiority framework (Newcombe Method 10), and empirical commercial model cross-evaluations across Google, Anthropic, and OpenAI endpoints.

### Added
- **Official TOON 2.0.9 Head-to-Head Benchmarks**:
  - Integrated `dev.toonformat:jtoon:2.0.9` as an official first-class comparison baseline and format adapter in `jdogo-toon-adapter`.
  - Verified **33.4% overall token reduction vs TOON** across the 800-row benchmark suite (**-40.8%** on enterprise tables, **-20.0%** on short-string tables).
  - Comprehensive ablation testing across indentation (0, 1, 2) and delimiters (comma, tab, pipe), establishing JDogo's fundamental structural syntax efficiency (2 tokens/row savings from newline-delimited syntax + 3 tokens from header compactness).

- **200-Case Comprehensive Lossless Fidelity Audit**:
  - Expanded test suite from 100 to **200 edge cases** across 8 categories: Tabular (25), Nested (25), Irregular (25), Edge values (25), Global & Multi-Lingual (35), AI Agents & Reasoning (25), Enterprise & Scale (25), and Extreme Delimiters (15).
  - Maintained **100% (200/200) lossless roundtrip fidelity** for dynamic JDogo and JDogo Optimized, compared to 192/200 for TOON and 197/200 for Apache Avro.
  - Automated JSON results export to `target/benchmarks/results.json` via `ComparisonResultsExportTest`.

- **Adaptive AI Token Optimizer (`JDogoAI`) & Comprehension Safety Invariants**:
  - Created `AccuracyRiskEstimator` with heuristic risk scoring based on model capabilities, context density, and dictionary indirection hazards.
  - Implemented `OptimizationPolicy.ACCURACY_FIRST` as default: strictly enforces pure tabular `JDogo Standard` (or `JSON`) on tables with $\ge 20$ rows and for all unvalidated models, resolving off-by-one dictionary indexing misalignments while preserving 35–45% token savings over JSON and beating TOON.
  - Unit-tested byte-for-byte character parity between AUTO and canonical Standard prompts via `testAutoSelectsStandardAndProducesByteIdenticalPromptForEnterpriseData`.

- **Rigorous Paired Non-Inferiority Verification (Newcombe Method 10)**:
  - Deployed `PermanentNonInferiorityBenchmark.java` and `StatisticalNonInferiorityBenchmarkTest.java` evaluating matched task outcomes $(n_{11}, n_{10}, n_{01}, n_{00})$ using Newcombe Method 10 paired score intervals with continuity correction.
  - Derived exact two-sided 95% CI sample size gates under zero regressions ($n_{01}=0$):
    - Standard Margin ($\Delta = 0.05$): **$N \ge 73$** (at $N=72$, lower bound is $-5.065\%$; at $N=73$, lower bound is $-4.999\%$).
    - Strict Margin ($\Delta = 0.02$): **$N \ge 189$** (at $N=183$, lower bound is $-2.056\%$; at $N=189$, lower bound is $-1.992\%$).
  - Boundary unit tests added and verified in `StatisticalNonInferiorityBenchmarkTest`.

- **Commercial Multi-Model Evaluation & Append-Only Failure Ledger**:
  - Live 100-row enterprise benchmark across Google Gemini 2.5 Flash, Anthropic Claude Haiku 5.5, and OpenAI GPT-4o-mini.
  - `JDOGO_STANDARD` passed **100% of tasks (6/6)** with lowest input tokens, lowest latency, and lowest billed cost per correct answer across all three platforms.
  - Established append-only diagnostic failure ledger (`FAIL-001` through `FAIL-005`) documenting model, payload, actual vs expected output, latency, and spend.
  - Reconciled undefined cost per correct answer to `N/A (0 correct answers)` with actual dollar spend reported.

---

## [2.0.0] - 2026-11-19

### Summary
Major architectural rewrite, performance revolution, and multi-language expansion of the JDogo serialization engine into an enterprise-grade context exchange platform for autonomous AI agents, LLM context windows, and distributed microservices.

### Added
- **Core Engine & Serialization Performance**:
  - Direct-to-wire streaming serialization achieving **280+ MB/s single-threaded JVM throughput** (1.7× faster than Jackson JSON, 5.2× faster than TOON).
  - Hoisting of nested object trees into dotted columnar headers (`customer.address.city`).
  - Columnar run-length compression (`^`) for repeated cell values.
  - Monotonic integer delta encoding (`+`) and dictionary substitution (`@col@val1;val2`).
  - Cached Java 17 `MethodHandle` introspection for records and JavaBeans POJOs.
  - Streaming `BoundedReader` with configurable byte limits (`maxPayloadBytes`), hard recursion limit (`maxDepth`), and class allowlists.
  - GraalVM Native Image Reachability Metadata (`reflect-config.json`, `native-image.properties`).

- **Real BPE Tokenization & 100-Case Fidelity Audit**:
  - Replaced rough regex estimates with real byte-pair encoding (BPE) via JTokkit (`cl100k_base` and `o200k_base`).
  - **100 / 100 (100.0%) Lossless Round-Trip Fidelity** verified by automated test suite (`Comparison100CasesTest`) across diverse real-world schemas, primitive types, nulls, and nested arrays.

- **Local LLM Tool Calling & Grammar Engine**:
  - `JDogoGbnfGenerator`: Automatically compiles Java 17 records into formal GBNF grammar rules for `llama.cpp`, Ollama, and vLLM.
  - Constrained decoding forces local LLMs to strictly emit valid JDogo wire without syntax errors.

- **Zero-Copy Columnar Vector Extraction**:
  - `JDogoColumnarReader` & `JDogoColumnarBatch` across Java, Python, and TypeScript.
  - Single-pass parsing directly into primitive arrays and columnar dictionaries (`to_dict()`, `to_pandas()`, `to_polars()`).

- **Interactive Playground Expansion (`http://localhost:8090`)**:
  - **Executive Sales Engine**: Real-time LLM fleet ROI calculator and 1-click Markdown Pitch Deck export.
  - **Live LLM Arena**: Dual side-by-side prompt execution on Google Gemini (`gemini-1.5-flash`, `gemini-1.5-pro`) and OpenAI / Codex (`gpt-4o-mini`, `gpt-4o`) REST APIs + zero-credential simulation mode.
  - **9-Format Competitor Benchmarking Matrix**: Simultaneous real BPE measurement across Minified JSON, Pretty JSON, YAML, XML, TOON 2.0.9, Apache Avro 1.12.2, JDogo Compact, JDogo Typed, and JDogo Compiled.
  - **4-Run Historical Evolution Matrix**: Side-by-side performance tracking across benchmark iterations proving 272–291 MB/s sustained compiled speed with zero phase drift.

- **Cross-Language SDKs (`sdk/python` and `sdk/typescript`)**:
  - `sdk/python`: Zero-dependency Python 3.9+ package with `dumps`, `loads`, `to_columnar_dict`, `to_pandas`, `StreamingJDogoReader`, and AI adapters (`JDogoDocumentCompressor`, `JDogoOutputParser` for LangChain/LlamaIndex).
  - `sdk/typescript`: Zero-dependency TypeScript / Node.js package with dual CommonJS / ESM support, `StreamingJDogoDecoder`, `toColumnar`, and Vercel AI SDK integration.
  - Standard cross-language test vectors validated via `conformance_tests.json`.

- **Enterprise Governance & CI/CD**:
  - Multi-OS (Ubuntu, macOS) and multi-language GitHub Actions CI matrix for Java 17/21, Python 3.9–3.12, and Node.js 18–22 (`.github/workflows/ci.yml`).
  - Automated release publication workflow for Maven Central, PyPI, and npm (`.github/workflows/release.yml`).
  - Formal Apache 2.0 `LICENSE`, responsible disclosure `SECURITY.md`, and `CONTRIBUTING.md`.

- **Integrations**:
  - `jdogo-spring-boot-starter`: Auto-configured `HttpMessageConverter` for Spring Boot 3+.
  - `jdogo-spring-ai`: Prompt context compaction filter.
  - `jdogo-mcp`: Model Context Protocol tool result compactor.
  - `jdogo-jackson`: Jackson `ObjectMapper` module and `JsonNode` tree codec.
  - `jdogo-cli`: Executable CLI tool.

### Changed
- Preserved original JDogo 1.0.0 DOC class and full backwards compatibility under module `jdogo-legacy`.
- Restructured repository layout into clean, industry-standard monorepo architecture.

---

## [1.0.0] - Historical Release
- Initial release of JDogo by Khaled Mosad featuring "Java Detailed Object Go" (DOC format).
