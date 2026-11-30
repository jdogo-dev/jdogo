package com.jdogo.benchmark.util;

import com.fasterxml.jackson.databind.ObjectMapper;
import com.fasterxml.jackson.datatype.jsr310.JavaTimeModule;
import com.jdogo.api.FormatMode;
import com.jdogo.api.JDogoConfig;
import com.jdogo.api.JDogoMapper;
import com.jdogo.api.type.TypeReference;
import dev.toonformat.jtoon.JToon;

import java.io.InputStream;
import java.io.OutputStream;
import java.io.Reader;
import java.io.Writer;
import java.nio.charset.StandardCharsets;

/**
 * Official reference TOON 4.4 adapter using JToon (dev.toonformat:jtoon) for benchmarks and evaluations.
 */
public final class ToonBenchmarkAdapter {

    public static final String TOON_INSTRUCTION =
            "The following data is formatted in TOON format.";

    // JToon decodes to JSON; this mapper binds that JSON to the benchmark records (Instant, Duration included).
    private static final ObjectMapper JSON_MAPPER = new ObjectMapper().registerModule(new JavaTimeModule());
    private static final JDogoMapper JDOGO_JSON_MAPPER = com.jdogo.core.mapper.JDogoCoreMapper.create(JDogoConfig.builder().formatMode(FormatMode.JSON).build());

    public static final JDogoMapper TOON_MAPPER = new ToonBenchmarkMapper();

    private ToonBenchmarkAdapter() {}

    public static String encode(Object data) {
        try {
            String json = (data instanceof String s) ? s : JDOGO_JSON_MAPPER.encode(data);
            return JToon.encodeJson(json);
        } catch (Exception e) {
            throw new RuntimeException("TOON encoding failed: " + e.getMessage(), e);
        }
    }

    public static <T> T decode(String toonText, Class<T> targetClass) {
        try {
            String json = JToon.decodeToJson(toonText);
            return JSON_MAPPER.readValue(json, targetClass);
        } catch (Exception e) {
            throw new RuntimeException("TOON decoding failed: " + e.getMessage(), e);
        }
    }

    public static String tryEncode(Object data, String fallbackJson) {
        try {
            return encode(data);
        } catch (Exception e) {
            return fallbackJson;
        }
    }

    private static final class ToonBenchmarkMapper implements JDogoMapper {

        @Override
        public String encode(Object value) {
            return ToonBenchmarkAdapter.encode(value);
        }

        @Override
        public <T> T decode(String payload, Class<T> type) {
            return ToonBenchmarkAdapter.decode(payload, type);
        }

        @Override
        @SuppressWarnings("unchecked")
        public <T> T decode(String payload, TypeReference<T> typeReference) {
            try {
                String json = JToon.decodeToJson(payload);
                return JSON_MAPPER.readValue(json, JSON_MAPPER.constructType(typeReference.getType()));
            } catch (Exception e) {
                throw new RuntimeException(e);
            }
        }

        @Override
        public void write(Object value, OutputStream output) {
            try {
                output.write(encode(value).getBytes(StandardCharsets.UTF_8));
            } catch (Exception e) {
                throw new RuntimeException(e);
            }
        }

        @Override
        public void write(Object value, Writer writer) {
            try {
                writer.write(encode(value));
            } catch (Exception e) {
                throw new RuntimeException(e);
            }
        }

        @Override
        public <T> T read(InputStream input, Class<T> type) {
            try {
                return decode(new String(input.readAllBytes(), StandardCharsets.UTF_8), type);
            } catch (Exception e) {
                throw new RuntimeException(e);
            }
        }

        @Override
        public <T> T read(InputStream input, TypeReference<T> typeReference) {
            try {
                return decode(new String(input.readAllBytes(), StandardCharsets.UTF_8), typeReference);
            } catch (Exception e) {
                throw new RuntimeException(e);
            }
        }

        @Override
        public <T> T read(Reader reader, Class<T> type) {
            try {
                StringBuilder sb = new StringBuilder();
                char[] buf = new char[4096];
                int r;
                while ((r = reader.read(buf)) != -1) sb.append(buf, 0, r);
                return decode(sb.toString(), type);
            } catch (Exception e) {
                throw new RuntimeException(e);
            }
        }

        @Override
        public <T> T read(Reader reader, TypeReference<T> typeReference) {
            try {
                StringBuilder sb = new StringBuilder();
                char[] buf = new char[4096];
                int r;
                while ((r = reader.read(buf)) != -1) sb.append(buf, 0, r);
                return decode(sb.toString(), typeReference);
            } catch (Exception e) {
                throw new RuntimeException(e);
            }
        }

        @Override
        public JDogoConfig getConfig() {
            return JDogoConfig.builder().build();
        }

        @Override
        public JDogoMapper withConfig(JDogoConfig config) {
            return this;
        }

        @Override
        public JDogoMapper withFormat(FormatMode mode) {
            return this;
        }
    }
}
