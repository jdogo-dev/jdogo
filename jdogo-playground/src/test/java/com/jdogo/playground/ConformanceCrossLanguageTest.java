package com.jdogo.playground;

import com.fasterxml.jackson.databind.ObjectMapper;
import com.jdogo.ai.JDogoAI;
import com.jdogo.ai.OptimizationMode;
import com.jdogo.ai.OptimizationOptions;
import com.jdogo.ai.OptimizationResult;
import com.jdogo.core.doc.DocCodec;
import org.junit.jupiter.api.Test;

import java.io.File;
import java.util.List;
import java.util.Map;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.assertThatThrownBy;

public class ConformanceCrossLanguageTest {

    private final ObjectMapper mapper = new ObjectMapper();

    @Test
    public void testCrossLanguageConformanceSuite() throws Exception {
        File specFile = new File("../spec/fixtures/conformance_tests.json");
        if (!specFile.exists()) {
            specFile = new File("spec/fixtures/conformance_tests.json");
        }
        if (!specFile.exists()) {
            specFile = new File("../../spec/fixtures/conformance_tests.json");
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
        File f = new File("../spec/fixtures/conformance_wire_vectors.json");
        if (!f.exists()) f = new File("spec/fixtures/conformance_wire_vectors.json");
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
        File f = new File("../spec/fixtures/conformance_encode_vectors.json");
        if (Boolean.getBoolean("jdogo.regenEncodeVectors")) {
            mapper.writeValue(f, buildEncodeVectors());
        }
        assertThat(f.exists()).as("missing " + f + "; run with -Djdogo.regenEncodeVectors=true").isTrue();
        List<Map<String, Object>> vectors = mapper.readValue(f, List.class);
        assertThat(vectors).hasSizeGreaterThanOrEqualTo(200);
        for (Map<String, Object> vec : vectors) {
            Object data = vec.get("data");
            assertThat(DocCodec.encode(data)).as(vec.get("id") + ": compact encoding changed; regenerate conformance_encode_vectors.json")
                    .isEqualTo(vec.get("compact"));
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
        // The compact transfer encoding: the Python and TypeScript SDKs must decode it back to `data`.
        m.put("compact", DocCodec.encode(data));
        m.put("variants", variants);
        return m;
    }

    @Test
    @SuppressWarnings("unchecked")
    public void testGroundingVectors() throws Exception {
        File f = new File("../spec/fixtures/grounding_vectors.json");
        if (Boolean.getBoolean("jdogo.regenGroundingVectors")) {
            mapper.writerWithDefaultPrettyPrinter().writeValue(f, buildGroundingVectors());
        }
        if (!f.exists()) f = new File("spec/fixtures/grounding_vectors.json");
        assertThat(f.exists()).as("missing " + f + "; run with -Djdogo.regenGroundingVectors=true").isTrue();
        List<Map<String, Object>> vectors = mapper.readValue(f, List.class);
        assertThat(vectors).isNotEmpty();

        for (Map<String, Object> vec : vectors) {
            String name = (String) vec.get("name");
            if (vec.containsKey("answer_text")) {
                String answerText = (String) vec.get("answer_text");
                Map<String, Object> expected = (Map<String, Object>) vec.get("parsed");
                JDogoAI.GroundedAnswer parsed = JDogoAI.parseGroundedAnswer(answerText);
                assertThat(parsed.count()).as(name + " count").isEqualTo(expected.get("count"));
                assertThat(parsed.ids()).as(name + " ids").isEqualTo(expected.get("ids"));
                assertThat(parsed.consistent()).as(name + " consistent").isEqualTo(expected.get("consistent"));
            } else if (vec.containsKey("error")) {
                String error = (String) vec.get("error");
                String q = (String) vec.get("question");
                Object data = vec.get("data");
                Map<String, Object> optsMap = (Map<String, Object>) vec.get("options");
                boolean grounded = Boolean.TRUE.equals(optsMap.get("grounded"));
                String idCol = (String) optsMap.get("id_column");
                int maxRows = optsMap.containsKey("ground_max_rows") ? ((Number) optsMap.get("ground_max_rows")).intValue() : 200;
                OptimizationOptions opts = OptimizationOptions.builder()
                        .mode(OptimizationMode.AUTO)
                        .question(q)
                        .groundCounts(grounded)
                        .idColumn(idCol)
                        .groundMaxRows(maxRows)
                        .numberRows(!Boolean.FALSE.equals(optsMap.get("number_rows")))
                        .build();
                if ("id_column".equals(error)) {
                    assertThatThrownBy(() -> JDogoAI.formatQueryPrompt(q, data, opts))
                            .isInstanceOf(IllegalArgumentException.class);
                }
            } else {
                String q = (String) vec.get("question");
                Object data = vec.get("data");
                Map<String, Object> optsMap = (Map<String, Object>) vec.get("options");
                boolean grounded = Boolean.TRUE.equals(optsMap.get("grounded"));
                String idCol = (String) optsMap.get("id_column");
                int maxRows = optsMap.containsKey("ground_max_rows") ? ((Number) optsMap.get("ground_max_rows")).intValue() : 200;
                OptimizationOptions opts = OptimizationOptions.builder()
                        .mode(OptimizationMode.AUTO)
                        .question(q)
                        .groundCounts(grounded)
                        .idColumn(idCol)
                        .groundMaxRows(maxRows)
                        .numberRows(!Boolean.FALSE.equals(optsMap.get("number_rows")))
                        .build();
                String prompt = JDogoAI.formatQueryPrompt(q, data, opts);
                assertThat(prompt).as(name).isEqualTo(vec.get("prompt"));
            }
        }
    }

    private List<Map<String, Object>> buildGroundingVectors() {
        List<Map<String, Object>> out = new java.util.ArrayList<>();

        List<Map<String, Object>> users = new java.util.ArrayList<>();
        for (int i = 1; i <= 10; i++) {
            Map<String, Object> u = new java.util.LinkedHashMap<>();
            u.put("user_id", "U" + i);
            u.put("name", "User" + i);
            u.put("dept", (i % 2 == 0) ? "Legal" : "Engineering");
            users.add(u);
        }

        List<Map<String, Object>> orders = new java.util.ArrayList<>();
        for (int i = 1; i <= 10; i++) {
            Map<String, Object> o = new java.util.LinkedHashMap<>();
            o.put("order_id", "ORD-" + (5000 + i));
            o.put("status", (i % 2 == 0) ? "PAID" : "PENDING");
            orders.add(o);
        }

        List<Map<String, Object>> txs = new java.util.ArrayList<>();
        for (int i = 1; i <= 10; i++) {
            Map<String, Object> t = new java.util.LinkedHashMap<>();
            t.put("tx_id", "TX_" + i);
            t.put("status", (i % 2 == 0) ? "FAILED" : "SUCCESS");
            txs.add(t);
        }

        List<Map<String, Object>> items = new java.util.ArrayList<>();
        for (int i = 1; i <= 10; i++) {
            Map<String, Object> it = new java.util.LinkedHashMap<>();
            it.put("item_id", "ITEM-" + i);
            it.put("category", (i % 2 == 0) ? "Hardware" : "Software");
            items.add(it);
        }

        List<Map<String, Object>> rows200 = new java.util.ArrayList<>();
        for (int i = 1; i <= 200; i++) {
            Map<String, Object> r = new java.util.LinkedHashMap<>();
            r.put("id", i);
            r.put("val", i * 10);
            rows200.add(r);
        }

        List<Map<String, Object>> rows201 = new java.util.ArrayList<>();
        for (int i = 1; i <= 201; i++) {
            Map<String, Object> r = new java.util.LinkedHashMap<>();
            r.put("id", i);
            r.put("val", i * 10);
            rows201.add(r);
        }

        List<Map<String, Object>> noId = new java.util.ArrayList<>();
        for (int i = 1; i <= 10; i++) {
            Map<String, Object> r = new java.util.LinkedHashMap<>();
            r.put("color", (i % 2 == 0) ? "red" : "blue");
            r.put("size", "M");
            r.put("weight", 10 + i);
            noId.add(r);
        }

        List<Map<String, Object>> skuRows = new java.util.ArrayList<>();
        for (int i = 1; i <= 10; i++) {
            Map<String, Object> r = new java.util.LinkedHashMap<>();
            r.put("sku", "SKU-100" + i);
            r.put("qty", i);
            skuRows.add(r);
        }

        List<Map<String, Object>> dupIdRows = new java.util.ArrayList<>();
        for (int i = 1; i <= 10; i++) {
            Map<String, Object> r = new java.util.LinkedHashMap<>();
            r.put("id", 1);
            r.put("user_id", "UID_" + i);
            r.put("active", true);
            dupIdRows.add(r);
        }

        List<Map<String, Object>> nestedRows = new java.util.ArrayList<>();
        for (int i = 1; i <= 10; i++) {
            Map<String, Object> r = new java.util.LinkedHashMap<>();
            r.put("id", "N" + i);
            Map<String, Object> loc = new java.util.LinkedHashMap<>();
            loc.put("city", (i % 2 == 0) ? "Paris" : "Berlin");
            r.put("loc", loc);
            nestedRows.add(r);
        }

        Map<String, Object> singleObj = new java.util.LinkedHashMap<>();
        singleObj.put("id", "SINGLE_1");
        singleObj.put("name", "Standalone");

        List<Object> jsonFallbackPrimitives = List.of(1, 2, 3, 4, 5);

        List<Map<String, Object>> boolIdRows = new java.util.ArrayList<>();
        for (int i = 1; i <= 5; i++) {
            Map<String, Object> r = new java.util.LinkedHashMap<>();
            r.put("id", i % 2 == 0);
            r.put("val", i);
            boolIdRows.add(r);
        }

        addPromptCase(out, "default_call_no_grounding", "How many users are in Legal? Respond with only the count.", users, false, null, 200);
        addPromptCase(out, "grounded_how_many_users", "How many users are in Legal? Respond with only the count.", users, true, null, 200);
        addPromptCase(out, "grounded_how_many_orders", "How many orders were paid?", orders, true, null, 200);
        addPromptCase(out, "grounded_how_many_users_valid", "How many users are valid?", users, true, null, 200);
        addPromptCase(out, "not_grounded_phone_number", "What is the phone number of user 1?", users, true, null, 200);
        addPromptCase(out, "not_grounded_order_number_last_row", "What is the order number of the last row?", orders, true, null, 200);
        addPromptCase(out, "not_grounded_which_users", "Which users are in Legal?", users, true, null, 200);
        addPromptCase(out, "not_grounded_list_ids", "List the ids of users in Legal.", users, true, null, 200);
        addPromptCase(out, "grounded_count_failed_transactions", "Count the FAILED transactions.", txs, true, null, 200);
        addPromptCase(out, "grounded_number_of_items", "Number of items in Hardware?", items, true, null, 200);
        addPromptCase(out, "table_200_rows_grounded", "How many rows have val > 5?", rows200, true, null, 200);
        addPromptCase(out, "table_201_rows_not_grounded", "How many rows have val > 5?", rows201, true, null, 200);
        addPromptCase(out, "no_id_column_not_grounded", "How many items are red?", noId, true, null, 200);
        addPromptCase(out, "custom_id_column_sku", "How many items have price > 10?", skuRows, true, "sku", 200);
        addErrorCase(out, "error_id_column_missing", "How many items have price > 10?", skuRows, true, "missing", 200, "id_column");
        addPromptCase(out, "id_duplicate_fallback", "How many users are active?", dupIdRows, true, null, 200);
        addPromptCase(out, "nested_payload_grounded", "How many users live in Paris?", nestedRows, true, null, 200);
        addPromptCase(out, "single_object_not_grounded", "How many users are active?", singleObj, true, null, 200);
        addPromptCase(out, "json_fallback_not_grounded", "How many numbers are greater than 1?", jsonFallbackPrimitives, true, null, 200);
        addPromptCase(out, "fix1_quoted_value_case", "How many rows have sku \"SKU-1001\"?", skuRows, true, "sku", 200);
        addPromptCase(out, "boolean_id_not_unique", "How many rows have val > 2?", boolIdRows, true, null, 200);

        addParserCase(out, "parse_bold_count", "**Count: 7**", 7, List.of(), false);
        addParserCase(out, "parse_tx_ids_consistent", "TX_1, TX_2\nCount: 2", 2, List.of("TX_1", "TX_2"), true);
        addParserCase(out, "parse_tx_ids_inconsistent", "TX_1, TX_2\nCount: 3", 3, List.of("TX_1", "TX_2"), false);
        addParserCase(out, "parse_no_count", "I think 5", null, List.of(), false);
        addParserCase(out, "parse_matching_ids_label", "Matching IDs: TX_1, TX_2\n\nCount: 2", 2, List.of("TX_1", "TX_2"), true);

        return out;
    }

    private static void addPromptCase(List<Map<String, Object>> out, String name, String question, Object data,
                                      boolean grounded, String idColumn, int maxRows) {
        OptimizationOptions opts = OptimizationOptions.builder()
                .mode(OptimizationMode.AUTO)
                .question(question)
                .groundCounts(grounded)
                .idColumn(idColumn)
                .groundMaxRows(maxRows)
                .build();
        String prompt = JDogoAI.formatQueryPrompt(question, data, opts);

        Map<String, Object> m = new java.util.LinkedHashMap<>();
        m.put("name", name);
        m.put("question", question);
        m.put("data", data);
        Map<String, Object> optMap = new java.util.LinkedHashMap<>();
        optMap.put("grounded", grounded);
        optMap.put("id_column", idColumn);
        optMap.put("ground_max_rows", maxRows);
        m.put("options", optMap);
        m.put("prompt", prompt);
        out.add(m);
    }

    private static void addErrorCase(List<Map<String, Object>> out, String name, String question, Object data,
                                     boolean grounded, String idColumn, int maxRows, String error) {
        Map<String, Object> m = new java.util.LinkedHashMap<>();
        m.put("name", name);
        m.put("question", question);
        m.put("data", data);
        Map<String, Object> optMap = new java.util.LinkedHashMap<>();
        optMap.put("grounded", grounded);
        optMap.put("id_column", idColumn);
        optMap.put("ground_max_rows", maxRows);
        m.put("options", optMap);
        m.put("error", error);
        out.add(m);
    }

    private static void addParserCase(List<Map<String, Object>> out, String name, String answerText,
                                      Integer count, List<String> ids, boolean consistent) {
        Map<String, Object> m = new java.util.LinkedHashMap<>();
        m.put("name", name);
        m.put("answer_text", answerText);
        Map<String, Object> parsed = new java.util.LinkedHashMap<>();
        parsed.put("count", count);
        parsed.put("ids", ids);
        parsed.put("consistent", consistent);
        m.put("parsed", parsed);
        out.add(m);
    }
}
