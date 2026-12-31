package com.jdogo.example;

import com.jdogo.ai.tokenizer.EncodingType;
import com.jdogo.ai.tokenizer.ModelTokenizer;
import com.jdogo.context.core.*;
import com.jdogo.context.store.redis.RedisContextStore;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

import java.nio.charset.StandardCharsets;
import java.util.*;

/**
 * End-to-End Live Multi-Agent Context Synchronization Demonstration.
 * Simulates a multi-agent autonomous swarm:
 * - Agent 1: Portfolio Planner Agent
 * - Agent 2: Risk Assessment Agent
 * - Agent 3: Broker Execution Agent
 *
 * All state transitions synchronize over Redis (or zero-dependency in-memory fallback),
 * secured by Autheto-style capability mandates and signed cryptographic context envelopes.
 */
public class MultiAgentContextSyncDemo {

    private static final Logger log = LoggerFactory.getLogger(MultiAgentContextSyncDemo.class);
    private static final java.security.SecureRandom SECURE_RANDOM = new java.security.SecureRandom();

    public record AgentMandate(String tenantId, String agentId, Set<String> capabilities) {}

    public static class SimulationResult {
        public boolean success;
        public long finalVersion;
        public String finalStateHash;
        public boolean tamperDetected;
        public boolean crossTenantBlocked;
        public int totalJsonBytes;
        public int totalJDogoBytes;
        public int totalJsonTokens;
        public int totalJDogoTokens;
        public double byteReductionPct;
        public double tokenReductionPct;
    }

    public static void main(String[] args) throws Exception {
        run("localhost", 6379);
    }

    public static SimulationResult run(String redisHost, int redisPort) throws Exception {
        System.out.println("================================================================================");
        System.out.println("   JDOGO 2.0 - LIVE MULTI-AGENT STATE SYNCHRONIZATION DEMONSTRATION             ");
        System.out.println("   Swarm Architecture: Planner -> Risk Analyst -> Execution Broker              ");
        System.out.println("   Security Model: Autheto Mandates + HMAC-SHA256 Cryptographic Envelopes       ");
        System.out.println("================================================================================\n");

        SimulationResult result = new SimulationResult();
        String tenantId = "tenant-wealth-global";
        String contextId = "ctx-portfolio-alpha-9";
        String envSecret = System.getenv("JDOGO_SYNC_SECRET");
        byte[] secretKey;
        if (envSecret != null && !envSecret.isBlank()) {
            secretKey = envSecret.getBytes(StandardCharsets.UTF_8);
        } else {
            secretKey = new byte[32];
            SECURE_RANDOM.nextBytes(secretKey);
        }

        // 1. Initialize Distributed or Embedded Context Store
        RedisContextStore store = RedisContextStore.connectOrFallback(redisHost, redisPort, 3600);
        store.clear();

        // 2. Define Autheto Security Enforcement SPI
        ContextAccessAuthorizer authorizer = (targetTenant, targetContext, op, callerSecurityContext) -> {
            if (!(callerSecurityContext instanceof AgentMandate mandate)) {
                throw new SecurityException("UNAUTHORIZED: Missing valid Autheto agent mandate");
            }
            if (!mandate.tenantId().equals(targetTenant)) {
                throw new SecurityException(String.format("CROSS_TENANT_VIOLATION: Agent '%s' of tenant '%s' cannot access context for tenant '%s'",
                        mandate.agentId(), mandate.tenantId(), targetTenant));
            }
            String requiredCap = switch (op) {
                case SNAPSHOT -> "READ_CONTEXT";
                case DELTA -> "WRITE_CONTEXT";
                case REFERENCE -> "READ_CONTEXT";
                case RESET, RESYNC -> "WRITE_CONTEXT";
            };
            if (!mandate.capabilities().contains(requiredCap)) {
                throw new SecurityException(String.format("FORBIDDEN: Agent '%s' lacks required capability '%s'", mandate.agentId(), requiredCap));
            }
        };

        ContextEngine engine = new ContextEngine();

        // Cumulative tracking
        int cumJsonBytes = 0;
        int cumJDogoBytes = 0;
        int cumJsonTokens = 0;
        int cumJDogoTokens = 0;

        // ---------------------------------------------------------------------
        // STEP 1: Planner Agent initializes portfolio context (Snapshot v1)
        // ---------------------------------------------------------------------
        AgentMandate plannerMandate = new AgentMandate(tenantId, "agent-planner-01", Set.of("READ_CONTEXT", "WRITE_CONTEXT"));
        authorizer.authorizeAccess(tenantId, contextId, ContextOperation.SNAPSHOT, plannerMandate);

        Map<String, Object> stateV1 = new LinkedHashMap<>();
        stateV1.put("portfolio_id", "port-8088");
        stateV1.put("risk_tier", "BALANCED");
        stateV1.put("cash_balance", 150000.0);
        stateV1.put("status", "PLANNING_INITIALIZED");
        stateV1.put("target_equities_pct", 0.60);
        stateV1.put("target_bonds_pct", 0.30);
        stateV1.put("target_cash_pct", 0.10);
        stateV1.put("active_assets", List.of("AAPL", "MSFT", "NVDA", "BND"));

        List<Map<String, Object>> holdings = new ArrayList<>();
        String[] tickers = {"AAPL", "MSFT", "NVDA", "AMZN", "GOOGL", "META", "BRK.B", "TSLA", "UNH", "JNJ",
                            "V", "PG", "XOM", "JPM", "MA", "HD", "CVX", "LLY", "ABBV", "MRK"};
        for (int i = 0; i < tickers.length; i++) {
            Map<String, Object> h = new LinkedHashMap<>();
            h.put("ticker", tickers[i]);
            h.put("shares", 50 + i * 10);
            h.put("cost_basis", 120.5 + i * 5.25);
            h.put("current_price", 145.0 + i * 4.80);
            h.put("beta", 0.85 + (i % 5) * 0.1);
            holdings.add(h);
        }
        stateV1.put("holdings", holdings);

        ContextSnapshot snapshotV1 = new ContextSnapshot(contextId, tenantId, 1L, System.currentTimeMillis(), stateV1);
        store.save(snapshotV1);

        String v1Envelope = ContextEnvelopeCodec.encodeHmac(snapshotV1, "did:autheto:agent-planner-01", secretKey);
        System.out.println("[Step 1] PlannerAgent initialized Snapshot v1");
        System.out.println("  -> Context ID: " + snapshotV1.getContextId() + " (v" + snapshotV1.getVersion() + ")");
        System.out.println("  -> State Hash: " + snapshotV1.getStateHash());
        System.out.println("  -> Holdings Tracked: " + holdings.size() + " positions");
        System.out.println("  -> Envelope Size: " + v1Envelope.length() + " chars\n");

        com.fasterxml.jackson.databind.ObjectMapper mapper = new com.fasterxml.jackson.databind.ObjectMapper();
        String jsonV1 = mapper.writeValueAsString(stateV1);
        cumJsonBytes += jsonV1.getBytes(StandardCharsets.UTF_8).length;
        cumJDogoBytes += v1Envelope.getBytes(StandardCharsets.UTF_8).length;
        cumJsonTokens += ModelTokenizer.countTokens(jsonV1, EncodingType.O200K_BASE);
        cumJDogoTokens += ModelTokenizer.countTokens(v1Envelope, EncodingType.O200K_BASE);

        // ---------------------------------------------------------------------
        // STEP 2: Risk Analyst Agent evaluates volatility & sends Delta (v1 -> v2)
        // ---------------------------------------------------------------------
        AgentMandate riskMandate = new AgentMandate(tenantId, "agent-risk-02", Set.of("READ_CONTEXT", "WRITE_CONTEXT"));
        authorizer.authorizeAccess(tenantId, contextId, ContextOperation.SNAPSHOT, riskMandate);

        // Risk agent loads snapshot v1 and verifies envelope
        ContextEnvelope recEnvelopeV1 = ContextEnvelopeCodec.decode(v1Envelope);
        if (!ContextEnvelopeCodec.verifySignature(recEnvelopeV1, secretKey)) {
            throw new SecurityException("Cryptographic envelope signature verification failed on Snapshot v1!");
        }

        // Mutate state: adjust cash allocation to 20%, reduce equities to 50%
        Map<String, Object> stateV2 = new LinkedHashMap<>(snapshotV1.getState());
        stateV2.put("status", "RISK_AUDITED");
        stateV2.put("target_equities_pct", 0.50);
        stateV2.put("target_cash_pct", 0.20);
        stateV2.put("rebalance_action", "SELL_NVDA_BUY_CASH");

        ContextDelta deltaV1toV2 = engine.diff(snapshotV1, stateV2);
        String v2DeltaEnvelope = ContextEnvelopeCodec.encodeHmac(deltaV1toV2, "did:autheto:agent-risk-02", secretKey);

        System.out.println("[Step 2] RiskAnalystAgent audited risk & generated atomic Delta v1 -> v2");
        System.out.println("  -> Base Version: " + deltaV1toV2.baseVersion() + " -> Target: " + deltaV1toV2.targetVersion());
        System.out.println("  -> Mutations: " + deltaV1toV2.mutations().size() + " fields modified");
        System.out.println("  -> Delta Wire Format:\n" + deltaV1toV2.toWireFormat().indent(6).stripTrailing());
        System.out.println("  -> Delta Envelope Size: " + v2DeltaEnvelope.length() + " chars\n");

        String jsonV2 = mapper.writeValueAsString(stateV2);
        cumJsonBytes += jsonV2.getBytes(StandardCharsets.UTF_8).length;
        cumJDogoBytes += v2DeltaEnvelope.getBytes(StandardCharsets.UTF_8).length;
        cumJsonTokens += ModelTokenizer.countTokens(jsonV2, EncodingType.O200K_BASE);
        cumJDogoTokens += ModelTokenizer.countTokens(v2DeltaEnvelope, EncodingType.O200K_BASE);

        // ---------------------------------------------------------------------
        // STEP 3: Execution Broker Agent verifies Delta, updates state to v2, executes trades to v3
        // ---------------------------------------------------------------------
        AgentMandate brokerMandate = new AgentMandate(tenantId, "agent-broker-03", Set.of("READ_CONTEXT", "WRITE_CONTEXT"));
        authorizer.authorizeAccess(tenantId, contextId, ContextOperation.DELTA, brokerMandate);

        ContextEnvelope recDeltaEnvelope = ContextEnvelopeCodec.decode(v2DeltaEnvelope);
        if (!ContextEnvelopeCodec.verifySignature(recDeltaEnvelope, secretKey)) {
            throw new SecurityException("Cryptographic signature invalid on Delta v1->v2!");
        }

        // Apply delta atomically
        ContextSnapshot snapshotV2 = engine.apply(snapshotV1, deltaV1toV2);
        store.save(snapshotV2);

        System.out.println("[Step 3] ExecutionBrokerAgent applied Delta v1->v2 atomically");
        System.out.println("  -> Advanced to Snapshot v2: status=" + snapshotV2.getState().get("status") + ", target_cash=" + snapshotV2.getState().get("target_cash_pct"));

        // Broker executes trades and updates to v3
        Map<String, Object> stateV3 = new LinkedHashMap<>(snapshotV2.getState());
        stateV3.put("status", "TRADES_EXECUTED");
        stateV3.put("cash_balance", 175000.0);
        stateV3.put("executed_trades", List.of("SELL NVDA $25,000 @ $128.50"));
        stateV3.remove("rebalance_action");

        ContextDelta deltaV2toV3 = engine.diff(snapshotV2, stateV3);
        ContextSnapshot snapshotV3 = engine.apply(snapshotV2, deltaV2toV3);
        store.save(snapshotV3);

        String v3DeltaEnvelope = ContextEnvelopeCodec.encodeHmac(deltaV2toV3, "did:autheto:agent-broker-03", secretKey);

        System.out.println("  -> Broker executed trades & generated Delta v2 -> v3");
        System.out.println("  -> Advanced to Snapshot v3: hash=" + snapshotV3.getStateHash() + ", cash=$" + snapshotV3.getState().get("cash_balance") + "\n");

        String jsonV3 = mapper.writeValueAsString(stateV3);
        cumJsonBytes += jsonV3.getBytes(StandardCharsets.UTF_8).length;
        cumJDogoBytes += v3DeltaEnvelope.getBytes(StandardCharsets.UTF_8).length;
        cumJsonTokens += ModelTokenizer.countTokens(jsonV3, EncodingType.O200K_BASE);
        cumJDogoTokens += ModelTokenizer.countTokens(v3DeltaEnvelope, EncodingType.O200K_BASE);

        // ---------------------------------------------------------------------
        // STEP 4: Adversarial Attack Simulation & Boundary Enforcement
        // ---------------------------------------------------------------------
        System.out.println("[Step 4] Running Adversarial Attack Simulations...");

        // 4a. Cross-Tenant Breakout Attempt
        AgentMandate attackerMandate = new AgentMandate("tenant-rogue", "agent-malicious-99", Set.of("READ_CONTEXT"));
        boolean crossTenantBlocked = false;
        try {
            authorizer.authorizeAccess(tenantId, contextId, ContextOperation.SNAPSHOT, attackerMandate);
        } catch (SecurityException ex) {
            crossTenantBlocked = true;
            System.out.println("  [PASS] Cross-Tenant Breakout Blocked: " + ex.getMessage());
        }

        // 4b. Wire-level Man-in-the-Middle Tamper Attempt
        // Corrupt a single byte in the wire payload
        String tamperedWire = v3DeltaEnvelope.replace("TRADES_EXECUTED", "TRADES_TAMPERED");
        boolean tamperDetected = false;
        try {
            ContextEnvelope tamperedEnvelope = ContextEnvelopeCodec.decode(tamperedWire);
            if (!ContextEnvelopeCodec.verifyDigest(tamperedEnvelope)) {
                tamperDetected = true;
                System.out.println("  [PASS] Wire Tamper Detected by SHA-256 Digest Validation before parsing!");
            }
        } catch (Exception ex) {
            tamperDetected = true;
            System.out.println("  [PASS] Wire Tamper Rejected: " + ex.getMessage());
        }

        // ---------------------------------------------------------------------
        // STEP 5: Cumulative Multi-Agent Token Economics
        // ---------------------------------------------------------------------
        double byteSavings = (1.0 - (double) cumJDogoBytes / cumJsonBytes) * 100.0;
        double tokenSavings = (1.0 - (double) cumJDogoTokens / cumJsonTokens) * 100.0;

        System.out.println("\n================================================================================");
        System.out.println("   MULTI-AGENT COLLABORATION TOKEN ECONOMICS (3 ROUNDS OF SWARM SYNC)           ");
        System.out.println("================================================================================");
        System.out.println(String.format("%-30s | %-12s | %-12s", "Protocol / Serialization", "Wire Bytes", "GPT-4o Tokens"));
        System.out.println("--------------------------------------------------------------------------------");
        System.out.println(String.format("%-30s | %-12d | %-12d", "Full JSON Over Wire (Baseline)", cumJsonBytes, cumJsonTokens));
        System.out.println(String.format("%-30s | %-12d | %-12d", "JDogo Signed Delta Envelopes", cumJDogoBytes, cumJDogoTokens));
        System.out.println("--------------------------------------------------------------------------------");
        System.out.println(String.format("Cumulative Byte Reduction : %.2f%%", byteSavings));
        System.out.println(String.format("Cumulative Token Reduction: %.2f%%\n", tokenSavings));

        result.success = true;
        result.finalVersion = snapshotV3.getVersion();
        result.finalStateHash = snapshotV3.getStateHash();
        result.crossTenantBlocked = crossTenantBlocked;
        result.tamperDetected = tamperDetected;
        result.totalJsonBytes = cumJsonBytes;
        result.totalJDogoBytes = cumJDogoBytes;
        result.totalJsonTokens = cumJsonTokens;
        result.totalJDogoTokens = cumJDogoTokens;
        result.byteReductionPct = byteSavings;
        result.tokenReductionPct = tokenSavings;
        return result;
    }
}
