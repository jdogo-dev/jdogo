package com.jdogo.example;

import com.jdogo.ai.optimizer.JDogoGbnfGenerator;
import com.jdogo.core.doc.DocCodec;
import com.jdogo.core.doc.JDogoColumnarBatch;
import com.jdogo.core.doc.JDogoColumnarReader;

import java.util.List;

/**
 * End-to-End Showcase of Constrained LLM Decoding using JDogo GBNF Grammar.
 *
 * <p>Demonstrates how local LLMs (such as {@code llama.cpp}, Ollama, vLLM) are constrained
 * to output guaranteed-parseable JDogo tabular responses without hallucinations, syntax errors,
 * or field omissions, followed by zero-copy columnar tensor ingestion.
 */
public class LlmConstrainedGbnfShowcase {

    public record SecurityEvent(String eventId, String ipAddress, int severity, boolean blocked) {}

    public static String generateGrammarForModel() {
        return JDogoGbnfGenerator.generateSchemaGrammar(SecurityEvent.class);
    }

    public static List<SecurityEvent> ingestLlmOutput(String llmOutput) {
        return DocCodec.decodeRecords(llmOutput, SecurityEvent.class);
    }

    public static JDogoColumnarBatch ingestColumnarVectors(String llmOutput) {
        return JDogoColumnarReader.read(llmOutput);
    }

    public static void main(String[] args) {
        System.out.println("=== 1. Generating GBNF Grammar for Local LLM (llama.cpp / Ollama) ===");
        String gbnf = generateGrammarForModel();
        System.out.println(gbnf);

        System.out.println("=== 2. Simulated Constrained LLM Output ===");
        String simulatedLlmOutput = """
                @eventId,ipAddress,severity,blocked
                evt_901,192.168.1.105,4,true
                evt_902,10.0.0.12,1,false
                evt_903,172.16.4.88,5,true
                """;
        System.out.println(simulatedLlmOutput);

        System.out.println("=== 3. Zero-Copy Columnar Vector Extraction ===");
        JDogoColumnarBatch batch = ingestColumnarVectors(simulatedLlmOutput);
        System.out.println("Row Count: " + batch.rowCount());
        System.out.println("Severity Vector: " + java.util.Arrays.toString(batch.getIntColumn("severity")));
        System.out.println("Blocked Vector: " + java.util.Arrays.toString(batch.getBooleanColumn("blocked")));

        System.out.println("\n=== 4. Direct Java 17 Record Mapping ===");
        List<SecurityEvent> events = ingestLlmOutput(simulatedLlmOutput);
        for (SecurityEvent e : events) {
            System.out.println("Parsed Event: " + e);
        }
    }
}
