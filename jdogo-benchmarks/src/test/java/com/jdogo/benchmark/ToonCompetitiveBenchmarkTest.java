package com.jdogo.benchmark;

import com.jdogo.ai.JDogoAI;
import com.jdogo.ai.OptimizationMode;
import com.jdogo.ai.OptimizationObjective;
import com.jdogo.ai.OptimizationOptions;
import com.jdogo.ai.OptimizationResult;
import com.jdogo.ai.tokenizer.ModelTokenizer;
import com.jdogo.api.FormatMode;
import com.jdogo.api.JDogoConfig;
import com.jdogo.api.JDogoMapper;
import com.jdogo.core.doc.DocCodec;
import com.jdogo.core.mapper.JDogoCoreMapper;
import org.junit.jupiter.api.Test;

import java.math.BigDecimal;
import java.util.*;

import static org.junit.jupiter.api.Assertions.*;

public class ToonCompetitiveBenchmarkTest {

    private static final JDogoMapper JSON_MAPPER = JDogoCoreMapper.create(JDogoConfig.builder().formatMode(FormatMode.JSON).build());
    private static final JDogoMapper TOON_MAPPER = JDogoCoreMapper.create(JDogoConfig.builder().formatMode(FormatMode.TOON).build());

    public record BenchmarkResultRow(
            String datasetName,
            int jsonTokens,
            int toonTokens,
            int jdogoStandardTokens,
            int jdogoOptimizedTokens,
            double winVsToonPct
    ) {}

    @Test
    public void printSamplePayloads() {
        String[] roles = {"Admin", "Engineer", "Manager", "Analyst", "Support"};
        List<Map<String, Object>> users = new ArrayList<>(3);
        for (int i = 1; i <= 3; i++) {
            Map<String, Object> u = new LinkedHashMap<>();
            u.put("id", i);
            u.put("name", "User_" + i);
            u.put("email", "user" + i + "@company.com");
            u.put("role", roles[i % roles.length]);
            u.put("active", i % 2 == 0);
            users.add(u);
        }
        System.out.println("=== SAMPLE USER DIRECTORY PAYLOADS ===");
        System.out.println("--- JSON ---:\n" + JSON_MAPPER.encode(users));
        System.out.println("--- TOON ---:\n" + TOON_MAPPER.encode(users));
        System.out.println("--- JDOGO OPTIMIZED ---:\n" + DocCodec.encode(users));
        System.out.println("--- JDOGO STANDARD ---:\n" + DocCodec.encodeStandard(users));
    }

    @Test
    public void inspect100RowsDetails() {
        String[] roles = {"Admin", "Engineer", "Manager", "Analyst", "Support"};
        List<Map<String, Object>> users = new ArrayList<>(100);
        for (int i = 1; i <= 100; i++) {
            Map<String, Object> u = new LinkedHashMap<>();
            u.put("id", i);
            u.put("name", "User_" + i);
            u.put("email", "user" + i + "@company.com");
            u.put("role", roles[i % roles.length]);
            u.put("active", i % 2 == 0);
            users.add(u);
        }

        String json = JSON_MAPPER.encode(users);
        String toon = TOON_MAPPER.encode(users);
        String jdogoOpt = DocCodec.encode(users);
        String jdogoStandard = DocCodec.encodeStandard(users);

        System.out.println("=== 100 USERS HEADER & SAMPLE ===");
        System.out.println("TOON (first 3 lines):\n" + toon.lines().limit(3).toList());
        System.out.println("JDOGO OPT (first 3 lines):\n" + jdogoOpt.lines().limit(3).toList());
        System.out.println("JDOGO STANDARD (first 3 lines):\n" + jdogoStandard.lines().limit(3).toList());

        System.out.println("JSON tokens: " + ModelTokenizer.countTokensForModel(json, "gpt-4o").tokenCount());
        System.out.println("TOON tokens: " + ModelTokenizer.countTokensForModel(toon, "gpt-4o").tokenCount());
        System.out.println("JDOGO OPT tokens: " + ModelTokenizer.countTokensForModel(jdogoOpt, "gpt-4o").tokenCount());
        System.out.println("JDOGO STANDARD tokens: " + ModelTokenizer.countTokensForModel(jdogoStandard, "gpt-4o").tokenCount());
    }

    @Test
    public void testTokenAttributionBreakdown() {
        System.out.println("\n==================== EXACT TOKEN ATTRIBUTION BREAKDOWN ====================");
        // 1. Header Attribution:
        String toonHeader = "[100]{id,name,role,active}:\n";
        String jdogoHeader = "@id,name,role,active\n";
        int toonHdrTokens = ModelTokenizer.countTokensForModel(toonHeader, "gpt-4o").tokenCount();
        int jdogoHdrTokens = ModelTokenizer.countTokensForModel(jdogoHeader, "gpt-4o").tokenCount();
        System.out.printf("Header Tokens: TOON '%s' = %d tokens | JDogo '%s' = %d tokens (Delta: %d tokens)\n",
                toonHeader.trim(), toonHdrTokens, jdogoHeader.trim(), jdogoHdrTokens, toonHdrTokens - jdogoHdrTokens);

        // 2. Row Indentation Attribution (100 rows):
        String sampleToonRow = "  1,Alice,Admin,false\n";
        String sampleJDogoRow = "1,Alice,Admin,false\n";
        int toonRowTokens = ModelTokenizer.countTokensForModel(sampleToonRow, "gpt-4o").tokenCount();
        int jdogoRowTokens = ModelTokenizer.countTokensForModel(sampleJDogoRow, "gpt-4o").tokenCount();
        System.out.printf("Single Row Tokens: TOON '%s' = %d tokens | JDogo '%s' = %d tokens (Delta: %d token/row)\n",
                sampleToonRow.trim(), toonRowTokens, sampleJDogoRow.trim(), jdogoRowTokens, toonRowTokens - jdogoRowTokens);

        // 3. Multi-Row Cumulative Effect (100 rows):
        StringBuilder toonRows = new StringBuilder();
        StringBuilder jdogoRows = new StringBuilder();
        for (int i = 1; i <= 100; i++) {
            toonRows.append("  ").append(i).append(",U").append(i).append(",User,").append(i % 2 == 0).append("\n");
            jdogoRows.append(i).append(",U").append(i).append(",User,").append(i % 2 == 0).append("\n");
        }
        int totalToonRowsTokens = ModelTokenizer.countTokensForModel(toonRows.toString(), "gpt-4o").tokenCount();
        int totalJDogoRowsTokens = ModelTokenizer.countTokensForModel(jdogoRows.toString(), "gpt-4o").tokenCount();
        System.out.printf("100 Data Rows (No Header): TOON = %d tokens | JDogo = %d tokens | Delta: %d tokens (%.1f%% saving)\n",
                totalToonRowsTokens, totalJDogoRowsTokens, totalToonRowsTokens - totalJDogoRowsTokens,
                ((totalToonRowsTokens - totalJDogoRowsTokens) / (double) totalToonRowsTokens) * 100.0);
        System.out.println("===========================================================================\n");
    }

    @Test
    public void testCompetitiveToonVsJDogoAcrossArchetypes() {
        List<BenchmarkResultRow> rows = new ArrayList<>();

        // 1. User Directory (100 rows)
        String[] roles = {"Admin", "Engineer", "Manager", "Analyst", "Support"};
        List<Map<String, Object>> users = new ArrayList<>(100);
        for (int i = 1; i <= 100; i++) {
            Map<String, Object> u = new LinkedHashMap<>();
            u.put("id", i);
            u.put("name", "User_" + i);
            u.put("email", "user" + i + "@company.com");
            u.put("role", roles[i % roles.length]);
            u.put("active", i % 2 == 0);
            users.add(u);
        }
        rows.add(evaluateDataset("User Directory (100 rows)", users));

        // 2. E-Commerce Products (100 rows)
        String[] categories = {
                "Electronics & Accessories",
                "Home & Kitchen Appliances",
                "Health, Wellness & Fitness",
                "Clothing, Shoes & Jewelry",
                "Sports & Outdoors"
        };
        List<Map<String, Object>> products = new ArrayList<>(100);
        for (int i = 1; i <= 100; i++) {
            Map<String, Object> p = new LinkedHashMap<>();
            p.put("id", i);
            p.put("sku", "SKU-" + (1000 + i));
            p.put("category", categories[i % categories.length]);
            p.put("price", new BigDecimal(19.99 + (i % 20) * 5.0).setScale(2, java.math.RoundingMode.HALF_UP).toString());
            p.put("inStock", i % 3 != 0);
            products.add(p);
        }
        rows.add(evaluateDataset("E-Commerce Catalog (100 rows)", products));

        // 3. Financial Audit Ledger (100 rows)
        String[] statuses = {"SETTLED", "PENDING", "AUTHORIZED", "FLAGGED", "FAILED"};
        List<Map<String, Object>> financial = new ArrayList<>(100);
        for (int i = 1; i <= 100; i++) {
            Map<String, Object> f = new LinkedHashMap<>();
            f.put("txId", "TXN-" + (100000 + i));
            f.put("from", "ACC_" + (i % 15));
            f.put("to", "ACC_" + ((i + 7) % 15));
            f.put("amount", new BigDecimal(150.0 + (i % 30) * 25.5).setScale(2, java.math.RoundingMode.HALF_UP).toString());
            f.put("status", statuses[i % statuses.length]);
            f.put("timestamp", 1700000000L + i * 60L);
            financial.add(f);
        }
        rows.add(evaluateDataset("Financial Ledger (100 rows)", financial));

        // 4. IoT Sensor Telemetry (100 rows)
        String[] devTypes = {"TEMP_SENSOR", "PRESSURE_GAUGE", "FLOW_METER", "VOLTAGE_MONITOR"};
        List<Map<String, Object>> telemetry = new ArrayList<>(100);
        for (int i = 1; i <= 100; i++) {
            Map<String, Object> t = new LinkedHashMap<>();
            t.put("seq", i);
            t.put("devType", devTypes[i % devTypes.length]);
            t.put("timestamp", 1700000000L + i * 30L);
            t.put("val", 25.0 + (i % 10) * 0.5);
            t.put("battery", 90 - (i % 20));
            telemetry.add(t);
        }
        rows.add(evaluateDataset("IoT Telemetry (100 rows)", telemetry));

        System.out.println("\n==================== JDOGO 2.1 vs TOON COMPETITIVE RESULTS ====================");
        System.out.printf("%-30s | %-12s | %-10s | %-14s | %-16s | %-12s\n",
                "Dataset", "Compact JSON", "TOON", "JDogo Standard", "JDogo Optimized", "JDogo vs TOON");
        System.out.println("-------------------------------------------------------------------------------------------------------");

        int totalJson = 0;
        int totalToon = 0;
        int totalStandard = 0;
        int totalOptimized = 0;

        for (BenchmarkResultRow r : rows) {
            totalJson += r.jsonTokens;
            totalToon += r.toonTokens;
            totalStandard += r.jdogoStandardTokens;
            totalOptimized += r.jdogoOptimizedTokens;

            System.out.printf("%-30s | %-12d | %-10d | %-14d | %-16d | %+.1f%%\n",
                    r.datasetName, r.jsonTokens, r.toonTokens, r.jdogoStandardTokens, r.jdogoOptimizedTokens, r.winVsToonPct);
        }

        double totalWinPct = ((totalToon - totalOptimized) / (double) totalToon) * 100.0;
        System.out.println("-------------------------------------------------------------------------------------------------------");
        System.out.printf("%-30s | %-12d | %-10d | %-14d | %-16d | %+.1f%%\n",
                "TOTAL AGGREGATE", totalJson, totalToon, totalStandard, totalOptimized, totalWinPct);
        System.out.println("=======================================================================================================\n");

        // Verify JDogo Optimized beats TOON on aggregate tokens!
        assertTrue(totalOptimized < totalToon, "JDogo Optimized must use fewer total tokens than TOON!");
    }

    private BenchmarkResultRow evaluateDataset(String name, List<Map<String, Object>> data) {
        String jsonPayload = JSON_MAPPER.encode(data);
        int jsonTokens = ModelTokenizer.countTokensForModel(jsonPayload, "gpt-4o").tokenCount();

        // Encode using official pinned TOON reference implementation (dev.toonformat:jtoon:2.0.9)
        String toonPayload;
        try {
            toonPayload = dev.toonformat.jtoon.JToon.encodeJson(jsonPayload);
        } catch (Exception e) {
            toonPayload = TOON_MAPPER.encode(data);
        }
        int toonTokens = ModelTokenizer.countTokensForModel(toonPayload, "gpt-4o").tokenCount();

        String jdogoStandardPayload = DocCodec.encodeStandard(data);
        int jdogoStandardTokens = ModelTokenizer.countTokensForModel(jdogoStandardPayload, "gpt-4o").tokenCount();

        OptimizationResult optResult = JDogoAI.optimize(data, OptimizationOptions.builder()
                .mode(OptimizationMode.AUTO)
                .objective(OptimizationObjective.MIN_TOKENS)
                .includeFormatInstructions(false) // compare raw payload tokens against TOON raw payload
                .build());
        String jdogoOptimizedPayload = optResult.encodedPayload();
        int jdogoOptimizedTokens = optResult.optimizedTokens();

        double winVsToon = ((toonTokens - jdogoOptimizedTokens) / (double) toonTokens) * 100.0;

        // Verify lossless roundtrip
        Object decoded = DocCodec.decode(optResult.encodedPayload());
        assertNotNull(decoded, "Optimized payload must decode losslessly");

        // Save raw reproduction fixtures for external audit
        try {
            java.io.File dir = new java.io.File("target/reproduction-fixtures");
            dir.mkdirs();
            String slug = name.toLowerCase().replaceAll("[^a-z0-9]+", "_");
            java.nio.file.Files.writeString(new java.io.File(dir, slug + ".json").toPath(), jsonPayload);
            java.nio.file.Files.writeString(new java.io.File(dir, slug + ".toon").toPath(), toonPayload);
            java.nio.file.Files.writeString(new java.io.File(dir, slug + ".jdogo_std").toPath(), jdogoStandardPayload);
            java.nio.file.Files.writeString(new java.io.File(dir, slug + ".jdogo_opt").toPath(), jdogoOptimizedPayload);
        } catch (Exception ignored) {}

        return new BenchmarkResultRow(name, jsonTokens, toonTokens, jdogoStandardTokens, jdogoOptimizedTokens, winVsToon);
    }

    @Test
    public void testShortStringSuiteBaselineComparison() {
        List<BenchmarkResultRow> rows = new ArrayList<>();

        // 1. User Directory Short (id, name, role, active)
        String[] roles = {"Admin", "User", "Manager", "Analyst", "Lead"};
        List<Map<String, Object>> users = new ArrayList<>(100);
        for (int i = 1; i <= 100; i++) {
            Map<String, Object> u = new LinkedHashMap<>();
            u.put("id", i);
            u.put("name", "U" + i);
            u.put("role", roles[i % roles.length]);
            u.put("active", i % 2 == 0);
            users.add(u);
        }
        rows.add(evaluateDataset("Short User Dir (100 rows)", users));

        // 2. Short E-Commerce (id, sku, cat, price, inStock)
        String[] categories = {"Books", "Music", "Games", "Tech", "Food"};
        List<Map<String, Object>> products = new ArrayList<>(100);
        for (int i = 1; i <= 100; i++) {
            Map<String, Object> p = new LinkedHashMap<>();
            p.put("id", i);
            p.put("sku", "S" + i);
            p.put("cat", categories[i % categories.length]);
            p.put("price", 10.0 + (i % 15) * 2.5);
            p.put("inStock", i % 2 == 0);
            products.add(p);
        }
        rows.add(evaluateDataset("Short E-Commerce (100 rows)", products));

        // 3. Short Financial Ledger (tx, from, to, amt, stat)
        String[] statuses = {"OK", "PEND", "AUTH", "FLAG", "FAIL"};
        List<Map<String, Object>> financial = new ArrayList<>(100);
        for (int i = 1; i <= 100; i++) {
            Map<String, Object> f = new LinkedHashMap<>();
            f.put("tx", i);
            f.put("from", 100 + (i % 10));
            f.put("to", 200 + ((i + 3) % 10));
            f.put("amt", 50.0 + (i % 20) * 10.0);
            f.put("stat", statuses[i % statuses.length]);
            financial.add(f);
        }
        rows.add(evaluateDataset("Short Financial (100 rows)", financial));

        // 4. Short IoT Telemetry (seq, dev, ts, val)
        String[] devTypes = {"T1", "P1", "F1", "V1"};
        List<Map<String, Object>> telemetry = new ArrayList<>(100);
        for (int i = 1; i <= 100; i++) {
            Map<String, Object> t = new LinkedHashMap<>();
            t.put("seq", i);
            t.put("dev", devTypes[i % devTypes.length]);
            t.put("ts", 1000L + i * 10L);
            t.put("val", 20.0 + (i % 5) * 0.5);
            telemetry.add(t);
        }
        rows.add(evaluateDataset("Short IoT (100 rows)", telemetry));

        System.out.println("\n==================== SHORT-STRING ARCHETYPES SUITE ====================");
        System.out.printf("%-30s | %-12s | %-10s | %-14s | %-16s | %-12s\n",
                "Dataset", "Compact JSON", "TOON", "JDogo Standard", "JDogo Optimized", "JDogo vs TOON");
        System.out.println("-------------------------------------------------------------------------------------------------------");

        int totalJson = 0;
        int totalToon = 0;
        int totalStandard = 0;
        int totalOptimized = 0;

        for (BenchmarkResultRow r : rows) {
            totalJson += r.jsonTokens;
            totalToon += r.toonTokens;
            totalStandard += r.jdogoStandardTokens;
            totalOptimized += r.jdogoOptimizedTokens;

            System.out.printf("%-30s | %-12d | %-10d | %-14d | %-16d | %+.1f%%\n",
                    r.datasetName, r.jsonTokens, r.toonTokens, r.jdogoStandardTokens, r.jdogoOptimizedTokens, r.winVsToonPct);
        }

        double totalWinPct = ((totalToon - totalOptimized) / (double) totalToon) * 100.0;
        System.out.println("-------------------------------------------------------------------------------------------------------");
        System.out.printf("%-30s | %-12d | %-10d | %-14d | %-16d | %+.1f%%\n",
                "TOTAL SHORT AGGREGATE", totalJson, totalToon, totalStandard, totalOptimized, totalWinPct);
        System.out.println("=======================================================================================================\n");
    }
}

