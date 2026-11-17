# JDogo — Next Implementation Phase: Detailed Execution Plan

**Document Version:** 2.0.0-EXEC  
**Date:** November 2026  
**Auditor Role:** Principal Software Architect & Lead Engineer  
**Focus:** Granular, prioritized task list for immediate implementation and verification

---

## 1. Executive Context & Immediate Focus

With the core 27-module architecture, security hardening (commit `b5b380e`), and multi-language SDKs fully verified and passing 100% of tests, the immediate next engineering phase focuses on **formalizing wire-level cryptographic envelopes (Phase P4)**, **publishing the formal EBNF grammar (Phase P1)**, and **packaging the independent Autheto integration mock demo (Phase P4 & 11)**.

This document provides a precise, ordered task list that any software engineer or autonomous coding agent can execute immediately without re-architecting the system.

---

## 2. Ordered Implementation Task List

### Task 1: Publish Formal EBNF Wire Specification
- **Target File**: [`docs/specification/JDOGO_GRAMMAR.ebnf`](file:///home/genius/__Z/Workspaces/Dogo_Workspace/jdogo/docs/specification/JDOGO_GRAMMAR.ebnf)
- **Objective**: Formally define the context-free grammar for JDogo 2.0 covering:
  - Magic headers (`!JDOGO/2 @mode <MODE>`)
  - Schema definitions (`@fields col1:type1,col2:type2`)
  - Compact row delimiters and escape sequences
  - Delta grammar (`+key=val`, `~key=val`, `-key`)
  - Reference pointers (`@mode REF @context <id> @v <v> @hash <hash>`)
- **Definition of Done**: A valid, complete W3C-compliant EBNF file committed to `docs/specification/`.

---

### Task 2: Standard Cryptographic Context Envelope Codec
- **Target Module**: `jdogo-context/jdogo-context-core`
- **Target Class**: `com.jdogo.context.core.ContextEnvelopeCodec.java`
- **Objective**: Serialize and deserialize signed context envelopes using standard format headers:
  ```
  !JDOGO/2 @mode ENVELOPE @context <ctxId> @v <version> @tenant <tenantId>
  @digest SHA-256:<hexDigest>
  @signature Ed25519:<issuerId>:<base64Signature>
  ---
  <payload>
  ```
- **Methods to Implement**:
  - `public String encodeEnvelope(ContextSnapshot snapshot, String issuerId, String signatureAlg, byte[] signature)`
  - `public ParsedEnvelope decodeEnvelope(String text)`
  - `public boolean verifyDigest(ParsedEnvelope envelope)`
- **Unit Tests**:
  - `ContextEnvelopeCodecTest.java`: Verify that modifying a single byte in the payload causes `verifyDigest()` to return `false`.

---

### Task 3: Independent Autheto Mock Authorization Showcase
- **Target Module**: `jdogo-examples`
- **Target Class**: `com.jdogo.example.AuthetoIntegrationShowcase.java`
- **Objective**: Provide an end-to-end runnable demonstration of the decoupled Autheto integration contract without requiring Autheto as a maven dependency:
  1. An agent initializes a structured task context (`ContextSnapshot` v1).
  2. The application registers a `ContextAccessAuthorizer` callback that checks for an active tenant mandate.
  3. When an authorized caller requests context resolution, the authorizer succeeds and JDogo emits the snapshot.
  4. When an unauthorized caller (mismatched tenant) attempts resolution, a `SecurityException` is thrown before any state deserialization occurs.
  5. Generate a `ContextDelta` for a task update, apply it atomically, verify the new SHA-256 state hash, and compare wire bytes against standard JSON.
- **Definition of Done**: Runnable Java main class and automated JUnit 5 test in `jdogo-examples` passing with 0 errors.

---

### Task 4: Kotlin-Idiomatic Extension Module (`jdogo-kotlin`)
- **Target Module**: `jdogo-integrations/jdogo-kotlin`
- **Objective**: Provide first-class Kotlin developer experience using reified type parameters:
  ```kotlin
  package com.jdogo.kotlin

  inline fun <reified T> JDogoMapper.decode(text: String): T =
      decode(text, object : TypeReference<T>() {})

  inline fun <reified T> JDogoMapper.decodeList(text: String): List<T> =
      decode(text, object : TypeReference<List<T>>() {})
  ```
- **Definition of Done**: Clean Maven module with Kotlin compiler plugin, unit tests in `JDogoKotlinTest.kt` passing.

---

### Task 5: Docker Containerization for Playground & Redis
- **Target Files**:
  - `Dockerfile`: Multi-stage build packaging `jdogo-playground-2.0.0-SNAPSHOT.jar` on Eclipse Temurin 17 JRE Alpine.
  - `docker-compose.yml`: Pairs the playground studio on port 8090 with a Redis 7.2 Alpine container with healthchecks and persistent volumes.
- **Definition of Done**: Running `docker compose up -d` boots the web playground and Redis context store, accessible via browser.

---

## 3. Strict Verification & Acceptance Criteria

For this phase to be deemed complete:
1. `mvn clean test` must pass across all reactor modules with **0 failures and 0 errors**.
2. Python SDK tests (`python3 -m unittest`) must pass 16/16 tests.
3. TypeScript tests (`npm test`) must pass with 0 errors.
4. No production source code outside of designated new classes may be broken or have backward compatibility compromised.
5. All security boundaries (bounded reads, depth guards, tenant isolation) must remain active and validated.
