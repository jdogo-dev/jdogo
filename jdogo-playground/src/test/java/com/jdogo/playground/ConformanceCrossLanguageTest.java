package com.jdogo.playground;

import com.fasterxml.jackson.databind.ObjectMapper;
import com.jdogo.core.doc.DocCodec;
import org.junit.jupiter.api.Test;

import java.io.File;
import java.util.List;
import java.util.Map;

import static org.assertj.core.api.Assertions.assertThat;

public class ConformanceCrossLanguageTest {

    private final ObjectMapper mapper = new ObjectMapper();

    @Test
    public void testCrossLanguageConformanceSuite() throws Exception {
        File specFile = new File("../conformance_tests.json");
        if (!specFile.exists()) {
            specFile = new File("conformance_tests.json");
        }
        if (!specFile.exists()) {
            specFile = new File("../../conformance_tests.json");
        }
        assertThat(specFile.exists()).isTrue();

        List<Map<String, Object>> vectors = mapper.readValue(specFile, List.class);
        assertThat(vectors).hasSizeGreaterThanOrEqualTo(5);

        for (Map<String, Object> vec : vectors) {
            String id = (String) vec.get("id");
            Object data = vec.get("data");

            String wire = DocCodec.encode(data);
            assertThat(wire).isNotNull();

            Object decoded = DocCodec.decode(wire);
            assertThat(ComparisonService.semanticEquals(data, decoded))
                    .as("Vector " + id + " diff: " + ComparisonService.firstDiff("$", data, decoded))
                    .isTrue();
        }
    }

    /** The shared wire vectors must match what the Java encoder writes today and decode back to their data. */
    @Test
    public void testJavaWireVectorsMatchEncoderAndDecode() throws Exception {
        File f = new File("../conformance_wire_vectors.json");
        if (!f.exists()) f = new File("conformance_wire_vectors.json");
        assertThat(f.exists()).isTrue();
        List<Map<String, Object>> vectors = mapper.readValue(f, List.class);
        assertThat(vectors).hasSizeGreaterThanOrEqualTo(5);
        for (Map<String, Object> vec : vectors) {
            String id = (String) vec.get("id");
            Object data = vec.get("data");
            String wire = (String) vec.get("wire");
            assertThat(DocCodec.encodeLegibleKeys(data)).as("Vector " + id + " no longer matches the encoder; regenerate conformance_wire_vectors.json").isEqualTo(wire);
            Object decoded = DocCodec.decode(wire);
            assertThat(ComparisonService.semanticEquals(data, decoded))
                    .as("Vector " + id + " diff: " + ComparisonService.firstDiff("$", data, decoded)).isTrue();
        }
    }

    /**
     * Encoder parity vectors for the Python and TypeScript SDKs: what Java's AUTO table encoder
     * (encodeLegibleKeys, its dense variant and instructionFor) writes for the 200 playground cases
     * and the live benchmark datasets (with questions, so question-aware columns are covered).
     * Regenerate with -Djdogo.regenEncodeVectors=true after an intended encoder change.
     */
    @Test
    @SuppressWarnings("unchecked")
    public void testEncodeVectorsMatchEncoder() throws Exception {
        File f = new File("../conformance_encode_vectors.json");
        if (Boolean.getBoolean("jdogo.regenEncodeVectors")) {
            mapper.writeValue(f, buildEncodeVectors());
        }
        assertThat(f.exists()).as("missing " + f + "; run with -Djdogo.regenEncodeVectors=true").isTrue();
        List<Map<String, Object>> vectors = mapper.readValue(f, List.class);
        assertThat(vectors).hasSizeGreaterThanOrEqualTo(200);
        for (Map<String, Object> vec : vectors) {
            Object data = vec.get("data");
            for (Map<String, Object> v : (List<Map<String, Object>>) vec.get("variants")) {
                String q = (String) v.get("question");
                String id = vec.get("id") + (q == null ? "" : " / " + q);
                String keys = DocCodec.encodeLegibleKeys(data, q);
                assertThat(keys).as(id + ": regenerate conformance_encode_vectors.json").isEqualTo(v.get("legible_keys"));
                assertThat(DocCodec.encodeLegibleKeysDense(data, q)).as(id).isEqualTo(v.get("dense"));
                assertThat(com.jdogo.ai.JDogoAI.instructionFor(keys)).as(id).isEqualTo(v.get("instruction"));
                Object decoded = DocCodec.decode(keys);
                assertThat(ComparisonService.semanticEquals(data, decoded))
                        .as(id + " diff: " + ComparisonService.firstDiff("$", data, decoded)).isTrue();
            }
        }
    }

    @SuppressWarnings("unchecked")
    private List<Map<String, Object>> buildEncodeVectors() throws Exception {
        List<Map<String, Object>> out = new java.util.ArrayList<>();
        for (ComparisonCases.Case c : ComparisonCases.all()) {
            if (c.large()) continue;
            // Round-trip through JSON so the data has exactly the types every SDK parses.
            Object data = mapper.readValue(ComparisonCases.toJson(c.data().get()), Object.class);
            if (!DocCodec.supports(data)) continue;
            out.add(vector("pg_" + c.id(), data, java.util.Collections.singletonList(null)));
        }
        File items = new File("../scripts/live_test_items.json");
        Map<String, Object> root = mapper.readValue(items, Map.class);
        Map<String, List<String>> questions = new java.util.LinkedHashMap<>();
        Map<String, Object> datasets = new java.util.LinkedHashMap<>();
        for (Map<String, Object> tc : (List<Map<String, Object>>) root.get("test_cases")) {
            String ds = (String) tc.get("dataset_name");
            String prompt = (String) ((Map<String, Object>) tc.get("prompts")).get("JSON");
            int at = prompt.indexOf("Data:\n") + 6, end = prompt.lastIndexOf("\n\nQuestion: ");
            datasets.computeIfAbsent(ds, k -> {
                try { return mapper.readValue(prompt.substring(at, end), Object.class); } catch (Exception e) { throw new RuntimeException(e); }
            });
            List<String> qs = questions.computeIfAbsent(ds, k -> new java.util.ArrayList<>(java.util.Collections.singletonList(null)));
            if (qs.size() < 7) qs.add((String) tc.get("question"));
        }
        for (Map.Entry<String, Object> e : datasets.entrySet()) out.add(vector("live_" + e.getKey(), e.getValue(), questions.get(e.getKey())));
        return out;
    }

    private static boolean jsExact(Object v) {
        if (v instanceof Double d) return d != Math.rint(d) || Double.isInfinite(d);
        if (v instanceof Float || v instanceof java.math.BigDecimal || v instanceof java.math.BigInteger) return false;
        if (v instanceof Long l) return Math.abs(l) <= (1L << 53);
        if (v instanceof List<?> l) { for (Object e : l) if (!jsExact(e)) return false; return true; }
        if (v instanceof Map<?, ?> m) {
            for (Map.Entry<?, ?> e : m.entrySet()) {
                if (String.valueOf(e.getKey()).matches("0|[1-9][0-9]{0,8}")) return false;
                if (!jsExact(e.getValue())) return false;
            }
        }
        return true;
    }

    private static Map<String, Object> vector(String id, Object data, List<String> questions) {
        List<Map<String, Object>> variants = new java.util.ArrayList<>();
        for (String q : questions) {
            Map<String, Object> v = new java.util.LinkedHashMap<>();
            String keys = DocCodec.encodeLegibleKeys(data, q);
            v.put("question", q);
            v.put("legible_keys", keys);
            v.put("dense", DocCodec.encodeLegibleKeysDense(data, q));
            v.put("instruction", com.jdogo.ai.JDogoAI.instructionFor(keys));
            variants.add(v);
        }
        Map<String, Object> m = new java.util.LinkedHashMap<>();
        m.put("id", id);
        // JavaScript cannot see these exactly: JSON.parse turns 5.0 into 5, moves integer-like keys
        // first, and rounds integers past 2^53. The TypeScript test checks such vectors by value only.
        m.put("js_exact", jsExact(data));
        m.put("data", data);
        m.put("variants", variants);
        return m;
    }
}
