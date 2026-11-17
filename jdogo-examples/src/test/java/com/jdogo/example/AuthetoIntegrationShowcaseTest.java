package com.jdogo.example;

import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;

import java.util.Map;

import static org.assertj.core.api.Assertions.assertThat;

class AuthetoIntegrationShowcaseTest {

    @Test
    @DisplayName("Executes complete end-to-end AI context and Autheto integration workflow")
    void testEndToEndAuthetoShowcase() throws Exception {
        Map<String, Object> results = AuthetoIntegrationShowcase.run();

        assertThat(results).isNotNull();
        assertThat(results.get("digestValid")).isEqualTo(true);

        int jsonBytes = (int) results.get("jsonBytes");
        int deltaBytes = (int) results.get("deltaBytes");
        assertThat(deltaBytes).isLessThan(jsonBytes);
    }
}
