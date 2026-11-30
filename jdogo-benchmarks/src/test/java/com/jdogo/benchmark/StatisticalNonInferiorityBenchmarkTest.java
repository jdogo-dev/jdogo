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

    private static final String OPENROUTER_ENDPOINT = "https://openrouter.ai/api/v1/chat/completions";

    private static final JDogoMapper JSON_MAPPER = JDogoCoreMapper.create(JDogoConfig.builder().formatMode(FormatMode.JSON).build());
    private static final JDogoMapper TOON_MAPPER = com.jdogo.benchmark.util.ToonBenchmarkAdapter.TOON_MAPPER;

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
        boolean liveEval = Boolean.getBoolean("benchmark.live");
        if (!liveEval) {
            System.out.println("Skipping live network calls in standard offline build. Enable with -Dbenchmark.live=true");
            return;
        }

        String apiKey = System.getProperty("openrouter.api.key", System.getenv("OPENROUTER_API_KEY"));
        if (apiKey == null || apiKey.isBlank()) {
            System.out.println("Skipping live statistical non-inferiority benchmark: OPENROUTER_API_KEY environment variable not configured");
            return;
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

        Map<String, Map<String, Boolean>> caseResults = new LinkedHashMap<>();
        for (String f : formats) {
            caseResults.put(f, new LinkedHashMap<>());
        }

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
                        prompt = com.jdogo.benchmark.util.ToonBenchmarkAdapter.TOON_INSTRUCTION + "\n\n" + c.question() + "\n\nData:\n" + toonData;
                    }
                    case "JDOGO_STANDARD" -> prompt = JDogoAI.JDOGO_INSTRUCTION_CONCISE + "\n\n" + c.question() + "\n\nData:\n" + DocCodec.encodeStandard(c.dataset());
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
                    caseResults.get(fmt).put(c.id(), ok);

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
        System.out.printf("%-16s | %-7s | %-17s | %-10s | %-8s | %-12s | %-24s%n",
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
            String costFormatted = (pas > 0)
                    ? String.format(Locale.US, "$%-14.6f", (totalBilledUsd / pas) * 1000.0)
                    : String.format(Locale.US, "N/A (0 correct, spend $%.6f)", totalBilledUsd);

            System.out.printf("%-16s | %2d / %-2d | [%5.1f%% - %5.1f%%]  | %8d tk | %5d ms | %8d ms  | %-24s%n",
                    fmt, pas, att, ci[0] * 100.0, ci[1] * 100.0, avgIn, p50, maxLat, costFormatted);
        }
        System.out.println("==================================================================================================================");

        System.out.println("\n------------------------------------------------------------------------------------------------------------------");
        System.out.println("   PAIRED CONTINGENCY ANALYSIS & NEWCOMBE METHOD 10 NON-INFERIORITY ASSESSMENT VS JSON");
        System.out.println("   Pre-specified Non-Inferiority Margin: Delta = -0.05 (-5.0 percentage points)");
        System.out.println("------------------------------------------------------------------------------------------------------------------");
        double nonInferiorityMargin = 0.05; // 5 percentage points

        for (String candidate : List.of("JDOGO_STANDARD", "JDOGO_OPTIMIZED", "JDOGO_AUTO")) {
            int n11 = 0, n10 = 0, n01 = 0, n00 = 0;
            for (BenchmarkCase c : cases) {
                boolean candOk = caseResults.get(candidate).getOrDefault(c.id(), false);
                boolean jsonOk = caseResults.get("JSON").getOrDefault(c.id(), false);
                if (candOk && jsonOk) n11++;
                else if (candOk && !jsonOk) n10++;
                else if (!candOk && jsonOk) n01++;
                else n00++;
            }
            PairedContingency table = new PairedContingency(n11, n10, n01, n00);
            double[] ciDiff = newcombePairedMethod10(table, 1.96);
            boolean lowerBoundExceedsMargin = ciDiff[0] > -nonInferiorityMargin;

            String status;
            if (lowerBoundExceedsMargin) {
                status = "NON-INFERIOR (Proven at Delta=0.05)";
            } else if (table.n01() == 0 && table.n10() == 0) {
                status = "Preliminary Parity Observed — Formal Non-Inferiority Pending (Sample size under-powered against Delta=0.05)";
            } else {
                status = String.format(Locale.US, "Observed lower accuracy (%+.1f%%); non-inferiority not demonstrated (confidence bound below -5%% margin)",
                        table.diff() * 100.0);
            }

            System.out.printf("  * %-15s vs JSON: [n11=%d, n10=%d, n01=%d, n00=%d] Diff = %+5.1f%% | 95%% CI = [%+5.1f%%, %+5.1f%%] -> %s%n",
                    candidate, table.n11(), table.n10(), table.n01(), table.n00(),
                    table.diff() * 100.0, ciDiff[0] * 100.0, ciDiff[1] * 100.0, status);
        }
        System.out.println("==================================================================================================================\n");

        // Invariant: JDogo Standard and JDogo AUTO must not have more than 1 failure in pilot
        assertThat(passes.get("JDOGO_STANDARD")).isGreaterThanOrEqualTo(attempts.get("JDOGO_STANDARD") - 1);
        assertThat(passes.get("JDOGO_AUTO")).isGreaterThanOrEqualTo(attempts.get("JDOGO_AUTO") - 1);
    }

    public record PairedContingency(int n11, int n10, int n01, int n00) {
        public int total() { return n11 + n10 + n01 + n00; }
        public double p1() { return total() > 0 ? (double) (n11 + n10) / total() : 0.0; }
        public double p2() { return total() > 0 ? (double) (n11 + n01) / total() : 0.0; }
        public double diff() { return p1() - p2(); }
    }

    /**
     * Exact reference implementation of Newcombe's Method 10 for paired binomial proportions.
     * Conforms to Newcombe (1998), Statistics in Medicine, and statsmodels confint_proportions_paired.
     */
    public static double[] newcombePairedMethod10(PairedContingency table, double z) {
        int n = table.total();
        if (n == 0) return new double[]{0.0, 0.0};

        double p1 = table.p1();
        double p2 = table.p2();
        double diff = p1 - p2;

        double[] ci1 = wilsonScoreInterval(table.n11() + table.n10(), n, z);
        double[] ci2 = wilsonScoreInterval(table.n11() + table.n01(), n, z);
        double l1 = ci1[0], u1 = ci1[1];
        double l2 = ci2[0], u2 = ci2[1];

        // Covariance and corrected correlation coefficient phi
        double margProd = (double) (table.n11() + table.n10())
                * (double) (table.n01() + table.n00())
                * (double) (table.n11() + table.n01())
                * (double) (table.n10() + table.n00());

        double phi = 0.0;
        if (margProd > 0) {
            double cov = (double) table.n11() * table.n00() - (double) table.n10() * table.n01();
            if (cov > 0) {
                cov = Math.max(cov - n / 2.0, 0.0);
            }
            phi = cov / Math.sqrt(margProd);
        }

        double dl = p1 - l1;
        double du = u2 - p2;
        double low = diff - Math.sqrt(Math.max(0.0, dl * dl - 2 * phi * dl * du + du * du));

        double dl2 = u1 - p1;
        double du2 = p2 - l2;
        double upp = diff + Math.sqrt(Math.max(0.0, dl2 * dl2 - 2 * phi * dl2 * du2 + du2 * du2));

        return new double[]{Math.max(-1.0, low), Math.min(1.0, upp)};
    }

    @Test
    public void testPairedNewcombeCalculationReference() {
        // Test Case 1: Concordant all passes [[4,0],[0,0]] -> [-0.4899, +0.4899]
        PairedContingency allPass = new PairedContingency(4, 0, 0, 0);
        double[] ci1 = newcombePairedMethod10(allPass, 1.96);
        assertThat(ci1[0]).isCloseTo(-0.4899, org.assertj.core.data.Offset.offset(0.001));
        assertThat(ci1[1]).isCloseTo(0.4899, org.assertj.core.data.Offset.offset(0.001));

        // Test Case 2: One discordant failure in sample 1 [[3,0],[1,0]] -> [-0.6994, +0.2808]
        PairedContingency oneFail = new PairedContingency(3, 0, 1, 0);
        double[] ci2 = newcombePairedMethod10(oneFail, 1.96);
        assertThat(ci2[0]).isCloseTo(-0.6994, org.assertj.core.data.Offset.offset(0.001));
        assertThat(ci2[1]).isCloseTo(0.2808, org.assertj.core.data.Offset.offset(0.001));

        // Test Case 3: N=40 discordant table [[30,5],[2,3]] -> [-0.0672, +0.2194]
        PairedContingency discordant = new PairedContingency(30, 5, 2, 3);
        double[] ci3 = newcombePairedMethod10(discordant, 1.96);
        assertThat(ci3[0]).isCloseTo(-0.0672, org.assertj.core.data.Offset.offset(0.001));
        assertThat(ci3[1]).isCloseTo(0.2194, org.assertj.core.data.Offset.offset(0.001));
    }

    @Test
    public void testPairedNewcombeSampleSizeBoundaries() {
        // Critical normal quantile for 95% two-sided confidence interval
        // Under zero observed regressions (all-concordant pairs n11 = N, n10 = 0, n01 = 0, n00 = 0):
        // Lower bound L = -z^2 / (N + z^2)
        double zExact = 1.95996398454;
        double z196 = 1.96;

        // ---------------------------------------------------------------------
        // Standard Margin: Delta = 0.05 (5.0 percentage points)
        // ---------------------------------------------------------------------
        // At N=72 concordant pairs:
        // L = -3.84146 / 75.84146 = -0.05065 (-5.065%), which is <= -0.05 and fails margin!
        PairedContingency n72 = new PairedContingency(72, 0, 0, 0);
        double[] ci72 = newcombePairedMethod10(n72, zExact);
        assertThat(ci72[0]).isLessThan(-0.05);
        assertThat(ci72[0]).isCloseTo(-0.05065, org.assertj.core.data.Offset.offset(0.0001));

        // At N=73 concordant pairs:
        // L = -3.84146 / 76.84146 = -0.04999 (-4.999%), which is > -0.05 and strictly passes margin!
        PairedContingency n73 = new PairedContingency(73, 0, 0, 0);
        double[] ci73 = newcombePairedMethod10(n73, zExact);
        assertThat(ci73[0]).isGreaterThan(-0.05);
        assertThat(ci73[0]).isCloseTo(-0.04999, org.assertj.core.data.Offset.offset(0.0001));

        // Cross-verify with z = 1.96:
        assertThat(newcombePairedMethod10(n72, z196)[0]).isLessThan(-0.05);
        assertThat(newcombePairedMethod10(n73, z196)[0]).isGreaterThan(-0.05);

        // ---------------------------------------------------------------------
        // Strict Margin: Delta = 0.02 (2.0 percentage points)
        // ---------------------------------------------------------------------
        // At N=183 concordant pairs:
        // L = -3.84146 / 186.84146 = -0.02056 (-2.056%), which is <= -0.02 and fails margin!
        PairedContingency n183 = new PairedContingency(183, 0, 0, 0);
        double[] ci183 = newcombePairedMethod10(n183, zExact);
        assertThat(ci183[0]).isLessThan(-0.02);
        assertThat(ci183[0]).isCloseTo(-0.02056, org.assertj.core.data.Offset.offset(0.0001));

        // At N=188 concordant pairs:
        // L = -3.84146 / 191.84146 = -0.02002 (-2.002%), which is still <= -0.02!
        PairedContingency n188 = new PairedContingency(188, 0, 0, 0);
        double[] ci188 = newcombePairedMethod10(n188, zExact);
        assertThat(ci188[0]).isLessThan(-0.02);
        assertThat(ci188[0]).isCloseTo(-0.02002, org.assertj.core.data.Offset.offset(0.0001));

        // At N=189 concordant pairs:
        // L = -3.84146 / 192.84146 = -0.01992 (-1.992%), which is > -0.02 and strictly passes margin!
        PairedContingency n189 = new PairedContingency(189, 0, 0, 0);
        double[] ci189 = newcombePairedMethod10(n189, zExact);
        assertThat(ci189[0]).isGreaterThan(-0.02);
        assertThat(ci189[0]).isCloseTo(-0.01992, org.assertj.core.data.Offset.offset(0.0001));

        // Cross-verify with z = 1.96:
        assertThat(newcombePairedMethod10(n183, z196)[0]).isLessThan(-0.02);
        assertThat(newcombePairedMethod10(n188, z196)[0]).isLessThan(-0.02);
        assertThat(newcombePairedMethod10(n189, z196)[0]).isGreaterThan(-0.02);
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

    private static String truncate(String s, int len) {
        if (s == null) return "null";
        s = s.replace("\n", " ").trim();
        return s.length() <= len ? s : s.substring(0, len - 2) + "..";
    }
}
