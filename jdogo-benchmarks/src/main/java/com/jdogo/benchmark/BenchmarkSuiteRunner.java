package com.jdogo.benchmark;

import com.jdogo.ai.tokenizer.ModelTokenizer;
import com.jdogo.api.FormatMode;
import com.jdogo.api.JDogoConfig;
import com.jdogo.api.JDogoMapper;
import com.jdogo.api.type.TypeReference;
import com.jdogo.core.mapper.JDogoCoreMapper;

import java.io.File;
import java.io.FileWriter;
import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.Paths;
import java.util.*;

public class BenchmarkSuiteRunner {

    public static void main(String[] args) throws Exception {
        runAndGenerateReports(Paths.get("benchmarks/results"));
    }

    public static void runAndGenerateReports(Path outputDir) throws Exception {
        Files.createDirectories(outputDir);

        JDogoMapper compactMapper = JDogoCoreMapper.create(JDogoConfig.builder().formatMode(FormatMode.COMPACT).build());
        JDogoMapper typedMapper = JDogoCoreMapper.create(JDogoConfig.builder().formatMode(FormatMode.TYPED).build());
        JDogoMapper jsonMapper = JDogoCoreMapper.create(JDogoConfig.builder().formatMode(FormatMode.JSON).build());
        JDogoMapper toonMapper = com.jdogo.benchmark.util.ToonBenchmarkAdapter.TOON_MAPPER;

        var customers = BenchmarkDatasetFactory.createCustomerDataset(100);
        var financial = BenchmarkDatasetFactory.createFinancialDataset(100);
        var uniform = BenchmarkDatasetFactory.createUniformTable(500);

        Map<String, Object> datasets = new LinkedHashMap<>();
        datasets.put("Flat_Customers_100", customers);
        datasets.put("Financial_UUID_Dec_100", financial);
        datasets.put("Uniform_Table_500", uniform);

        List<SerializationMetric> serializationMetrics = new ArrayList<>();
        List<TokenMetric> tokenMetrics = new ArrayList<>();
        List<AccuracyMetric> accuracyMetrics = new ArrayList<>();

        Map<String, JDogoMapper> formatMappers = new LinkedHashMap<>();
        formatMappers.put("JDogo_Compact", compactMapper);
        formatMappers.put("JDogo_Typed", typedMapper);
        formatMappers.put("TOON", toonMapper);
        formatMappers.put("Minified_JSON", jsonMapper);

        // Warm up JVM
        for (int w = 0; w < 50; w++) {
            compactMapper.encode(customers);
            jsonMapper.encode(customers);
        }

        for (Map.Entry<String, Object> dEntry : datasets.entrySet()) {
            String datasetName = dEntry.getKey();
            Object data = dEntry.getValue();

            int jsonTokens = 0;
            int toonTokens = 0;

            for (Map.Entry<String, JDogoMapper> fEntry : formatMappers.entrySet()) {
                String formatName = fEntry.getKey();
                JDogoMapper mapper = fEntry.getValue();

                // Serialization benchmark
                long start = System.nanoTime();
                String payload = "";
                int iterations = 100;
                for (int i = 0; i < iterations; i++) {
                    payload = mapper.encode(data);
                }
                long elapsed = System.nanoTime() - start;
                double avgLatencyUs = (elapsed / (double) iterations) / 1000.0;
                double opsPerSec = (iterations / (elapsed / 1_000_000_000.0));
                int bytes = payload.getBytes().length;
                int tokens = ModelTokenizer.countTokens(payload);

                if ("Minified_JSON".equals(formatName)) jsonTokens = tokens;
                if ("TOON".equals(formatName)) toonTokens = tokens;

                serializationMetrics.add(new SerializationMetric(
                        datasetName, formatName, opsPerSec, avgLatencyUs, bytes
                ));

                // Round-trip test: decode and compare every record by value with the input
                int matched = 0;
                int total = ((List<?>) data).size();
                String failure = null;
                try {
                    List<?> decoded;
                    if (datasetName.startsWith("Flat_Customers")) {
                        decoded = mapper.decode(payload, new TypeReference<List<BenchmarkDatasetFactory.CustomerRecord>>() {});
                    } else if (datasetName.startsWith("Financial")) {
                        decoded = mapper.decode(payload, new TypeReference<List<BenchmarkDatasetFactory.FinancialRecord>>() {});
                    } else {
                        decoded = mapper.decode(payload, new TypeReference<List<BenchmarkDatasetFactory.UniformTableRow>>() {});
                    }
                    List<?> original = (List<?>) data;
                    for (int i = 0; i < Math.min(original.size(), decoded.size()); i++) {
                        if (sameValue(original.get(i), decoded.get(i))) matched++;
                    }
                    if (decoded.size() != total) failure = "decoded " + decoded.size() + " of " + total + " records";
                } catch (Exception e) {
                    failure = e.getClass().getSimpleName() + ": " + e.getMessage();
                }
                boolean lossless = failure == null && matched == total;
                if (!lossless) {
                    System.err.println("Round trip failed for " + datasetName + " / " + formatName + ": "
                            + (failure != null ? failure : matched + " of " + total + " records equal"));
                }
                accuracyMetrics.add(new AccuracyMetric(datasetName, formatName, lossless,
                        String.format(Locale.US, "%d/%d", matched, total)));
            }

            // Record token metrics with diffs
            for (Map.Entry<String, JDogoMapper> fEntry : formatMappers.entrySet()) {
                String formatName = fEntry.getKey();
                String payload = fEntry.getValue().encode(data);
                int tokens = ModelTokenizer.countTokens(payload);
                double diffJson = jsonTokens > 0 ? ((tokens - jsonTokens) / (double) jsonTokens) * 100.0 : 0.0;
                double diffToon = toonTokens > 0 ? ((tokens - toonTokens) / (double) toonTokens) * 100.0 : 0.0;

                tokenMetrics.add(new TokenMetric(
                        datasetName, formatName, tokens, diffJson, diffToon
                ));
            }
        }

        // Write CSV reports
        writeSerializationCsv(outputDir.resolve("serialization-results.csv"), serializationMetrics);
        writeTokenCsv(outputDir.resolve("token-results.csv"), tokenMetrics);
        writeAccuracyCsv(outputDir.resolve("accuracy-results.csv"), accuracyMetrics);
        writeSummaryMarkdown(outputDir.resolve("benchmark-summary.md"), serializationMetrics, tokenMetrics, accuracyMetrics);
    }

    private static void writeSerializationCsv(Path path, List<SerializationMetric> list) throws IOException {
        try (FileWriter fw = new FileWriter(path.toFile())) {
            fw.write("Dataset,Format,OpsPerSec,AvgLatencyUs,Bytes\n");
            for (SerializationMetric m : list) {
                fw.write(String.format(Locale.US, "%s,%s,%.2f,%.2f,%d\n",
                        m.dataset, m.format, m.opsPerSec, m.avgLatencyUs, m.bytes));
            }
        }
    }

    private static void writeTokenCsv(Path path, List<TokenMetric> list) throws IOException {
        try (FileWriter fw = new FileWriter(path.toFile())) {
            fw.write("Dataset,Format,TokenCount,DiffVsJsonPct,DiffVsToonPct\n");
            for (TokenMetric m : list) {
                fw.write(String.format(Locale.US, "%s,%s,%d,%.2f%%,%.2f%%\n",
                        m.dataset, m.format, m.tokens, m.diffJson, m.diffToon));
            }
        }
    }

    private static void writeAccuracyCsv(Path path, List<AccuracyMetric> list) throws IOException {
        try (FileWriter fw = new FileWriter(path.toFile())) {
            fw.write("Dataset,Format,LosslessRoundTrip,RecordsEqual\n");
            for (AccuracyMetric m : list) {
                fw.write(String.format("%s,%s,%b,%s\n", m.dataset, m.format, m.lossless, m.score));
            }
        }
    }

    private static void writeSummaryMarkdown(
            Path path,
            List<SerializationMetric> sMetrics,
            List<TokenMetric> tMetrics,
            List<AccuracyMetric> aMetrics
    ) throws IOException {
        StringBuilder sb = new StringBuilder();
        sb.append("# JDogo 2.1 Benchmark Summary (RC1)\n\n");
        sb.append("**Date**: ").append(java.time.LocalDate.now()).append("  \n");
        sb.append(String.format("**Environment**: %s, %s %s  \n",
                System.getProperty("java.vm.name", "OpenJDK 64-Bit Server VM"),
                System.getProperty("os.name", "Linux"),
                System.getProperty("os.arch", "x86_64")));
        sb.append("**Evaluated Formats**: JDogo Compact, JDogo Typed, TOON 4.4 (JToon 2.0.9), Minified JSON  \n");
        sb.append("**Tokenizer**: o200k (jtokkit). Latency is one 100-iteration run with a short warm-up, so treat it as indicative.  \n\n");

        sb.append("## 1. Token Efficiency Comparison\n\n");
        sb.append("| Dataset | Format | Tokens | vs JSON | vs TOON |\n");
        sb.append("|---|---|---|---|---|\n");
        for (TokenMetric m : tMetrics) {
            sb.append(String.format(Locale.US, "| %s | %s | %d | %+.1f%% | %+.1f%% |\n",
                    m.dataset, m.format, m.tokens, m.diffJson, m.diffToon));
        }

        sb.append("\n## 2. Serialization Performance (Throughput & Latency)\n\n");
        sb.append("| Dataset | Format | Ops/sec | Avg Latency (µs) | Payload Bytes |\n");
        sb.append("|---|---|---|---|---|\n");
        for (SerializationMetric m : sMetrics) {
            sb.append(String.format(Locale.US, "| %s | %s | %,.0f | %.2f µs | %,d B |\n",
                    m.dataset, m.format, m.opsPerSec, m.avgLatencyUs, m.bytes));
        }

        sb.append("\n## 3. Correctness & Round-Trip Losslessness\n\n");
        sb.append("Each payload is decoded back into the record type and every record is compared field by field with the input (decimals by value).\n\n");
        sb.append("| Dataset | Format | Lossless | Records equal |\n");
        sb.append("|---|---|---|---|\n");
        for (AccuracyMetric m : aMetrics) {
            sb.append(String.format("| %s | %s | %s | %s |\n",
                    m.dataset, m.format, m.lossless ? "YES" : "NO", m.score));
        }

        sb.append("\n## 4. Summary\n\n");
        for (String format : List.of("JDogo_Compact", "JDogo_Typed")) {
            double minJson = Double.MAX_VALUE, maxJson = -Double.MAX_VALUE, minToon = Double.MAX_VALUE, maxToon = -Double.MAX_VALUE;
            for (TokenMetric m : tMetrics) {
                if (!m.format.equals(format)) continue;
                minJson = Math.min(minJson, m.diffJson); maxJson = Math.max(maxJson, m.diffJson);
                minToon = Math.min(minToon, m.diffToon); maxToon = Math.max(maxToon, m.diffToon);
            }
            sb.append(String.format(Locale.US, "- **%s**: %+.1f%% to %+.1f%% tokens vs minified JSON, %+.1f%% to %+.1f%% vs TOON on these datasets.\n",
                    format, minJson, maxJson, minToon, maxToon));
        }
        long lossless = aMetrics.stream().filter(m -> m.lossless).count();
        sb.append(String.format(Locale.US, "- **Round trip**: %d of %d format and dataset pairs decode back to the input exactly.\n", lossless, aMetrics.size()));
        sb.append("- For TOON on more shapes, with the reference `@toon-format/toon@4.4.0` encoder, see `TOON_REFERENCE_COMPARISON.md`.\n");

        Files.writeString(path, sb.toString());
    }

    /** Field-by-field equality for records; decimals compare by value (1250.99 equals 1250.9900). */
    static boolean sameValue(Object a, Object b) {
        if (a instanceof java.math.BigDecimal x && b instanceof java.math.BigDecimal y) return x.compareTo(y) == 0;
        if (a != null && b != null && a.getClass().isRecord() && a.getClass() == b.getClass()) {
            try {
                for (var c : a.getClass().getRecordComponents()) {
                    if (!sameValue(c.getAccessor().invoke(a), c.getAccessor().invoke(b))) return false;
                }
                return true;
            } catch (ReflectiveOperationException e) {
                return false;
            }
        }
        return Objects.equals(a, b);
    }

    public record SerializationMetric(String dataset, String format, double opsPerSec, double avgLatencyUs, int bytes) {}
    public record TokenMetric(String dataset, String format, int tokens, double diffJson, double diffToon) {}
    public record AccuracyMetric(String dataset, String format, boolean lossless, String score) {}
}
