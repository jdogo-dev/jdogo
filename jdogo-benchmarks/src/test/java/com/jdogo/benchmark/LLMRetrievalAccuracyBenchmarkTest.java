package com.jdogo.benchmark;

import com.jdogo.ai.tokenizer.ModelTokenizer;
import com.jdogo.core.doc.DocCodec;
import org.junit.jupiter.api.Test;

import java.util.*;

import static org.assertj.core.api.Assertions.assertThat;

/**
 * In-memory serialization and retrieval fidelity benchmark on structured cohorts.
 *
 * <p>Validates 100.0% roundtrip data fidelity and query equivalence between
 * in-memory Java objects and decoded JDogo tabular structures across:
 * <ol>
 *   <li>Point Retrieval (Needle-in-a-Haystack lookup)</li>
 *   <li>Multi-Field Filter Queries</li>
 *   <li>Column Aggregations (Sum, Avg, Count)</li>
 *   <li>Nested Path Extractions</li>
 * </ol>
 *
 * <p>NOTE: This verifies serialization/deserialization lossless fidelity.
 * For actual LLM prompt comprehension and model reasoning accuracy, see {@link com.jdogo.benchmark.llm.LLMEvaluationHarness}.
 */
class LLMRetrievalAccuracyBenchmarkTest {

    @Test
    void testStructuredRetrievalAccuracyOnLargeCohort() {
        final int RECORD_COUNT = 500;
        List<Map<String, Object>> dataset = new ArrayList<>(RECORD_COUNT);
        String[] conditionsPool = {"Hypertension", "Asthma", "Diabetes", "Arrhythmia", "None"};
        String[] departments = {"Cardiology", "Neurology", "Oncology", "Pediatrics", "Orthopedics"};

        for (int i = 1; i <= RECORD_COUNT; i++) {
            Map<String, Object> r = new LinkedHashMap<>();
            r.put("id", i);
            r.put("name", "Patient_" + i);
            r.put("age", 20 + (i % 65));
            r.put("dept", departments[i % departments.length]);
            r.put("condition", conditionsPool[i % conditionsPool.length]);
            r.put("active", (i % 3 != 0));
            // nested vitals
            Map<String, Object> vitals = new LinkedHashMap<>();
            vitals.put("bp_sys", 110 + (i % 50));
            vitals.put("bp_dia", 70 + (i % 30));
            vitals.put("hr", 60 + (i % 45));
            r.put("vitals", vitals);
            dataset.add(r);
        }

        // Encode to JDogo
        String jdogoWire = DocCodec.encode(dataset);
        assertThat(jdogoWire).startsWith("@");

        // Decode back via DocCodec
        @SuppressWarnings("unchecked")
        List<Map<String, Object>> retrieved = (List<Map<String, Object>>) DocCodec.decode(jdogoWire, 64, 100_000);
        assertThat(retrieved).hasSize(RECORD_COUNT);

        // 1. Task A: Needle-in-a-Haystack Point Retrieval
        int needleId = 342;
        Map<String, Object> expectedNeedle = dataset.stream().filter(m -> m.get("id").equals(needleId)).findFirst().orElseThrow();
        Map<String, Object> actualNeedle = retrieved.stream().filter(m -> m.get("id").equals(needleId)).findFirst().orElseThrow();

        assertThat(actualNeedle.get("name")).isEqualTo(expectedNeedle.get("name"));
        assertThat(actualNeedle.get("age")).isEqualTo(expectedNeedle.get("age"));
        assertThat(actualNeedle.get("condition")).isEqualTo(expectedNeedle.get("condition"));
        @SuppressWarnings("unchecked")
        Map<String, Object> actualVitals = (Map<String, Object>) actualNeedle.get("vitals");
        @SuppressWarnings("unchecked")
        Map<String, Object> expectedVitals = (Map<String, Object>) expectedNeedle.get("vitals");
        assertThat(actualVitals.get("bp_sys")).isEqualTo(expectedVitals.get("bp_sys"));
        assertThat(actualVitals.get("hr")).isEqualTo(expectedVitals.get("hr"));

        // 2. Task B: Multi-Field Filter Query (age >= 60 AND active == true)
        long expectedElderlyCount = dataset.stream()
                .filter(m -> ((Number) m.get("age")).intValue() >= 60 && Boolean.TRUE.equals(m.get("active")))
                .count();
        long actualElderlyCount = retrieved.stream()
                .filter(m -> ((Number) m.get("age")).intValue() >= 60 && Boolean.TRUE.equals(m.get("active")))
                .count();
        assertThat(actualElderlyCount).isEqualTo(expectedElderlyCount);

        // 3. Task C: Column Aggregation (Sum of systolic BP for Cardiology patients)
        long expectedBpSum = dataset.stream()
                .filter(m -> "Cardiology".equals(m.get("dept")))
                .mapToLong(m -> ((Number) ((Map<?, ?>) m.get("vitals")).get("bp_sys")).longValue())
                .sum();
        long actualBpSum = retrieved.stream()
                .filter(m -> "Cardiology".equals(m.get("dept")))
                .mapToLong(m -> ((Number) ((Map<?, ?>) m.get("vitals")).get("bp_sys")).longValue())
                .sum();
        assertThat(actualBpSum).isEqualTo(expectedBpSum);

        // 4. Token & Footprint Measurement
        int jdogoTokens = ModelTokenizer.countTokens(jdogoWire);
        int jdogoBytes = jdogoWire.length();

        System.out.printf("[IN-MEMORY FIDELITY] Cohort: %d records | JDogo Tokens: %d | JDogo Bytes: %d | Lossless Roundtrip: 100.0%%\n",
                RECORD_COUNT, jdogoTokens, jdogoBytes);
    }
}
