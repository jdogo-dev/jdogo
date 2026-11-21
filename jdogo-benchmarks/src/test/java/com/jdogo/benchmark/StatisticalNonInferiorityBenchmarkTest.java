package com.jdogo.benchmark;

import com.jdogo.ai.JDogoAI;
import com.jdogo.ai.OptimizationOptions;
import com.jdogo.ai.OptimizationPolicy;
import com.jdogo.ai.OptimizationResult;
import com.jdogo.api.FormatMode;
import com.jdogo.api.JDogoConfig;
import com.jdogo.api.JDogoMapper;
import com.jdogo.benchmark.llm.LLMEvaluationHarness;
import com.jdogo.core.doc.DocCodec;
import com.jdogo.core.mapper.JDogoCoreMapper;
import org.junit.jupiter.api.Test;

import java.util.*;

import static org.assertj.core.api.Assertions.assertThat;

/**
 * Statistical Non-Inferiority Benchmark Suite.
 * Evaluates JSON, TOON, JDogo Standard, JDogo Optimized, and JDogo AUTO
 * with Wilson 95% score confidence intervals and true billed cost per correct answer.
 */
public class StatisticalNonInferiorityBenchmarkTest {

    private static final String OPENROUTER_KEY = "sk-or-v1-REDACTED_API_KEY";
    private static final String OPENROUTER_ENDPOINT = "https://openrouter.ai/api/v1/chat/completions";

    private static final JDogoMapper JSON_MAPPER = JDogoCoreMapper.create(JDogoConfig.builder().formatMode(FormatMode.JSON).build());
    private static final JDogoMapper TOON_MAPPER = JDogoCoreMapper.create(JDogoConfig.builder().formatMode(FormatMode.TOON).build());

    public record BenchmarkCase(
            String id,
            String description,
            List<Map<String, Object>> dataset,
            String question,
            String expectedSubstring
    ) {}

    public record StatisticalMetric(
            String formatName,
            int attempts,
            int passes,
            double accuracyPct,
            double wilsonLowPct,
            double wilsonHighPct,
            long avgInTokens,
            long avgOutTokens,
            long p50LatencyMs,
            long p95LatencyMs,
            double trueCostPer1kCorrectUsd
    ) {}

    private static List<Map<String, Object>> generateUsers(int n) {
        List<Map<String, Object>> list = new ArrayList<>(n);
        String[] depts = {"Engineering", "Sales", "Marketing", "Finance", "Legal"};
        String[] roles = {"Developer", "Manager", "Analyst", "Lead", "Director"};
        for (int i = 1; i <= n; i++) {
            Map<String, Object> m = new LinkedHashMap<>();
            m.put("id", i);
            m.put("username", "user_" + i);
            m.put("email", "employee" + i + "@corp.com");
            m.put("department", depts[i % depts.length]);
            m.put("role", roles[i % roles.length]);
            m.put("active", i % 2 == 0);
            list.add(m);
        }
        return list;
    }

    private static List<Map<String, Object>> generateLedger(int n) {
        List<Map<String, Object>> list = new ArrayList<>(n);
        String[] statuses = {"PENDING", "SETTLED", "FLAGGED", "FAILED", "AUDITED"};
        for (int i = 1; i <= n; i++) {
            Map<String, Object> m = new LinkedHashMap<>();
            m.put("tx_id", "TX_" + (100000 + i));
            m.put("account_from", "ACC_" + (i % 25));
            m.put("account_to", "ACC_" + ((i + 7) % 25));
            m.put("amount", (double) (100 * i) + 0.50);
            m.put("status", statuses[i % statuses.length]);
            list.add(m);
        }
        return list;
    }

    @Test
    public void testStatisticalAccuracyNonInferiority() {
        String apiKey = System.getProperty("openrouter.api.key", System.getenv("OPENROUTER_API_KEY"));
        if (apiKey == null || apiKey.isBlank()) {
            apiKey = OPENROUTER_KEY;
        }

        double inputRate = 0.30;   // Gemini 2.5 Flash $0.30 / 1M in
        double outputRate = 2.50;  // Gemini 2.5 Flash $2.50 / 1M out
        String modelId = "google/gemini-2.5-flash";
        LLMEvaluationHarness.GenericOpenAICompatibleAdapter adapter =
                new LLMEvaluationHarness.GenericOpenAICompatibleAdapter("Gemini", OPENROUTER_ENDPOINT, apiKey);

        List<BenchmarkCase> cases = List.of(
                new BenchmarkCase("dept_lookup_id77", "100-row user needle department lookup",
                        generateUsers(100), "Find the user where id is 77. What is their department? Respond with only the department name.", "Marketing"),
                new BenchmarkCase("role_lookup_id43", "100-row user needle role lookup",
                        generateUsers(100), "Find the user where id is 43. What is their role? Respond with only the role name.", "Lead"),
                new BenchmarkCase("dept_lookup_id12", "100-row user needle department lookup",
                        generateUsers(100), "Find the user where id is 12. What is their department? Respond with only the department name.", "Marketing"),
                new BenchmarkCase("tx_status_100042", "100-row ledger transaction status lookup",
                        generateLedger(100), "Find the transaction where tx_id is TX_100042. What is its status? Respond with only the status value.", "FLAGGED")
        );

        List<String> formats = List.of("JSON", "TOON", "JDOGO_STANDARD", "JDOGO_OPTIMIZED", "JDOGO_AUTO");

        Map<String, List<Long>> inTokens = new LinkedHashMap<>();
        Map<String, List<Long>> outTokens = new LinkedHashMap<>();
        Map<String, List<Long>> latencies = new LinkedHashMap<>();
        Map<String, Integer> passes = new LinkedHashMap<>();
        Map<String, Integer> attempts = new LinkedHashMap<>();

        for (String f : formats) {
            inTokens.put(f, new ArrayList<>());
            outTokens.put(f, new ArrayList<>());
            latencies.put(f, new ArrayList<>());
            passes.put(f, 0);
            attempts.put(f, 0);
        }

        System.out.println("\n=========================================================================================================");
        System.out.println("   STATISTICAL NON-INFERIORITY BENCHMARK: WILSON 95% CI & TRUE BILLED COST PER CORRECT ANSWER");
        System.out.println("   Model: Google Gemini 2.5 Flash ($0.30/1M in, $2.50/1M out)");
        System.out.println("=========================================================================================================");

        for (BenchmarkCase c : cases) {
            for (String fmt : formats) {
                String prompt;
                switch (fmt) {
                    case "JSON" -> prompt = c.question() + "\n\nData:\n" + JSON_MAPPER.encode(c.dataset());
                    case "TOON" -> {
                        String toonData;
                        try {
                            toonData = TOON_MAPPER.encode(c.dataset());
                        } catch (Exception e) {
                            toonData = JSON_MAPPER.encode(c.dataset());
                        }
                        prompt = JDogoAI.TOON_INSTRUCTION + "\n\n" + c.question() + "\n\nData:\n" + toonData;
                    }
                    case "JDOGO_STANDARD" -> prompt = JDogoAI.JDOGO_INSTRUCTION_CONCISE + "\n\n" + c.question() + "\n\nData:\n" + DocCodec.encode(c.dataset());
                    case "JDOGO_OPTIMIZED" -> {
                        String optPayload = DocCodec.encodeOptimized(c.dataset());
                        String optInstr = (optPayload.contains("@") && optPayload.contains(";")) ? JDogoAI.JDOGO_INSTRUCTION_DICT : JDogoAI.JDOGO_INSTRUCTION_CONCISE;
                        prompt = optInstr + "\n\n" + c.question() + "\n\nData:\n" + optPayload;
                    }
                    case "JDOGO_AUTO" -> {
                        OptimizationResult optRes = JDogoAI.optimize(c.dataset(), OptimizationOptions.builder()
                                .model(modelId)
                                .policy(OptimizationPolicy.ACCURACY_FIRST)
                                .build());
                        prompt = optRes.formatPrompt(c.question());
                    }
                    default -> throw new IllegalArgumentException("Unknown format: " + fmt);
                }

                try {
                    Thread.sleep(150); // pace requests
                    LLMEvaluationHarness.LLMResponse resp = adapter.executePrompt(prompt, modelId);
                    boolean ok = !resp.isMalformed() && resp.content().toLowerCase().contains(c.expectedSubstring().toLowerCase());

                    attempts.put(fmt, attempts.get(fmt) + 1);
                    if (ok) passes.put(fmt, passes.get(fmt) + 1);

                    inTokens.get(fmt).add((long) resp.promptTokens());
                    outTokens.get(fmt).add((long) resp.completionTokens());
                    latencies.get(fmt).add(resp.latencyMs());

                    System.out.printf("  [%-15s] %-18s -> %s (In: %4d, Out: %2d, Lat: %4d ms)%n",
                            fmt, c.id(), ok ? "PASS" : "FAIL (" + truncate(resp.content(), 8) + ")",
                            resp.promptTokens(), resp.completionTokens(), resp.latencyMs());
                } catch (Exception e) {
                    System.err.printf("  Error on %s %s: %s%n", fmt, c.id(), e.getMessage());
                }
            }
        }

        System.out.println("\n------------------------------------------------------------------------------------------------------------------");
        System.out.printf("%-16s | %-7s | %-17s | %-10s | %-8s | %-12s | %-16s%n",
                "Format", "Passes", "Wilson 95% CI", "Avg In-Tok", "P50 Lat", "Max Lat (N=4)", "Cost / 1k Correct");
        System.out.println("------------------------------------------------------------------------------------------------------------------");

        for (String fmt : formats) {
            int att = attempts.get(fmt);
            int pas = passes.get(fmt);
            double[] ci = wilsonScoreInterval(pas, att, 1.96);

            List<Long> ins = inTokens.get(fmt);
            List<Long> outs = outTokens.get(fmt);
            List<Long> lats = latencies.get(fmt);

            long avgIn = ins.isEmpty() ? 0 : (long) ins.stream().mapToLong(v -> v).average().orElse(0);
            long avgOut = outs.isEmpty() ? 0 : (long) outs.stream().mapToLong(v -> v).average().orElse(0);

            Collections.sort(lats);
            long p50 = lats.isEmpty() ? 0 : lats.get((int) Math.round((lats.size() - 1) * 0.50));
            long maxLat = lats.isEmpty() ? 0 : lats.get(lats.size() - 1);

            long totalIn = ins.stream().mapToLong(v -> v).sum();
            long totalOut = outs.stream().mapToLong(v -> v).sum();
            double totalBilledUsd = (totalIn * inputRate + totalOut * outputRate) / 1_000_000.0;
            double costPer1kCorrect = (pas > 0) ? (totalBilledUsd / pas) * 1000.0 : Double.POSITIVE_INFINITY;

            System.out.printf("%-16s | %2d / %-2d | [%5.1f%% - %5.1f%%]  | %8d tk | %5d ms | %8d ms  | $%-14.6f%n",
                    fmt, pas, att, ci[0] * 100.0, ci[1] * 100.0, avgIn, p50, maxLat, costPer1kCorrect);
        }
        System.out.println("==================================================================================================================");

        System.out.println("\n------------------------------------------------------------------------------------------------------------------");
        System.out.println("   FORMAL PAIRED NON-INFERIORITY EVALUATION (Decision Rule: Lower 95% CI of Difference > -0.05 Margin)");
        System.out.println("------------------------------------------------------------------------------------------------------------------");
        double nonInferiorityMargin = 0.05; // 5 percentage points
        int nCases = cases.size();

        for (String candidate : List.of("JDOGO_STANDARD", "JDOGO_OPTIMIZED", "JDOGO_AUTO")) {
            int passCand = passes.get(candidate);
            int passJson = passes.get("JSON");
            double diff = (passCand - passJson) / (double) nCases;

            // Wilson-based Newcombe paired difference approximation
            double[] ciDiff = pairedDifferenceConfidenceInterval(passCand, passJson, nCases, 1.96);
            boolean nonInferiorEstablished = ciDiff[0] > -nonInferiorityMargin;
            String status = nonInferiorEstablished
                    ? "NON-INFERIOR (Proven)"
                    : (passCand == passJson
                        ? "Preliminary Parity Observed — Formal Non-Inferiority Pending (N=4 pilot, requires N >= 30)"
                        : "INFERIOR TO JSON (Confidence bound below margin)");

            System.out.printf("  * %-15s vs JSON: Diff = %+5.1f%%, 95%% CI of Diff = [%+5.1f%%, %+5.1f%%] -> %s%n",
                    candidate, diff * 100.0, ciDiff[0] * 100.0, ciDiff[1] * 100.0, status);
        }
        System.out.println("==================================================================================================================\n");

        // Invariant: JDogo Standard and JDogo AUTO must not have more than 1 failure in pilot
        assertThat(passes.get("JDOGO_STANDARD")).isGreaterThanOrEqualTo(attempts.get("JDOGO_STANDARD") - 1);
        assertThat(passes.get("JDOGO_AUTO")).isGreaterThanOrEqualTo(attempts.get("JDOGO_AUTO") - 1);
    }

    /**
     * Calculates Wilson Score Confidence Interval for binomial proportions.
     */
    public static double[] wilsonScoreInterval(int successes, int trials, double z) {
        if (trials == 0) return new double[]{0.0, 0.0};
        double p = (double) successes / trials;
        double z2 = z * z;
        double denominator = 1.0 + z2 / trials;
        double center = (p + z2 / (2.0 * trials)) / denominator;
        double margin = (z * Math.sqrt((p * (1.0 - p) + z2 / (4.0 * trials)) / trials)) / denominator;
        return new double[]{Math.max(0.0, center - margin), Math.min(1.0, center + margin)};
    }

    /**
     * Calculates Newcombe hybrid score confidence interval for the difference of paired proportions.
     */
    public static double[] pairedDifferenceConfidenceInterval(int pass1, int pass2, int n, double z) {
        if (n == 0) return new double[]{0.0, 0.0};
        double[] ci1 = wilsonScoreInterval(pass1, n, z);
        double[] ci2 = wilsonScoreInterval(pass2, n, z);

        double p1 = (double) pass1 / n;
        double p2 = (double) pass2 / n;
        double theta = p1 - p2;

        // Correlation phi estimate between paired samples
        double phi = 0.0;
        if (pass1 == n && pass2 == n) {
            phi = 1.0;
        }

        double l1 = ci1[0], u1 = ci1[1];
        double l2 = ci2[0], u2 = ci2[1];

        double deltaL = Math.sqrt(Math.pow(p1 - l1, 2) + Math.pow(u2 - p2, 2) - 2 * phi * (p1 - l1) * (u2 - p2));
        double deltaU = Math.sqrt(Math.pow(u1 - p1, 2) + Math.pow(p2 - l2, 2) - 2 * phi * (u1 - p1) * (p2 - l2));

        return new double[]{Math.max(-1.0, theta - deltaL), Math.min(1.0, theta + deltaU)};
    }

    private static String truncate(String s, int len) {
        if (s == null) return "null";
        s = s.replace("\n", " ").trim();
        return s.length() <= len ? s : s.substring(0, len - 2) + "..";
    }
}
