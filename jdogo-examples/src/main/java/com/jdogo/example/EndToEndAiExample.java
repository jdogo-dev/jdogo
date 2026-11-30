package com.jdogo.example;

import com.jdogo.ai.optimizer.JDogoOptimizer;
import com.jdogo.ai.optimizer.OptimizedPayload;
import com.jdogo.api.FormatMode;
import com.jdogo.api.JDogoConfig;
import com.jdogo.api.JDogoMapper;
import com.jdogo.api.OptimizationStrategy;
import com.jdogo.api.type.TypeReference;
import com.jdogo.core.mapper.JDogoCoreMapper;
import com.jdogo.mcp.McpToolOptimizer;
import com.jdogo.mcp.McpToolResponse;

import java.math.BigDecimal;
import java.time.Instant;
import java.util.*;

public class EndToEndAiExample {

    public record Product(int id, String name, BigDecimal price, int inventory) {}
    public record Order(UUID orderId, String customer, Instant timestamp, List<Product> items) {}

    public static void main(String[] args) {
        run();
    }

    public static void run() {
        System.out.println("=== JDogo 2.0 End-to-End AI & Application Serialization Demo ===");

        // 1. Application Serialization
        JDogoMapper compactMapper = JDogoCoreMapper.create(JDogoConfig.builder().formatMode(FormatMode.COMPACT).build());
        JDogoMapper typedMapper = JDogoCoreMapper.create(JDogoConfig.builder().formatMode(FormatMode.TYPED).build());

        List<Product> catalog = List.of(
                new Product(1, "Laptop Pro 16", new BigDecimal("2499.00"), 45),
                new Product(2, "Wireless Mouse", new BigDecimal("49.99"), 230),
                new Product(3, "4K Monitor 32", new BigDecimal("699.50"), 18)
        );

        String compactPayload = compactMapper.encode(catalog);
        System.out.println("\n[JDogo Compact Payload]:\n" + compactPayload);

        List<Product> decodedCatalog = compactMapper.decode(compactPayload, new TypeReference<List<Product>>() {});
        System.out.println("Successfully decoded " + decodedCatalog.size() + " products.");

        // 2. AI Prompt Optimization
        JDogoOptimizer optimizer = JDogoOptimizer.builder()
                .formats(FormatMode.COMPACT, FormatMode.TYPED, FormatMode.JSON)
                .strategy(OptimizationStrategy.MINIMUM_TOKENS)
                .build();

        OptimizedPayload optimized = optimizer.optimize(catalog);
        System.out.println("\n[AI Optimizer Result]:");
        System.out.println("Format selected: " + optimized.format());
        System.out.println("Token count: " + optimized.tokenCount() + " (vs JSON: " + optimized.baselineTokenCount() + ")");
        System.out.println("Token reduction: " + String.format(Locale.US, "%.1f%%", optimized.tokenReductionPercent()));
        System.out.println("Audit explanation: " + optimized.explanation());

        // 3. MCP Tool Response Compaction
        McpToolOptimizer mcpOptimizer = new McpToolOptimizer();
        McpToolResponse mcpResp = mcpOptimizer.optimize(catalog, Map.of("tool", "search_products"));
        System.out.println("\n[MCP Tool Response Metadata]: " + mcpResp.getMetadata());
        System.out.println("MCP Content snippet:\n" + mcpResp.getContent().get(0).text());
    }
}
