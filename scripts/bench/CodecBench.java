import com.fasterxml.jackson.databind.ObjectMapper;
import com.jdogo.core.doc.DocCodec;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

/**
 * Java side of scripts/bench_codecs.py. Every SDK's bench program does the same: read the 206 shared values
 * (conformance_encode_vectors.json), check its compact output against the shared bytes, then time one pass
 * over all values per operation (compact encode, decode, readable encode, and Jackson as the JSON
 * baseline): the median of 11 batches of at least 200 ms after 1 s of warm-up, in nanoseconds per pass.
 */
public class CodecBench {
    static volatile Object sink;

    interface Op { void run() throws Exception; }

    static double median(Op op) throws Exception {
        long end = System.nanoTime() + 1_000_000_000L;
        while (System.nanoTime() < end) op.run();
        long one = System.nanoTime();
        op.run();
        long per = Math.max(1, 200_000_000L / Math.max(1, System.nanoTime() - one));
        double[] b = new double[11];
        for (int k = 0; k < 11; k++) {
            long s = System.nanoTime();
            for (long i = 0; i < per; i++) op.run();
            b[k] = (System.nanoTime() - s) / (double) per;
        }
        Arrays.sort(b);
        return b[5];
    }

    @SuppressWarnings("unchecked")
    public static void main(String[] args) throws Exception {
        ObjectMapper om = new ObjectMapper();
        List<Map<String, Object>> vectors = om.readValue(Files.readString(Path.of(args[0])), List.class);
        List<Object> values = new ArrayList<>();
        List<String> compact = new ArrayList<>();
        List<String> json = new ArrayList<>();
        for (Map<String, Object> v : vectors) {
            values.add(v.get("data"));
            compact.add((String) v.get("compact"));
            json.add(om.writeValueAsString(v.get("data")));
        }
        int mismatches = 0;
        for (int i = 0; i < values.size(); i++) if (!DocCodec.encode(values.get(i)).equals(compact.get(i))) mismatches++;
        Map<String, Object> ns = new LinkedHashMap<>();
        ns.put("encode", median(() -> { for (Object v : values) sink = DocCodec.encode(v); }));
        ns.put("decode", median(() -> { for (String c : compact) sink = DocCodec.decode(c); }));
        ns.put("readable", median(() -> { for (Object v : values) sink = DocCodec.encodeLegibleKeys(v); }));
        ns.put("json_encode", median(() -> { for (Object v : values) sink = om.writeValueAsString(v); }));
        ns.put("json_decode", median(() -> { for (String t : json) sink = om.readValue(t, Object.class); }));
        Map<String, Object> out = new LinkedHashMap<>();
        out.put("sdk", "java");
        out.put("values", values.size());
        out.put("mismatches", mismatches);
        out.put("ns", ns);
        Files.writeString(Path.of(args[1]), om.writeValueAsString(out));
    }
}
