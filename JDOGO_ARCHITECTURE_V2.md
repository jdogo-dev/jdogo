# JDogo 2.0 / 2.1 Architecture & Technical Specification

## 1. Executive Architecture Summary

JDogo is an enterprise-grade, human-readable structured serialization format purpose-built for:
1. **AI Context & Prompt Token Minimization**: Hoists repetitive object schemas, common column prefixes, and low-cardinality enums to eliminate token bloat by **40%–61% over compact JSON** and **20%–41% over TOON**.
2. **High-Throughput JVM Streaming Pipelines**: Zero intermediate String allocation, bounded heap memory (**1.0 MB peak for 50,000 records**), and **510,000 rec/s** streaming throughput (+8.2% faster than Jackson).
3. **Lossless Roundtrip Fidelity**: **100.0% conformance (200 / 200 cases)** across all edge-case suites, preserving arbitrary precision `BigDecimal`/`BigInteger`, distinct `null` vs `missing` fields, and nested structures.
4. **Live Commercial LLM Comprehension**: 100% accuracy verified on commercial models (`gpt-4o-mini`, `gemini`, `claude`) using concise, high-density format instructions (14–18 tokens).

---

## 2. System Architecture & Module Map

```mermaid
graph TD
    App[User Application / LLM Client] --> JDogoAI[Unified JDogoAI Entry Point]
    JDogoAI --> ModeCheck{Optimization Mode?}
    ModeCheck -->|AUTO| ProfitCheck[Compute Exact Net BPE Tokens vs JSON]
    ModeCheck -->|FORCE_JDOGO| CoreCodec[DocCodec / ByteDocCodec]
    ModeCheck -->|FORCE_JSON| JsonBaseline[Compact Jackson JSON]
    
    ProfitCheck -->|Net Savings > 0| CoreCodec
    ProfitCheck -->|Instruction Overhead Exceeds Savings| JsonBaseline
    
    CoreCodec --> Hoisting[Schema Hoisting Engine]
    CoreCodec --> DictCodec[Column Dictionary & Prefix Hoisting]
    CoreCodec --> ASM[ASM Bytecode Compiler with Fallback]
    CoreCodec --> Streaming[ByteDocCodec Streaming I/O]
    
    Streaming --> BufferedIO[16KB BufferedWriter / JDogoStreamWriter]
    
    ContextEng[Context Engine] --> DiffEng[Recursive ContextDiffEngine]
    DiffEng --> Patches[Hierarchical JSON Pointer Patches]
```

### Module Responsibilities:
- `jdogo-core`: Core syntax parser, lossless scalar encoders, dynamic schema hoisting, and roundtrip decoders.
- `jdogo-ai/jdogo-tokenizer`: Exact BPE token counting powered by `jtokkit` (Java) and `tiktoken` (Python) supporting `o200k_base`, `cl100k_base`, and calibrated fallbacks.
- `jdogo-ai/jdogo-optimizer`: Unified `JDogoAI` API providing payload optimization, candidate evaluation, `AccuracyRiskEstimator` for table density analysis and model risk mitigation, `OptimizationPolicy` (`ACCURACY_FIRST` safe default vs `COMPRESSION_FIRST`), and prompt construction with parity guarantees.
- `jdogo-streaming`: High-throughput non-allocating streaming I/O (`ByteDocCodec`, `JDogoStreamReader`, `JDogoStreamWriter`).
- `jdogo-compiler`: Runtime ASM bytecode generation for compiled schema POJOs with safe fallback on heterogeneous arrays.
- `jdogo-context/jdogo-context-core`: Recursive JSON Pointer / dot-notation state diffing (`ContextDiffEngine`) and hierarchical patch management (`ContextEngine`).
- `jdogo-integrations`: Official Spring Boot Starter, Jackson Dataformat module, Kotlin DSL extensions, and Model Context Protocol (MCP) server.
- `sdk/python`: Python 3.10+ package with native `tiktoken` tokenization and compact JSON baselines.
- `sdk/typescript`: TypeScript 5+ package with Vercel AI SDK adapters and compact JSON baselines.

---

## 3. Syntax & Schema Hoisting Specification

JDogo eliminates repetitive map keys and common tokens through layered syntactic hoisting:

### 3.1 Standard Tabular Hoisting
```text
@id,name,role,salary
1,Alice,Admin,95000
2,Bob,Engineer,85000
3,Charlie,Designer,80000
```
- `@` denotes a tabular schema definition followed by comma-separated column names.
- Rows are newline-separated (`\n`), eliminating TOON's multi-token indentation tax (`\n  `).
- Values within rows are strictly ordered matching the schema header.
- `~` represents an explicit null value.

### 3.2 Column Prefix Hoisting
```text
@id,name^User_,email^user
1,1,1@company.com
2,2,2@company.com
```
- `^Prefix` in the schema header declares a common string prefix for that column.
- Row entries provide only the remainder, collapsing repeated token fragments.

### 3.3 Column Dictionary Deduplication
```text
@id,name,role@Engineer;Manager;Analyst;Admin,active
1,Alice,0,false
2,Bob,1,true
3,Charlie,2,false
```
- `@val0;val1;...` in the header defines an indexed dictionary for that column.
- Row entries use 0-indexed integer pointers, cutting multi-token string representations down to single-token integers.
- String literals containing `$0` or `$1` are safely quoted as string literals, completely preventing global collision.

---

## 4. LLM Prompt Instruction Design

To minimize prompt overhead while guaranteeing 100% comprehension, JDogo uses ultra-concise prompt instructions:

1. **Standard Tabular (14 tokens):**
   `JDogo: '@' header, rows newline-separated, '~' null.`
2. **Optimized Dictionary (18 tokens):**
   `JDogo: '@' header (dictionary '@v1;v2' indexed 0,1..), rows newline-separated, '~' null.`

Compared to legacy 32-token and TOON's descriptive instructions, JDogo's concise instructions reduce prompt overhead by **56%**, lowering the break-even crossover point to just 3–4 records.
