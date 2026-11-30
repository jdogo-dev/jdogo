package com.jdogo.playground;

import com.fasterxml.jackson.databind.DeserializationFeature;
import com.fasterxml.jackson.databind.ObjectMapper;
import com.jdogo.api.FormatMode;
import com.jdogo.api.JDogoConfig;
import com.jdogo.api.JDogoMapper;
import com.jdogo.core.mapper.JDogoCoreMapper;
import com.knuddels.jtokkit.Encodings;
import com.knuddels.jtokkit.api.Encoding;
import com.knuddels.jtokkit.api.EncodingType;
import dev.toonformat.jtoon.JToon;

import java.math.BigDecimal;
import java.nio.charset.StandardCharsets;
import java.util.*;

/**
 * Runs the same JSON tree through JSON, JDogo, TOON (JToon reference impl) and Avro and measures:
 * size, real BPE tokens (JTokkit cl100k / o200k), encode + decode time, and whether the round trip
 * returns the original data (semantic equality, and key-order preservation separately).
 */
public class ComparisonService {

    private static final Encoding CL100K = Encodings.newDefaultEncodingRegistry().getEncoding(EncodingType.CL100K_BASE);
    private static final Encoding O200K = Encodings.newDefaultEncodingRegistry().getEncoding(EncodingType.O200K_BASE);

    private final ObjectMapper mapper = new ObjectMapper().enable(DeserializationFeature.USE_BIG_DECIMAL_FOR_FLOATS);
    private final JDogoMapper jdogo = JDogoCoreMapper.create(JDogoConfig.builder().formatMode(FormatMode.COMPACT).build());
    private final JDogoMapper jdogoTyped = JDogoCoreMapper.create(JDogoConfig.builder().formatMode(FormatMode.TYPED).build());
    private volatile boolean warmed = false;

    // ------------------------------------------------------------------ results
    public static final class FormatResult {
        public String id;
        public String label;
        public boolean encodeOk;
        public boolean decodeOk;
        /** False when the playground has no parser for the format (YAML, XML): decodeOk, lossless and
         *  orderKept are then false because nothing was decoded, not because data changed. */
        public boolean decodeMeasured = true;
        public boolean lossless;
        public boolean orderKept;
        public String error;
        public int bytes;
        /** Size after gzip (level 6, the usual HTTP default): what actually crosses a compressed connection. */
        public int gzipBytes;
        public int tokensCl100k;
        public int tokensO200k;
        public double encodeUs;
        public double decodeUs;
        public String sample;
        public String note;
        public Integer schemaBytes;
        public Double setupUs;
    }

    public static final class CaseResult {
        public String id, group, title, description;
        public int inputBytes;
        public int prettyBytes;
        public int prettyTokensCl100k;
        /** Sampling time per encode and per decode measurement (35 ms light, 250 ms full, 8 ms for pasted data). */
        public int timingBudgetMs;
        public String dataJson;      // returned when small enough for the in-browser optimizer
        public List<FormatResult> formats = new ArrayList<>();
    }

    public record Tokens(int cl100k, int o200k, int bytes) {}

    /** Size of the bytes after gzip at the default level, as an HTTP server or object store would send them. */
    static int gzipSize(byte[] raw) {
        java.io.ByteArrayOutputStream bos = new java.io.ByteArrayOutputStream(Math.max(64, raw.length / 4));
        try (java.util.zip.GZIPOutputStream gz = new java.util.zip.GZIPOutputStream(bos)) {
            gz.write(raw);
        } catch (java.io.IOException e) {
            throw new java.io.UncheckedIOException(e);
        }
        return bos.size();
    }

    public Tokens tokens(String text) {
        return new Tokens(CL100K.countTokensOrdinary(text), O200K.countTokensOrdinary(text), text.getBytes(StandardCharsets.UTF_8).length);
    }

    // ---------------------------------------------------------------------- run
    public CaseResult run(String id, String group, String title, String description, String dataJson, boolean fullPerf) throws Exception {
        return run(id, group, title, description, dataJson, fullPerf ? 250 : 35, fullPerf ? 100 : 15);
    }

    /** Same as {@link #run(String, String, String, String, String, boolean)} with explicit timing
     *  budgets: budgetMs of samples and warmMs of warm-up per encode and per decode. */
    public CaseResult run(String id, String group, String title, String description, String dataJson, int budgetMs, int warmMs) throws Exception {
        warmUp();
        Object tree = mapper.readValue(dataJson, Object.class);
        String jsonMin = mapper.writeValueAsString(tree);

        CaseResult cr = new CaseResult();
        cr.id = id; cr.group = group; cr.title = title; cr.description = description;
        cr.timingBudgetMs = budgetMs;
        cr.inputBytes = jsonMin.getBytes(StandardCharsets.UTF_8).length;
        String pretty = mapper.writerWithDefaultPrettyPrinter().writeValueAsString(tree);
        cr.prettyBytes = pretty.getBytes(StandardCharsets.UTF_8).length;
        cr.prettyTokensCl100k = CL100K.countTokensOrdinary(pretty);
        if (cr.inputBytes <= 150_000) cr.dataJson = jsonMin;

        long budgetNs = budgetMs * 1_000_000L;
        long warmNs = warmMs * 1_000_000L;

        cr.formats.add(measure("json_pretty", "JSON (pretty)", tree, budgetNs, warmNs,
                () -> mapper.writerWithDefaultPrettyPrinter().writeValueAsString(tree),
                w -> mapper.readValue((String) w, Object.class),
                w -> (String) w, null));

        cr.formats.add(measure("json", "JSON (minified)", tree, budgetNs, warmNs,
                () -> mapper.writeValueAsString(tree),
                w -> mapper.readValue((String) w, Object.class),
                w -> (String) w, null));

        cr.formats.add(measure("yaml", "YAML", tree, budgetNs, warmNs,
                () -> YAML.writeValueAsString(tree),
                w -> YAML.readValue((String) w, Object.class),
                w -> (String) w, null));

        cr.formats.add(measure("xml", "XML", tree, budgetNs, warmNs,
                () -> toXml(tree),
                null,
                w -> (String) w, null));

        cr.formats.add(measure("jdogo", "JDogo (compact)", tree, budgetNs, warmNs,
                () -> jdogo.encode(tree),
                w -> jdogo.decode((String) w, Object.class),
                w -> (String) w, null));

        cr.formats.add(measure("jdogo_typed", "JDogo (typed)", tree, budgetNs, warmNs,
                () -> jdogoTyped.encode(tree),
                w -> jdogoTyped.decode((String) w, Object.class),
                w -> (String) w, null));

        // Readable JDogo: full key names and full values, no deltas, hoisted prefixes or ditto marks.
        // For logs and debugging; it is also the layout the AI prompt builder sends to models.
        cr.formats.add(measure("jdogo_readable", "JDogo (readable)", tree, budgetNs, warmNs,
                () -> com.jdogo.core.doc.DocCodec.encodeLegibleKeys(tree),
                w -> com.jdogo.core.doc.DocCodec.decode((String) w),
                w -> (String) w, null));

        // JDogo compiled schema: schema is compiled once up front, exactly like Avro.
        try {
            long t0 = System.nanoTime();
            com.jdogo.core.doc.DocCodec.CompiledSchema compiled = com.jdogo.core.doc.DocCodec.compile(tree);
            long setupNanos = System.nanoTime() - t0;
            if (compiled != null) {
                FormatResult jdCompiled = measure("jdogo_compiled", "JDogo (compiled schema)", tree, budgetNs, warmNs,
                        () -> compiled.encode(tree),
                        w -> jdogo.decode((String) w, Object.class),
                        w -> (String) w, null);
                jdCompiled.setupUs = setupNanos / 1000.0;
                jdCompiled.note = "Schema compiled once (setup " + String.format("%.1f", jdCompiled.setupUs) + " µs, like Avro). Zero inference during encode.";
                cr.formats.add(jdCompiled);
            }
        } catch (Throwable ignored) {}

        cr.formats.add(measure("toon", "TOON v4.4 (JToon 2.0.9)", tree, budgetNs, warmNs,
                () -> JToon.encodeJson(jsonMin),
                w -> mapper.readValue(JToon.decodeToJson((String) w), Object.class),
                w -> (String) w, null));

        // Avro: schema is inferred once; encode/decode time excludes inference.
        FormatResult av = new FormatResult();
        av.id = "avro"; av.label = "Avro (binary)";
        try {
            AvroCodec codec = new AvroCodec(tree);
            av = measure("avro", "Avro (binary)", tree, budgetNs, warmNs,
                    () -> codec.encode(tree),
                    w -> codec.decode((byte[]) w),
                    w -> Base64.getEncoder().encodeToString((byte[]) w),
                    codec);
        } catch (Throwable t) {
            av.error = "Schema/encode failed: " + oneLine(t);
        }
        cr.formats.add(av);
        return cr;
    }

    @FunctionalInterface private interface Thrower<T> { T call() throws Exception; }
    @FunctionalInterface private interface Fn<A, B> { B apply(A a) throws Exception; }

    private FormatResult measure(String id, String label, Object tree, long budgetNs, long warmNs,
                                 Thrower<Object> enc, Fn<Object, Object> dec, Fn<Object, String> asText, AvroCodec avro) {
        FormatResult r = new FormatResult();
        r.id = id; r.label = label;
        Object wire;
        try {
            wire = enc.call();
            r.encodeOk = true;
        } catch (Throwable t) {
            r.error = "Encode failed: " + oneLine(t);
            return r;
        }
        boolean binary = wire instanceof byte[];
        String text;
        try {
            text = asText.apply(wire);
        } catch (Exception e) {
            r.error = "Encode failed: " + oneLine(e);
            return r;
        }
        byte[] raw = binary ? (byte[]) wire : text.getBytes(StandardCharsets.UTF_8);
        r.bytes = raw.length;
        r.gzipBytes = gzipSize(raw);
        r.tokensCl100k = CL100K.countTokensOrdinary(text);
        r.tokensO200k = O200K.countTokensOrdinary(text);
        if (binary) {
            r.sample = hexDump((byte[]) wire, 160);
            r.note = "Binary. Tokens are for the base64 text you would need to put in a prompt.";
        } else {
            r.sample = text.length() > 1600 ? text.substring(0, 1600) + "\n..." : text;
        }
        if (avro != null) {
            r.schemaBytes = avro.schemaJson().getBytes(StandardCharsets.UTF_8).length;
            r.setupUs = avro.setupNanos / 1000.0;
            String sj = avro.schemaJson();
            r.note = (r.note == null ? "" : r.note + " ") + "Schema (" + r.schemaBytes + " B, inferred): " + (sj.length() > 400 ? sj.substring(0, 400) + "..." : sj);
        }
        if (dec == null) {
            // No parser for this format here: report the size and encode time only. Returning the
            // input as the "decoded" value would claim a round trip that was never measured.
            r.decodeMeasured = false;
            r.note = (r.note == null ? "" : r.note + " ") + "Not decoded: the playground has no parser for this format, so the round trip is not measured.";
            r.encodeUs = timeMicros(() -> enc.call(), budgetNs, warmNs);
            return r;
        }
        try {
            Object back = dec.apply(wire);
            r.decodeOk = true;
            r.lossless = semanticEquals(tree, back);
            r.orderKept = r.lossless && sameOrder(tree, back);
            if (!r.lossless) r.error = "Round trip changed the data: " + firstDiff("$", tree, back);
        } catch (Throwable t) {
            r.error = "Decode failed: " + oneLine(t);
        }
        // timing (only meaningful when encode works)
        r.encodeUs = timeMicros(() -> enc.call(), budgetNs, warmNs);
        if (r.decodeOk) {
            final Object w = wire;
            r.decodeUs = timeMicros(() -> dec.apply(w), budgetNs, warmNs);
        }
        return r;
    }

    private static double timeMicros(Thrower<Object> op, long budgetNs, long warmNs) {
        try {
            long start = System.nanoTime();
            int w = 0;
            while (System.nanoTime() - start < warmNs || w < 5) { op.call(); w++; if (w > 5000) break; }
            List<Long> samples = new ArrayList<>();
            long t0 = System.nanoTime();
            while ((System.nanoTime() - t0 < budgetNs && samples.size() < 4000) || samples.size() < 5) {
                long a = System.nanoTime();
                op.call();
                samples.add(System.nanoTime() - a);
            }
            Collections.sort(samples);
            return samples.get(samples.size() / 2) / 1000.0;
        } catch (Throwable t) {
            return -1;
        }
    }

    private void warmUp() throws Exception {
        if (warmed) return;
        synchronized (this) {
            if (warmed) return;
            for (String cid : List.of("t_flat_100", "n_orders", "n_chat")) {
                String json = ComparisonCases.toJson(ComparisonCases.find(cid).orElseThrow().data().get());
                Object tree = mapper.readValue(json, Object.class);
                AvroCodec codec = new AvroCodec(tree);
                for (int i = 0; i < 80; i++) {
                    mapper.readValue(mapper.writeValueAsString(tree), Object.class);
                    try { jdogo.decode(jdogo.encode(tree), Object.class); } catch (Throwable ignored) {}
                    try { JToon.decodeToJson(JToon.encodeJson(json)); } catch (Throwable ignored) {}
                    codec.decode(codec.encode(tree));
                }
            }
            warmed = true;
        }
    }

    // ------------------------------------------------------------------ helpers
    private static String oneLine(Throwable t) {
        String m = t.getMessage() == null ? t.getClass().getSimpleName() : t.getClass().getSimpleName() + ": " + t.getMessage();
        m = m.replace('\n', ' ').replace('\r', ' ');
        return m.length() > 220 ? m.substring(0, 220) + "..." : m;
    }

    private static String hexDump(byte[] b, int max) {
        StringBuilder sb = new StringBuilder();
        int n = Math.min(b.length, max);
        for (int i = 0; i < n; i++) {
            sb.append(String.format("%02x", b[i] & 0xff));
            sb.append((i + 1) % 16 == 0 ? '\n' : ' ');
        }
        if (b.length > max) sb.append("\n... (").append(b.length).append(" bytes total)");
        return sb.toString();
    }

    static boolean semanticEquals(Object a, Object b) {
        if (a == null || b == null) return a == b;
        if (a instanceof Number x && b instanceof Number y) {
            try {
                return new BigDecimal(x.toString()).compareTo(new BigDecimal(y.toString())) == 0;
            } catch (NumberFormatException e) {
                return x.doubleValue() == y.doubleValue();
            }
        }
        if (a instanceof Map<?, ?> m && b instanceof Map<?, ?> n) {
            if (m.size() != n.size()) return false;
            for (Map.Entry<?, ?> e : m.entrySet()) {
                if (!n.containsKey(e.getKey()) || !semanticEquals(e.getValue(), n.get(e.getKey()))) return false;
            }
            return true;
        }
        if (a instanceof List<?> l && b instanceof List<?> k) {
            if (l.size() != k.size()) return false;
            for (int i = 0; i < l.size(); i++) if (!semanticEquals(l.get(i), k.get(i))) return false;
            return true;
        }
        return a.equals(b);
    }

    /** Describes the first place where the decoded value differs from the original. */
    static String firstDiff(String path, Object a, Object b) {
        if (semanticEquals(a, b)) return null;
        if (a instanceof Map<?, ?> m && b instanceof Map<?, ?> n) {
            for (Object k : m.keySet()) {
                if (!n.containsKey(k)) return path + "." + k + " missing after decode";
                String d = firstDiff(path + "." + k, m.get(k), n.get(k));
                if (d != null) return d;
            }
            for (Object k : n.keySet()) if (!m.containsKey(k)) return path + "." + k + " appeared after decode";
        }
        if (a instanceof List<?> l && b instanceof List<?> k) {
            if (l.size() != k.size()) return path + " length " + l.size() + " became " + k.size();
            for (int i = 0; i < l.size(); i++) {
                String d = firstDiff(path + "[" + i + "]", l.get(i), k.get(i));
                if (d != null) return d;
            }
        }
        return path + " expected " + brief(a) + " got " + brief(b);
    }

    private static String brief(Object o) {
        if (o == null) return "null";
        String s = o instanceof CharSequence ? "\"" + o + "\"" : String.valueOf(o);
        s = s.replace("\n", "\\n");
        if (s.length() > 60) s = s.substring(0, 60) + "...";
        return s + " (" + o.getClass().getSimpleName() + ")";
    }

    static boolean sameOrder(Object a, Object b) {
        if (a instanceof Map<?, ?> m && b instanceof Map<?, ?> n) {
            if (!new ArrayList<>(m.keySet()).equals(new ArrayList<>(n.keySet()))) return false;
            for (Object k : m.keySet()) if (!sameOrder(m.get(k), n.get(k))) return false;
            return true;
        }
        if (a instanceof List<?> l && b instanceof List<?> k) {
            for (int i = 0; i < l.size(); i++) if (!sameOrder(l.get(i), k.get(i))) return false;
        }
        return true;
    }

    /** Block-style YAML as people write it: no '---' line, quotes only where YAML needs them. */
    private static final com.fasterxml.jackson.dataformat.yaml.YAMLMapper YAML = com.fasterxml.jackson.dataformat.yaml.YAMLMapper.builder()
            .disable(com.fasterxml.jackson.dataformat.yaml.YAMLGenerator.Feature.WRITE_DOC_START_MARKER)
            .enable(com.fasterxml.jackson.dataformat.yaml.YAMLGenerator.Feature.MINIMIZE_QUOTES)
            // a string that looks like a number stays a string (without this, "8" came back as 8)
            .enable(com.fasterxml.jackson.dataformat.yaml.YAMLGenerator.Feature.ALWAYS_QUOTE_NUMBERS_AS_STRINGS)
            .enable(com.fasterxml.jackson.databind.DeserializationFeature.USE_BIG_DECIMAL_FOR_FLOATS)
            .build();

    /** The old hand-written emitter, kept for reference; the comparison uses the YAML library above. */
    public static String toYaml(Object v) {
        StringBuilder sb = new StringBuilder(512);
        emitYaml(v, 0, sb, false);
        return sb.toString();
    }

    private static void emitYaml(Object v, int indent, StringBuilder sb, boolean inline) {
        String pad = "  ".repeat(Math.max(0, indent));
        if (v == null) {
            sb.append("null\n");
        } else if (v instanceof Map<?, ?> m) {
            if (m.isEmpty()) { sb.append("{}\n"); return; }
            if (inline) sb.append("\n");
            for (Map.Entry<?, ?> e : m.entrySet()) {
                sb.append(pad).append(e.getKey()).append(": ");
                emitYaml(e.getValue(), indent + 1, sb, false);
            }
        } else if (v instanceof List<?> list) {
            if (list.isEmpty()) { sb.append("[]\n"); return; }
            if (inline) sb.append("\n");
            for (Object item : list) {
                sb.append(pad).append("- ");
                if (item instanceof Map<?, ?> || item instanceof List<?>) {
                    emitYaml(item, indent + 1, sb, true);
                } else {
                    emitYaml(item, indent + 1, sb, false);
                }
            }
        } else if (v instanceof String s) {
            if (s.contains("\n") || s.contains(":") || s.contains("#") || s.startsWith("-") || s.isEmpty()) {
                sb.append("\"").append(s.replace("\\", "\\\\").replace("\"", "\\\"").replace("\n", "\\n")).append("\"\n");
            } else {
                sb.append(s).append("\n");
            }
        } else {
            sb.append(v).append("\n");
        }
    }

    public static String toXml(Object v) {
        StringBuilder sb = new StringBuilder(512);
        sb.append("<data>");
        emitXml(v, sb, "item");
        sb.append("</data>");
        return sb.toString();
    }

    private static void emitXml(Object v, StringBuilder sb, String tag) {
        if (v == null) {
            sb.append("<").append(tag).append(" nil=\"true\"/>");
        } else if (v instanceof Map<?, ?> m) {
            sb.append("<").append(tag).append(">");
            for (Map.Entry<?, ?> e : m.entrySet()) {
                String k = sanitizeXmlTag(String.valueOf(e.getKey()));
                emitXml(e.getValue(), sb, k);
            }
            sb.append("</").append(tag).append(">");
        } else if (v instanceof List<?> list) {
            sb.append("<").append(tag).append(">");
            for (Object item : list) {
                emitXml(item, sb, "row");
            }
            sb.append("</").append(tag).append(">");
        } else {
            sb.append("<").append(tag).append(">");
            sb.append(escapeXml(String.valueOf(v)));
            sb.append("</").append(tag).append(">");
        }
    }

    private static String sanitizeXmlTag(String s) {
        String clean = s.replaceAll("[^a-zA-Z0-9_.-]", "_");
        if (clean.isEmpty() || Character.isDigit(clean.charAt(0))) clean = "_" + clean;
        return clean;
    }

    private static String escapeXml(String s) {
        return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("\"", "&quot;");
    }
}
