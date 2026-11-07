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
            double byteReductionPct
    ) {}

    public CompactResponse compact(String jsonBody, FormatMode mode) throws Exception {
        Object data = objectMapper.readValue(jsonBody, Object.class);

        JDogoOptimizer optimizer = JDogoOptimizer.builder()
                .formats(mode)
                .strategy(OptimizationStrategy.BALANCED)
                .encoding(EncodingType.CL100K_BASE)
                .build();

        OptimizedPayload result = optimizer.optimize(data);

        return new CompactResponse(
                result.content(),
                result.baselineTokenCount(),
                result.tokenCount(),
                result.tokenReductionPercent(),
                result.baselineByteSize(),
                result.byteSize(),
                result.byteReductionPercent()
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

    public ObjectMapper getObjectMapper() {
        return objectMapper;
    }
}
