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
}
