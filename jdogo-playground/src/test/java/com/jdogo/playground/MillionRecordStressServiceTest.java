package com.jdogo.playground;

import org.junit.jupiter.api.Test;

import static org.assertj.core.api.Assertions.assertThat;

public class MillionRecordStressServiceTest {

    @Test
    public void testStressBenchmarkExecution() throws Exception {
        MillionRecordStressService service = new MillionRecordStressService();

        // Run on 50,000 records for fast verification in CI/test
        MillionRecordStressService.BenchmarkSuiteResult suite = service.runFullSuite(50_000);

        assertThat(suite.requestedCount()).isEqualTo(50_000);
        assertThat(suite.streaming()).isNotNull();
        assertThat(suite.streaming().formats()).hasSize(3);

        // Find streaming formats
        var jdogoStream = suite.streaming().formats().stream().filter(f -> "jdogo".equals(f.id())).findFirst().orElseThrow();
        var jsonStream = suite.streaming().formats().stream().filter(f -> "json".equals(f.id())).findFirst().orElseThrow();
        var avroStream = suite.streaming().formats().stream().filter(f -> "avro".equals(f.id())).findFirst().orElseThrow();

        System.out.println("=== 50,000 ROWS STRESS TEST RESULTS ===");
        System.out.printf("JSON Streaming : %d ms, %.0f rec/s, %d bytes, %.1f MB RAM%n",
                jsonStream.elapsedMs(), jsonStream.recordsPerSec(), jsonStream.bytesWritten(), jsonStream.memoryMb());
        System.out.printf("JDogo Streaming: %d ms, %.0f rec/s, %d bytes (%.1f%% saving vs JSON), %.1f MB RAM%n",
                jdogoStream.elapsedMs(), jdogoStream.recordsPerSec(), jdogoStream.bytesWritten(), jdogoStream.savingsVsJsonBytesPct(), jdogoStream.memoryMb());
        System.out.printf("Avro Streaming : %d ms, %.0f rec/s, %d bytes (%.1f%% saving vs JSON), %.1f MB RAM%n",
                avroStream.elapsedMs(), avroStream.recordsPerSec(), avroStream.bytesWritten(), avroStream.savingsVsJsonBytesPct(), avroStream.memoryMb());

        assertThat(jdogoStream.bytesWritten()).isLessThan(jsonStream.bytesWritten());
        assertThat(jdogoStream.savingsVsJsonBytesPct()).isGreaterThan(50.0); // >50% wire reduction

        // Verify buffered
        assertThat(suite.buffered()).isNotNull();
        assertThat(suite.buffered().formats()).hasSize(3);
    }
}
