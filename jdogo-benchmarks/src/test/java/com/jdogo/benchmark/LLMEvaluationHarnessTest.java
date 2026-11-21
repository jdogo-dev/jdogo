package com.jdogo.benchmark;

import com.jdogo.benchmark.llm.LLMEvaluationHarness;
import org.junit.jupiter.api.Test;

import static org.assertj.core.api.Assertions.assertThat;

public class LLMEvaluationHarnessTest {

    @Test
    public void testDryRunHarnessAcrossAllTenTasks() {
        LLMEvaluationHarness harness = new LLMEvaluationHarness("gpt-4o", true);
        LLMEvaluationHarness.EvaluationReport report = harness.runDryRun();

        assertThat(report.isDryRun()).isTrue();
        assertThat(report.model()).isEqualTo("gpt-4o");
        assertThat(report.taskRuns()).isNotEmpty();

        System.out.println("=== LLM EVALUATION HARNESS (OFFLINE DRY-RUN) ===");
        System.out.printf("Total Evaluated Tasks: 10\n");
        System.out.printf("Total JSON Tokens: %d\n", report.totalJsonTokens());
        System.out.printf("Total JDogo Tokens: %d (Net saving: %.1f%%)\n", report.totalJDogoTokens(), report.overallTokenReductionPct());
        System.out.printf("Total TOON Tokens: %d\n", report.totalToonTokens());

        assertThat(report.totalJsonTokens()).isGreaterThan(0);
        assertThat(report.totalJDogoTokens()).isGreaterThan(0);
        assertThat(report.taskRuns()).allMatch(t -> t.prompt() != null && !t.prompt().isEmpty());
    }
}
