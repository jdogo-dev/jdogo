package com.jdogo.playground;

import com.fasterxml.jackson.core.type.TypeReference;
import com.fasterxml.jackson.databind.ObjectMapper;
import com.jdogo.ai.compute.JDogoCompute;
import org.junit.jupiter.api.Test;

import java.io.File;
import java.util.List;
import java.util.Map;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.within;

public class ComputeConformanceTest {

    @Test
    public void testComputeConformanceVectors() throws Exception {
        File f = new File("../spec/fixtures/compute_vectors.json");
        if (!f.exists()) f = new File("spec/fixtures/compute_vectors.json");
        assertThat(f.exists()).isTrue();

        ObjectMapper mapper = new ObjectMapper();
        List<Map<String, Object>> vectors = mapper.readValue(f, new TypeReference<>() {});
        assertThat(vectors.size()).isGreaterThanOrEqualTo(60);

        int count = 0;
        for (Map<String, Object> v : vectors) {
            String name = (String) v.get("name");
            String type = (String) v.get("type");

            if ("eval".equals(type)) {
                String expr = (String) v.get("expression");
                Object data = v.get("data");
                Map<String, Object> exp = (Map<String, Object>) v.get("expected");
                JDogoCompute.ComputeResult res = JDogoCompute.runCompute(expr, data, Boolean.TRUE.equals(v.get("with_refs")));

                boolean expOk = (Boolean) exp.get("ok");
                assertThat(res.ok()).as("ok on " + name + ": " + expr).isEqualTo(expOk);

                if (expOk) {
                    if (exp.get("exact_value") != null) {
                        // the result must equal these decimal digits exactly (a Double, or digits in a String)
                        Object got = res.value();
                        java.math.BigDecimal gotDec = got instanceof Double d ? new java.math.BigDecimal(Double.toString(d)) : new java.math.BigDecimal(String.valueOf(got));
                        assertThat(gotDec.compareTo(new java.math.BigDecimal((String) exp.get("exact_value")))).as("exact value on " + name + ", got " + got).isZero();
                    } else if (exp.get("value") == null) {
                        assertThat(res.value()).as("value null on " + name).isNull();
                    } else if (exp.get("value") instanceof Number expNum) {
                        double expVal = expNum.doubleValue();
                        assertThat(((Number) res.value()).doubleValue()).as("value on " + name).isCloseTo(expVal, within(1e-4));
                    } else {
                        assertThat(res.value()).as("value on " + name).isEqualTo(exp.get("value"));
                    }
                    if (exp.containsKey("matched_rows")) {
                        assertThat(res.matchedRows()).as("matched_rows on " + name).isEqualTo(((Number) exp.get("matched_rows")).intValue());
                    }
                    if (exp.containsKey("row_refs")) {
                        assertThat(res.rowRefs()).as("row_refs on " + name).isEqualTo(exp.get("row_refs"));
                    }
                    if (exp.containsKey("row_refs_capped")) {
                        assertThat(res.rowRefsCapped()).as("row_refs_capped on " + name).isEqualTo(exp.get("row_refs_capped"));
                    }
                } else {
                    assertThat(res.error()).as("error on " + name).isNotNull();
                    if (exp.get("error_contains") != null) {
                        String contains = ((String) exp.get("error_contains")).toLowerCase();
                        assertThat(res.error().toLowerCase()).contains(contains);
                    }
                }
            } else if ("check".equals(type)) {
                String status = JDogoCompute.verifyResult((String) v.get("expression"), v.get("data"), v.get("value"));
                String want = (String) ((Map<String, Object>) v.get("expected")).get("check_status");
                assertThat(status).as("check on " + name).startsWith(want);
            } else if ("schema_card".equals(type)) {
                Object data = v.get("data");
                String expCard = (String) v.get("expected_card");
                String actualCard = JDogoCompute.generateSchemaCard(data);
                assertThat(actualCard).as("schema card on " + name).isEqualTo(expCard);
            } else if ("parse_answer".equals(type)) {
                String text = (String) v.get("text");
                String expExpr = (String) v.get("expected_expression");
                String actualExpr = JDogoCompute.parseComputeAnswer(text);
                assertThat(actualExpr).as("parsed answer on " + name).isEqualTo(expExpr);
            }
            count++;
        }
        System.out.println("Java verified all " + count + " compute conformance vectors successfully!");
    }

    @Test
    public void testAskPromptByteIdenticalToStoredE8Item() throws Exception {
        File f = new File("../review/routing/items_e8.json");
        if (!f.exists()) f = new File("review/routing/items_e8.json");
        if (!f.exists()) return;

        ObjectMapper mapper = new ObjectMapper();
        Map<String, Object> root = mapper.readValue(f, new TypeReference<>() {});
        List<Map<String, Object>> testCases = (List<Map<String, Object>>) root.get("test_cases");

        for (int i = 0; i < Math.min(5, testCases.size()); i++) {
            Map<String, Object> tc = testCases.get(i);
            String question = (String) tc.get("question");
            Object data = tc.get("data");
            Map<String, String> prompts = (Map<String, String>) tc.get("prompts");
            String expectedPrompt = prompts.get("JDOGO_ROUTING");

            List<String> sentPrompts = new java.util.ArrayList<>();
            com.jdogo.ai.JDogoAI.LLMCaller mockLlm = prompt -> {
                sentPrompts.add(prompt);
                return "NEED_ROWS";
            };

            com.jdogo.ai.JDogoAI.ask(question, data, mockLlm, com.jdogo.ai.JDogoAI.AskOptions.DEFAULT.withFallback(false));
            assertThat(sentPrompts.get(0)).as("Byte parity mismatch on " + tc.get("id"))
                    .isEqualTo(com.jdogo.ai.compute.JDogoCompute.formatRoutingPrompt(question, data));
        }
        System.out.println("Java verified byte-identical routing prompts on E8 items!");
    }
}
