package com.jdogo.benchmark;

import com.jdogo.api.FormatMode;
import com.jdogo.api.JDogoConfig;
import com.jdogo.api.JDogoMapper;
import com.jdogo.core.mapper.JDogoCoreMapper;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;

import java.io.ByteArrayOutputStream;
import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.List;
import java.util.zip.Deflater;
import java.util.zip.DeflaterOutputStream;
import java.util.zip.GZIPOutputStream;

import static org.assertj.core.api.Assertions.assertThat;

public class WireCompressionBenchmark {

    public record ServerLogEntry(
            long timestamp,
            String host,
            String service,
            String level,
            int statusCode,
            long latencyMs,
            String traceId,
            String message
    ) {}

    private static byte[] compressGzip(byte[] data) throws IOException {
        ByteArrayOutputStream baos = new ByteArrayOutputStream();
        try (GZIPOutputStream gzip = new GZIPOutputStream(baos)) {
            gzip.write(data);
        }
        return baos.toByteArray();
    }

    private static byte[] compressDeflate(byte[] data) throws IOException {
        ByteArrayOutputStream baos = new ByteArrayOutputStream();
        try (DeflaterOutputStream deflate = new DeflaterOutputStream(baos, new Deflater(Deflater.BEST_COMPRESSION))) {
            deflate.write(data);
        }
        return baos.toByteArray();
    }

    @Test
    @DisplayName("Compare wire transfer byte footprint: Raw vs Gzip vs Deflate across JSON and JDogo")
    void testWireCompressionFootprint() throws Exception {
        int recordCount = 5_000;
        List<ServerLogEntry> records = new ArrayList<>(recordCount);
        for (int i = 1; i <= recordCount; i++) {
            records.add(new ServerLogEntry(
                    1700000000000L + (i * 100L),
                    "node-" + (i % 32) + ".prod.internal",
                    "auth-service",
                    (i % 50 == 0) ? "ERROR" : ((i % 10 == 0) ? "WARN" : "INFO"),
                    (i % 50 == 0) ? 500 : 200,
                    15 + (i % 80),
                    "trace-" + Long.toHexString(1000000L + i),
                    "User authentication request processed successfully"
            ));
        }

        JDogoMapper jsonMapper = JDogoCoreMapper.create(JDogoConfig.builder().formatMode(FormatMode.JSON).build());
        JDogoMapper jdogoMapper = JDogoCoreMapper.create(JDogoConfig.builder().formatMode(FormatMode.COMPACT).build());

        // Serialize
        byte[] jsonRawBytes = jsonMapper.encode(records).getBytes(StandardCharsets.UTF_8);
        byte[] jdogoRawBytes = jdogoMapper.encode(records).getBytes(StandardCharsets.UTF_8);

        // Compress
        byte[] jsonGzipBytes = compressGzip(jsonRawBytes);
        byte[] jsonDeflateBytes = compressDeflate(jsonRawBytes);

        byte[] jdogoGzipBytes = compressGzip(jdogoRawBytes);
        byte[] jdogoDeflateBytes = compressDeflate(jdogoRawBytes);

        double rawSavingsPct = ((double) (jsonRawBytes.length - jdogoRawBytes.length) / jsonRawBytes.length) * 100.0;
        double gzipSavingsPct = ((double) (jsonGzipBytes.length - jdogoGzipBytes.length) / jsonGzipBytes.length) * 100.0;
        double deflateSavingsPct = ((double) (jsonDeflateBytes.length - jdogoDeflateBytes.length) / jsonDeflateBytes.length) * 100.0;

        System.out.println("===============================================================================");
        System.out.println("  WIRE TRANSMISSION COMPRESSION BENCHMARK (5,000 Structured Log Records)");
        System.out.println("===============================================================================");
        System.out.printf("  1. Raw JSON:         %,8d bytes  (Baseline)%n", jsonRawBytes.length);
        System.out.printf("  2. Raw JDogo:        %,8d bytes  (%.1f%% reduction vs Raw JSON)%n", jdogoRawBytes.length, rawSavingsPct);
        System.out.printf("  3. JSON + GZIP:      %,8d bytes%n", jsonGzipBytes.length);
        System.out.printf("  4. JDogo + GZIP:     %,8d bytes  (%.1f%% reduction vs JSON + GZIP)%n", jdogoGzipBytes.length, gzipSavingsPct);
        System.out.printf("  5. JSON + Deflate:   %,8d bytes%n", jsonDeflateBytes.length);
        System.out.printf("  6. JDogo + Deflate:  %,8d bytes  (%.1f%% reduction vs JSON + Deflate)%n", jdogoDeflateBytes.length, deflateSavingsPct);
        System.out.println("===============================================================================");

        assertThat(jdogoRawBytes.length).isLessThan(jsonRawBytes.length);
        assertThat(jdogoGzipBytes.length).isLessThan(jsonGzipBytes.length);
        assertThat(rawSavingsPct).isGreaterThan(40.0);
        assertThat(gzipSavingsPct).isGreaterThan(20.0);
    }
}
