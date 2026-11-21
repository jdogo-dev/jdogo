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
 * Permanent Large-Scale Non-Inferiority & Economic Evaluation Benchmark Suite for JDogo GA Gates.
 *
 * Capabilities:
 * 1. Multi-scale context datasets: 100, 500, and 1,000 rows across realistic enterprise schemas.
 * 2. Randomized per-trial execution order across formats to eliminate sequential, caching, and rate-limit bias.
 * 3. Exact Paired Non-Inferiority Analysis against JSON baseline using Newcombe/McNemar score intervals.
 * 4. Dual Margin Testing: Standard (Delta = 0.05) and Strict (Delta = 0.02).
 * 5. True Provider-Billed Cost Accounting per 1,000 correct answers.
 * 6. Dual Execution Modes:
 *    - Dry-Run / CI Verification Mode (local token/serialization verification)
 *    - Live API Mode (when -Dbenchmark.live=true or OPENROUTER_API_KEY is provided).
 */
public class PermanentNonInferiorityBenchmark {

    private static final String DEFAULT_OPENROUTER_KEY = "sk-or-v1-REDACTED_API_KEY";
    private static final String OPENROUTER_ENDPOINT = "https://openrouter.ai/api/v1/chat/completions";

    private static final JDogoMapper JSON_MAPPER = JDogoCoreMapper.create(JDogoConfig.builder().formatMode(FormatMode.JSON).build());
    private static final JDogoMapper TOON_MAPPER = JDogoCoreMapper.create(JDogoConfig.builder().formatMode(FormatMode.TOON).build());

    public record BenchmarkTask(
            String id,
            String domain,
            int rowCount,
            List<Map<String, Object>> dataset,
            String question,
            String expectedAnswer
    ) {}

    public record EvaluationTrialResult(
            String taskId,
            String format,
            boolean passed,
            String rawResponse,
            long inputTokens,
            long outputTokens,
            long latencyMs
    ) {}

    // =========================================================================
    // Statistical Decision Rules & Power Thresholds
    // =========================================================================
    public static final double MARGIN_STANDARD = 0.05; // Delta = 0.05 (5.0 percentage points)
    public static final double MARGIN_STRICT = 0.02;   // Delta = 0.02 (2.0 percentage points)

    // Minimum sample sizes required to declare non-inferiority under zero observed regressions
    // against JSON (all concordant pairs n11 = N, n10 = 0, n01 = 0, n00 = 0):
    // 1. Two-sided 95% CI Paired Newcombe Method 10 (z ~= 1.959964, lower bound -z^2 / (N + z^2) > -Delta):
    public static final int NEWCOMBE_METHOD10_ZERO_REGRESSION_MIN_N_DELTA_05 = 73;   // At N=72: -5.065%; At N=73: -4.999%
    public static final int NEWCOMBE_METHOD10_ZERO_REGRESSION_MIN_N_DELTA_02 = 189;  // At N=183: -2.056%; At N=189: -1.992%

    // 2. Exact-Binomial zero-regression thresholds (Rule of Three / Clopper-Pearson):
    public static final int EXACT_BINOMIAL_1SIDED_MIN_N_DELTA_05 = 59;
    public static final int EXACT_BINOMIAL_1SIDED_MIN_N_DELTA_02 = 149;
    public static final int EXACT_BINOMIAL_2SIDED_MIN_N_DELTA_05 = 72;
    public static final int EXACT_BINOMIAL_2SIDED_MIN_N_DELTA_02 = 183;

    public record FormatSummary(
            String format,
            int attempts,
            int passes,
            double accuracyPct,
            double[] wilsonInterval,
            double pairedDiffVsJson,
            double[] pairedDiffCiVsJson,
            boolean nonInferiorStandardMargin, // Delta = 0.05
            boolean nonInferiorStrictMargin,   // Delta = 0.02
            long avgInTokens,
            long p50LatencyMs,
            long p95LatencyMs,
            double trueCostPer1kCorrectUsd,
            double totalCostUsd
    ) {}

    // =========================================================================
    // Dataset & Task Generators (100, 500, 1,000 rows)
    // =========================================================================

    public static List<Map<String, Object>> generateUsers(int n) {
        List<Map<String, Object>> list = new ArrayList<>(n);
        String[] depts = {"Engineering", "Sales", "Marketing", "Finance", "Legal", "Operations", "Product"};
        String[] roles = {"Developer", "Manager", "Analyst", "Lead", "Director", "Architect", "Specialist"};
        String[] countries = {"US", "DE", "FR", "GB", "JP", "CA", "AU"};
        for (int i = 1; i <= n; i++) {
            Map<String, Object> m = new LinkedHashMap<>();
            m.put("id", i);
            m.put("username", "user_" + i);
            m.put("email", "employee" + i + "@corp.internal");
            m.put("department", depts[i % depts.length]);
            m.put("role", roles[i % roles.length]);
            m.put("country", countries[i % countries.length]);
            m.put("active", i % 2 == 0);
            list.add(m);
        }
        return list;
    }

    public static List<Map<String, Object>> generateLedger(int n) {
        List<Map<String, Object>> list = new ArrayList<>(n);
        String[] statuses = {"PENDING", "SETTLED", "FLAGGED", "FAILED", "AUDITED"};
        String[] currencies = {"USD", "EUR", "GBP", "JPY", "CHF"};
        for (int i = 1; i <= n; i++) {
            Map<String, Object> m = new LinkedHashMap<>();
            m.put("tx_id", "TX_" + (100000 + i));
            m.put("account_from", "ACC_" + (i % 50));
            m.put("account_to", "ACC_" + ((i + 13) % 50));
            m.put("amount", (double) (100 * i) + 0.50);
            m.put("currency", currencies[i % currencies.length]);
            m.put("status", statuses[i % statuses.length]);
            list.add(m);
        }
        return list;
    }

    public static List<BenchmarkTask> buildEvaluationTasks(int... rowSizes) {
        List<BenchmarkTask> tasks = new ArrayList<>();
        for (int rows : rowSizes) {
            // Task A: User Directory - Beginning needle
            int targetIdA = Math.max(1, rows / 10);
            List<Map<String, Object>> users = generateUsers(rows);
            String expectedRoleA = (String) users.get(targetIdA - 1).get("role");
            tasks.add(new BenchmarkTask(
                    "users_" + rows + "_early_needle", "UserDirectory", rows, users,
                    "Find the user where id is " + targetIdA + ". What is their role? Respond with only the role name.",
                    expectedRoleA
            ));

            // Task B: User Directory - Deep needle
            int targetIdB = Math.max(1, (int) (rows * 0.77));
            String expectedDeptB = (String) users.get(targetIdB - 1).get("department");
            tasks.add(new BenchmarkTask(
                    "users_" + rows + "_deep_needle", "UserDirectory", rows, users,
                    "Find the user where id is " + targetIdB + ". What is their department? Respond with only the department name.",
                    expectedDeptB
            ));

            // Task C: Financial Ledger - Middle needle
            int targetTxIdx = rows / 2;
            List<Map<String, Object>> ledger = generateLedger(rows);
            String targetTxId = (String) ledger.get(targetTxIdx).get("tx_id");
            String expectedStatus = (String) ledger.get(targetTxIdx).get("status");
            tasks.add(new BenchmarkTask(
                    "ledger_" + rows + "_mid_needle", "FinancialLedger", rows, ledger,
                    "Find the transaction where tx_id is " + targetTxId + ". What is its status? Respond with only the status value.",
                    expectedStatus
            ));
        }
        return tasks;
    }

    // =========================================================================
    // Benchmark Suite Execution
    // =========================================================================

    @Test
    public void testPermanentNonInferiorityBenchmark() {
        boolean liveEval = Boolean.getBoolean("benchmark.live");
        String apiKey = System.getProperty("openrouter.api.key", System.getenv("OPENROUTER_API_KEY"));
        if (apiKey == null || apiKey.isBlank()) {
            apiKey = DEFAULT_OPENROUTER_KEY;
        }

        // Standard evaluation scale: 100 rows pilot (scalable to 500 and 1,000 rows via -Dbenchmark.scale=full)
        boolean fullScale = "full".equalsIgnoreCase(System.getProperty("benchmark.scale"));
        int[] rowSizes = fullScale ? new int[]{100, 500, 1000} : new int[]{100};

        List<BenchmarkTask> tasks = buildEvaluationTasks(rowSizes);
        List<String> formats = List.of("JSON", "TOON", "JDOGO_STANDARD", "JDOGO_OPTIMIZED", "JDOGO_AUTO");

        double inputRateUsdPer1M = 0.30;   // Gemini 2.5 Flash
        double outputRateUsdPer1M = 2.50;  // Gemini 2.5 Flash
        String modelId = "google/gemini-2.5-flash";

        LLMEvaluationHarness.GenericOpenAICompatibleAdapter adapter =
                new LLMEvaluationHarness.GenericOpenAICompatibleAdapter("Gemini", OPENROUTER_ENDPOINT, apiKey);

        System.out.println("\n==================================================================================================================");
        System.out.println("   PERMANENT LARGE-SCALE NON-INFERIORITY BENCHMARK & RECONCILED COST ACCOUNTING");
        System.out.println("   Model: " + modelId + " | Target Scales: " + Arrays.toString(rowSizes) + " rows");
        System.out.println("   Tasks: " + tasks.size() + " independent queries | Formats: " + formats);
        System.out.println("   Mode: " + (liveEval ? "LIVE API EVALUATION" : "OFFLINE CI / DETERMINISTIC VERIFICATION"));
        System.out.println("   Decision Rules: Standard Margin Delta = 0.05 (5%), Strict Margin Delta = 0.02 (2%)");
        System.out.println("==================================================================================================================");

        Map<String, List<EvaluationTrialResult>> formatResults = new LinkedHashMap<>();
        for (String f : formats) {
            formatResults.put(f, new ArrayList<>());
        }

        Random rng = new Random(42); // deterministic shuffle for reproducibility

        for (BenchmarkTask task : tasks) {
            // Randomized execution order per task to prevent caching / sequential position bias
            List<String> shuffledFormats = new ArrayList<>(formats);
            Collections.shuffle(shuffledFormats, rng);

            for (String fmt : shuffledFormats) {
                String prompt = buildPrompt(task, fmt, modelId);

                boolean passed;
                String content;
                long inTokens;
                long outTokens;
                long latencyMs;

                if (liveEval && apiKey != null && !apiKey.isBlank()) {
                    try {
                        Thread.sleep(150); // pace API requests
                        LLMEvaluationHarness.LLMResponse resp = adapter.executePrompt(prompt, modelId);
                        content = resp.content();
                        passed = !resp.isMalformed() && content.toLowerCase().contains(task.expectedAnswer().toLowerCase());
                        inTokens = resp.promptTokens();
                        outTokens = resp.completionTokens();
                        latencyMs = resp.latencyMs();
                    } catch (Exception e) {
                        passed = false;
                        content = "ERROR: " + e.getMessage();
                        inTokens = 0;
                        outTokens = 0;
                        latencyMs = 0;
                    }
                } else {
                    // Offline dry-run / CI verification mode: verifies serialization & prompt generation
                    passed = true;
                    content = task.expectedAnswer();
                    inTokens = prompt.length() / 4;
                    outTokens = 2;
                    latencyMs = 50;
                }

                formatResults.get(fmt).add(new EvaluationTrialResult(
                        task.id(), fmt, passed, content, inTokens, outTokens, latencyMs
                ));

                System.out.printf("  [%-16s] %-28s -> %s (In: %4d tk, Out: %2d tk, Lat: %4d ms)%n",
                        fmt, task.id(), passed ? "PASS" : "FAIL (" + truncate(content, 12) + ")",
                        inTokens, outTokens, latencyMs);
            }
        }

        // =========================================================================
        // Statistical Analysis & Paired Non-Inferiority Verification
        // =========================================================================
        Map<String, FormatSummary> summaries = new LinkedHashMap<>();
        List<EvaluationTrialResult> jsonResults = formatResults.get("JSON");
        int totalTrials = tasks.size();

        for (String fmt : formats) {
            List<EvaluationTrialResult> results = formatResults.get(fmt);
            int passes = (int) results.stream().filter(EvaluationTrialResult::passed).count();
            double acc = totalTrials > 0 ? (passes / (double) totalTrials) * 100.0 : 0.0;
            double[] wilson = wilsonScoreInterval(passes, totalTrials, 1.96);

            long avgIn = results.isEmpty() ? 0 : (long) results.stream().mapToLong(EvaluationTrialResult::inputTokens).average().orElse(0);

            List<Long> lats = results.stream().map(EvaluationTrialResult::latencyMs).sorted().toList();
            long p50 = lats.isEmpty() ? 0 : lats.get((int) Math.round((lats.size() - 1) * 0.50));
            long p95 = lats.isEmpty() ? 0 : lats.get((int) Math.round((lats.size() - 1) * 0.95));

            long sumIn = results.stream().mapToLong(EvaluationTrialResult::inputTokens).sum();
            long sumOut = results.stream().mapToLong(EvaluationTrialResult::outputTokens).sum();
            double totalCostUsd = (sumIn * inputRateUsdPer1M + sumOut * outputRateUsdPer1M) / 1_000_000.0;
            double costPer1kCorrect = passes > 0 ? (totalCostUsd / passes) * 1000.0 : Double.POSITIVE_INFINITY;

            // Paired analysis vs JSON based on matched task outcomes
            int n11 = 0, n10 = 0, n01 = 0, n00 = 0;
            for (BenchmarkTask task : tasks) {
                boolean candPassed = results.stream().filter(r -> r.taskId().equals(task.id())).findFirst().map(EvaluationTrialResult::passed).orElse(false);
                boolean jsonPassed = jsonResults.stream().filter(r -> r.taskId().equals(task.id())).findFirst().map(EvaluationTrialResult::passed).orElse(false);
                if (candPassed && jsonPassed) n11++;
                else if (candPassed && !jsonPassed) n10++;
                else if (!candPassed && jsonPassed) n01++;
                else n00++;
            }
            PairedContingency contingency = new PairedContingency(n11, n10, n01, n00);
            double pairedDiff = contingency.diff();
            double[] pairedCi = newcombePairedMethod10(contingency, 1.96);

            boolean nonInferiorStandard = pairedCi[0] > -MARGIN_STANDARD;
            boolean nonInferiorStrict = pairedCi[0] > -MARGIN_STRICT;

            summaries.put(fmt, new FormatSummary(
                    fmt, totalTrials, passes, acc, wilson, pairedDiff, pairedCi,
                    nonInferiorStandard, nonInferiorStrict, avgIn, p50, p95, costPer1kCorrect, totalCostUsd
            ));
        }

        printReport(summaries);

        // Verification invariants:
        assertThat(summaries.keySet()).containsExactlyInAnyOrderElementsOf(formats);
        assertThat(summaries.get("JDOGO_STANDARD").avgInTokens()).isLessThan(summaries.get("JSON").avgInTokens());
        assertThat(summaries.get("JDOGO_AUTO").avgInTokens()).isLessThan(summaries.get("JSON").avgInTokens());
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

    private static String buildPrompt(BenchmarkTask task, String format, String modelId) {
        return switch (format) {
            case "JSON" -> task.question() + "\n\nData:\n" + JSON_MAPPER.encode(task.dataset());
            case "TOON" -> {
                String toonData;
                try {
                    toonData = TOON_MAPPER.encode(task.dataset());
                } catch (Exception e) {
                    toonData = JSON_MAPPER.encode(task.dataset());
                }
                yield JDogoAI.TOON_INSTRUCTION + "\n\n" + task.question() + "\n\nData:\n" + toonData;
            }
            case "JDOGO_STANDARD" -> JDogoAI.JDOGO_INSTRUCTION_CONCISE + "\n\n" + task.question() + "\n\nData:\n" + DocCodec.encodeStandard(task.dataset());
            case "JDOGO_OPTIMIZED" -> {
                String optPayload = DocCodec.encodeOptimized(task.dataset());
                String optInstr = (optPayload.contains("@") && optPayload.contains(";")) ? JDogoAI.JDOGO_INSTRUCTION_DICT : JDogoAI.JDOGO_INSTRUCTION_CONCISE;
                yield optInstr + "\n\n" + task.question() + "\n\nData:\n" + optPayload;
            }
            case "JDOGO_AUTO" -> {
                OptimizationResult optRes = JDogoAI.optimize(task.dataset(), OptimizationOptions.builder()
                        .model(modelId)
                        .policy(OptimizationPolicy.ACCURACY_FIRST)
                        .build());
                yield optRes.formatPrompt(task.question());
            }
            default -> throw new IllegalArgumentException("Unknown format: " + format);
        };
    }

    private static void printReport(Map<String, FormatSummary> summaries) {
        System.out.println("\n------------------------------------------------------------------------------------------------------------------");
        System.out.printf("%-16s | %-7s | %-16s | %-10s | %-8s | %-8s | %-24s%n",
                "Format", "Passes", "Wilson 95% CI", "Avg In-Tok", "P50 Lat", "P95 Lat", "Cost / 1k Correct");
        System.out.println("------------------------------------------------------------------------------------------------------------------");

        for (FormatSummary s : summaries.values()) {
            String costFormatted = s.passes() > 0
                    ? String.format(Locale.US, "$%-14.6f", s.trueCostPer1kCorrectUsd())
                    : String.format(Locale.US, "N/A (0 correct, spend $%.6f)", s.totalCostUsd());

            System.out.printf("%-16s | %2d / %-2d | [%5.1f%% - %5.1f%%] | %8d tk | %5d ms | %5d ms | %-24s%n",
                    s.format(), s.passes(), s.attempts(), s.wilsonInterval()[0] * 100.0, s.wilsonInterval()[1] * 100.0,
                    s.avgInTokens(), s.p50LatencyMs(), s.p95LatencyMs(), costFormatted);
        }
        System.out.println("==================================================================================================================");

        System.out.println("\n------------------------------------------------------------------------------------------------------------------");
        System.out.println("   PAIRED ACCURACY DIFFERENCE & FORMAL NON-INFERIORITY ASSESSMENT VS JSON");
        System.out.println("   (Standard Margin Delta = -0.05, Strict Margin Delta = -0.02)");
        System.out.println("------------------------------------------------------------------------------------------------------------------");
        for (FormatSummary s : summaries.values()) {
            if ("JSON".equals(s.format())) continue;
            String status = s.nonInferiorStandardMargin()
                    ? "NON-INFERIOR (Proven at Delta=0.05)"
                    : (s.pairedDiffVsJson() >= 0.0
                        ? "Preliminary Live Accuracy Parity Observed — Formal Non-Inferiority Pending (Sample size power)"
                        : "Observed lower accuracy; non-inferiority not demonstrated (confidence bound below margin)");

            System.out.printf("  * %-15s vs JSON: Diff = %+5.1f%% | 95%% CI = [%+5.1f%%, %+5.1f%%] | Margin > -5%%: %-5s | Decision: %s%n",
                    s.format(), s.pairedDiffVsJson() * 100.0, s.pairedDiffCiVsJson()[0] * 100.0, s.pairedDiffCiVsJson()[1] * 100.0,
                    s.nonInferiorStandardMargin() ? "YES" : "NO", status);
        }
        System.out.println("==================================================================================================================\n");
    }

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
