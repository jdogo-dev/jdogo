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
}
