# JDogo — Target Architectural Specification

**Document Version:** 2.0.0-ARCH  
**Date:** November 2026  
**Auditor Role:** Principal Software Architect & Java Library Engineer  
**Focus:** Layered system architecture, separation of concerns, public API stability, and zero-overhead execution

---

## 1. Architectural Principles & Boundary Separation

A primary mandate of JDogo 2.0 is preserving the purity and independence of its core serialization capabilities while establishing an advanced, decoupled layer for AI context management:

```
+-----------------------------------------------------------------------------------+
|                            APPLICATION / AGENT WORKFLOWS                          |
|         (Spring Boot 3, Spring AI, Anthropic MCP, LangChain, Vercel AI SDK)       |
+-----------------------------------------+-----------------------------------------+
                                          |
        +---------------------------------+---------------------------------+
        |                                                                   |
        v                                                                   v
+-------------------------------+                         +---------------------------------+
|      AI CONTEXT PLATFORM      |                         |    HIGH-THROUGHPUT SERIALIZER   |
|   (jdogo-context, jdogo-ai)   |                         |   (jdogo-formats, jdogo-schema) |
+-------------------------------+                         +---------------------------------+
| • ContextSnapshot (v1, v2...) |                         | • Compact Tabular Codec         |
| • Atomic ContextDelta (+/-)   |                         | • Typed Codec (@fields)         |
| • ContextDiffEngine           |                         | • Streaming Bounded Parser      |
| • Tenant-Isolated Redis Store |                         | • JDBC Schema Registry          |
| • Token Estimators & Budgets  |                         | • MethodHandle Introspection    |
+-------------------------------+                         +---------------------------------+
        |                                                                   |
        +---------------------------------+---------------------------------+
                                          |
                                          v
+-----------------------------------------------------------------------------------+
|                                  JDOGO CORE & API                                 |
|                         (jdogo-api, jdogo-core, jdogo-schema)                     |
|  • Public Contracts: JDogoMapper, JDogoConfig, TypeReference                      |
|  • Introspection Engine: Cached ClassDescriptors & MethodHandle Invokers          |
|  • Safety Core: BoundedReader, Recursion Guard, Polymorphic Allowlist             |
+-----------------------------------------------------------------------------------+
```

### Guiding Principles
1. **Decoupled General Serialization**: Core serialization (`jdogo-core`, `jdogo-formats`, `jdogo-schema`) has **zero dependencies** on AI frameworks, vector databases, or context engines. It is an ultra-fast, general-purpose serialization engine.
2. **Context Engine as an Add-on Layer**: `jdogo-context` and `jdogo-ai` consume `jdogo-api` and `jdogo-core` just like any external application would.
3. **No External Framework Coupling**: Core modules require only standard Java 17 LTS and SLF4J. No Jackson, Spring, or external heavy libraries exist in core hot paths.

---

## 2. Multi-Module Reactor Dependencies & Boundaries

```mermaid
graph TD
    subgraph Core Layer
        API[jdogo-api] --> SCHEMA[jdogo-schema]
        API --> CORE[jdogo-core]
        SCHEMA --> CORE
    end

    subgraph Formats Layer
        CORE --> COMPACT[jdogo-compact]
        CORE --> TYPED[jdogo-typed]
        CORE --> JSON[jdogo-json]
        CORE --> TOON[jdogo-toon-adapter]
        CORE --> JACKSON[jdogo-jackson]
    end

    subgraph AI & Context Layer
        API --> CONTEXT_CORE[jdogo-context-core]
        CONTEXT_CORE --> CONTEXT_STORE[jdogo-context-store]
        CONTEXT_CORE --> REDIS_STORE[jdogo-context-store-redis]
        CORE --> TOKENIZER[jdogo-tokenizer]
        TOKENIZER --> OPTIMIZER[jdogo-optimizer]
    end

    subgraph Enterprise & Integrations
        API --> SB[jdogo-spring-boot-starter]
        OPTIMIZER --> SPRING_AI[jdogo-spring-ai]
        OPTIMIZER --> MCP[jdogo-mcp]
        SCHEMA --> SCHEMA_JDBC[jdogo-schema-jdbc]
    end

    subgraph Tooling & Delivery
        OPTIMIZER --> CLI[jdogo-cli]
        CONTEXT_CORE --> CLI
        OPTIMIZER --> PLAYGROUND[jdogo-playground]
        LEGACY[jdogo-legacy]
    end
```

---

## 3. Public API Contract & Stability Guarantees

The public API is strictly encapsulated in package `com.jdogo.api`:

### 3.1 Primary Entry Point: `JDogoMapper`
```java
package com.jdogo.api;

public interface JDogoMapper {
    // Serialization
    String encode(Object obj);
    void encode(Object obj, Writer writer);
    byte[] encodeToBytes(Object obj);

    // Deserialization
    <T> T decode(String text, Class<T> targetClass);
    <T> T decode(String text, TypeReference<T> typeReference);
    <T> T decode(Reader reader, Class<T> targetClass);
    <T> T decode(Reader reader, TypeReference<T> typeReference);

    // Configuration & Metadata
    JDogoConfig getConfig();
    FormatMode getFormatMode();
}
```

### 3.2 Configuration Engine: `JDogoConfig`
Immutable builder pattern with safe production defaults:
```java
JDogoConfig config = JDogoConfig.builder()
    .formatMode(FormatMode.COMPACT)
    .maxPayloadBytes(50 * 1024 * 1024)   // 50 MB hard stream ceiling
    .maxDepth(64)                        // 64 levels recursion ceiling
    .maxCollectionSize(100_000)          // 100k items collection limit
    .allowedPolymorphicPrefixes(List.of("java.", "com.mycompany."))
    .build();

JDogoMapper mapper = JDogoCoreMapper.create(config);
```

---

## 4. Reflection & Introspection Engine

To achieve maximum throughput without runtime bytecode generation libraries (such as ByteBuddy or CGLIB), JDogo uses Java 17 `java.lang.invoke.MethodHandle` trees cached in [`ClassIntrospector.java`](file:///home/genius/__Z/Workspaces/Dogo_Workspace/jdogo/jdogo-core/src/main/java/com/jdogo/core/reflect/ClassIntrospector.java):

```mermaid
sequenceDiagram
    participant App as Application
    participant Introspector as ClassIntrospector
    participant Cache as ConcurrentHashMap
    participant Handle as MethodHandle Invoker
    participant Object as Target Instance

    App->>Introspector: introspect(Class<T>)
    Introspector->>Cache: get(clazz)
    alt Cache Miss
        Introspector->>Introspector: Inspect RecordComponents or Getters/Setters
        Introspector->>Introspector: MethodHandles.Lookup.unreflectConstructor() / unreflect()
        Introspector->>Cache: put(clazz, ClassDescriptor)
    end
    Cache-->>App: ClassDescriptor<T>
    App->>Handle: invokeExact(targetInstance)
    Handle->>Object: Direct memory invocation
    Object-->>App: Return property value
```

### Advantages Over Traditional Reflection:
1. **Zero Access Checks**: `MethodHandle` undergoes access checks once upon creation; subsequent invocations execute at JIT-compiled near-native speed.
2. **First-Class Java Record Support**: Canonical constructor resolution automatically maps tabular pipe-separated columns directly to immutable record constructor arguments.
3. **GraalVM Native Image Ready**: Reflection descriptors are deterministically populated, allowing seamless native compilation with pre-generated reachability metadata.

---

## 5. Concurrency, Memory Predictability & Thread-Safety

1. **Immutability of Codecs and Mappers**: `JDogoCoreMapper`, `JDogoConfig`, `ClassDescriptor`, and `FieldDescriptor` are completely immutable and thread-safe. A single `JDogoMapper` instance can be shared across all worker threads.
2. **Buffer Recycling**: Serializers utilize thread-local or pooled `StringBuilder` allocations with pre-sized capacities calculated from record schemas, reducing GC churn during 100k+ batch serialization.
3. **Stream Boundary Guarantees**: Deserialization via `Reader` reads via bounded streaming buffers, preventing memory exhaustion when reading from high-latency network sockets.
