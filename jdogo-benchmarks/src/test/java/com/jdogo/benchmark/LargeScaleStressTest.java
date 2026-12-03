package com.jdogo.benchmark;

import com.jdogo.api.FormatMode;
import com.jdogo.api.JDogoConfig;
import com.jdogo.api.JDogoMapper;
import com.jdogo.core.mapper.JDogoCoreMapper;
import org.junit.jupiter.api.Tag;
import org.junit.jupiter.api.Test;

import java.util.ArrayList;
import java.util.List;

import static org.assertj.core.api.Assertions.assertThat;

class LargeScaleStressTest {

    public record TelemetryRecord(
            long id,
            String device,
            double temperature,
            double humidity,
            int battery,
            boolean alert
    ) {}

    @Test
    void testHundredThousandRowsThroughputAndIntegrity() throws Exception {
        int rowCount = 100_000;
        List<TelemetryRecord> records = new ArrayList<>(rowCount);
        for (int i = 1; i <= rowCount; i++) {
            records.add(new TelemetryRecord(
                    i,
                    "sensor-" + (i % 100),
                    20.0 + (i % 50) * 0.1,
                    40.0 + (i % 40) * 0.2,
                    100 - (i % 100),
                    (i % 1000) == 0
            ));
        }

        JDogoMapper mapper = JDogoCoreMapper.create(JDogoConfig.builder().formatMode(FormatMode.COMPACT).build());

        // Warm up
        for (int i = 0; i < 3; i++) {
            mapper.encode(records.subList(0, 1000));
        }

        // Measure Serialization Throughput
        long startEncode = System.currentTimeMillis();
        String payload = mapper.encode(records);
        long encodeDurationMs = Math.max(1, System.currentTimeMillis() - startEncode);

        double encodeRecordsPerSec = (rowCount / (double) encodeDurationMs) * 1000.0;
        System.out.printf("⚡ [100,000 Rows Encode]: %d ms (%.0f records/sec, %.2f MB payload)%n",
                encodeDurationMs, encodeRecordsPerSec, payload.length() / (1024.0 * 1024.0));

        // A 2.x document: the shared "sensor-" prefix is written once in the header, and the ids as steps. Spec 2.3:
        // every row decides the column forms, and a whole double is written as an integer (20.0 -> 20).
        assertThat(payload).startsWith("@id+,device^sensor-,temperature,humidity,battery,alert\n");
        assertThat(payload).contains("\n1,1,20.1,40.2,99,false\n");
        assertThat(payload).endsWith("\n1,0,20,40,100,true");

        // Measure Deserialization Throughput
        long startDecode = System.currentTimeMillis();
        TelemetryRecord[] decoded = mapper.decode(payload, TelemetryRecord[].class);
        long decodeDurationMs = Math.max(1, System.currentTimeMillis() - startDecode);

        double decodeRecordsPerSec = (rowCount / (double) decodeDurationMs) * 1000.0;
        System.out.printf("⚡ [100,000 Rows Decode]: %d ms (%.0f records/sec)%n",
                decodeDurationMs, decodeRecordsPerSec);

        assertThat(decoded).hasSize(rowCount);
        assertThat(decoded[0].id()).isEqualTo(1L);
        assertThat(decoded[0].device()).isEqualTo("sensor-1");
        assertThat(decoded[rowCount - 1].id()).isEqualTo(100_000L);
        assertThat(decoded[rowCount - 1].alert()).isTrue();
    }
}
