# JDogo 2.1 Architecture Specification

## 1. System Vision & Architectural Objectives
JDogo 2.1 delivers an enterprise-grade serialization engine designed specifically for high-throughput microservices and token-efficient Large Language Model (LLM) agent architectures.

The architecture addresses the fundamental triad of serialization performance:
1. **Model-Input Token Efficiency**: Outperform both compact JSON and TOON on real Byte Pair Encoding (BPE) vocabularies.
2. **Runtime Throughput & Scalability**: Exceed standard Jackson JSON streaming throughput while operating in strictly bounded ($1.0 - 2.0\text{ MB}$) heap memory.
3. **Lossless Type Fidelity**: Maintain 100% roundtrip fidelity across primitive types, big numbers (`BigInteger`, `BigDecimal`), nested collections, edge cases, and cross-language SDKs (Java, Python, TypeScript).

```
                      +---------------------------------------+
                      |          JDogo 2.1 Ecosystem          |
                      +---------------------------------------+
                                          |
         +--------------------------------+--------------------------------+
         |                                |                                |
         v                                v                                v
+------------------+             +------------------+             +------------------+
| JDogo AI Engine  |             | Streaming Engine |             | Multi-Lang SDKs  |
| - Adaptive Opt   |             | - Lock-Free I/O  |             | - Java 17+       |
| - Multi-Candidate|             | - Fast Primitives|             | - Python 3.10+   |
| - Fallback Guard |             | - 1.0 MB Heap RAM|             | - TypeScript 5+  |
| - Provider Adapts|             | - 510k rec/s     |             | - 100% Lossless  |
+------------------+             +------------------+             +------------------+
```

---

## 2. Core Architectural Components

### A. The Adaptive Serialization Optimizer (`JDogoAI`)
The optimizer (`com.jdogo.ai.JDogoAI`) is a multi-strategy serialization engine that dynamically analyzes payload characteristics, table density, and model comprehension risk to select the optimal representation based on the user's policy:

```java
OptimizationResult result = JDogoAI.optimize(data, OptimizationOptions.builder()
    .policy(OptimizationPolicy.ACCURACY_FIRST) // Safe default: guarantees zero index confusion
    .objective(OptimizationObjective.MIN_TOKENS)
    .targetModel("google/gemini-2.5-flash")
    .includeInstruction(true)
    .allowFallbackToJson(true)
    .build());

// Produce canonical, byte-for-byte verified model prompt
String prompt = result.formatPrompt("Find the status of user 42");
```

#### Optimization Policies:
- `ACCURACY_FIRST` (**Default**): Prioritizes model comprehension safety. Uses `AccuracyRiskEstimator` to assess payload density. Any tabular dataset with $\ge 20$ rows is strictly prohibited from numeric dictionary indirection, falling back to pure columnar `DocCodec.encodeStandard(data)` or compact JSON.
- `COMPRESSION_FIRST`: Aggressively seeks minimum token footprint via dictionary and prefix transforms, intended for short lists (< 20 rows) or specialized fine-tuned models.

#### Optimization Objectives:
- `MIN_TOKENS`: Prioritizes smallest total prompt tokens (data tokens + format instruction tokens).
- `MAX_THROUGHPUT`: Selects highest serialization speed (bypasses heavy candidate analysis).
- `MIN_MEMORY`: Streaming tabular representation avoiding buffer allocation.
- `BALANCED`: Balances token density, encoding speed, and fidelity.

#### Candidate Generation & Evaluation Pipeline:
1. **Candidate 1: JDOGO_STANDARD**: Schema hoisting (`@schema=k1,k2`), zero-indentation tabular rows via `DocCodec.encodeStandard(data)`. Zero dictionary headers, zero prefix tags (`^`), zero deltas (`+`).
2. **Candidate 2: JDOGO_OPTIMIZED**: Evaluates string frequency tables. If categorical repetition exists and comprehension risk is low, hoists repeated strings into `@dict=v1,v2` with integer references (`$0, $1`).
3. **Candidate 3: FORCE_JSON**: Generates compact JSON.
4. **Candidate 4: FORCE_TOON**: Formats as TOON tabular format (`[count]{k1,k2}:\n  v1,v2`).
5. **Instruction Calibration**: Format instructions are dynamically tailored:
   - Standard concise instruction: 14 tokens (`"JDogo: '@' header, rows newline-separated, '~' null."`).
   - Dictionary instruction: 18 tokens (`"JDogo: '@' header (dictionary '@v1;v2' indexed 0,1..), rows newline-separated, '~' null."`).
6. **Negative Delta Guard**: If the payload is small (e.g., 1 row) and the format instruction cost exceeds data savings, the optimizer automatically falls back to raw JSON (`FORCE_JSON`) with 0 instruction tokens.
7. **Byte-for-Byte Prompt Parity**: `OptimizationResult.formatPrompt(question)` generates prompts character-identical to canonical `JDOGO_STANDARD` for exact token parity.

#### Statistical Non-Inferiority Assurance:
To ensure the optimizer's safe defaults preserve model comprehension in production, candidates are benchmarked against matched paired contingency tables using **Newcombe Method 10** confidence intervals:
- Standard Margin ($\Delta = 0.05$): Requires minimum $N \ge 73$ concordant evaluations.
- Strict Margin ($\Delta = 0.02$): Requires minimum $N \ge 189$ concordant evaluations.

### B. High-Performance Synchronous Streaming Pipeline (`JDogoStreamWriter`)
To recover from earlier 2.0 throughput deficits and surpass Jackson JSON, the streaming layer was re-architected:
1. **Elimination of Monitor Locks**: Removed per-row `synchronized` contention, eliminating monitor locking overhead for single-writer pipeline threads. Following standard JVM I/O patterns (e.g. `java.io.BufferedWriter`, Jackson `JsonGenerator`), each writer instance is designed for single-thread buffered stream execution, achieving maximum throughput without monitor overhead.
2. **Direct Primitive Formatting**: Specialized `formatInt(int)` and `formatLong(long)` routines write characters directly into output buffers without allocating temporary `java.lang.String` or `java.lang.Integer` objects.
3. **Zero-Intermediate String Path**: `writeDirectString(String)` traverses the string in-place, escaping delimiters on-the-fly and writing directly to the underlying `Writer`.
4. **Empirically Bounded Heap Footprint**: Data is flushed periodically without buffering row collections in memory, operating with **1.0 MB** heap allocation over 50,000 continuous records. Formal multi-fork JMH microbenchmarks and allocation profiling over 100k and 1M records are scheduled for the GA milestone.

### C. LLM Evaluation Harness & Multi-Provider Architecture
Located in `jdogo-benchmarks`, the evaluation harness provides a decoupled architecture for testing LLM comprehension:

```
                  +---------------------------+
                  |    LLMEvaluationHarness   |
                  +---------------------------+
                                |
          +---------------------+---------------------+
          |                     |                     |
          v                     v                     v
+--------------------+ +--------------------+ +--------------------+
| OfflineDryRunAdapt | | GenericOpenAIAdapt | |  Anthropic /       |
| (Local Tokenizer)  | | (GPT-4o, etc.)     | |  Gemini Adapters   |
+--------------------+ +--------------------+ +--------------------+
```

- **Modular Adapters**: Implements `LLMProviderAdapter` with standard request/response mapping and model metadata.
- **Dry-Run Mode**: Offline verification using exact BPE tokenizer calculations without making outbound network requests or consuming paid API credits.
- **10 Core Reasoning Tasks**: Evaluates comprehension across real-world query patterns:
  1. Tabular Schema Extraction
  2. Exact Key-Value Lookup
  3. Filter Rows by Multiple Criteria
  4. Aggregate Sum and Average
  5. Sort Table by Numeric Field
  6. Join Simulation between Tables
  7. Missing Value Imputation
  8. Boolean Logic & Complex Conditions
  9. Anomaly Detection in Numeric Outliers
  10. Code Generation from Structured Schema

---

## 3. Schema & Wire Syntax Specification

### Tabular Format:
```
@schema=id,name,role,status
1,Alice,Engineer,ACTIVE
2,Bob,Manager,ACTIVE
3,Charlie,Designer,INACTIVE
```

### Tabular with Dictionary Compression:
```
@schema=id,name,role,status
@dict=Engineer,ACTIVE,Manager,Designer,INACTIVE
1,Alice,$0,$1
2,Bob,$2,$1
3,Charlie,$3,$4
```

### Delta Synchronization Payload:
```
@diff=update
/users/0/status:SUSPENDED
/users/1/role:Director
```

---

## 4. Cross-Language Conformance Architecture
Fidelity across language boundaries is maintained by continuous cross-language tests:
- **Java**: `com.jdogo.core.doc.DocCodec`
- **Python**: `jdogo_codec.py` / `test_jdogo.py` (41 unit tests)
- **TypeScript**: `src/codec.ts` / `tests/conformance.test.ts` (16 unit tests)
- **Test Invariants**:
  - `decode(encode(v)) == v` (100% identity preservation)
  - Numeric fidelity: IEEE 754 float precision, arbitrary-precision decimals, integer boundaries ($[-2^{63}, 2^{63}-1]$).
  - Delimiter escaping: commas, colons, newlines, quotes, and backslashes properly escaped and unescaped.
