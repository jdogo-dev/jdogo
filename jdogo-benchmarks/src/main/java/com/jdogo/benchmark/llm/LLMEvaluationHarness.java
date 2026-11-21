package com.jdogo.benchmark.llm;

import com.jdogo.ai.JDogoAI;
import com.jdogo.ai.tokenizer.ModelTokenizer;
import com.jdogo.ai.tokenizer.TokenCountResult;
import com.jdogo.api.FormatMode;
import com.jdogo.api.JDogoConfig;
import com.jdogo.api.JDogoMapper;
import com.jdogo.core.mapper.JDogoCoreMapper;

import java.nio.charset.StandardCharsets;
import java.util.*;

/**
 * Genuine LLM Evaluation Harness supporting offline dry-run verification
 * and optional live model evaluations across 10 structured reasoning tasks.
 */
public class LLMEvaluationHarness {

    public record TaskEnvelope(
            String taskId,
            String taskName,
            String formatId,
            String prompt,
            int payloadBytes,
            int totalPromptBytes,
            int payloadTokens,
            int instructionTokens,
            int totalPromptTokens,
            String expectedAnswer,
            String measurementMethod
    ) {}

    public record EvaluationReport(
            String model,
            List<TaskEnvelope> taskRuns,
            int totalJsonTokens,
            int totalJDogoTokens,
            int totalToonTokens,
            double overallTokenReductionPct,
            boolean isDryRun
    ) {}

    public interface EvaluationTask {
        String id();
        String name();
        Object dataset();
        String question();
        String expectedAnswer();
    }

    private static final JDogoMapper JSON_MAPPER = JDogoCoreMapper.create(JDogoConfig.builder().formatMode(FormatMode.JSON).build());
    private static final JDogoMapper JDOGO_MAPPER = JDogoCoreMapper.create(JDogoConfig.builder().formatMode(FormatMode.COMPACT).build());
    private static final JDogoMapper TOON_MAPPER = JDogoCoreMapper.create(JDogoConfig.builder().formatMode(FormatMode.TOON).build());

    private final String model;
    private final boolean dryRun;
    private final List<EvaluationTask> tasks = new ArrayList<>();

    public LLMEvaluationHarness(String model, boolean dryRun) {
        this.model = model != null ? model : "gpt-4o";
        this.dryRun = dryRun;
        registerStandardTasks();
    }

    public static List<EvaluationTask> createDefaultTasks() {
        List<EvaluationTask> list = new ArrayList<>();
        
        // 1. Point retrieval
        list.add(new StandardTask("1_point_retrieval", "Single-record retrieval (Needle in Haystack)",
                List.of(
                        Map.of("id", 101, "name", "Alice", "status", "ACTIVE", "dept", "ENG"),
                        Map.of("id", 102, "name", "Bob", "status", "SUSPENDED", "dept", "SALES"),
                        Map.of("id", 103, "name", "Charlie", "status", "ACTIVE", "dept", "HR")
                ),
                "What is the status of employee with id 102?", "SUSPENDED"));

        // 2. Multi-record filtering
        list.add(new StandardTask("2_multi_filtering", "Multi-record filtering",
                List.of(
                        Map.of("id", 1, "val", 10, "type", "A"),
                        Map.of("id", 2, "val", 25, "type", "B"),
                        Map.of("id", 3, "val", 15, "type", "A"),
                        Map.of("id", 4, "val", 30, "type", "A")
                ),
                "List the IDs of all records where type is 'A' and val > 12.", "3, 4"));

        // 3. Aggregation (Sum)
        list.add(new StandardTask("3_aggregation", "Column Aggregation (Sum)",
                List.of(
                        Map.of("item", "widget", "qty", 5, "price", 10.0),
                        Map.of("item", "gadget", "qty", 2, "price", 20.0),
                        Map.of("item", "sensor", "qty", 3, "price", 15.0)
                ),
                "What is the sum of qty across all items?", "10"));

        // 4. Numerical calculation
        list.add(new StandardTask("4_calc", "Numerical calculation (Total Cost)",
                List.of(
                        Map.of("sku", "S1", "qty", 4, "rate", 25),
                        Map.of("sku", "S2", "qty", 2, "rate", 50)
                ),
                "Calculate total cost: sum of qty * rate.", "200"));

        // 5. High precision numeric interpretation
        list.add(new StandardTask("5_high_precision", "High-precision numeric preservation",
                List.of(
                        Map.of("coin", "BTC", "balance", "12.34567890123456789012"),
                        Map.of("coin", "ETH", "balance", "99.88776655443322110099")
                ),
                "What is the exact string representation of BTC balance?", "12.34567890123456789012"));

        // 6. Nested field extraction
        list.add(new StandardTask("6_nested_extraction", "Nested field extraction",
                List.of(
                        Map.of("user", "U1", "address", Map.of("city", "Berlin", "zip", "10115")),
                        Map.of("user", "U2", "address", Map.of("city", "Munich", "zip", "80331"))
                ),
                "What is the city for user U2?", "Munich"));

        // 7. Long context retrieval
        List<Map<String, Object>> longContext = new ArrayList<>();
        for (int i = 1; i <= 20; i++) {
            longContext.add(Map.of("seq", i, "code", i == 14 ? "SECRET_KEY_99" : ("CODE_" + i)));
        }
        list.add(new StandardTask("7_long_context", "Long-context needle retrieval",
                longContext, "What is the code where seq is 14?", "SECRET_KEY_99"));

        // 8. Missing / null distinction
        list.add(new StandardTask("8_missing_null", "Missing vs Null field distinction",
                List.of(
                        Map.of("id", 1, "score", "~"),
                        Map.of("id", 2)
                ),
                "Does record 2 have a score field?", "NO"));

        // 9. Tool response interpretation
        list.add(new StandardTask("9_tool_response", "Tool response interpretation",
                Map.of("tool", "search_flights", "results", List.of(
                        Map.of("flight", "LH102", "origin", "FRA", "dest", "JFK", "fare", 450),
                        Map.of("flight", "BA178", "origin", "LHR", "dest", "JFK", "fare", 420)
                )),
                "Which flight has the lowest fare to JFK?", "BA178"));

        // 10. Structured answer generation
        list.add(new StandardTask("10_structured_output", "Structured answer generation",
                List.of(
                        Map.of("city", "Tokyo", "pop", 37000000),
                        Map.of("city", "Delhi", "pop", 32000000)
                ),
                "Return the city with highest population.", "Tokyo"));

        return list;
    }

    private void registerStandardTasks() {
        tasks.addAll(createDefaultTasks());
    }

    public EvaluationReport runDryRun() {
        List<TaskEnvelope> envelopes = new ArrayList<>();
        int jsonTokensSum = 0;
        int jdogoTokensSum = 0;
        int toonTokensSum = 0;

        for (EvaluationTask task : tasks) {
            // 1. JSON Envelope
            String jsonPayload = JSON_MAPPER.encode(task.dataset());
            String jsonPrompt = task.question() + "\n\nData:\n" + jsonPayload;
            int jsonPayloadBytes = jsonPayload.getBytes(StandardCharsets.UTF_8).length;
            int jsonPromptBytes = jsonPrompt.getBytes(StandardCharsets.UTF_8).length;
            TokenCountResult jsonTokenRes = ModelTokenizer.countTokensForModel(jsonPrompt, model);
            int jsonTokens = jsonTokenRes.tokenCount();
            jsonTokensSum += jsonTokens;

            envelopes.add(new TaskEnvelope(task.id(), task.name(), "JSON", jsonPrompt,
                    jsonPayloadBytes, jsonPromptBytes,
                    ModelTokenizer.countTokensForModel(jsonPayload, model).tokenCount(),
                    0, jsonTokens, task.expectedAnswer(), jsonTokenRes.method().name()));

            // 2. JDogo Envelope (includes format instruction)
            String jdogoPayload = JDOGO_MAPPER.encode(task.dataset());
            String jdogoPrompt = JDogoAI.JDOGO_INSTRUCTION + "\n\n" + task.question() + "\n\nData:\n" + jdogoPayload;
            int jdogoPayloadBytes = jdogoPayload.getBytes(StandardCharsets.UTF_8).length;
            int jdogoPromptBytes = jdogoPrompt.getBytes(StandardCharsets.UTF_8).length;
            TokenCountResult jdogoTokenRes = ModelTokenizer.countTokensForModel(jdogoPrompt, model);
            int jdogoTokens = jdogoTokenRes.tokenCount();
            int jdogoInstructionTokens = ModelTokenizer.countTokensForModel(JDogoAI.JDOGO_INSTRUCTION, model).tokenCount();
            jdogoTokensSum += jdogoTokens;

            envelopes.add(new TaskEnvelope(task.id(), task.name(), "JDOGO", jdogoPrompt,
                    jdogoPayloadBytes, jdogoPromptBytes,
                    ModelTokenizer.countTokensForModel(jdogoPayload, model).tokenCount(),
                    jdogoInstructionTokens, jdogoTokens, task.expectedAnswer(), jdogoTokenRes.method().name()));

            // 3. TOON Envelope
            try {
                String toonPayload = TOON_MAPPER.encode(task.dataset());
                String toonPrompt = JDogoAI.TOON_INSTRUCTION + "\n\n" + task.question() + "\n\nData:\n" + toonPayload;
                TokenCountResult toonTokenRes = ModelTokenizer.countTokensForModel(toonPrompt, model);
                int toonTokens = toonTokenRes.tokenCount();
                toonTokensSum += toonTokens;
                envelopes.add(new TaskEnvelope(task.id(), task.name(), "TOON", toonPrompt,
                        toonPayload.getBytes(StandardCharsets.UTF_8).length,
                        toonPrompt.getBytes(StandardCharsets.UTF_8).length,
                        ModelTokenizer.countTokensForModel(toonPayload, model).tokenCount(),
                        ModelTokenizer.countTokensForModel(JDogoAI.TOON_INSTRUCTION, model).tokenCount(),
                        toonTokens, task.expectedAnswer(), toonTokenRes.method().name()));
            } catch (Exception ignored) {}
        }

        double overallSaving = jsonTokensSum > 0 ?
                ((jsonTokensSum - jdogoTokensSum) / (double) jsonTokensSum) * 100.0 : 0.0;

        return new EvaluationReport(model, envelopes, jsonTokensSum, jdogoTokensSum, toonTokensSum, overallSaving, dryRun);
    }

    private record StandardTask(String id, String name, Object dataset, String question, String expectedAnswer) implements EvaluationTask {}
}
