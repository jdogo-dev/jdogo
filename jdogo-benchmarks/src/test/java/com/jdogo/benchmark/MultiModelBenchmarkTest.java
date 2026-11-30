package com.jdogo.benchmark;

import com.jdogo.ai.JDogoAI;
import com.jdogo.api.FormatMode;
import com.jdogo.api.JDogoConfig;
import com.jdogo.api.JDogoMapper;
import com.jdogo.benchmark.llm.LLMEvaluationHarness;
import com.jdogo.core.doc.DocCodec;
import com.jdogo.core.mapper.JDogoCoreMapper;
import org.junit.jupiter.api.Test;

import java.nio.charset.StandardCharsets;
import java.util.*;

import static org.assertj.core.api.Assertions.assertThat;

/**
 * Multi-Engine LLM Benchmark Suite evaluating JDogo comprehension, accuracy, and latency
 * across Claude, Gemini, OpenCode (local on-device), and OpenAI.
 */
public class MultiModelBenchmarkTest {

    private static final String OPENROUTER_ENDPOINT = "https://openrouter.ai/api/v1/chat/completions";

    private static final JDogoMapper JSON_MAPPER = JDogoCoreMapper.create(JDogoConfig.builder().formatMode(FormatMode.JSON).build());
    private static final JDogoMapper TOON_MAPPER = com.jdogo.benchmark.util.ToonBenchmarkAdapter.TOON_MAPPER;

    public record EngineResult(
            String engineName,
            String modelId,
            int totalPrompts,
            int passedPrompts,
            double accuracyPct,
            long averageLatencyMs,
            int jdogoOptPassed,
            int jdogoOptTotal
    ) {}

    @Test
    public void testLiveMultiModelComprehension() {
        boolean liveEval = Boolean.getBoolean("benchmark.live");
        if (!liveEval) {
            System.out.println("Skipping live multi-model benchmark in standard offline build (enable with -Dbenchmark.live=true)");
            return;
        }

        String apiKey = System.getProperty("openrouter.api.key", System.getenv("OPENROUTER_API_KEY"));
        if (apiKey == null || apiKey.isBlank()) {
            System.out.println("Skipping live multi-model benchmark: OPENROUTER_API_KEY environment variable not configured");
            return;
        }

        List<EngineConfig> engines = new ArrayList<>();

        // 1. Anthropic Claude (via OpenRouter)
        engines.add(new EngineConfig("Anthropic Claude", "anthropic/claude-haiku-4.5",
                new LLMEvaluationHarness.GenericOpenAICompatibleAdapter("Claude", OPENROUTER_ENDPOINT, apiKey)));

        // 2. Google Gemini (via OpenRouter)
        engines.add(new EngineConfig("Google Gemini", "google/gemini-2.5-flash",
                new LLMEvaluationHarness.GenericOpenAICompatibleAdapter("Gemini", OPENROUTER_ENDPOINT, apiKey)));

        // 3. OpenCode Local Beam (on-device)
        engines.add(new EngineConfig("OpenCode Beam (Local)", "opencode/beam-free",
                new LLMEvaluationHarness.OpenCodeCliAdapter("opencode/beam-free")));

        // 4. OpenCode Local DeepSeek (on-device)
        engines.add(new EngineConfig("OpenCode DeepSeek (Local)", "opencode/deepseek-v4.1-flash-free",
                new LLMEvaluationHarness.OpenCodeCliAdapter("opencode/deepseek-v4.1-flash-free")));

        // 5. OpenAI GPT-4o-mini (via OpenRouter)
        engines.add(new EngineConfig("OpenAI GPT-4o-mini", "openai/gpt-4o-mini",
                new LLMEvaluationHarness.GenericOpenAICompatibleAdapter("OpenAI", OPENROUTER_ENDPOINT, apiKey)));

        // Filter standard tasks down to 4 representative core challenges
        List<LLMEvaluationHarness.EvaluationTask> coreTasks = LLMEvaluationHarness.createDefaultTasks().stream()
                .filter(t -> t.id().equals("1_point_retrieval") ||
                             t.id().equals("2_multi_filtering") ||
                             t.id().equals("3_aggregation") ||
                             t.id().equals("5_high_precision"))
                .toList();

        List<EngineResult> summary = new ArrayList<>();

        System.out.println("\n===============================================================================");
        System.out.println("   MULTI-ENGINE LIVE LLM BENCHMARK: CLAUDE, GEMINI, OPENCODE, OPENAI");
        System.out.println("===============================================================================");

        for (EngineConfig engine : engines) {
            if (!engine.adapter().isAvailable()) {
                System.out.printf("[SKIP] Engine '%s' (%s) adapter unavailable%n", engine.name(), engine.modelId());
                continue;
            }

            System.out.printf("%nEvaluating Engine: %s (%s)...%n", engine.name(), engine.modelId());
            long startEngineTime = System.currentTimeMillis();

            int evaluatedCount = 0;
            int passedCount = 0;
            int jdogoOptTotal = 0;
            int jdogoOptPassed = 0;
            long latencySum = 0;

            for (LLMEvaluationHarness.EvaluationTask task : coreTasks) {
                // Formats: JSON, TOON, JDOGO_STANDARD, JDOGO_OPTIMIZED
                Map<String, String> formatPrompts = new LinkedHashMap<>();
                formatPrompts.put("JSON", task.question() + " Answer with only the answer value.\n\nData:\n" + JSON_MAPPER.encode(task.dataset()));
                try {
                    formatPrompts.put("TOON", com.jdogo.benchmark.util.ToonBenchmarkAdapter.TOON_INSTRUCTION + "\n\n" + task.question() + " Answer with only the answer value.\n\nData:\n" + TOON_MAPPER.encode(task.dataset()));
                } catch (Exception ignored) {}
                formatPrompts.put("JDOGO_STANDARD", JDogoAI.JDOGO_INSTRUCTION_CONCISE + "\n\n" + task.question() + " Answer with only the answer value.\n\nData:\n" + DocCodec.encodeStandard(task.dataset()));
                
                String optPayload = DocCodec.encodeOptimized(task.dataset());
                String optInstr = (optPayload.contains("@") && optPayload.contains(";")) ? JDogoAI.JDOGO_INSTRUCTION_DICT : JDogoAI.JDOGO_INSTRUCTION_CONCISE;
                formatPrompts.put("JDOGO_OPTIMIZED", optInstr + "\n\n" + task.question() + " Answer with only the answer value.\n\nData:\n" + optPayload);

                for (Map.Entry<String, String> entry : formatPrompts.entrySet()) {
                    String fmt = entry.getKey();
                    String prompt = entry.getValue();

                    try {
                        // Pace requests to avoid RPM spikes
                        Thread.sleep(150);
                        LLMEvaluationHarness.LLMResponse resp = engine.adapter().executePrompt(prompt, engine.modelId());
                        boolean verified = !resp.isMalformed() && LLMEvaluationHarness.verifyAccuracy(task.expectedAnswer(), resp.content());
                        evaluatedCount++;
                        latencySum += resp.latencyMs();
                        if (verified) passedCount++;

                        if ("JDOGO_OPTIMIZED".equals(fmt)) {
                            jdogoOptTotal++;
                            if (verified) jdogoOptPassed++;
                        }

                        System.out.printf("  [%s] %-16s | %-15s -> %s (latency: %d ms)%n",
                                engine.name(), task.id(), fmt, verified ? "PASS" : "FAIL (" + truncate(resp.content(), 15) + ")", resp.latencyMs());
                    } catch (Exception e) {
                        System.err.printf("  [%s] Error on %s %s: %s%n", engine.name(), task.id(), fmt, e.getMessage());
                    }
                }
            }

            long avgLatency = evaluatedCount > 0 ? latencySum / evaluatedCount : 0;
            double accPct = evaluatedCount > 0 ? (passedCount / (double) evaluatedCount) * 100.0 : 0.0;
            EngineResult result = new EngineResult(
                    engine.name(), engine.modelId(),
                    evaluatedCount, passedCount, accPct, avgLatency,
                    jdogoOptPassed, jdogoOptTotal
            );
            summary.add(result);

            System.out.printf("  => Summary for %s: %d/%d (%.1f%%) | JDogo Opt: %d/%d | Avg Latency: %d ms%n",
                    engine.name(), result.passedPrompts(), result.totalPrompts(),
                    result.accuracyPct(), result.jdogoOptPassed(), result.jdogoOptTotal(), result.averageLatencyMs());
        }

        System.out.println("\n===============================================================================");
        System.out.println("   CROSS-ENGINE BENCHMARK SUMMARY TABLE");
        System.out.println("===============================================================================");
        System.out.printf("%-26s | %-32s | %-8s | %-14s | %-12s%n",
                "Engine / Family", "Model Identifier", "Accuracy", "JDogo Opt Pass", "Avg Latency");
        System.out.println("-------------------------------------------------------------------------------");

        for (EngineResult res : summary) {
            System.out.printf("%-26s | %-32s | %6.1f%%  | %6d / %-4d   | %6d ms%n",
                    res.engineName(), res.modelId(), res.accuracyPct(),
                    res.jdogoOptPassed(), res.jdogoOptTotal(), res.averageLatencyMs());
        }
        System.out.println("===============================================================================");

        assertThat(summary).isNotEmpty();
    }

    private static String truncate(String s, int len) {
        if (s == null) return "null";
        s = s.replace("\n", " ").trim();
        return s.length() <= len ? s : s.substring(0, len - 2) + "..";
    }

    private record EngineConfig(String name, String modelId, LLMEvaluationHarness.LLMProviderAdapter adapter) {}
}
