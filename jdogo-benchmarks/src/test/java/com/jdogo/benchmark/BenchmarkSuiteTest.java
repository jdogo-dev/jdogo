package com.jdogo.benchmark;

import static org.junit.jupiter.api.Assertions.*;

import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.Paths;

import org.junit.jupiter.api.Test;

public class BenchmarkSuiteTest {

    @Test
    public void testRunBenchmarkSuiteAndGenerateReports() throws Exception {
        Path resultsDir = Paths.get("target/benchmark-results");
        BenchmarkSuiteRunner.runAndGenerateReports(resultsDir);

        assertTrue(Files.exists(resultsDir.resolve("serialization-results.csv")));
        assertTrue(Files.exists(resultsDir.resolve("token-results.csv")));
        assertTrue(Files.exists(resultsDir.resolve("accuracy-results.csv")));
        assertTrue(Files.exists(resultsDir.resolve("context-results.csv")));
        assertTrue(Files.exists(resultsDir.resolve("benchmark-summary.md")));

        // Also write to repository root benchmarks/results/
        Path rootResultsDir = Paths.get("../benchmarks/results");
        if (Files.exists(rootResultsDir)) {
            BenchmarkSuiteRunner.runAndGenerateReports(rootResultsDir);
        }
        Path localResultsDir = Paths.get("benchmarks/results");
        if (Files.exists(localResultsDir)) {
            BenchmarkSuiteRunner.runAndGenerateReports(localResultsDir);
        }
    }
}
