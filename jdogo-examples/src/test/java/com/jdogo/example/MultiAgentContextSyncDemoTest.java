package com.jdogo.example;

import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;

import static org.assertj.core.api.Assertions.assertThat;

class MultiAgentContextSyncDemoTest {

    @Test
    @DisplayName("Executes full multi-agent context synchronization simulation with Autheto and cryptographic envelopes")
    void testMultiAgentSimulation() throws Exception {
        MultiAgentContextSyncDemo.SimulationResult result = MultiAgentContextSyncDemo.run("localhost", 6379);

        assertThat(result.success).isTrue();
        assertThat(result.finalVersion).isEqualTo(3L);
        assertThat(result.finalStateHash).isNotNull().hasSize(64);
        assertThat(result.crossTenantBlocked).isTrue();
        assertThat(result.tamperDetected).isTrue();
        assertThat(result.totalJDogoBytes).isLessThan(result.totalJsonBytes);
        assertThat(result.byteReductionPct).isGreaterThan(0.0);
        assertThat(result.tokenReductionPct).isGreaterThan(0.0);
    }
}
