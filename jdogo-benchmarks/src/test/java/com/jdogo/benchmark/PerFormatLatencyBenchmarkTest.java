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
 * Dedicated benchmark evaluating isolated per-format latency (ms),
 * token consumption, and cost per 1,000 correct answers across
 * JSON, TOON, JDogo Standard, and JDogo Optimized.
 */
public class PerFormatLatencyBenchmarkTest {

    private static final String OPENROUTER_ENDPOINT = "https://openrouter.ai/api/v1/chat/completions";

    private static final JDogoMapper JSON_MAPPER = JDogoCoreMapper.create(JDogoConfig.builder().formatMode(FormatMode.JSON).build());
    private static final JDogoMapper TOON_MAPPER = com.jdogo.benchmark.util.ToonBenchmarkAdapter.TOON_MAPPER;

    public record FormatMetrics(
            String formatName,
            int totalRequests,
            int successfulAnswers,
            double accuracyPct,
            long avgLatencyMs,
            long p50LatencyMs,
            long p90LatencyMs,
            long totalInputTokens,
            double estimatedCostPer1kCorrectUsd
    ) {}

    @Test
    public void testPerFormatLatencyAndCost() {
        boolean liveEval = Boolean.getBoolean("benchmark.live");
        if (!liveEval) {
            System.out.println("Skipping live per-format latency benchmark in standard offline build (enable with -Dbenchmark.live=true)");
            return;
        }

        String apiKey = System.getProperty("openrouter.api.key", System.getenv("OPENROUTER_API_KEY"));
        if (apiKey == null || apiKey.isBlank()) {
            System.out.println("Skipping live per-format latency benchmark: OPENROUTER_API_KEY environment variable not configured");
            return;
        }

        // Test with Gemini 2.5 Flash and OpenAI GPT-4o-mini for stable pricing and low latency
        List<EngineConfig> engines = List.of(
                new EngineConfig("Google Gemini 2.5 Flash", "google/gemini-2.5-flash", 0.075, // $0.075 / 1M input tokens
                        new LLMEvaluationHarness.GenericOpenAICompatibleAdapter("Gemini", OPENROUTER_ENDPOINT, apiKey)),
                new EngineConfig("OpenAI GPT-4o-mini", "openai/gpt-4o-mini", 0.150, // $0.150 / 1M input tokens
                        new LLMEvaluationHarness.GenericOpenAICompatibleAdapter("OpenAI", OPENROUTER_ENDPOINT, apiKey))
        );

        List<LLMEvaluationHarness.EvaluationTask> coreTasks = LLMEvaluationHarness.createDefaultTasks().stream()
                .filter(t -> t.id().equals("1_point_retrieval") ||
                             t.id().equals("2_multi_filtering") ||
                             t.id().equals("3_aggregation") ||
                             t.id().equals("5_high_precision"))
                .toList();

        List<String> formats = List.of("JSON", "TOON", "JDOGO_STANDARD", "JDOGO_OPTIMIZED");

        System.out.println("\n=========================================================================================");
        System.out.println("   ISOLATED PER-FORMAT LATENCY & COST-PER-1,000-CORRECT-ANSWERS BENCHMARK");
        System.out.println("=========================================================================================");

        for (EngineConfig engine : engines) {
            System.out.printf("%nEvaluating Engine: %s (%s)...%n", engine.name(), engine.modelId());
            Map<String, List<Long>> formatLatencies = new LinkedHashMap<>();
            Map<String, Integer> formatPasses = new LinkedHashMap<>();
            Map<String, Integer> formatTotals = new LinkedHashMap<>();
            Map<String, Long> formatInputTokens = new LinkedHashMap<>();

            for (String f : formats) {
                formatLatencies.put(f, new ArrayList<>());
                formatPasses.put(f, 0);
                formatTotals.put(f, 0);
                formatInputTokens.put(f, 0L);
            }

            for (LLMEvaluationHarness.EvaluationTask task : coreTasks) {
                for (String fmt : formats) {
                    String prompt;
                    switch (fmt) {
                        case "JSON" -> prompt = task.question() + " Answer with only the answer value.\n\nData:\n" + JSON_MAPPER.encode(task.dataset());
                        case "TOON" -> {
                            String toonData;
                            try {
                                toonData = TOON_MAPPER.encode(task.dataset());
                            } catch (Exception e) {
                                toonData = JSON_MAPPER.encode(task.dataset());
                            }
                            prompt = com.jdogo.benchmark.util.ToonBenchmarkAdapter.TOON_INSTRUCTION + "\n\n" + task.question() + " Answer with only the answer value.\n\nData:\n" + toonData;
                        }
                        case "JDOGO_STANDARD" -> prompt = JDogoAI.JDOGO_INSTRUCTION_CONCISE + "\n\n" + task.question() + " Answer with only the answer value.\n\nData:\n" + DocCodec.encodeStandard(task.dataset());
                        case "JDOGO_OPTIMIZED" -> {
                            String optPayload = DocCodec.encodeOptimized(task.dataset());
                            String optInstr = (optPayload.contains("@") && optPayload.contains(";")) ? JDogoAI.JDOGO_INSTRUCTION_DICT : JDogoAI.JDOGO_INSTRUCTION_CONCISE;
                            prompt = optInstr + "\n\n" + task.question() + " Answer with only the answer value.\n\nData:\n" + optPayload;
                        }
                        default -> throw new IllegalArgumentException("Unknown format: " + fmt);
                    }

                    try {
                        Thread.sleep(150); // pace requests
                        LLMEvaluationHarness.LLMResponse resp = engine.adapter().executePrompt(prompt, engine.modelId());
                        boolean verified = !resp.isMalformed() && LLMEvaluationHarness.verifyAccuracy(task.expectedAnswer(), resp.content());
                        
                        formatTotals.put(fmt, formatTotals.get(fmt) + 1);
                        if (verified) {
                            formatPasses.put(fmt, formatPasses.get(fmt) + 1);
                        }
                        formatLatencies.get(fmt).add(resp.latencyMs());
                        formatInputTokens.put(fmt, formatInputTokens.get(fmt) + resp.promptTokens());

                        System.out.printf("  [%s] %-15s | %-16s -> %s (latency: %d ms, tokens: %d)%n",
                                engine.name(), fmt, task.id(), verified ? "PASS" : "FAIL", resp.latencyMs(), resp.promptTokens());
                    } catch (Exception e) {
                        System.err.printf("  Error on %s %s: %s%n", fmt, task.id(), e.getMessage());
                    }
                }
            }

            System.out.printf("%n--- Per-Format Results for %s ---%n", engine.name());
            System.out.printf("%-16s | %-8s | %-10s | %-10s | %-12s | %-16s%n",
                    "Format", "Accuracy", "Avg Latency", "P90 Latency", "Avg In-Tokens", "Cost / 1k Correct");
            System.out.println("-----------------------------------------------------------------------------------------");

            for (String fmt : formats) {
                List<Long> lats = formatLatencies.get(fmt);
                int total = formatTotals.get(fmt);
                int pass = formatPasses.get(fmt);
                long totalTok = formatInputTokens.get(fmt);

                double acc = total > 0 ? (pass / (double) total) * 100.0 : 0.0;
                long avgLat = lats.isEmpty() ? 0 : (long) lats.stream().mapToLong(v -> v).average().orElse(0);
                Collections.sort(lats);
                long p90 = lats.isEmpty() ? 0 : lats.get((int) Math.min(lats.size() - 1, Math.round(lats.size() * 0.90)));
                long avgTok = total > 0 ? totalTok / total : 0;

                double costPer1k = (acc > 0) ? ((avgTok * 1000.0) / 1_000_000.0 * engine.pricePerMillionInput()) / (acc / 100.0) : Double.POSITIVE_INFINITY;

                System.out.printf("%-16s | %6.1f%%  | %7d ms | %7d ms | %10d tk | $%-14.6f%n",
                        fmt, acc, avgLat, p90, avgTok, costPer1k);
            }
            System.out.println("-----------------------------------------------------------------------------------------");
        }
    }

    private record EngineConfig(String name, String modelId, double pricePerMillionInput, LLMEvaluationHarness.LLMProviderAdapter adapter) {}
}
