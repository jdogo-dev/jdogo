package com.jdogo.benchmark;

import com.jdogo.ai.JDogoAI;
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
 * Enterprise benchmark comparing JSON, TOON, JDogo Standard (Accuracy-First),
 * and JDogo Optimized (Compression-First) under 100-row enterprise workloads
 * with reconciled cost-per-correct-answer accounting.
 */
public class AccuracyAwareScaleBenchmarkTest {

    private static final String OPENROUTER_ENDPOINT = "https://openrouter.ai/api/v1/chat/completions";

    private static final JDogoMapper JSON_MAPPER = JDogoCoreMapper.create(JDogoConfig.builder().formatMode(FormatMode.JSON).build());
    private static final JDogoMapper TOON_MAPPER = com.jdogo.benchmark.util.ToonBenchmarkAdapter.TOON_MAPPER;

    public record BenchmarkTask(
            String id,
            String description,
            List<Map<String, Object>> dataset,
            String question,
            String expectedSubstring
    ) {}

    public record EngineRates(
            String name,
            String modelId,
            double inputRatePerMillion,
            double outputRatePerMillion,
            LLMEvaluationHarness.LLMProviderAdapter adapter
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

    private static List<Map<String, Object>> generateTransactions(int n) {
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
    public void testAccuracyAwareScaleComparison() {
        boolean liveEval = Boolean.getBoolean("benchmark.live");
        if (!liveEval) {
            System.out.println("Skipping live accuracy-aware scale benchmark in standard offline build (enable with -Dbenchmark.live=true)");
            return;
        }

        String apiKey = System.getProperty("openrouter.api.key", System.getenv("OPENROUTER_API_KEY"));
        if (apiKey == null || apiKey.isBlank()) {
            System.out.println("Skipping live accuracy-aware scale benchmark: OPENROUTER_API_KEY environment variable not configured");
            return;
        }

        List<BenchmarkTask> tasks = List.of(
                new BenchmarkTask(
                        "100_row_dept_lookup",
                        "User Directory needle department lookup (ID 77)",
                        generateUsers(100),
                        "Look through the 100 user records and find the record where id is 77. What is their department? Answer with only the department name.",
                        "Marketing"
                ),
                new BenchmarkTask(
                        "100_row_tx_status",
                        "Transaction status exact lookup (TX_100042)",
                        generateTransactions(100),
                        "Look through the 100 transactions and find the record where tx_id is TX_100042. What is its status? Answer with only the status value.",
                        "FLAGGED"
                )
        );

        List<EngineRates> engines = List.of(
                new EngineRates("Google Gemini 2.5 Flash", "google/gemini-2.5-flash", 0.30, 2.50,
                        new LLMEvaluationHarness.GenericOpenAICompatibleAdapter("Gemini", OPENROUTER_ENDPOINT, apiKey)),
                new EngineRates("OpenAI GPT-4o-mini", "openai/gpt-4o-mini", 0.15, 0.60,
                        new LLMEvaluationHarness.GenericOpenAICompatibleAdapter("OpenAI", OPENROUTER_ENDPOINT, apiKey))
        );

        List<String> formats = List.of("JSON", "TOON", "JDOGO_STANDARD", "JDOGO_OPTIMIZED");

        System.out.println("\n=========================================================================================================");
        System.out.println("   ACCURACY-AWARE SCALE BENCHMARK: JSON vs TOON vs JDOGO STANDARD vs JDOGO OPTIMIZED");
        System.out.println("=========================================================================================================");

        for (EngineRates engine : engines) {
            System.out.printf("%n>>> Evaluating Engine: %s (%s)%n", engine.name(), engine.modelId());
            System.out.println("---------------------------------------------------------------------------------------------------------");
            System.out.printf("%-16s | %-22s | %-6s | %-8s | %-8s | %-8s | %-14s%n",
                    "Format", "Task", "Status", "In-Tok", "Out-Tok", "Latency", "Billed Cost / 1k");
            System.out.println("---------------------------------------------------------------------------------------------------------");

            Map<String, Long> totalInTokens = new HashMap<>();
            Map<String, Long> totalOutTokens = new HashMap<>();
            Map<String, Long> totalLatency = new HashMap<>();
            Map<String, Integer> passes = new HashMap<>();
            Map<String, Integer> totals = new HashMap<>();

            for (String f : formats) {
                totalInTokens.put(f, 0L);
                totalOutTokens.put(f, 0L);
                totalLatency.put(f, 0L);
                passes.put(f, 0);
                totals.put(f, 0);
            }

            for (BenchmarkTask task : tasks) {
                for (String fmt : formats) {
                    String prompt;
                    switch (fmt) {
                        case "JSON" -> prompt = task.question() + "\n\nData:\n" + JSON_MAPPER.encode(task.dataset());
                        case "TOON" -> {
                            String toonData;
                            try {
                                toonData = TOON_MAPPER.encode(task.dataset());
                            } catch (Exception e) {
                                toonData = JSON_MAPPER.encode(task.dataset());
                            }
                            prompt = com.jdogo.benchmark.util.ToonBenchmarkAdapter.TOON_INSTRUCTION + "\n\n" + task.question() + "\n\nData:\n" + toonData;
                        }
                        case "JDOGO_STANDARD" -> prompt = JDogoAI.JDOGO_INSTRUCTION_CONCISE + "\n\n" + task.question() + "\n\nData:\n" + DocCodec.encodeStandard(task.dataset());
                        case "JDOGO_OPTIMIZED" -> {
                            String optPayload = DocCodec.encodeOptimized(task.dataset());
                            String optInstr = (optPayload.contains("@") && optPayload.contains(";")) ? JDogoAI.JDOGO_INSTRUCTION_DICT : JDogoAI.JDOGO_INSTRUCTION_CONCISE;
                            prompt = optInstr + "\n\n" + task.question() + "\n\nData:\n" + optPayload;
                        }
                        default -> throw new IllegalArgumentException("Unknown: " + fmt);
                    }

                    try {
                        Thread.sleep(250); // pace requests
                        LLMEvaluationHarness.LLMResponse resp = engine.adapter().executePrompt(prompt, engine.modelId());
                        boolean ok = !resp.isMalformed() && resp.content().toLowerCase().contains(task.expectedSubstring().toLowerCase());

                        totals.put(fmt, totals.get(fmt) + 1);
                        if (ok) passes.put(fmt, passes.get(fmt) + 1);

                        totalInTokens.put(fmt, totalInTokens.get(fmt) + resp.promptTokens());
                        totalOutTokens.put(fmt, totalOutTokens.get(fmt) + resp.completionTokens());
                        totalLatency.put(fmt, totalLatency.get(fmt) + resp.latencyMs());

                        double singleCost = (resp.promptTokens() * engine.inputRatePerMillion() + resp.completionTokens() * engine.outputRatePerMillion()) / 1_000_000.0;
                        double cost1k = singleCost * 1000.0;

                        System.out.printf("%-16s | %-22s | %-6s | %8d | %8d | %6d ms | $%-13.6f%n",
                                fmt, task.id(), ok ? "PASS" : "FAIL (" + truncate(resp.content(), 8) + ")",
                                resp.promptTokens(), resp.completionTokens(), resp.latencyMs(), cost1k);
                    } catch (Exception e) {
                        System.err.printf("  Error on %s %s: %s%n", fmt, task.id(), e.getMessage());
                    }
                }
            }

            System.out.println("---------------------------------------------------------------------------------------------------------");
            System.out.printf("Summary for %s:%n", engine.name());
            System.out.printf("%-16s | %-8s | %-12s | %-12s | %-12s | %-20s%n",
                    "Format", "Accuracy", "Avg In-Tok", "Avg Out-Tok", "Avg Latency", "Cost / 1k Correct");
            System.out.println("---------------------------------------------------------------------------------------------------------");

            for (String fmt : formats) {
                int tot = totals.get(fmt);
                int pas = passes.get(fmt);
                double acc = tot > 0 ? (pas / (double) tot) * 100.0 : 0.0;
                long avgIn = tot > 0 ? totalInTokens.get(fmt) / tot : 0;
                long avgOut = tot > 0 ? totalOutTokens.get(fmt) / tot : 0;
                long avgLat = tot > 0 ? totalLatency.get(fmt) / tot : 0;

                double totalCostAllAttempts = (totalInTokens.get(fmt) * engine.inputRatePerMillion() + totalOutTokens.get(fmt) * engine.outputRatePerMillion()) / 1_000_000.0;
                double costPer1kCorrect = (pas > 0) ? (totalCostAllAttempts / pas) * 1000.0 : Double.POSITIVE_INFINITY;

                System.out.printf("%-16s | %5.1f%%   | %10d tk | %10d tk | %9d ms | $%-18.6f%n",
                        fmt, acc, avgIn, avgOut, avgLat, costPer1kCorrect);
            }
            System.out.println("=========================================================================================================");
        }
    }

    private static String truncate(String s, int len) {
        if (s == null) return "null";
        s = s.replace("\n", " ").trim();
        return s.length() <= len ? s : s.substring(0, len - 2) + "..";
    }
}
