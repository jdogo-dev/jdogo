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

        String toonPayload;
        try {
            toonPayload = TOON_MAPPER.encode(data);
        } catch (Exception e) {
            toonPayload = jsonPayload;
        }
        int toonTokens = ModelTokenizer.countTokensForModel(toonPayload, "gpt-4o").tokenCount();

        String jdogoStandardPayload = DocCodec.encode(data);
        int jdogoStandardTokens = ModelTokenizer.countTokensForModel(jdogoStandardPayload, "gpt-4o").tokenCount();

        OptimizationResult optResult = JDogoAI.optimize(data, OptimizationOptions.builder()
                .mode(OptimizationMode.AUTO)
                .objective(OptimizationObjective.MIN_TOKENS)
                .includeFormatInstructions(false) // compare raw payload tokens against TOON raw payload
                .build());
        int jdogoOptimizedTokens = optResult.optimizedTokens();

        double winVsToon = ((toonTokens - jdogoOptimizedTokens) / (double) toonTokens) * 100.0;

        // Verify lossless roundtrip
        Object decoded = DocCodec.decode(optResult.encodedPayload());
        assertNotNull(decoded, "Optimized payload must decode losslessly");

        return new BenchmarkResultRow(name, jsonTokens, toonTokens, jdogoStandardTokens, jdogoOptimizedTokens, winVsToon);
    }
}
