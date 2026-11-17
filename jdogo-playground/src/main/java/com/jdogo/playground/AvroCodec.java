package com.jdogo.playground;

import org.apache.avro.Schema;
import org.apache.avro.generic.GenericData;
import org.apache.avro.generic.GenericDatumReader;
import org.apache.avro.generic.GenericDatumWriter;
import org.apache.avro.generic.GenericRecord;
import org.apache.avro.io.BinaryDecoder;
import org.apache.avro.io.BinaryEncoder;
import org.apache.avro.io.DecoderFactory;
import org.apache.avro.io.EncoderFactory;

import java.io.ByteArrayOutputStream;
import java.math.BigInteger;
import java.util.*;
import java.util.regex.Pattern;

/**
 * Apache Avro binary encoding of an arbitrary JSON tree.
 *
 * Avro needs a schema up front, so this infers one from the data. The inference rules are what a
 * careful engineer would write:
 *   - objects whose key lists are identical and Avro-legal become records
 *   - anything else (varying keys, illegal field names) becomes map&lt;string, T&gt;
 *   - mixed value types become a union
 * The schema is built once ("setup"); encode/decode timings exclude inference.
 */
public final class AvroCodec {

    private enum Kind { NULL, BOOL, LONG, DOUBLE, STRING, ARRAY, MAP, RECORD, UNION }

    private static final class Ty {
        Kind kind;
        Ty item;                 // ARRAY element / MAP value (null item = unknown)
        List<String> keys;       // RECORD
        List<Ty> fields;         // RECORD
        List<Ty> alts;           // UNION

        Ty(Kind k) { this.kind = k; }
    }

    private static final Pattern NAME = Pattern.compile("[A-Za-z_][A-Za-z0-9_]*");

    private final Schema schema;
    private final String schemaJson;
    public final long setupNanos;

    public AvroCodec(Object tree) {
        long t0 = System.nanoTime();
        Ty ty = infer(tree);
        int[] counter = {0};
        this.schemaJson = emit(ty, counter);
        this.schema = new Schema.Parser().parse(schemaJson);
        this.setupNanos = System.nanoTime() - t0;
    }

    public String schemaJson() { return schemaJson; }

    // --------------------------------------------------------------- inference
    private static Ty infer(Object v) {
        if (v == null) return new Ty(Kind.NULL);
        if (v instanceof Boolean) return new Ty(Kind.BOOL);
        if (v instanceof Integer || v instanceof Long || v instanceof Short || v instanceof Byte) return new Ty(Kind.LONG);
        if (v instanceof BigInteger bi) return new Ty(bi.bitLength() < 64 ? Kind.LONG : Kind.DOUBLE);
        if (v instanceof Number) return new Ty(Kind.DOUBLE);
        if (v instanceof CharSequence) return new Ty(Kind.STRING);
        if (v instanceof List<?> l) {
            Ty arr = new Ty(Kind.ARRAY);
            for (Object o : l) arr.item = merge(arr.item, infer(o));
            return arr;
        }
        if (v instanceof Map<?, ?> m) {
            boolean legal = m.keySet().stream().allMatch(k -> k instanceof String s && NAME.matcher(s).matches());
            if (!legal) {
                Ty map = new Ty(Kind.MAP);
                for (Object o : m.values()) map.item = merge(map.item, infer(o));
                return map;
            }
            Ty rec = new Ty(Kind.RECORD);
            rec.keys = new ArrayList<>();
            rec.fields = new ArrayList<>();
            for (Map.Entry<?, ?> e : m.entrySet()) {
                rec.keys.add((String) e.getKey());
                rec.fields.add(infer(e.getValue()));
            }
            return rec;
        }
        throw new IllegalArgumentException("Unsupported value " + v.getClass());
    }

    private static Ty toMap(Ty t) {
        if (t.kind == Kind.MAP) return t;
        Ty m = new Ty(Kind.MAP);
        for (Ty f : t.fields) m.item = merge(m.item, f);
        return m;
    }

    private static Ty merge(Ty a, Ty b) {
        if (a == null) return b;
        if (b == null) return a;
        if (a.kind == Kind.UNION || b.kind == Kind.UNION) {
            Ty u = new Ty(Kind.UNION);
            u.alts = new ArrayList<>();
            for (Ty x : List.of(a, b)) {
                if (x.kind == Kind.UNION) for (Ty alt : x.alts) addAlt(u, alt);
                else addAlt(u, x);
            }
            return collapse(u);
        }
        if (a.kind == b.kind) {
            switch (a.kind) {
                case ARRAY, MAP -> { a.item = merge(a.item, b.item); return a; }
                case RECORD -> {
                    if (a.keys.equals(b.keys)) {
                        for (int i = 0; i < a.fields.size(); i++) a.fields.set(i, merge(a.fields.get(i), b.fields.get(i)));
                        return a;
                    }
                    return merge(toMap(a), toMap(b));
                }
                default -> { return a; }
            }
        }
        if ((a.kind == Kind.MAP || a.kind == Kind.RECORD) && (b.kind == Kind.MAP || b.kind == Kind.RECORD)) {
            return merge(toMap(a), toMap(b));
        }
        Ty u = new Ty(Kind.UNION);
        u.alts = new ArrayList<>();
        addAlt(u, a);
        addAlt(u, b);
        return collapse(u);
    }

    private static boolean objectLike(Kind k) { return k == Kind.MAP || k == Kind.RECORD; }

    private static void addAlt(Ty u, Ty x) {
        for (int i = 0; i < u.alts.size(); i++) {
            Ty e = u.alts.get(i);
            if (e.kind == x.kind || (objectLike(e.kind) && objectLike(x.kind))) {
                u.alts.set(i, merge(e, x));
                return;
            }
        }
        u.alts.add(x);
    }

    private static Ty collapse(Ty u) { return u.alts.size() == 1 ? u.alts.get(0) : u; }

    private static String emit(Ty t, int[] counter) {
        if (t == null) return "\"null\"";
        return switch (t.kind) {
            case NULL -> "\"null\"";
            case BOOL -> "\"boolean\"";
            case LONG -> "\"long\"";
            case DOUBLE -> "\"double\"";
            case STRING -> "\"string\"";
            case ARRAY -> "{\"type\":\"array\",\"items\":" + emit(t.item, counter) + "}";
            case MAP -> "{\"type\":\"map\",\"values\":" + emit(t.item, counter) + "}";
            case RECORD -> {
                StringBuilder sb = new StringBuilder("{\"type\":\"record\",\"name\":\"r").append(counter[0]++).append("\",\"fields\":[");
                for (int i = 0; i < t.keys.size(); i++) {
                    if (i > 0) sb.append(',');
                    sb.append("{\"name\":\"").append(t.keys.get(i)).append("\",\"type\":").append(emit(t.fields.get(i), counter)).append('}');
                }
                yield sb.append("]}").toString();
            }
            case UNION -> {
                StringBuilder sb = new StringBuilder("[");
                for (int i = 0; i < t.alts.size(); i++) {
                    if (i > 0) sb.append(',');
                    sb.append(emit(t.alts.get(i), counter));
                }
                yield sb.append(']').toString();
            }
        };
    }

    // ------------------------------------------------------------------- encode
    public byte[] encode(Object tree) throws Exception {
        Object datum = toAvro(tree, schema);
        ByteArrayOutputStream out = new ByteArrayOutputStream(256);
        BinaryEncoder enc = EncoderFactory.get().binaryEncoder(out, null);
        new GenericDatumWriter<Object>(schema).write(datum, enc);
        enc.flush();
        return out.toByteArray();
    }

    private static Object toAvro(Object v, Schema s) {
        switch (s.getType()) {
            case UNION -> {
                for (Schema b : s.getTypes()) if (matches(v, b)) return toAvro(v, b);
                throw new IllegalStateException("No union branch for " + (v == null ? "null" : v.getClass()));
            }
            case NULL -> { return null; }
            case BOOLEAN -> { return v; }
            case LONG -> { return ((Number) v).longValue(); }
            case DOUBLE -> { return ((Number) v).doubleValue(); }
            case STRING -> { return v.toString(); }
            case ARRAY -> {
                List<Object> out = new ArrayList<>();
                for (Object o : (List<?>) v) out.add(toAvro(o, s.getElementType()));
                return out;
            }
            case MAP -> {
                Map<String, Object> out = new LinkedHashMap<>();
                for (Map.Entry<?, ?> e : ((Map<?, ?>) v).entrySet()) out.put((String) e.getKey(), toAvro(e.getValue(), s.getValueType()));
                return out;
            }
            case RECORD -> {
                GenericData.Record rec = new GenericData.Record(s);
                Map<?, ?> m = (Map<?, ?>) v;
                for (Schema.Field f : s.getFields()) rec.put(f.pos(), toAvro(m.get(f.name()), f.schema()));
                return rec;
            }
            default -> throw new IllegalStateException("Unsupported " + s.getType());
        }
    }

    private static boolean isLongLike(Object v) {
        return v instanceof Integer || v instanceof Long || v instanceof Short || v instanceof Byte || (v instanceof BigInteger bi && bi.bitLength() < 64);
    }

    private static boolean matches(Object v, Schema b) {
        return switch (b.getType()) {
            case NULL -> v == null;
            case BOOLEAN -> v instanceof Boolean;
            case LONG -> isLongLike(v);
            case DOUBLE -> v instanceof Number && !isLongLike(v);
            case STRING -> v instanceof CharSequence;
            case ARRAY -> v instanceof List;
            case MAP -> v instanceof Map;
            case RECORD -> v instanceof Map<?, ?> m && new ArrayList<>(m.keySet()).equals(b.getFields().stream().map(Schema.Field::name).toList());
            default -> false;
        };
    }

    // ------------------------------------------------------------------- decode
    public Object decode(byte[] bytes) throws Exception {
        BinaryDecoder dec = DecoderFactory.get().binaryDecoder(bytes, null);
        Object raw = new GenericDatumReader<Object>(schema).read(null, dec);
        return fromAvro(raw);
    }

    private static Object fromAvro(Object o) {
        if (o == null) return null;
        if (o instanceof CharSequence cs) return cs.toString();
        if (o instanceof GenericRecord r) {
            Map<String, Object> m = new LinkedHashMap<>();
            for (Schema.Field f : r.getSchema().getFields()) m.put(f.name(), fromAvro(r.get(f.pos())));
            return m;
        }
        if (o instanceof Map<?, ?> m) {
            Map<String, Object> out = new LinkedHashMap<>();
            for (Map.Entry<?, ?> e : m.entrySet()) out.put(e.getKey().toString(), fromAvro(e.getValue()));
            return out;
        }
        if (o instanceof Collection<?> c) {
            List<Object> out = new ArrayList<>(c.size());
            for (Object x : c) out.add(fromAvro(x));
            return out;
        }
        return o;
    }
}
