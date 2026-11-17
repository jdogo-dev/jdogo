# JDogo — Autheto Integration Architecture & Interface Contract

**Document Version:** 2.0.0-AUTHETO  
**Date:** November 2026  
**Auditor Role:** Enterprise Security Architect & Integration Engineer  
**Focus:** Decoupled integration contract, external authorization hooks, reference resolution, and threat scenarios

---

## 1. Architectural Philosophy: Absolute Decoupling

**Autheto** is an independent enterprise platform for decentralized identity, agent authorization mandates, and zero-trust policy enforcement.

### The Decoupling Mandate:
1. **JDogo Must Remain 100% Independent**: JDogo core (`jdogo-core`, `jdogo-context`, `jdogo-api`) has **zero compile-time or runtime dependencies on Autheto**. JDogo can be deployed as an open-source serialization and context library without Autheto installed.
2. **Adapter Pattern**: Integration is achieved through an external bridge library: `autheto-jdogo-adapter`, which depends on JDogo's public interfaces (`com.jdogo.api.*` and `com.jdogo.context.core.*`).
3. **Strict Separation of Concerns**: JDogo formats, parses, and hashes structured context; Autheto evaluates whether a specific agent identity is authorized to access, mutate, or transmit that context.

```
+-------------------------------------------------------------+
|                     AUTHETO PLATFORM                        |
|  (Decentralized Identity, Mandates, Policy Enforcement Engine) |
+------------------------------+------------------------------+
                               |
                               v
+-------------------------------------------------------------+
|                   AUTHETO JDOGO ADAPTER                     |
|  • Implements JDogo's ContextReferenceResolver              |
|  • Enforces Autheto Mandate Tokens                          |
|  • Injects & Verifies Ed25519 Context Envelope Signatures   |
+------------------------------+------------------------------+
                               |
                               v
+-------------------------------------------------------------+
|                     JDOGO PUBLIC SDK                        |
|  • Pure Data Representation & Context Synchronization       |
|  • ContextSnapshot, ContextDelta, ContextDiffEngine         |
|  • Wire Codecs (Compact, Typed) & Bounded Parsers           |
+-------------------------------------------------------------+
```

---

## 2. Public Extension Contracts in JDogo

JDogo exposes clean SPI (Service Provider Interface) extension points for external authorization platforms:

### 2.1 Context Reference Resolver Hook
When an agent encounters a `ContextReference` (`!JDOGO/2 @mode REF @context ctx-123 @tenant tenant-a`), it invokes the registered resolver:

```java
package com.jdogo.context.core;

@FunctionalInterface
public interface ContextAccessAuthorizer {
    /**
     * Invoked prior to loading or resolving any context state.
     *
     * @param tenantId Target tenant boundary
     * @param contextId Unique context identifier
     * @param operation Read, Mutate, or Delete operation
     * @param callerSecurityContext Ambient security context supplied by application
     * @throws SecurityException if access is denied by external policy
     */
    void authorizeAccess(
        String tenantId,
        String contextId,
        ContextOperation operation,
        Object callerSecurityContext
    );
}
```

### 2.2 Context Envelope Security Metadata
JDogo provides standard, unopinionated metadata slots in `ContextSnapshot` and `ContextDelta` for cryptographic envelopes:

```java
public record ContextEnvelopeHeader(
    String formatVersion,       // "!JDOGO/2"
    String contextId,           // "ctx-agent-44"
    String tenantId,            // "tenant-acme"
    long version,               // 5L
    String digestAlgorithm,     // "SHA-256"
    String payloadDigest,       // Hex-encoded state digest
    String issuerId,            // Optional agent identity / Autheto DID
    String signatureAlgorithm,  // e.g. "Ed25519" or "ES256"
    String signatureBytes       // Base64-encoded cryptographic signature
) {}
```
**JDogo's Responsibility**: Serialize, parse, and verify the deterministic `payloadDigest`.  
**Autheto Adapter's Responsibility**: Verify the `signatureBytes` against the `issuerId`'s public key and evaluate whether the issuer holds a valid authorization mandate.

---

## 3. Threat Scenarios & Security Boundaries

| Threat Scenario | Attack Vector | Mitigation Boundary |
|---|---|---|
| **1. Cross-Tenant Context Poisoning** | Attacker supplies `tenantId="tenant-b"` while authenticated as `tenant-a` to access private snapshots. | **JDogo**: Validates identifier delimiters.<br>**Autheto Adapter**: Rejects request if ambient security token does not match target `tenantId`. |
| **2. Delta Tampering** | Attacker intercepts `ContextDelta` in transit and alters `~salary=150000` to `~salary=999999`. | **JDogo**: Verifies `deltaHash` matches reconstructed change vector.<br>**Autheto Adapter**: Verifies cryptographic envelope signature before applying delta. |
| **3. State Desynchronization (Split-Brain)** | Attacker replays an old delta with `baseVersion=1` against a context currently at `version=5`. | **JDogo**: `ContextDiffEngine` strictly enforces `snapshot.version() == delta.baseVersion()`, throwing `VersionConflictException`. |
| **4. Arbitrary Remote File Inclusion** | Attacker crafts a `ContextReference` pointing to `file:///etc/passwd` or `https://malicious.org`. | **JDogo**: Does **not** perform network or filesystem fetches.<br>**Autheto Adapter**: Resolves references strictly through tenant-isolated storage (Redis or SQL). |

---

## 4. Cross-Project Integration Testing Protocol

When the `autheto-jdogo-adapter` is developed, integration verification must follow this automated matrix:
1. **Mock Security Context Test**: Execute snapshot serialization and delta application with a mock authorizer that permits authorized callers and throws `SecurityException` on forged tenant IDs.
2. **Signature Round-Trip Test**: Serialize a `ContextSnapshot`, sign it with standard Ed25519 keys via Autheto, parse in JDogo, verify digest, and confirm Autheto signature validation passes.
3. **Replay Rejection Test**: Confirm that an outdated delta is rejected by JDogo's base version validation before any state mutation can occur.
