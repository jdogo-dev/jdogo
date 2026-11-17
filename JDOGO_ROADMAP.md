# JDogo — Next-Generation Development Roadmap (Phases P0 – P5)

**Document Version:** 2.0.0-ROADMAP  
**Date:** November 2026  
**Auditor Role:** Principal Software Architect & Product Lead  
**Scope:** Comprehensive phased engineering roadmap from core stabilization to enterprise ecosystem delivery

---

## Roadmap Overview

```mermaid
gantt
    title JDogo Engineering Roadmap (P0 - P5)
    dateFormat  YYYY-MM-DD
    section Core Precision
    P0: Core Serialization Stabilization     :done,    p0, 2026-11-01, 2026-11-05
    P1: Format Maturity & Wire Determinism   :active,  p1, 2026-11-06, 2026-11-12
    section AI & Context
    P2: AI Context Foundation & Snapshots   :         p2, 2026-11-13, 2026-11-19
    P3: Incremental Deltas & State Sync      :         p3, 2026-11-20, 2026-11-26
    section Enterprise Security & Distribution
    P4: Secure Context Exchange & Envelopes  :         p4, 2026-11-27, 2026-12-03
    P5: Multi-Platform SDKs & Ecosystem     :         p5, 2026-12-04, 2026-12-10
```

---

## Phase P0: Core Serialization Stabilization & Precision

### 1. Objective
Eliminate parser ambiguities, establish robust character escaping, enforce bounded streaming IO, and guarantee 100% round-trip fidelity for all standard Java primitives, Collections, Maps, and Java 17 Records.

### 2. Existing Relevant Code
- [`StringEscapeUtils.java`](file:///home/genius/__Z/Workspaces/Dogo_Workspace/jdogo/jdogo-core/src/main/java/com/jdogo/core/lexer/StringEscapeUtils.java)
- [`ClassIntrospector.java`](file:///home/genius/__Z/Workspaces/Dogo_Workspace/jdogo/jdogo-core/src/main/java/com/jdogo/core/reflect/ClassIntrospector.java)
- [`CompactFormatCodec.java`](file:///home/genius/__Z/Workspaces/Dogo_Workspace/jdogo/jdogo-formats/jdogo-compact/src/main/java/com/jdogo/format/compact/CompactFormatCodec.java)
- [`BoundedReader.java`](file:///home/genius/__Z/Workspaces/Dogo_Workspace/jdogo/jdogo-core/src/main/java/com/jdogo/core/mapper/JDogoCoreMapper.java)

### 3. Remaining Gaps
- Sub-bracketed object parsing for deeply nested collections within single tabular cells requires formal quote escaping.
- Non-string keys in maps (`Map<Integer, V>`) must preserve type information during round-trip.

### 4. Required Changes
- Implement optional quoted string tokens (`"..."`) in lexical scanner for text containing nested braces or semicolons.
- Enhance `TypeReference` generic type capture to support arbitrary map key-value pairs.

### 5. Proposed Interfaces
```java
public interface ScalarCodec<T> {
    String serialize(T value);
    T deserialize(String text);
    Class<T> getTargetType();
}
```

### 6. Compatibility Implications
100% backwards compatible. `jdogo-legacy` module isolates v1.0.0 behavior.

### 7. Testing
- Fuzz testing with property-based inputs (arbitrary UTF-8, null sequences, control characters).
- 100% round-trip coverage for all Java standard temporal and scalar types.

### 8. Performance Targets
- Serialization throughput: $\ge 1,000,000$ scalar objects / sec.
- Zero reflection allocation on hot paths.

### 9. Dependencies
None (Java 17 LTS standard runtime only).

### 10. Risks
Over-complicating the lexer could reduce raw parsing throughput.

### 11. Estimated Effort
Completed in Phase 1; 2 engineer-days for remaining edge-case polish.

### 12. Acceptance Criteria
- All 14 tests in `jdogo-compact` pass.
- Bounded reader rejects payloads $> 50$ MB with `SecurityLimitExceededException`.
- Zero memory leakage during continuous 100k row processing.

---

## Phase P1: Format Maturity, Strict Schemas & Wire Determinism

### 1. Objective
Formalize the JDogo wire specification (EBNF), implement deterministic canonical key sorting, establish schema fingerprinting (SHA-256), and support SQL/JDBC schema registries with evolution rules (`BACKWARD`, `FORWARD`, `FULL`).

### 2. Existing Relevant Code
- [`Schema.java`](file:///home/genius/__Z/Workspaces/Dogo_Workspace/jdogo/jdogo-schema/src/main/java/com/jdogo/schema/Schema.java)
- [`SchemaEvolutionValidator.java`](file:///home/genius/__Z/Workspaces/Dogo_Workspace/jdogo/jdogo-schema/src/main/java/com/jdogo/schema/SchemaEvolutionValidator.java)
- [`JdbcSchemaRegistry.java`](file:///home/genius/__Z/Workspaces/Dogo_Workspace/jdogo/jdogo-schema-jdbc/src/main/java/com/jdogo/schema/jdbc/JdbcSchemaRegistry.java)
- [`TypedFormatCodec.java`](file:///home/genius/__Z/Workspaces/Dogo_Workspace/jdogo/jdogo-formats/jdogo-typed/src/main/java/com/jdogo/format/typed/TypedFormatCodec.java)

### 3. Remaining Gaps
- Integration of schema fingerprinting directly into wire header (`@schema <id>#<fingerprint>`).
- Formal published EBNF grammar in repository root.

### 4. Required Changes
- Add schema ID and version headers to `TypedFormatCodec`.
- Generate `JDOGO_GRAMMAR.ebnf` reference document.

### 5. Proposed Interfaces
```java
public interface SchemaRegistry {
    void register(Schema schema);
    Optional<Schema> get(String schemaId, int version);
    void validateEvolution(String schemaId, Schema newSchema, EvolutionMode mode);
}
```

### 6. Compatibility Implications
Fully backwards-compatible; untyped `COMPACT` mode remains available for zero-overhead scenarios.

### 7. Testing
- Compatibility test suite testing `BACKWARD`, `FORWARD`, and `FULL` schema mutations.
- Multi-database tests for JDBC registry (PostgreSQL, MySQL, H2).

### 8. Performance Targets
- Schema lookup from cache $< 1$ microsecond.
- Fingerprint generation $< 5$ microseconds per schema.

### 9. Dependencies
`jdogo-schema-jdbc` requires standard JDBC driver at runtime; core remains dependency-free.

### 10. Risks
Schema registry network latency in distributed environments. Mitigated by local concurrent cache.

### 11. Estimated Effort
Completed in current branch; 1 engineer-day for EBNF publication.

### 12. Acceptance Criteria
- Registering an incompatible schema under `FULL` evolution throws `SchemaEvolutionException`.
- Database schema auto-creation scripts pass on PostgreSQL and H2.

---

## Phase P2: AI Context Foundation & Snapshots

### 1. Objective
Establish the foundational AI context layer: `ContextSnapshot`, state hashing, context projection, LLM token estimation (`cl100k_base`, `o200k_base`), and automated token optimization.

### 2. Existing Relevant Code
- [`ContextSnapshot.java`](file:///home/genius/__Z/Workspaces/Dogo_Workspace/jdogo/jdogo-context/jdogo-context-core/src/main/java/com/jdogo/context/core/ContextSnapshot.java)
- [`ModelTokenizer.java`](file:///home/genius/__Z/Workspaces/Dogo_Workspace/jdogo/jdogo-ai/jdogo-tokenizer/src/main/java/com/jdogo/ai/tokenizer/ModelTokenizer.java)
- [`JDogoOptimizer.java`](file:///home/genius/__Z/Workspaces/Dogo_Workspace/jdogo/jdogo-ai/jdogo-optimizer/src/main/java/com/jdogo/ai/optimizer/JDogoOptimizer.java)

### 3. Remaining Gaps
- Direct context projection DSL (`context.select("user.profile, orders[0:5]")`).
- Support for token budgeting constraints (`optimizeToBudget(payload, maxTokens=2000)`).

### 4. Required Changes
- Implement `ContextProjectionEngine` supporting JSONPath-style field pruning.
- Add `maxTokens` truncation heuristics to `JDogoOptimizer`.

### 5. Proposed Interfaces
```java
public interface ContextEngine {
    ContextSnapshot createSnapshot(String tenantId, String contextId, Map<String, Object> state);
    ContextSnapshot project(ContextSnapshot snapshot, List<String> fieldMask);
    TokenAudit auditTokens(Object payload, OptimizationStrategy strategy);
}
```

### 6. Compatibility Implications
Clean additive module `jdogo-context-core` with no impact on core serialization APIs.

### 7. Testing
- Token count parity tests comparing JDogo BPE estimator against official OpenAI tiktoken output.
- Deterministic hash verification across repeated snapshot creation.

### 8. Performance Targets
- Token estimation throughput $> 500,000$ tokens / sec.
- Context snapshot generation $< 50$ microseconds for 100-field state.

### 9. Dependencies
SLF4J API only.

### 10. Risks
BPE token regex complexity in Java. Mitigated by compiled cached patterns.

### 11. Estimated Effort
Completed in current branch; 3 engineer-days for projection DSL.

### 12. Acceptance Criteria
- Token reduction achieves $\ge 25\%$ savings vs standard JSON on tabular datasets.
- State hash verifies deterministically across JVM restarts.

---

## Phase P3: Incremental Context Engine (Deltas & References)

### 1. Objective
Deliver high-performance incremental state synchronization: atomic `ContextDelta` generation and application, base-version validation, conflict detection, and tenant-isolated distributed storage (Redis).

### 2. Existing Relevant Code
- [`ContextDelta.java`](file:///home/genius/__Z/Workspaces/Dogo_Workspace/jdogo/jdogo-context/jdogo-context-core/src/main/java/com/jdogo/context/core/ContextDelta.java)
- [`ContextDiffEngine.java`](file:///home/genius/__Z/Workspaces/Dogo_Workspace/jdogo/jdogo-context/jdogo-context-core/src/main/java/com/jdogo/context/core/ContextDiffEngine.java)
- [`RedisContextStore.java`](file:///home/genius/__Z/Workspaces/Dogo_Workspace/jdogo/jdogo-context/jdogo-context-store-redis/src/main/java/com/jdogo/context/store/redis/RedisContextStore.java)

### 3. Remaining Gaps
- Automated tombstone compaction for contexts with $> 100$ sequential deltas.
- Three-way delta merge for concurrent agent branches.

### 4. Required Changes
- Add `compactHistory(String tenantId, String contextId)` to `ContextStore`.
- Implement three-way state reconciliation when target versions diverge.

### 5. Proposed Interfaces
```java
public interface ContextStore {
    void save(ContextSnapshot snapshot);
    Optional<ContextSnapshot> load(String tenantId, String contextId);
    Optional<ContextSnapshot> loadVersion(String tenantId, String contextId, long version);
    void saveDelta(ContextDelta delta);
    List<ContextDelta> getDeltasBetween(String tenantId, String contextId, long fromV, long toV);
    boolean delete(String tenantId, String contextId);
}
```

### 6. Compatibility Implications
Additive module; wire delta mode clearly demarcated by `!JDOGO/2 @mode DELTA`.

### 7. Testing
- Concurrent version conflict tests.
- Redis multi-tenant isolation tests.
- Delta reconstruction integrity tests.

### 8. Performance Targets
- Delta diff computation $< 100$ microseconds for 500 attributes.
- Delta application $< 20$ microseconds.

### 9. Dependencies
Jedis or Lettuce for Redis store (provided optionally; defaults to concurrent in-memory store).

### 10. Risks
Network partition during distributed Redis delta writes. Mitigated by Redis Lua transactions or CAS version checks.

### 11. Estimated Effort
Completed in current branch; 3 engineer-days for three-way merge.

### 12. Acceptance Criteria
- Transmitting state mutations via `ContextDelta` consumes $< 15\%$ bytes of full snapshot.
- Applying delta with mismatched `baseVersion` strictly throws `VersionConflictException`.

---

## Phase P4: Secure Context Exchange & Autheto Adapter

### 1. Objective
Establish cryptographically verified context envelopes for agent-to-agent exchange, trusted vs application metadata demarcation, and decoupled integration hooks for Autheto mandate evaluation.

### 2. Existing Relevant Code
- [`ContextReferenceResolver.java`](file:///home/genius/__Z/Workspaces/Dogo_Workspace/jdogo/jdogo-context/jdogo-context-core/src/main/java/com/jdogo/context/core/ContextReferenceResolver.java)
- Key validation in [`RedisContextStore.java`](file:///home/genius/__Z/Workspaces/Dogo_Workspace/jdogo/jdogo-context/jdogo-context-store-redis/src/main/java/com/jdogo/context/store/redis/RedisContextStore.java)

### 3. Remaining Gaps
- Standard envelope wire layout parsing for signatures (`@sig alg=Ed25519 key=... bytes=...`).
- Decoupled `autheto-jdogo-adapter` sample module.

### 4. Required Changes
- Implement envelope codec supporting detached cryptographic signatures.
- Build mock Autheto authorization callback demo.

### 5. Proposed Interfaces
```java
public interface ContextSecurityProvider {
    ContextEnvelope sign(ContextSnapshot snapshot, PrivateKey signingKey);
    boolean verify(ContextEnvelope envelope, PublicKey verificationKey);
}
```

### 6. Compatibility Implications
Maintains complete independence; signature metadata is strictly optional.

### 7. Testing
- Forged signature rejection tests.
- Spoofed tenant ID rejection tests.
- Replay attack rejection tests.

### 8. Performance Targets
- Ed25519 signature verification $< 1$ millisecond.

### 9. Dependencies
Standard Java `java.security` (no proprietary cryptographic libraries).

### 10. Risks
Misattributing security policy responsibility to JDogo. Mitigated by clear documentation and architecture contracts.

### 11. Estimated Effort
4 engineer-days.

### 12. Acceptance Criteria
- Tampered delta payloads fail cryptographic verification before state mutation.
- Context access without valid tenant authorization throws `SecurityException`.

---

## Phase P5: Multi-Platform SDKs, Enterprise Ecosystem & Publishing

### 1. Objective
Package, test, benchmark, and publish the complete enterprise ecosystem across Java (Maven Central), Python (PyPI), TypeScript (npm), Spring Boot Starter, CLI fat jar, and Web Studio.

### 2. Existing Relevant Code
- Python SDK (`sdk/python/jdogo`)
- TypeScript SDK (`sdk/typescript/src`)
- Spring Boot Starter (`jdogo-integrations/jdogo-spring-boot-starter`)
- MCP Tool Compactor (`jdogo-integrations/jdogo-mcp`)
- Spring AI Prompt Advisor (`jdogo-integrations/jdogo-spring-ai`)
- CLI (`jdogo-cli`)
- Playground Web Studio (`jdogo-playground`)

### 3. Remaining Gaps
- Kotlin-idiomatic extension functions (`inline fun <reified T> JDogoMapper.decode(...)`).
- Final publishing to Maven Central, PyPI, and npm registries.

### 4. Required Changes
- Add `jdogo-kotlin` module with reified inline extension functions.
- Configure GPG signing profiles in `pom.xml` for Sonatype OSSRH.

### 5. Proposed Interfaces
```kotlin
// Kotlin extension interface
inline fun <reified T> JDogoMapper.decode(text: String): T = 
    decode(text, object : TypeReference<T>() {})
```

### 6. Compatibility Implications
Additive convenience extensions only.

### 7. Testing
- Full cross-language roundtrip tests (Python -> Java -> TypeScript).
- Spring Boot 3 autoconfiguration integration tests.

### 8. Performance Targets
- CLI cold start $< 200$ ms.
- Playground UI response latency $< 10$ ms.

### 9. Dependencies
Python 3.9+, Node.js 18+, Spring Boot 3.x.

### 10. Risks
Dependency version divergence across ecosystems. Mitigated by automated multi-language test suites.

### 11. Estimated Effort
Completed in current branch; 2 engineer-days for Kotlin module and registry staging.

### 12. Acceptance Criteria
- `mvn verify` completes with 0 errors across all 27 modules.
- Python wheel installs and passes 16 tests via pip.
- npm package builds and runs streaming decoders seamlessly.
