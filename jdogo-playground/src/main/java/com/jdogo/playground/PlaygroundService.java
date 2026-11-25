package com.jdogo.playground;

import com.fasterxml.jackson.core.type.TypeReference;
import com.fasterxml.jackson.databind.ObjectMapper;
import com.fasterxml.jackson.databind.SerializationFeature;
import com.jdogo.ai.optimizer.JDogoOptimizer;
import com.jdogo.ai.optimizer.OptimizedPayload;
import com.jdogo.ai.tokenizer.EncodingType;
import com.jdogo.api.FormatMode;
import com.jdogo.api.JDogoConfig;
import com.jdogo.api.JDogoMapper;
import com.jdogo.api.OptimizationStrategy;
import com.jdogo.context.core.ContextDelta;
import com.jdogo.context.core.ContextDiffEngine;
import com.jdogo.context.core.ContextSnapshot;
import com.jdogo.core.mapper.JDogoCoreMapper;

import java.util.*;

public class PlaygroundService {

    private final ObjectMapper objectMapper = new ObjectMapper().enable(SerializationFeature.INDENT_OUTPUT);

    public record CompactResponse(
            String payload,
            int baselineTokens,
            int tokens,
            double tokenReductionPct,
            int baselineBytes,
            int bytes,
            double byteReductionPct,
            List<Map<String, Object>> stages
    ) {}

    public CompactResponse compact(String jsonBody, FormatMode mode) throws Exception {
        Object data = objectMapper.readValue(jsonBody, Object.class);

        JDogoOptimizer optimizer = JDogoOptimizer.builder()
                .formats(mode)
                .strategy(OptimizationStrategy.BALANCED)
                .encoding(EncodingType.CL100K_BASE)
                .build();

        OptimizedPayload result = optimizer.optimize(data);

        List<Map<String, Object>> stages = new ArrayList<>();
        if (mode == FormatMode.COMPACT && com.jdogo.core.doc.DocCodec.supports(data)) {
            Map<String, Object> raw = new LinkedHashMap<>();
            raw.put("key", "json");
            raw.put("label", "Raw JSON");
            raw.put("tokens", result.baselineTokenCount());
            raw.put("bytes", result.baselineByteSize());
            raw.put("pct", 0.0);
            stages.add(raw);
            for (String[] st : com.jdogo.core.doc.DocCodec.stages(data)) {
                int tk = com.jdogo.ai.tokenizer.ModelTokenizer.countTokens(st[2], EncodingType.CL100K_BASE);
                Map<String, Object> m = new LinkedHashMap<>();
                m.put("key", st[0]);
                m.put("label", st[1]);
                m.put("tokens", tk);
                m.put("bytes", st[2].getBytes(java.nio.charset.StandardCharsets.UTF_8).length);
                m.put("pct", (1.0 - (double) tk / Math.max(1, result.baselineTokenCount())) * 100.0);
                m.put("payload", st[2]);
                stages.add(m);
            }
        }

        return new CompactResponse(
                result.content(),
                result.baselineTokenCount(),
                result.tokenCount(),
                result.tokenReductionPercent(),
                result.baselineByteSize(),
                result.byteSize(),
                result.byteReductionPercent(),
                stages
        );
    }

    public Object decode(String jdogoPayload) throws Exception {
        FormatMode mode = jdogoPayload.startsWith("!JDOGO/2") ? FormatMode.TYPED : FormatMode.COMPACT;
        JDogoMapper mapper = JDogoCoreMapper.create(JDogoConfig.builder().formatMode(mode).build());
        return mapper.decode(jdogoPayload, Object.class);
    }

    public String diff(Map<String, Object> base, Map<String, Object> target) {
        ContextSnapshot baseSnapshot = new ContextSnapshot("playground-ctx", "default", 1, System.currentTimeMillis(), base);
        ContextDelta delta = ContextDiffEngine.diff(baseSnapshot, target);
        return delta.toWireFormat();
    }

    public String generateSchemaCard(Object data) throws Exception {
        if (data instanceof List<?> list) {
            List<Map<String, Object>> rows = new ArrayList<>();
            for (Object item : list) {
                if (item instanceof Map<?, ?> m) {
                    @SuppressWarnings("unchecked")
                    Map<String, Object> casted = (Map<String, Object>) m;
                    rows.add(casted);
                }
            }
            return com.jdogo.ai.compute.JDogoCompute.generateSchemaCard(rows);
        }
        throw new IllegalArgumentException("Expected an array of objects to generate schema card");
    }

    public Object runCompute(String expression, Object data) throws Exception {
        if (data instanceof List<?> list) {
            List<Map<String, Object>> rows = new ArrayList<>();
            for (Object item : list) {
                if (item instanceof Map<?, ?> m) {
                    @SuppressWarnings("unchecked")
                    Map<String, Object> casted = (Map<String, Object>) m;
                    rows.add(casted);
                }
            }
            return com.jdogo.ai.compute.JDogoCompute.runCompute(expression, rows);
        }
        throw new IllegalArgumentException("Expected an array of objects for compute execution");
    }

    public ObjectMapper getObjectMapper() {
        return objectMapper;
    }
}
