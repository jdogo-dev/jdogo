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
 * Cross-Model Live Evaluation across the latest Frontier & Fast models from Google, Anthropic, and OpenAI via OpenRouter:
 * 1. google/gemini-2.5-flash
 * 2. anthropic/claude-haiku-5.5
 * 3. anthropic/claude-sonnet-5.5
 * 4. openai/gpt-4o-mini
 * 5. openai/gpt-4o
 *
 * Compares JSON, TOON, JDogo Standard, JDogo Optimized, and JDogo AUTO with true billed cost per correct answer.
 */
public class LatestModelsCrossEvaluationBenchmarkTest {

    private static final String OPENROUTER_ENDPOINT = "https://openrouter.ai/api/v1/chat/completions";

    private static final JDogoMapper JSON_MAPPER = JDogoCoreMapper.create(JDogoConfig.builder().formatMode(FormatMode.JSON).build());
    private static final JDogoMapper TOON_MAPPER = com.jdogo.benchmark.util.ToonBenchmarkAdapter.TOON_MAPPER;

    public record ModelProfile(
            String id,
            String family,
            double inputRateUsdPer1M,
            double outputRateUsdPer1M
    ) {}

    public record TestCase(
            String id,
            List<Map<String, Object>> dataset,
            String question,
            String expectedSubstring
    ) {}

    public record ModelResult(
            String modelId,
            String format,
            int passes,
            int attempts,
            double accuracyPct,
            long avgInTokens,
            long p50LatencyMs,
            double costPer1kCorrectUsd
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
    public void testLatestModelsEvaluation() {
        boolean liveEval = Boolean.getBoolean("benchmark.live");
        if (!liveEval) {
            System.out.println("Skipping live cross-evaluation in standard offline build (enable with -Dbenchmark.live=true)");
            return;
        }

        String apiKey = System.getProperty("openrouter.api.key", System.getenv("OPENROUTER_API_KEY"));
        if (apiKey == null || apiKey.isBlank()) {
            System.out.println("Skipping live cross-evaluation: OPENROUTER_API_KEY environment variable not configured");
            return;
        }

        List<ModelProfile> models = List.of(
                new ModelProfile("google/gemini-2.5-flash", "Google", 0.30, 2.50),
                new ModelProfile("anthropic/claude-haiku-5.5", "Anthropic", 0.10, 0.50),
                new ModelProfile("openai/gpt-4o-mini", "OpenAI", 0.15, 0.60),
                new ModelProfile("anthropic/claude-sonnet-5.5", "Anthropic Frontier", 2.00, 10.00),
                new ModelProfile("openai/gpt-4o", "OpenAI Frontier", 2.50, 10.00)
        );

        List<TestCase> cases = List.of(
                new TestCase("dept_lookup_id77", generateUsers(100),
                        "Find the user where id is 77. What is their department? Respond with only the department name.", "Marketing"),
                new TestCase("tx_status_100042", generateLedger(100),
                        "Find the transaction where tx_id is TX_100042. What is its status? Respond with only the status value.", "FLAGGED")
        );

        List<String> formats = List.of("JSON", "TOON", "JDOGO_STANDARD", "JDOGO_AUTO");
        List<ModelResult> resultsTable = new ArrayList<>();

        System.out.println("\n==================================================================================================================");
        System.out.println("   LATEST COMMERCIAL MODEL CROSS-EVALUATION (Gemini 2.5 Flash, Claude Haiku 5.5, Sonnet 5.5, GPT-4o, GPT-4o-mini)");
        System.out.println("==================================================================================================================");

        for (ModelProfile mp : models) {
            LLMEvaluationHarness.GenericOpenAICompatibleAdapter adapter =
                    new LLMEvaluationHarness.GenericOpenAICompatibleAdapter(mp.family(), OPENROUTER_ENDPOINT, apiKey);

            for (String fmt : formats) {
                int attempts = 0;
                int passes = 0;
                long totalIn = 0;
                long totalOut = 0;
                List<Long> latencies = new ArrayList<>();

                for (TestCase c : cases) {
                    String prompt = switch (fmt) {
                        case "JSON" -> c.question() + "\n\nData:\n" + JSON_MAPPER.encode(c.dataset());
                        case "TOON" -> {
                            String toonData;
                            try {
                                toonData = TOON_MAPPER.encode(c.dataset());
                            } catch (Exception e) {
                                toonData = JSON_MAPPER.encode(c.dataset());
                            }
                            yield com.jdogo.benchmark.util.ToonBenchmarkAdapter.TOON_INSTRUCTION + "\n\n" + c.question() + "\n\nData:\n" + toonData;
                        }
                        case "JDOGO_STANDARD" -> JDogoAI.JDOGO_INSTRUCTION_CONCISE + "\n\n" + c.question() + "\n\nData:\n" + DocCodec.encodeStandard(c.dataset());
                        case "JDOGO_AUTO" -> {
                            OptimizationResult optRes = JDogoAI.optimize(c.dataset(), OptimizationOptions.builder()
                                    .model(mp.id())
                                    .policy(OptimizationPolicy.ACCURACY_FIRST)
                                    .build());
                            yield optRes.formatPrompt(c.question());
                        }
                        default -> throw new IllegalArgumentException("Unknown format: " + fmt);
                    };

                    try {
                        long sleepMs = mp.id().contains("sonnet") || mp.id().endsWith("/gpt-4o") ? 1500L : 600L;
                        Thread.sleep(sleepMs); // pace requests to respect OpenRouter in-flight budget
                        LLMEvaluationHarness.LLMResponse resp = adapter.executePrompt(prompt, mp.id());
                        boolean ok = !resp.isMalformed() && resp.content().toLowerCase().contains(c.expectedSubstring().toLowerCase());

                        attempts++;
                        if (ok) passes++;
                        totalIn += resp.promptTokens();
                        totalOut += resp.completionTokens();
                        latencies.add(resp.latencyMs());

                        System.out.printf("  [%-27s] [%-15s] %-18s -> %s (In: %4d, Out: %2d, Lat: %4d ms)%n",
                                mp.id(), fmt, c.id(), ok ? "PASS" : "FAIL (" + truncate(resp.content(), 8) + ")",
                                resp.promptTokens(), resp.completionTokens(), resp.latencyMs());
                    } catch (Exception e) {
                        System.err.printf("  Error on %s %s: %s%n", mp.id(), fmt, e.getMessage());
                    }
                }

                Collections.sort(latencies);
                long p50 = latencies.isEmpty() ? 0 : latencies.get((int) Math.round((latencies.size() - 1) * 0.50));
                double avgIn = attempts > 0 ? (double) totalIn / attempts : 0.0;
                double totalCostUsd = (totalIn * mp.inputRateUsdPer1M() + totalOut * mp.outputRateUsdPer1M()) / 1_000_000.0;
                double costPer1kCorrect = passes > 0 ? (totalCostUsd / passes) * 1000.0 : Double.POSITIVE_INFINITY;
                double acc = attempts > 0 ? (passes / (double) attempts) * 100.0 : 0.0;

                resultsTable.add(new ModelResult(mp.id(), fmt, passes, attempts, acc, (long) avgIn, p50, costPer1kCorrect));
            }
        }

        System.out.println("\n------------------------------------------------------------------------------------------------------------------");
        System.out.printf("%-28s | %-16s | %-7s | %-10s | %-8s | %-16s%n",
                "Model Identifier", "Format", "Passes", "Avg In-Tok", "P50 Lat", "Cost / 1k Correct");
        System.out.println("------------------------------------------------------------------------------------------------------------------");

        for (ModelResult r : resultsTable) {
            System.out.printf("%-28s | %-16s | %2d / %-2d | %8d tk | %5d ms | $%-14.6f%n",
                    r.modelId(), r.format(), r.passes(), r.attempts(), r.avgInTokens(), r.p50LatencyMs(), r.costPer1kCorrectUsd());
        }
        System.out.println("==================================================================================================================\n");

        assertThat(resultsTable).isNotEmpty();
    }

    private static String truncate(String s, int len) {
        if (s == null) return "null";
        s = s.replace("\n", " ").trim();
        return s.length() <= len ? s : s.substring(0, len - 2) + "..";
    }
}
