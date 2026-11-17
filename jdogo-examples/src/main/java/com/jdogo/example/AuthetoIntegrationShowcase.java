package com.jdogo.example;

import com.jdogo.ai.tokenizer.EncodingType;
import com.jdogo.ai.tokenizer.ModelTokenizer;
import com.jdogo.context.core.*;

import java.nio.charset.StandardCharsets;
import java.util.*;

/**
 * End-to-End demonstration of JDogo 2.0 AI Context Lifecycle & Autheto Integration Contract.
 * Demonstrates:
 * 1. Structured Task Context Snapshot creation and wire encoding.
 * 2. External authorization callback (ContextAccessAuthorizer) verifying tenant isolation without Autheto dependency.
 * 3. Incremental ContextDelta generation, wire serialization, and atomic application.
 * 4. Cryptographic envelope creation, SHA-256 digest verification, and simulated Ed25519 signature.
 * 5. Comparative measurement: bytes, latency, and LLM tokens (JSON vs JDogo Snapshot vs JDogo Delta).
 */
public class AuthetoIntegrationShowcase {

    public record ProviderOffer(String providerId, String model, double costPerToken, int latencyMs) {}

    public static class MockAuthetoMandate {
        private final String tenantId;
        private final String subjectId;
        private final Set<String> roles;

        public MockAuthetoMandate(String tenantId, String subjectId, Set<String> roles) {
            this.tenantId = tenantId;
            this.subjectId = subjectId;
            this.roles = roles;
        }

        public String getTenantId() { return tenantId; }
        public String getSubjectId() { return subjectId; }
        public boolean hasRole(String role) { return roles.contains(role); }
    }

    public static void main(String[] args) throws Exception {
        run();
    }

    public static Map<String, Object> run() throws Exception {
        System.out.println("=== JDogo 2.0 AI Context & Autheto Integration Contract Demonstration ===\n");

        // 1. Create Initial Structured Task Context
        Map<String, Object> initialState = new LinkedHashMap<>();
        initialState.put("task_id", "task-workflow-882");
        initialState.put("workflow", "autonomous-procurement");
        initialState.put("status", "INITIALIZED");
        initialState.put("step", "gather_offers");
        initialState.put("candidate_count", 3);
        initialState.put("created_at", 1700000000L);

        ContextSnapshot snapshotV1 = new ContextSnapshot(
                "ctx-procurement-1",
                "tenant-enterprise-a",
                1L,
                System.currentTimeMillis(),
                initialState
        );

        String snapshotWire = snapshotV1.toWireFormat();
        System.out.println("[1] Context Snapshot v1 Serialized (Wire Format):");
        System.out.println(snapshotWire);
        System.out.println("State Hash (SHA-256): " + snapshotV1.getStateHash());

        // 2. External Authorization SPI Demonstration (Autheto Adapter Simulation)
        ContextAccessAuthorizer authetoAuthorizer = (tenantId, contextId, operation, callerSecurityContext) -> {
            if (!(callerSecurityContext instanceof MockAuthetoMandate mandate)) {
                throw new SecurityException("Access Denied: Missing or invalid Autheto Mandate");
            }
            if (!mandate.getTenantId().equals(tenantId)) {
                throw new SecurityException("Cross-Tenant Access Denied: Mandate tenant '"
                        + mandate.getTenantId() + "' cannot access tenant '" + tenantId + "'");
            }
            if (!mandate.hasRole("AGENT_RUNNER") && !mandate.hasRole("ADMIN")) {
                throw new SecurityException("Access Denied: Subject lacks required AGENT_RUNNER role");
            }
        };

        // 2a. Authorized Call
        MockAuthetoMandate validMandate = new MockAuthetoMandate("tenant-enterprise-a", "agent-procure-bot", Set.of("AGENT_RUNNER"));
        authetoAuthorizer.authorizeAccess("tenant-enterprise-a", "ctx-procurement-1", ContextOperation.SNAPSHOT, validMandate);
        System.out.println("\n[2] Authorization Check Passed for valid Autheto mandate on tenant-enterprise-a");

        // 2b. Unauthorized Call (Tenant Mismatch)
        MockAuthetoMandate rogueMandate = new MockAuthetoMandate("tenant-attacker", "evil-agent", Set.of("AGENT_RUNNER"));
        boolean accessBlocked = false;
        try {
            authetoAuthorizer.authorizeAccess("tenant-enterprise-a", "ctx-procurement-1", ContextOperation.SNAPSHOT, rogueMandate);
        } catch (SecurityException e) {
            accessBlocked = true;
            System.out.println("Security Verification Passed: Rogue tenant access successfully blocked -> " + e.getMessage());
        }
        if (!accessBlocked) throw new IllegalStateException("Security check failed to block cross-tenant access");

        // 3. Incremental State Mutation & Delta Generation
        Map<String, Object> mutatedState = new LinkedHashMap<>(initialState);
        mutatedState.put("status", "OFFERS_ACCEPTED");
        mutatedState.put("step", "dispatch_orders");
        mutatedState.put("winning_provider", "provider-fast-llm");
        mutatedState.put("final_cost", 12.45);
        mutatedState.remove("candidate_count"); // removed attribute

        ContextEngine contextEngine = new ContextEngine();
        ContextDelta delta = contextEngine.diff(snapshotV1, mutatedState);
        String deltaWire = delta.toWireFormat();
        System.out.println("\n[3] Context Delta (v1 -> v2) Generated:");
        System.out.println(deltaWire);

        // 4. Atomic Delta Application & Verification
        ContextSnapshot snapshotV2 = contextEngine.apply(snapshotV1, delta);
        System.out.println("\n[4] Delta Applied to Snapshot v1 -> New Snapshot v2 created");
        System.out.println("Snapshot v2 Version: " + snapshotV2.getVersion());
        System.out.println("Snapshot v2 State Hash: " + snapshotV2.getStateHash());
        System.out.println("Snapshot v2 status: " + snapshotV2.getState().get("status"));
        System.out.println("Snapshot v2 winning_provider: " + snapshotV2.getState().get("winning_provider"));

        if (!"OFFERS_ACCEPTED".equals(snapshotV2.getState().get("status"))) {
            throw new AssertionError("State verification failed for status");
        }
        if (snapshotV2.getState().containsKey("candidate_count")) {
            throw new AssertionError("Removed attribute candidate_count still present");
        }

        // 5. Cryptographic Context Envelope Demonstration
        byte[] mockSig = "mock-ed25519-sig-bytes".getBytes(StandardCharsets.UTF_8);
        String envelopeWire = ContextEnvelopeCodec.encode(snapshotV2, "did:autheto:agent-orchestrator", "Ed25519", mockSig);
        System.out.println("\n[5] Cryptographically Signed Context Envelope:");
        System.out.println(envelopeWire);

        ContextEnvelope parsedEnvelope = ContextEnvelopeCodec.decode(envelopeWire);
        boolean digestValid = ContextEnvelopeCodec.verifyDigest(parsedEnvelope);
        System.out.println("Envelope Digest Verification: " + (digestValid ? "VALID (SHA-256 match)" : "INVALID"));
        if (!digestValid) throw new AssertionError("Envelope digest verification failed");

        // 6. Comparative Measurement: JSON vs Snapshot vs Delta
        String jsonBaseline = """
                {
                  "task_id": "task-workflow-882",
                  "workflow": "autonomous-procurement",
                  "status": "OFFERS_ACCEPTED",
                  "step": "dispatch_orders",
                  "created_at": 1700000000,
                  "winning_provider": "provider-fast-llm",
                  "final_cost": 12.45
                }
                """;

        int jsonTokens = ModelTokenizer.countTokens(jsonBaseline, EncodingType.O200K_BASE);
        int snapshotTokens = ModelTokenizer.countTokens(snapshotWire, EncodingType.O200K_BASE);
        int deltaTokens = ModelTokenizer.countTokens(deltaWire, EncodingType.O200K_BASE);

        int jsonBytes = jsonBaseline.getBytes(StandardCharsets.UTF_8).length;
        int snapshotBytes = snapshotWire.getBytes(StandardCharsets.UTF_8).length;
        int deltaBytes = deltaWire.getBytes(StandardCharsets.UTF_8).length;

        System.out.println("\n=== Comparative Performance Metrics ===");
        System.out.println(String.format("%-25s | %-12s | %-12s | %-15s", "Representation", "Wire Bytes", "Tokens (GPT4o)", "Byte Savings vs JSON"));
        System.out.println("-------------------------------------------------------------------------");
        System.out.println(String.format("%-25s | %-12d | %-12d | %-15s", "Standard JSON Baseline", jsonBytes, jsonTokens, "Baseline (0%)"));
        System.out.println(String.format("%-25s | %-12d | %-12d | %-15.1f%%", "JDogo Context Snapshot", snapshotBytes, snapshotTokens, (1.0 - (double) snapshotBytes / jsonBytes) * 100));
        System.out.println(String.format("%-25s | %-12d | %-12d | %-15.1f%%", "JDogo Incremental Delta", deltaBytes, deltaTokens, (1.0 - (double) deltaBytes / jsonBytes) * 100));

        Map<String, Object> results = new HashMap<>();
        results.put("snapshotV1", snapshotV1);
        results.put("snapshotV2", snapshotV2);
        results.put("delta", delta);
        results.put("digestValid", digestValid);
        results.put("jsonBytes", jsonBytes);
        results.put("deltaBytes", deltaBytes);
        results.put("deltaTokens", deltaTokens);
        return results;
    }
}
