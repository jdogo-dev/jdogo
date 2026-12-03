import com.fasterxml.jackson.databind.ObjectMapper;
import com.jdogo.core.doc.DocCodec;
import com.jdogo.core.doc.JDogoStreamReader;
import com.jdogo.core.doc.JDogoStreamWriter;

import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

/**
 * Java side of scripts/fuzz_codecs.py. Batch mode, so one JVM handles thousands of values.
 *
 *   java FuzzBridge encode in.json out.json   in: JSON array of JSON texts; out: [{ok, text | error}]
 *   (timeencode: the same, with spec 2.2 time columns turned on)
 *   java FuzzBridge decode in.json out.json   in: JSON array of encodings (or null); out: [{ok, json | error}]
 *   streamwrite / streamread: used by scripts/fuzz_streams.py
 */
@SuppressWarnings("unchecked")
public class FuzzBridge {
    static final com.jdogo.api.JDogoMapper TYPED = com.jdogo.core.mapper.JDogoCoreMapper.create(
            com.jdogo.api.JDogoConfig.builder().formatMode(com.jdogo.api.FormatMode.TYPED).build());
    public static void main(String[] args) throws Exception {
        ObjectMapper om = new ObjectMapper();
        List<Object> in = om.readValue(Files.readString(Path.of(args[1]), StandardCharsets.UTF_8), List.class);
        List<Map<String, Object>> out = new ArrayList<>(in.size());
        for (Object item : in) {
            Map<String, Object> r = new LinkedHashMap<>();
            long t0 = System.nanoTime();
            try {
                if (args[0].equals("encode")) {
                    Object value = om.readValue((String) item, Object.class);
                    r.put("text", DocCodec.encode(value));
                } else if (args[0].equals("timeencode")) {
                    // Spec 2.2 time columns, opt-in: the same encoder with EncodeOptions(timeDeltas=true)
                    Object value = om.readValue((String) item, Object.class);
                    r.put("text", DocCodec.encode(value, new DocCodec.EncodeOptions(true)));
                } else if (args[0].equals("reencode")) {
                    // decode this SDK's own document, then encode the decoded value again: must give the same bytes
                    if (item == null) throw new IllegalArgumentException("no input");
                    r.put("text", DocCodec.encode(DocCodec.decode((String) item)));
                } else if (args[0].equals("typedencode")) {
                    Object value = om.readValue((String) item, Object.class);
                    r.put("text", TYPED.encode(value));
                } else if (args[0].equals("typeddecode")) {
                    if (item == null) throw new IllegalArgumentException("no input");
                    r.put("json", om.writeValueAsString(TYPED.decode((String) item, Object.class)));
                } else if (args[0].equals("encodebytes")) {
                    Object value = om.readValue((String) item, Object.class);
                    java.io.ByteArrayOutputStream bo = new java.io.ByteArrayOutputStream();
                    DocCodec.encode(value, bo);
                    r.put("text", bo.toString(StandardCharsets.UTF_8));
                } else if (args[0].equals("decodebytes")) {
                    if (item == null) throw new IllegalArgumentException("no input");
                    Object value = DocCodec.decode(new java.io.ByteArrayInputStream(((String) item).getBytes(StandardCharsets.UTF_8)));
                    r.put("json", om.writeValueAsString(value));
                } else if (args[0].equals("streamwrite")) {
                    Map<String, Object> spec = om.readValue((String) item, Map.class);
                    java.io.StringWriter sw = new java.io.StringWriter();
                    JDogoStreamWriter w = new JDogoStreamWriter(sw);
                    w.writeHeader((List<String>) spec.get("columns"));
                    for (Object row : (List<Object>) spec.get("rows")) w.writeRow((Map<String, Object>) row);
                    w.flush();
                    r.put("text", sw.toString());
                } else if (args[0].equals("streamread")) {
                    if (item == null) throw new IllegalArgumentException("no input");
                    List<Object> rows = new ArrayList<>();
                    for (Map<String, Object> row : new JDogoStreamReader(new java.io.StringReader((String) item))) rows.add(row);
                    r.put("json", om.writeValueAsString(rows));
                } else if (args[0].equals("context")) {
                    Map<String, Object> spec = om.readValue((String) item, Map.class);
                    Map<String, Object> s1 = (Map<String, Object>) spec.get("state");
                    Map<String, Object> s2 = (Map<String, Object>) spec.get("next");
                    String tenant = (String) spec.getOrDefault("tenant", "t1");
                    String ctxId = (String) spec.getOrDefault("contextId", "c1");
                    long version = ((Number) spec.getOrDefault("version", 1)).longValue();
                    long time = ((Number) spec.getOrDefault("timestamp", 1000)).longValue();

                    com.jdogo.context.core.ContextSnapshot snap = new com.jdogo.context.core.ContextSnapshot(ctxId, tenant, version, time, s1);
                    String snapWire = snap.toWireFormat();
                    com.jdogo.context.core.ContextSnapshot parsedSnap = com.jdogo.context.core.ContextSnapshot.fromWireFormat(snapWire);

                    com.jdogo.context.core.ContextEngine engine = new com.jdogo.context.core.ContextEngine();
                    com.jdogo.context.core.ContextDelta delta = engine.diff(snap, s2);
                    String deltaWire = delta.toWireFormat();
                    com.jdogo.context.core.ContextDelta parsedDelta = com.jdogo.context.core.ContextDelta.fromWireFormat(deltaWire);
                    com.jdogo.context.core.ContextSnapshot applied = engine.apply(snap, parsedDelta);

                    r.put("snapWire", snapWire);
                    r.put("deltaWire", deltaWire);
                    r.put("parsedState", om.writeValueAsString(parsedSnap.getState()));
                    r.put("appliedState", om.writeValueAsString(applied.getState()));
                } else if (args[0].equals("context_decode")) {
                    if (item == null) throw new IllegalArgumentException("no input");
                    com.jdogo.context.core.ContextSnapshot snap = com.jdogo.context.core.ContextSnapshot.fromWireFormat((String) item);
                    r.put("json", om.writeValueAsString(snap.getState()));
                } else {
                    if (item == null) throw new IllegalArgumentException("no input");
                    Object value = DocCodec.decode((String) item);
                    r.put("json", om.writeValueAsString(value));
                }
                r.put("ok", true);
            } catch (Throwable e) {
                r.put("ok", false);
                r.put("error", e.getClass().getSimpleName() + ": " + String.valueOf(e.getMessage()).split("\n")[0]);
                r.put("errorType", e.getClass().getSimpleName());
            }
            r.put("ms", (System.nanoTime() - t0) / 1e6);
            out.add(r);
        }
        // Escape non-ASCII so decoded lone surrogates (valid in JSON as "\\uD800") can still be written out.
        String json = om.writer().with(com.fasterxml.jackson.core.json.JsonWriteFeature.ESCAPE_NON_ASCII).writeValueAsString(out);
        Files.writeString(Path.of(args[2]), json, StandardCharsets.UTF_8);
    }
}
