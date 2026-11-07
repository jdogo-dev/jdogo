# Changelog

All notable changes to the JDogo ecosystem are documented in this file.
This project adheres to [Semantic Versioning](https://semver.org/).

---

## [2.0.0] - 2026-11-07

### Summary
Major architectural rewrite and modernization of the JDogo serialization engine into an enterprise-grade, multi-module ecosystem and stateful context exchange platform for distributed systems and LLMs.

### Added
- **Core Engine**:
  - Replaced legacy reflection with cached Java 17 `MethodHandle` introspector for records and JavaBeans POJOs.
  - Streaming `BoundedReader` and configurable byte limits (`maxPayloadBytes`).
  - Hard recursion ceiling (`maxDepth`) and polymorphic class allowlists.
  - GraalVM Native Image Reachability Metadata (`reflect-config.json`, `native-image.properties`).
- **Wire Formats**:
  - `COMPACT`: Tabular header (`@col1,col2\nval1|val2`) eliminating redundant field names in collections.
  - `TYPED`: Self-describing schema directives (`!JDOGO/2 @mode TYPED @schema S#1 @fields id:uuid|name:str`).
  - `JSON`: High-speed streaming JSON codec.
  - `TOON`: Bidirectional adapter for Tabular Object Oriented Notation.
  - Dynamic `Map` and untyped collection encoding/decoding without predefined classes.
- **AI & Context Management**:
  - `jdogo-tokenizer`: Regex BPE token estimation for OpenAI `cl100k_base` and `o200k_base`.
  - `jdogo-optimizer`: Dynamic candidate selection, audit logging, and prompt enhancement.
  - `jdogo-context-core`: Snapshot-and-delta synchronization (`SNAPSHOT`, `DELTA`, `REFERENCE`, `RESET`, `RESYNC`).
  - `jdogo-context-store`: In-memory multi-tenant store with TTL expiration.
  - `jdogo-context-store-redis`: Distributed Redis store with TTL, tenant isolation, and version indexing.
- **Schema Management**:
  - `jdogo-schema`: Schema definition builder, evolution rules (`BACKWARD`, `FORWARD`, `FULL`), SHA-256 fingerprinting.
  - `jdogo-schema-jdbc`: Persistent ANSI SQL schema registry with automatic DDL table creation.
- **Cross-Language SDKs**:
  - `sdk/python`: Zero-dependency Python 3.9+ SDK with `dumps`, `loads`, `calculate_savings`, `optimize_prompt`, and AI adapters (`JDogoDocumentCompressor`, `JDogoOutputParser`, `wrap_tool_function` for LangChain, LlamaIndex, DSPy).
  - `sdk/typescript`: Zero-dependency TypeScript/Node/Browser SDK with `StreamingJDogoDecoder`, `decodeStream` async generators for reactive streaming LLM tokens, and npm tarball distribution.
- **Integrations & Tooling**:
  - `jdogo-spring-boot-starter`: Auto-configured `HttpMessageConverter` for Spring Boot 3 with dual-format content negotiation showcase.
  - `jdogo-spring-ai`: Compaction filter for Spring AI prompt contexts.
  - `jdogo-mcp`: Model Context Protocol tool result compactor.
  - `jdogo-jackson`: Jackson `ObjectMapper` module and `JsonNode` tree codec (`JDogoTreeCodec`).
  - `jdogo-cli`: Executable CLI tool with subcommands `compact`, `decode`, `tokens`, `diff`, `schema`, `validate`, and `benchmark`.
  - `jdogo-playground`: Embedded interactive studio with live token gauge, Delta Diff visualizer tab, code export modal, and schema inspector.
- **Benchmarks & Demos**:
  - `jdogo-benchmarks`: Empirical test suite demonstrating up to 42.3% token savings over Minified JSON and 9.1% over TOON.
  - Wire compression benchmarks confirming JDogo+GZIP and JDogo+Deflate reduce compressed payloads by an additional 26.8% - 29.3% over JSON+GZIP and JSON+Deflate.
  - 100,000-row stress test achieving 520,000+ records/sec throughput.
  - Python and JavaScript AI agent flight booking integration demos.

### Changed
- Preserved original JDogo 1.0.0 DOC class and full backwards compatibility under module `jdogo-legacy`.
- Upgraded baseline requirement to Java 17 LTS.

---

## [1.0.0] - Historical Release
- Initial release of JDogo by Khaled Mosad featuring "Java Detailed Object Go" (DOC format).
