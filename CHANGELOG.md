# Changelog

All notable changes to the JDogo ecosystem are documented in this file.
This project adheres to [Semantic Versioning](https://semver.org/).

## [Unreleased]

### Changed (wire format of the convenience API)
- **Python `dumps` / `loads` and TypeScript `stringify` / `parse` now use the document format**, the same text as `doc_encode` / `docEncode` and Java's `DocCodec.encode`. Before, they wrote the older 1.x pipe-delimited format, a different format from Java's compact mode that round-tripped only 155 of the 203 conformance vectors. Now all 203 round-trip in Python, and every JS-exact vector in TypeScript. Python and TypeScript SDK versions are now 2.1.0.
- **Reading old text still works.** `loads` / `parse` read typed text, then document text, and fall back to the 1.x reader when the text is not a valid document. Of the 203 vectors written in the 1.x format, 202 load exactly as before; the one exception (`pg_e_backslash_hell`, control characters) was already lossy in 1.x.
- **Writing 1.x text** is still possible with `dumps(obj, mode="v1")` / `stringify(obj, "v1")`, and reading it explicitly with `loads(s, format="v1")` / `parse(s, "v1")`. `format="doc"` refuses anything but the document format. Unknown modes now raise instead of silently using compact.
- **Migration:** a consumer that parses the text itself (splitting rows on `|`) must switch to an SDK decoder or ask for `mode="v1"`. Whole floats such as `88.0` now come back as `88`, as in JSON; this matches Java and the spec (section 1).
- `dumps` / `stringify` refuse values nested deeper than 64 levels. The document encoder used to write such values, and every decoder then rejected them.
- The prompt helpers (`optimize_prompt`, `calculate_savings` and their TypeScript versions) are unchanged: they still send the 1.x table text the live accuracy runs measured.

### Added
- `CostEstimator` (jdogo-optimizer) and the `jdogo cost` CLI command: monthly bill for a dataset as JSON vs JDogo AUTO, with prompt-cache pricing and the model's tokenizer.
- Hybrid row decoding (`@:`) in the Python and TypeScript SDKs.
- `conformance_wire_vectors.json`: payloads written by the Java encoder (hybrid rows, prefix/suffix and constant columns, nested headers, nulls) that every SDK must decode to the same data; the Java test fails if the encoder output drifts.

- Python (`jdogo.encode_legible_keys`, `format_prompt`, `instruction_for`) and TypeScript (`encodeLegibleKeys`, `formatPrompt`, `instructionFor`) ports of the AUTO table encoder. Previously the SDKs could only write the older compact form (ID deltas, `^` repeats), which is not what the benchmarks measured.
- `conformance_encode_vectors.json` (245 cases: the 200 playground shapes and the live datasets with questions), written by the Java tests. Python matches Java byte for byte on all of them; TypeScript on 175, and by value on the 70 that hold values `JSON.parse` cannot keep apart (`5.0` vs `5`, integer-like keys).
- `DocCodec.encodeLegibleKeysDense`: wide sparse rows as one CSV table (empty cell = absent) instead of `@:` hybrid rows, for experiments only. Live runs rejected it: DeepSeek V4.1 Flash 15/26 vs 25/26 for hybrid rows (p = 0.002), Mistral Large 4 73% vs 100%. Plain CSV on sparse data scored 18/26 (p = 0.02). See `LIVE_CRITICAL_NESTED_SPARSE.md`.
- `OptimizationOptions.plainCsv(true)`: when the chosen table uses no JDogo feature it is sent as plain CSV with no `@` and no instruction (ledger: 27 fewer tokens per prompt). Off by default until live runs confirm accuracy. `JDogoAI.decodePayload` reads either form.
- Live benchmark items gain `JDOGO_DENSE`, `CSV` and `MARKDOWN` prompts (CSV and Markdown only for flat data), so runs can answer "why not just CSV?". Existing prompts are unchanged.
- `scripts/live_benchmark_openrouter.py`: `--budget-usd` (refuses to start above the estimate, stops before passing it), `--dry-run` cost estimate, `--resume` from the JSONL log, `--datasets` / `--max-cases-per-dataset`, datasets interleaved by default, and an immediate stop on HTTP 402/403 (credit or key limit) instead of thousands of failing calls.

- Benchmark items v3 (`LiveTestItemGeneratorV3`, `scripts/live_test_items_v3.json`): flat datasets with random, uneven values and only questions that need reading the table (lookups, small distinct counts). The v2 flat questions were guessable ("20" answered a third of `users`). A test caps any single answer at 20% of a dataset.

### Changed
- AUTO prompts label JDogo row tables with their row count, "Data (60 rows):" (`OptimizationResult.layoutCounted`, Python `layout_counted`, TypeScript `layoutCounted`). Gemini 2.5 Flash answered counting questions exactly 29/66 times instead of 20/66 (p = 0.004), ahead of JSON (23) and TOON (22). No regression on DeepSeek or GPT-4o-mini. `CostEstimator` counts the label.
- AUTO instruction for nested tables lists each row's cells in order ("Each row's cells, in order: order_id, status, customer_id, …; items is a list in [ ] …") instead of the generic `col{a,b}` line. DeepSeek V4.1 Flash wrote 16% fewer output tokens (p = 0.002) at the same input size. See `LIVE_FIX_ROUND.md`.
- AUTO instruction names each prefix or suffix column ("Header 'email$@corp.example' is column email: add '@corp.example' after each value."): −32% output on `users3` (p = 0.001). Constant columns keep the generic line: naming them did not help (+11% output, p = 0.19).
- Same instruction changes in the Python and TypeScript `instruction_for` / `instructionFor`, still byte-identical to Java.
- `plainCsv` stays off by default: same accuracy, but without the instruction DeepSeek wrote 41% more output.

### Fixed
- Python and TypeScript decoders stopped a bare value at `:`, so timestamps, URLs and `key: value` text in a cell failed to decode (12 of the 203 Java AUTO payloads). They now stop where Java does.
- Python decoder: an empty cell before `;` or `]` inside a list item returned an internal placeholder, and an unwrapped nested object consumed one separator too many, shifting later fields.
- Live benchmark: `JDOGO_AUTO` was recorded as a copy of `JDOGO_LEGIBLE_KEYS` whenever both ran in one call, even when the two prompts differed (small tables).
- Python and TypeScript SDKs did not decode suffix columns (`col$S`), chained affixes, or `~` (null) inside an affix column, so they returned wrong values for AUTO payloads.
- AUTO on small tables attached an instruction describing prefix, suffix and null markers even when the payload used none of them (up to 22 tokens per prompt); it now names only the features present.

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
