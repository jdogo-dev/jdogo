package com.jdogo.benchmark;

import com.jdogo.benchmark.llm.LLMEvaluationHarness;
import org.junit.jupiter.api.Test;

import static org.assertj.core.api.Assertions.assertThat;

public class LLMEvaluationHarnessTest {

    @Test
    public void testDryRunHarnessAcrossAllTenTasks() {
        LLMEvaluationHarness harness = new LLMEvaluationHarness("gpt-4o", true);
        LLMEvaluationHarness.EvaluationReport report = harness.runDryRun();

        assertThat(report.liveModelVerified()).isFalse();
        assertThat(report.model()).isEqualTo("gpt-4o");
        assertThat(report.taskRuns()).isNotEmpty();

        System.out.println("=== LLM EVALUATION HARNESS (OFFLINE DRY-RUN) ===");
        System.out.printf("Total Evaluated Tasks: 10\n");
        System.out.printf("Total JSON Tokens: %d\n", report.totalJsonTokens());
        System.out.printf("Total TOON Tokens: %d\n", report.totalToonTokens());
        System.out.printf("Total JDogo Standard Tokens: %d\n", report.totalJDogoStandardTokens());
        System.out.printf("Total JDogo Optimized Tokens: %d (Net saving vs JSON: %.1f%%, vs TOON: %.1f%%)\n",
                report.totalJDogoOptimizedTokens(), report.overallTokenReductionVsJsonPct(), report.overallTokenReductionVsToonPct());
        System.out.printf("Total JDogo AUTO Tokens: %d\n", report.totalJDogoAutoTokens());

        assertThat(report.totalJsonTokens()).isGreaterThan(0);
        assertThat(report.totalJDogoOptimizedTokens()).isGreaterThan(0);
        assertThat(report.taskRuns()).allMatch(t -> t.prompt() != null && !t.prompt().isEmpty());
    }

    @Test
    public void testLiveLLMComprehensionOpenRouter() {
        boolean liveEval = Boolean.getBoolean("benchmark.live");
        if (!liveEval) {
            System.out.println("Skipping live OpenRouter test in standard offline build (enable with -Dbenchmark.live=true)");
            return;
        }

        String apiKey = System.getProperty("openrouter.api.key", System.getenv("OPENROUTER_API_KEY"));
        if (apiKey == null || apiKey.isBlank()) {
            System.out.println("Skipping live OpenRouter test: OPENROUTER_API_KEY not configured");
            return;
        }

        var adapter = new LLMEvaluationHarness.GenericOpenAICompatibleAdapter(
                "OpenRouter", "https://openrouter.ai/api/v1/chat/completions", apiKey);

        LLMEvaluationHarness harness = new LLMEvaluationHarness("openai/gpt-4o-mini", false, adapter);
        LLMEvaluationHarness.EvaluationReport report = harness.runLive();

        System.out.println("\n=======================================================");
        System.out.println("   JDOGO LIVE LLM EVALUATION REPORT (OPENROUTER / GPT-4O-MINI)");
        System.out.println("=======================================================");
        System.out.printf("Provider: %s | Model: %s%n", report.provider(), report.model());
        System.out.printf("Live Verified: %b | Total Tasks Evaluated: %d | Passed: %d (%.1f%%)%n%n",
                report.liveModelVerified(), report.totalLiveTasks(), report.totalLivePassed(), report.liveAccuracyPct());

        System.out.printf("%-18s | %-16s | %-10s | %-10s | %-6s | %-8s%n",
                "Task ID", "Format", "Expected", "Actual", "Pass", "Latency");
        System.out.println("-------------------------------------------------------------------------------");

        int jdogoOptCount = 0;
        int jdogoOptPassed = 0;

        for (var run : report.taskRuns()) {
            System.out.printf("%-18s | %-16s | %-10s | %-10s | %-6s | %d ms%n",
                    run.taskId(),
                    run.formatId(),
                    truncate(run.expectedAnswer(), 10),
                    truncate(run.actualAnswer(), 10),
                    run.accuracyVerified() ? "PASS" : "FAIL",
                    run.latencyMs());

            if ("JDOGO_OPTIMIZED".equals(run.formatId())) {
                jdogoOptCount++;
                if (run.accuracyVerified()) jdogoOptPassed++;
            }
        }

        System.out.println("-------------------------------------------------------------------------------");
        System.out.printf("JDogo Optimized Comprehension: %d / %d (%.1f%%)%n",
                jdogoOptPassed, jdogoOptCount, (jdogoOptPassed / (double) jdogoOptCount) * 100.0);
        System.out.printf("Token Comparison: JSON=%d, TOON=%d, JDogo Std=%d, JDogo Opt=%d (-%.1f%% vs TOON)%n",
                report.totalJsonTokens(), report.totalToonTokens(), report.totalJDogoStandardTokens(),
                report.totalJDogoOptimizedTokens(), report.overallTokenReductionVsToonPct());

        assertThat(report.liveModelVerified()).isTrue();
        assertThat(report.totalLivePassed()).isGreaterThanOrEqualTo((int) (report.totalLiveTasks() * 0.90));
        assertThat(jdogoOptPassed).isGreaterThanOrEqualTo(9); // At least 9/10 (>=90%)
    }

    private static String truncate(String s, int len) {
        if (s == null) return "null";
        s = s.replace("\n", " ").trim();
        return s.length() <= len ? s : s.substring(0, len - 2) + "..";
    }
}
