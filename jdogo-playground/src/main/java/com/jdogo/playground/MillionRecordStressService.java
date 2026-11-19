package com.jdogo.playground;

import com.fasterxml.jackson.core.JsonEncoding;
import com.fasterxml.jackson.core.JsonFactory;
import com.fasterxml.jackson.core.JsonGenerator;
import com.fasterxml.jackson.databind.ObjectMapper;
import com.jdogo.api.FormatMode;
import com.jdogo.api.JDogoConfig;
import com.jdogo.api.JDogoMapper;
import com.jdogo.core.doc.DocCodec;
import com.jdogo.core.doc.JDogoStreamWriter;
import com.jdogo.core.mapper.JDogoCoreMapper;
import org.apache.avro.Schema;
import org.apache.avro.file.DataFileWriter;
import org.apache.avro.generic.GenericData;
import org.apache.avro.generic.GenericDatumWriter;
import org.apache.avro.generic.GenericRecord;

import java.io.ByteArrayOutputStream;
import java.io.IOException;
import java.io.OutputStream;
import java.io.OutputStreamWriter;
import java.nio.charset.StandardCharsets;
import java.util.*;

/**
 * High-throughput industrial stress testing engine for 1,000,000 records.
 * Compares Streaming (direct-to-wire zero-copy) vs Buffered (in-memory)
 * across JDogo, Jackson JSON, and Apache Avro.
 */
public class MillionRecordStressService {

    public record BenchmarkSuiteResult(
            int requestedCount,
            BenchmarkResult streaming,
            BenchmarkResult buffered
    ) {}

    public record BenchmarkResult(
            String mode,
            int recordCount,
            List<FormatStressResult> formats
    ) {}

    public record FormatStressResult(
            String id,
            String name,
            long elapsedMs,
            double recordsPerSec,
            double throughputMbSec,
            long bytesWritten,
            double memoryMb,
            double savingsVsJsonBytesPct,
            double speedupVsJsonPct
    ) {}

    public static class CountingOutputStream extends OutputStream {
        private long count = 0;
        @Override
        public void write(int b) { count++; }
        @Override
        public void write(byte[] b, int off, int len) { count += len; }
        public long getCount() { return count; }
    }

    private static final String[] SYMBOLS = {"NVDA", "AAPL", "MSFT", "AMZN", "GOOGL", "META", "TSLA", "AVGO", "ORCL", "AMD"};
    private static final Schema AVRO_SCHEMA;
    private static final ObjectMapper MAPPER = new ObjectMapper();
    private static final JsonFactory JSON_FACTORY = new JsonFactory();

    static {
        String schemaJson = "{"
                + "\"type\":\"record\",\"name\":\"Trade\",\"fields\":["
                + "{\"name\":\"id\",\"type\":\"long\"},"
                + "{\"name\":\"symbol\",\"type\":\"string\"},"
                + "{\"name\":\"price\",\"type\":\"double\"},"
                + "{\"name\":\"volume\",\"type\":\"int\"},"
                + "{\"name\":\"side\",\"type\":\"string\"},"
                + "{\"name\":\"trader\",\"type\":\"string\"},"
                + "{\"name\":\"latencyMs\",\"type\":\"double\"},"
                + "{\"name\":\"flag\",\"type\":\"boolean\"}"
                + "]}";
        AVRO_SCHEMA = new Schema.Parser().parse(schemaJson);
    }

    public BenchmarkSuiteResult runFullSuite(int count) throws Exception {
        BenchmarkResult streaming = runStreamingBenchmark(count);
        BenchmarkResult buffered = runBufferedBenchmark(Math.min(count, 200_000));
        return new BenchmarkSuiteResult(count, streaming, buffered);
    }

    public BenchmarkResult runStreamingBenchmark(int count) throws Exception {
        List<FormatStressResult> list = new ArrayList<>();

        // Warm up JIT
        runStreamingJdogo(10_000);
        runStreamingJackson(10_000);
        runStreamingAvro(10_000);

        // 1. Jackson Streaming (Baseline)
        FormatStressResult jsonRes = runStreamingJackson(count);
        list.add(jsonRes);

        // 2. JDogo Streaming
        FormatStressResult jdogoRes = runStreamingJdogo(count);
        list.add(jdogoRes);

        // 3. Avro Streaming
        FormatStressResult avroRes = runStreamingAvro(count);
        list.add(avroRes);

        // Compute relative stats vs JSON
        long jsonBytes = jsonRes.bytesWritten;
        long jsonElapsed = jsonRes.elapsedMs;
        List<FormatStressResult> formatted = new ArrayList<>();
        for (FormatStressResult r : list) {
            double byteSaving = jsonBytes > 0 ? (1.0 - (double) r.bytesWritten / jsonBytes) * 100.0 : 0.0;
            double speedup = r.elapsedMs > 0 ? ((double) jsonElapsed / r.elapsedMs) * 100.0 : 100.0;
            formatted.add(new FormatStressResult(
                    r.id, r.name, r.elapsedMs, r.recordsPerSec, r.throughputMbSec,
                    r.bytesWritten, r.memoryMb, byteSaving, speedup
            ));
        }

        return new BenchmarkResult("streaming", count, formatted);
    }

    public BenchmarkResult runBufferedBenchmark(int count) throws Exception {
        List<FormatStressResult> list = new ArrayList<>();

        // Synthesize in-memory dataset
        List<Map<String, Object>> records = new ArrayList<>(count);
        for (int i = 0; i < count; i++) {
            Map<String, Object> m = new LinkedHashMap<>();
            m.put("id", (long) i);
            m.put("symbol", SYMBOLS[i % SYMBOLS.length]);
            m.put("price", 100.0 + (i % 50) * 0.5);
            m.put("volume", 100 * (1 + (i % 10)));
            m.put("side", (i % 2 == 0) ? "BUY" : "SELL");
            m.put("trader", "TRD-" + (i % 20));
            m.put("latencyMs", 0.5 + (i % 10) * 0.1);
            m.put("flag", (i % 4 == 0));
            records.add(m);
        }

        // 1. Jackson JSON Buffered
        System.gc();
        long mem0 = getUsedMemoryMb();
        long t0 = System.nanoTime();
        byte[] jsonBytes = MAPPER.writeValueAsBytes(records);
        long elapsedJson = Math.max(1, (System.nanoTime() - t0) / 1_000_000L);
        long memJson = Math.max(1, getUsedMemoryMb() - mem0);
        double jsonRecSec = ((double) count / elapsedJson) * 1000.0;
        double jsonMbSec = ((double) jsonBytes.length / (1024 * 1024)) / (elapsedJson / 1000.0);
        FormatStressResult jsonRes = new FormatStressResult("json", "JSON Buffered", elapsedJson, jsonRecSec, jsonMbSec, jsonBytes.length, memJson, 0.0, 100.0);
        list.add(jsonRes);

        // 2. JDogo Buffered
        System.gc();
        long mem1 = getUsedMemoryMb();
        long t1 = System.nanoTime();
        JDogoMapper mapper = JDogoCoreMapper.create(JDogoConfig.builder().formatMode(FormatMode.COMPACT).build());
        byte[] jdogoBytes = mapper.encode(records).getBytes(StandardCharsets.UTF_8);
        long elapsedJdogo = Math.max(1, (System.nanoTime() - t1) / 1_000_000L);
        long memJdogo = Math.max(1, getUsedMemoryMb() - mem1);
        double jdogoRecSec = ((double) count / elapsedJdogo) * 1000.0;
        double jdogoMbSec = ((double) jdogoBytes.length / (1024 * 1024)) / (elapsedJdogo / 1000.0);
        double jdogoSaving = (1.0 - (double) jdogoBytes.length / jsonBytes.length) * 100.0;
        double jdogoSpeedup = ((double) elapsedJson / elapsedJdogo) * 100.0;
        list.add(new FormatStressResult("jdogo", "JDogo Buffered", elapsedJdogo, jdogoRecSec, jdogoMbSec, jdogoBytes.length, memJdogo, jdogoSaving, jdogoSpeedup));

        // 3. Avro Buffered
        System.gc();
        long mem2 = getUsedMemoryMb();
        long t2 = System.nanoTime();
        ByteArrayOutputStream baos = new ByteArrayOutputStream();
        try (DataFileWriter<GenericRecord> dw = new DataFileWriter<>(new GenericDatumWriter<>(AVRO_SCHEMA))) {
            dw.create(AVRO_SCHEMA, baos);
            GenericRecord rec = new GenericData.Record(AVRO_SCHEMA);
            for (Map<String, Object> r : records) {
                rec.put("id", r.get("id"));
                rec.put("symbol", r.get("symbol"));
                rec.put("price", r.get("price"));
                rec.put("volume", r.get("volume"));
                rec.put("side", r.get("side"));
                rec.put("trader", r.get("trader"));
                rec.put("latencyMs", r.get("latencyMs"));
                rec.put("flag", r.get("flag"));
                dw.append(rec);
            }
        }
        byte[] avroBytes = baos.toByteArray();
        long elapsedAvro = Math.max(1, (System.nanoTime() - t2) / 1_000_000L);
        long memAvro = Math.max(1, getUsedMemoryMb() - mem2);
        double avroRecSec = ((double) count / elapsedAvro) * 1000.0;
        double avroMbSec = ((double) avroBytes.length / (1024 * 1024)) / (elapsedAvro / 1000.0);
        double avroSaving = (1.0 - (double) avroBytes.length / jsonBytes.length) * 100.0;
        double avroSpeedup = ((double) elapsedJson / elapsedAvro) * 100.0;
        list.add(new FormatStressResult("avro", "Avro Buffered", elapsedAvro, avroRecSec, avroMbSec, avroBytes.length, memAvro, avroSaving, avroSpeedup));

        return new BenchmarkResult("buffered", count, list);
    }

    private FormatStressResult runStreamingJdogo(int count) throws IOException {
        CountingOutputStream out = new CountingOutputStream();
        System.gc();
        long mem0 = getUsedMemoryMb();
        long t0 = System.nanoTime();
        try (JDogoStreamWriter w = new JDogoStreamWriter(new OutputStreamWriter(out, StandardCharsets.UTF_8))) {
            w.writeHeader("id", "symbol", "price", "volume", "side", "trader", "latencyMs", "flag");
            for (int i = 0; i < count; i++) {
                w.writeRow(
                        i,
                        SYMBOLS[i % SYMBOLS.length],
                        100.0 + (i % 50) * 0.5,
                        100 * (1 + (i % 10)),
                        (i % 2 == 0) ? "BUY" : "SELL",
                        "TRD-" + (i % 20),
                        0.5 + (i % 10) * 0.1,
                        (i % 4 == 0)
                );
            }
        }
        long elapsedMs = Math.max(1, (System.nanoTime() - t0) / 1_000_000L);
        long memUsed = Math.max(1, getUsedMemoryMb() - mem0);
        double recSec = ((double) count / elapsedMs) * 1000.0;
        double mbSec = ((double) out.getCount() / (1024 * 1024)) / (elapsedMs / 1000.0);
        return new FormatStressResult("jdogo", "JDogo Streaming", elapsedMs, recSec, mbSec, out.getCount(), memUsed, 0, 100);
    }

    private FormatStressResult runStreamingJackson(int count) throws IOException {
        CountingOutputStream out = new CountingOutputStream();
        System.gc();
        long mem0 = getUsedMemoryMb();
        long t0 = System.nanoTime();
        try (JsonGenerator gen = JSON_FACTORY.createGenerator(out, JsonEncoding.UTF8)) {
            gen.writeStartArray();
            for (int i = 0; i < count; i++) {
                gen.writeStartObject();
                gen.writeNumberField("id", i);
                gen.writeStringField("symbol", SYMBOLS[i % SYMBOLS.length]);
                gen.writeNumberField("price", 100.0 + (i % 50) * 0.5);
                gen.writeNumberField("volume", 100 * (1 + (i % 10)));
                gen.writeStringField("side", (i % 2 == 0) ? "BUY" : "SELL");
                gen.writeStringField("trader", "TRD-" + (i % 20));
                gen.writeNumberField("latencyMs", 0.5 + (i % 10) * 0.1);
                gen.writeBooleanField("flag", (i % 4 == 0));
                gen.writeEndObject();
            }
            gen.writeEndArray();
        }
        long elapsedMs = Math.max(1, (System.nanoTime() - t0) / 1_000_000L);
        long memUsed = Math.max(1, getUsedMemoryMb() - mem0);
        double recSec = ((double) count / elapsedMs) * 1000.0;
        double mbSec = ((double) out.getCount() / (1024 * 1024)) / (elapsedMs / 1000.0);
        return new FormatStressResult("json", "JSON Streaming", elapsedMs, recSec, mbSec, out.getCount(), memUsed, 0, 100);
    }

    private FormatStressResult runStreamingAvro(int count) throws IOException {
        CountingOutputStream out = new CountingOutputStream();
        System.gc();
        long mem0 = getUsedMemoryMb();
        long t0 = System.nanoTime();
        try (DataFileWriter<GenericRecord> dw = new DataFileWriter<>(new GenericDatumWriter<>(AVRO_SCHEMA))) {
            dw.create(AVRO_SCHEMA, out);
            GenericRecord rec = new GenericData.Record(AVRO_SCHEMA);
            for (int i = 0; i < count; i++) {
                rec.put("id", (long) i);
                rec.put("symbol", SYMBOLS[i % SYMBOLS.length]);
                rec.put("price", 100.0 + (i % 50) * 0.5);
                rec.put("volume", 100 * (1 + (i % 10)));
                rec.put("side", (i % 2 == 0) ? "BUY" : "SELL");
                rec.put("trader", "TRD-" + (i % 20));
                rec.put("latencyMs", 0.5 + (i % 10) * 0.1);
                rec.put("flag", (i % 4 == 0));
                dw.append(rec);
            }
        }
        long elapsedMs = Math.max(1, (System.nanoTime() - t0) / 1_000_000L);
        long memUsed = Math.max(1, getUsedMemoryMb() - mem0);
        double recSec = ((double) count / elapsedMs) * 1000.0;
        double mbSec = ((double) out.getCount() / (1024 * 1024)) / (elapsedMs / 1000.0);
        return new FormatStressResult("avro", "Avro Streaming", elapsedMs, recSec, mbSec, out.getCount(), memUsed, 0, 100);
    }

    private static long getUsedMemoryMb() {
        Runtime rt = Runtime.getRuntime();
        return (rt.totalMemory() - rt.freeMemory()) / (1024 * 1024);
    }
}
