# JDogo — AI Context Platform Specification

**Document Version:** 2.0.0-CONTEXT  
**Date:** November 2026  
**Auditor Role:** AI Context Engineering Architect & Distributed Systems Specialist  
**Target Focus:** Context snapshots, atomic deltas, reference resolution, token optimization, and security boundaries

---

## 1. Product Vision & Architectural Mandate

In multi-agent systems and LLM pipelines, autonomous agents continuously exchange conversational histories, retrieved knowledge chunks (RAG), tool execution results, and operational task states. Standard approaches either resend massive JSON states on every turn (wasting up to 70% of context windows and incurring heavy token costs) or rely on unversioned ad-hoc patches.

JDogo introduces a formal, version-pinned **AI Context Layer** (`jdogo-context-core`, `jdogo-context-store`, `jdogo-ai`) designed around three core primitives:
1. **SNAPSHOT (Full State)**: An immutable, cryptographically fingerprinted representation of complete state at version $V_n$.
2. **DELTA (Incremental State)**: An atomic, directional transition vector representing mutations between version $V_n$ and $V_{n+1}$.
3. **REFERENCE (State Pointer)**: A verifiable reference pointer resolving to a pinned snapshot across distributed agents without resending the underlying state payload.

---

## 2. Core Primitive A: Context Snapshot

A `ContextSnapshot` encapsulates complete agent state at a specific point in time:

### 2.1 Object Model
```java
package com.jdogo.context.core;

public record ContextSnapshot(
    String contextId,             // Unique conversation / task context ID
    String tenantId,              // Multi-tenant boundary identifier
    long version,                 // Monotonically increasing version counter
    long timestamp,               // Unix epoch millisecond timestamp
    Map<String, Object> state,    // Complete state payload
    String stateHash              // SHA-256 deterministic digest of state
)
```

### 2.2 Wire Layout
```
!JDOGO/2 @mode SNAPSHOT @context ctx-agent-982 @v 4 @tenant tenant-prod @hash a8f2d4e6...
@fields task_id:string,status:string,active_step:string,items_count:int32
task-102|IN_PROGRESS|STEP_ANALYSIS|45
```

### 2.3 Deterministic Hashing
To prevent state desynchronization, `stateHash` is generated via canonical tree traversal: keys are sorted lexicographically, scalar values are serialized into standard UTF-8 representations, and an incremental SHA-256 digest is produced.

---

## 3. Core Primitive B: Context Delta

When an agent executes an action (e.g. modifies a task status or appends a tool output), resending the entire state is wasteful. A `ContextDelta` expresses only the net mutations.

### 3.1 Object Model
```java
package com.jdogo.context.core;

public record ContextDelta(
    String contextId,             // Target context identifier
    String tenantId,              // Tenant scope
    long baseVersion,             // Required base version (must match current state version)
    long targetVersion,           // Target version after application
    Map<String, Object> added,    // Newly introduced attributes
    Map<String, Object> updated,  // Modified attributes
    Set<String> removed,          // Deleted attributes
    String deltaHash              // Digest over baseVersion + targetVersion + changes
)
```

### 3.2 Wire Layout (`!JDOGO/2 @mode DELTA`)
```
!JDOGO/2 @mode DELTA @context ctx-agent-982 @base 4 @target 5 @tenant tenant-prod
+new_metric=98.6
~status=COMPLETED
-obsolete_flag
```
- `+field=value`: New attribute inserted.
- `~field=value`: Existing attribute mutated.
- `-field`: Attribute removed.

### 3.3 Conflict Detection & Atomic Application
Applying a delta to a snapshot in [`ContextDiffEngine.java`](file:///home/genius/__Z/Workspaces/Dogo_Workspace/jdogo/jdogo-context/jdogo-context-core/src/main/java/com/jdogo/context/core/ContextDiffEngine.java) enforces strict transactional invariants:
1. **Base-Version Verification**: If `snapshot.version() != delta.baseVersion()`, the operation is aborted with a `VersionConflictException`.
2. **Atomic In-Memory Mutation**: Changes are staged into a cloned mutable state map.
3. **Target Version Increment**: The new snapshot is assigned `delta.targetVersion()` and a new cryptographic `stateHash` is calculated.

```mermaid
sequenceDiagram
    participant AgentA as Agent Alpha (Planner)
    participant Engine as ContextDiffEngine
    participant Store as RedisContextStore
    participant AgentB as Agent Beta (Executor)

    AgentA->>Store: load("tenant-prod", "ctx-1")
    Store-->>AgentA: ContextSnapshot (v4)
    AgentA->>AgentA: Mutate state (status=COMPLETED)
    AgentA->>Engine: diff(snapshotV4, modifiedState, targetVersion=5)
    Engine-->>AgentA: ContextDelta (base=4, target=5)
    AgentA->>Store: saveDelta(delta)
    AgentA->>AgentB: Transmit ContextDelta (wire size: 68 bytes)
    AgentB->>Engine: apply(snapshotV4, delta)
    Engine-->>AgentB: Reconstructed ContextSnapshot (v5)
```

---

## 4. Core Primitive C: Context Reference

In distributed multi-agent systems, agents frequently operate over large read-only contexts (e.g., enterprise knowledge bases, codebases, or catalogs). Transmitting these repeatedly degrades network and token throughput.

### 4.1 Reference Contract
A `ContextReference` provides an immutable pointer:
```
!JDOGO/2 @mode REF @context ctx-kb-docs-2026 @v 12 @tenant tenant-prod @hash e3b0c442...
```

### 4.2 Trustworthy Resolution Protocol
References are resolved through [`ContextReferenceResolver`](file:///home/genius/__Z/Workspaces/Dogo_Workspace/jdogo/jdogo-context/jdogo-context-core/src/main/java/com/jdogo/context/core/ContextReferenceResolver.java):
```java
public interface ContextReferenceResolver {
    Optional<ContextSnapshot> resolve(
        ContextReference ref,
        SecurityContext callerSecurityContext
    );
}
```
**Strict Resolution Invariants**:
1. **Tenant Isolation**: The resolver verifies that `callerSecurityContext.getTenantId().equals(ref.getTenantId())`. Cross-tenant reference resolution throws `SecurityException`.
2. **Cryptographic Validation**: After loading from cache or storage, the resolved snapshot's `stateHash` is validated against `ref.getHash()`. Any hash mismatch aborts resolution.
3. **No Arbitrary Remote Resolution**: JDogo **never** performs automatic arbitrary external HTTP/URL fetching. Resolution must be handled by an embedding application adapter backed by a local store or authorized VPC service.

---

## 5. Agent Context Capabilities: Projection, Redaction & Token Budgeting

Module `jdogo-ai` equips autonomous agents with structured context management:

### 5.1 Context Projection & Field Filtering
Before sending context to an LLM, agents project relevant fields while filtering internal orchestration metadata:
```java
ContextSnapshot projected = contextEngine.project(
    fullSnapshot,
    List.of("task_id", "status", "deliverables") // Exclude internal execution traces
);
```

### 5.2 Token Budget Estimation & Optimization
Using BPE token estimators ([`ModelTokenizer.java`](file:///home/genius/__Z/Workspaces/Dogo_Workspace/jdogo/jdogo-ai/jdogo-tokenizer/src/main/java/com/jdogo/ai/tokenizer/ModelTokenizer.java)), JDogo calculates precise token counts across target model families:
- `cl100k_base` (GPT-4, GPT-3.5)
- `o200k_base` (GPT-4o)
- Claude & Gemini token proxies

```java
TokenAudit audit = JDogoOptimizer.evaluate(payload, OptimizationStrategy.MINIMUM_TOKENS);
System.out.println("JSON tokens: " + audit.jsonTokens());
System.out.println("JDogo tokens: " + audit.jdogoTokens());
System.out.println("Token reduction: " + audit.tokenReductionPct() + "%");
```

---

## 6. Critical Security Boundary Principle

> [!IMPORTANT]
> **Data Representation vs. Authorization Enforcement**:  
> JDogo is an efficient structured data serialization and context-management framework. It **MUST NOT** claim to provide identity authentication, delegated authorization, access control, or runtime policy enforcement simply because security fields (`tenantId`, `callerId`, `signature`) appear in its envelopes.  
> All access control and policy validation are the strict responsibility of the embedding application or a dedicated authorization platform (such as Autheto).
