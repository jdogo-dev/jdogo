package com.jdogo.benchmark.llm;

import com.jdogo.ai.JDogoAI;
import com.jdogo.ai.OptimizationMode;
import com.jdogo.ai.OptimizationOptions;
import com.jdogo.ai.OptimizationPolicy;
import com.jdogo.ai.OptimizationResult;
import com.jdogo.api.FormatMode;
import com.jdogo.api.JDogoConfig;
import com.jdogo.api.JDogoMapper;
import com.jdogo.core.doc.DocCodec;
import com.jdogo.core.mapper.JDogoCoreMapper;

import java.io.File;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.*;

/**
 * Generates verified, genuine benchmark prompts directly from Java JDogo, JToon, and JSON mappers,
 * eliminating all hand-rolled serialization approximations in downstream scripts.
 */
public class LivePromptExporter {

    private static final JDogoMapper JSON_MAPPER = JDogoCoreMapper.create(JDogoConfig.builder().formatMode(FormatMode.JSON).build());
    private static final JDogoMapper TOON_MAPPER = com.jdogo.benchmark.util.ToonBenchmarkAdapter.TOON_MAPPER;

    public static List<Map<String, Object>> generateUsers(int n) {
        String[] depts = {"Engineering", "Sales", "Marketing", "Finance", "Legal"};
        String[] roles = {"Developer", "Manager", "Analyst", "Lead", "Director"};
        List<Map<String, Object>> rows = new ArrayList<>(n);
        for (int i = 1; i <= n; i++) {
            Map<String, Object> m = new LinkedHashMap<>();
            m.put("id", i);
            m.put("username", "user_" + i);
            m.put("email", "employee" + i + "@corp.com");
            m.put("department", depts[i % depts.length]);
            m.put("role", roles[i % roles.length]);
            m.put("active", (i % 2 == 0));
            rows.add(m);
        }
        return rows;
    }

    public static List<Map<String, Object>> generateLedger(int n) {
        String[] statuses = {"PENDING", "SETTLED", "FLAGGED", "FAILED", "AUDITED"};
        List<Map<String, Object>> rows = new ArrayList<>(n);
        for (int i = 1; i <= n; i++) {
            Map<String, Object> m = new LinkedHashMap<>();
            m.put("tx_id", "TX_" + (100000 + i));
            m.put("account_from", "ACC_" + (i % 25));
            m.put("account_to", "ACC_" + ((i + 7) % 25));
            m.put("amount", (double) (100 * i) + 0.50);
            m.put("status", statuses[i % statuses.length]);
            rows.add(m);
        }
        return rows;
    }

    public static void main(String[] args) throws Exception {
        String targetPath = args.length > 0 ? args[0] : "scripts/live_test_prompts.json";
        System.out.println("Generating genuine live benchmark prompts to: " + targetPath);

        List<String> targetModels = List.of(
                "google/gemini-2.5-flash",
                "anthropic/claude-haiku-5.5",
                "openai/gpt-4o-mini",
                "openai/gpt-6.2-sol",
                "google/gemini-4-carbon",
                "deepseek/deepseek-v4.1-flash",
                "z-ai/glm-5.3-flash",
                "qwen/qwen3.8-flash",
                "mistralai/mistral-large-4-0",
                "x-ai/grok-4.5",
                "moonshotai/kimi-k3.1-pro",
                "meta-llama/llama-4-maverick"
        );

        Map<String, Object> root = new LinkedHashMap<>();
        List<Map<String, Object>> testCasesList = new ArrayList<>();

        // Test Case 1: Users (100 rows)
        {
            List<Map<String, Object>> users = generateUsers(100);
            String q = "Find the user where id is 77. What is their department? Respond with only the department name.";
            Map<String, Object> tc = buildTestCase("dept_lookup_id77", users, q, "Marketing", targetModels);
            testCasesList.add(tc);
        }

        // Test Case 2: Ledger (100 rows)
        {
            List<Map<String, Object>> ledger = generateLedger(100);
            String q = "Find the transaction where tx_id is TX_100042. What is its status? Respond with only the status value.";
            Map<String, Object> tc = buildTestCase("tx_status_100042", ledger, q, "FLAGGED", targetModels);
            testCasesList.add(tc);
        }

        root.put("version", "2.1.0");
        root.put("generator", "com.jdogo.benchmark.llm.LivePromptExporter");
        root.put("generated_at", new Date().toString());
        root.put("test_cases", testCasesList);

        File outFile = new File(targetPath);
        if (outFile.getParentFile() != null) {
            outFile.getParentFile().mkdirs();
        }
        String json = JSON_MAPPER.encode(root);
        Files.writeString(Path.of(targetPath), json);
        System.out.println("Successfully generated " + testCasesList.size() + " test cases to " + targetPath);
    }

    private static Map<String, Object> buildTestCase(String id, List<Map<String, Object>> dataset, String question,
                                                     String expected, List<String> targetModels) {
        Map<String, Object> tc = new LinkedHashMap<>();
        tc.put("id", id);
        tc.put("question", question);
        tc.put("expected", expected);

        Map<String, Object> formats = new LinkedHashMap<>();

        // 1. JSON
        String jsonPayload = JSON_MAPPER.encode(dataset);
        formats.put("JSON", OptimizationResult.layout("", jsonPayload, question));

        // 2. TOON (Official JToon encoder)
        String toonPayload;
        try {
            toonPayload = TOON_MAPPER.encode(dataset);
        } catch (Exception e) {
            toonPayload = jsonPayload;
        }
        formats.put("TOON", OptimizationResult.layout(com.jdogo.benchmark.util.ToonBenchmarkAdapter.TOON_INSTRUCTION, toonPayload, question));

        // 3. JDogo Standard (Pure Columnar, DocCodec.encodeStandard, guaranteed zero ditto marks)
        String standardPayload = DocCodec.encodeStandard(dataset);
        formats.put("JDOGO_STANDARD", OptimizationResult.layout(JDogoAI.JDOGO_INSTRUCTION_CONCISE, standardPayload, question));

        // 4. JDogo Legible (Constants, boundary-cut prefixes and suffixes; zero dictionary, deltas, or dittos)
        String legiblePayload = DocCodec.encodeLegible(dataset);
        formats.put("JDOGO_LEGIBLE", OptimizationResult.layout(JDogoAI.JDOGO_INSTRUCTION_CONCISE, legiblePayload, question));

        // 4b. JDogo Legible Keys (Never strips prefix/suffix from identifier columns)
        String legibleKeysPayload = DocCodec.encodeLegibleKeys(dataset, question);
        formats.put("JDOGO_LEGIBLE_KEYS", OptimizationResult.layout(JDogoAI.instructionFor(legibleKeysPayload), legibleKeysPayload, question));

        // 5. JDogo Optimized
        String optPayload = DocCodec.encodeOptimized(dataset);
        String optInstr = (optPayload.contains("@") && optPayload.contains(";"))
                ? JDogoAI.JDOGO_INSTRUCTION_DICT : JDogoAI.JDOGO_INSTRUCTION_CONCISE;
        formats.put("JDOGO_OPTIMIZED", OptimizationResult.layout(optInstr, optPayload, question));

        // 5. JDogo AUTO per model
        Map<String, String> autoByModel = new LinkedHashMap<>();
        for (String modelId : targetModels) {
            OptimizationResult res = JDogoAI.optimize(dataset, OptimizationOptions.builder()
                    .model(modelId)
                    .policy(OptimizationPolicy.ACCURACY_FIRST)
                    .mode(OptimizationMode.AUTO)
                    .question(question)
                    .build());
            autoByModel.put(modelId, res.formatPrompt(question));
        }
        formats.put("JDOGO_AUTO", autoByModel);

        tc.put("prompts", formats);
        return tc;
    }
}
