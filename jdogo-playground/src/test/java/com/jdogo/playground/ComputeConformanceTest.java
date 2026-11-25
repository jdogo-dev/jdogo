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
        File f = new File("../compute_vectors.json");
        if (!f.exists()) f = new File("compute_vectors.json");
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
                JDogoCompute.ComputeResult res = JDogoCompute.runCompute(expr, data);

                boolean expOk = (Boolean) exp.get("ok");
                assertThat(res.ok()).as("ok on " + name + ": " + expr).isEqualTo(expOk);

                if (expOk) {
                    if (exp.get("value") == null) {
                        assertThat(res.value()).as("value null on " + name).isNull();
                    } else if (exp.get("value") instanceof Number expNum) {
                        double expVal = expNum.doubleValue();
                        assertThat(((Number) res.value()).doubleValue()).as("value on " + name).isCloseTo(expVal, within(1e-4));
                    } else {
                        assertThat(res.value()).as("value on " + name).isEqualTo(exp.get("value"));
                    }
                } else {
                    assertThat(res.error()).as("error on " + name).isNotNull();
                    if (exp.get("error_contains") != null) {
                        String contains = ((String) exp.get("error_contains")).toLowerCase();
                        assertThat(res.error().toLowerCase()).contains(contains);
                    }
                }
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
}
