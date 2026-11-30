package com.jdogo.benchmark.llm;

import com.jdogo.ai.JDogoAI;
import com.jdogo.ai.OptimizationMode;
import com.jdogo.ai.OptimizationOptions;
import com.jdogo.ai.OptimizationPolicy;
import com.jdogo.ai.OptimizationResult;
import com.jdogo.ai.tokenizer.ModelTokenizer;
import com.jdogo.api.FormatMode;
import com.jdogo.api.JDogoConfig;
import com.jdogo.api.JDogoMapper;
import com.jdogo.core.doc.DocCodec;
import com.jdogo.core.mapper.JDogoCoreMapper;

import java.nio.file.Files;
import java.nio.file.Path;
import java.util.*;

/**
 * Offline token comparison of JDogo vs TOON on shapes where TOON's tabular mode does not apply
 * (nested objects, arrays of objects inside rows, sparse/optional fields, non-tabular trees).
 * Every payload comes from the real encoders and is checked to decode back to the input.
 * No API calls are made.
 */
public final class NestedSparseTokenBenchmark {

    private static final JDogoMapper JSON_MAPPER = JDogoCoreMapper.create(JDogoConfig.builder().formatMode(FormatMode.JSON).build());
    private static final JDogoMapper TOON_MAPPER = com.jdogo.benchmark.util.ToonBenchmarkAdapter.TOON_MAPPER;
    public static final long DEFAULT_SEED = 20261122L;

    public record Row(String dataset, String format, int dataTokens, int promptTokens, boolean roundTrip) {}

    public static Map<String, Object> datasets(long seed) {
        Map<String, Object> out = new LinkedHashMap<>();
        out.put("nested_orders", nestedOrders(new Random(seed), 60));
        out.put("sparse_events", sparseEvents(new Random(seed + 1), 100));
        out.put("optional_users", optionalUsers(new Random(seed + 2), 100));
        out.put("config_tree", configTree(new Random(seed + 3)));
        return out;
    }

    static List<Map<String, Object>> nestedOrders(Random r, int n) {
        String[] cities = {"London", "Paris", "Berlin", "Tokyo", "Madrid"};
        String[] status = {"SHIPPED", "DELIVERED", "PENDING", "CANCELLED"};
        List<Map<String, Object>> list = new ArrayList<>();
        for (int i = 1; i <= n; i++) {
            Map<String, Object> addr = new LinkedHashMap<>();
            addr.put("city", cities[r.nextInt(cities.length)]);
            addr.put("zip", String.valueOf(10000 + r.nextInt(89999)));
            Map<String, Object> cust = new LinkedHashMap<>();
            cust.put("customer_id", "CUST_" + (100 + r.nextInt(40)));
            cust.put("name", "Customer " + (char) ('A' + r.nextInt(26)) + r.nextInt(100));
            cust.put("address", addr);
            List<Map<String, Object>> lines = new ArrayList<>();
            int k = 1 + r.nextInt(4);
            for (int j = 0; j < k; j++) {
                Map<String, Object> li = new LinkedHashMap<>();
                li.put("sku", "SKU-" + (1000 + r.nextInt(50)));
                li.put("qty", 1 + r.nextInt(5));
                li.put("price", (5 + r.nextInt(200)) + 0.5 * r.nextInt(2));
                lines.add(li);
            }
            Map<String, Object> o = new LinkedHashMap<>();
            o.put("order_id", "ORD-" + (5000 + i));
            o.put("status", status[r.nextInt(status.length)]);
            o.put("customer", cust);
            o.put("items", lines);
            list.add(o);
        }
        return list;
    }

    static List<Map<String, Object>> sparseEvents(Random r, int n) {
        String[] optional = {"user_id", "session", "page", "referrer", "device", "country", "duration_ms",
                "error_code", "campaign", "experiment", "variant", "latency_ms"};
        String[] types = {"click", "view", "error", "purchase", "signup"};
        List<Map<String, Object>> list = new ArrayList<>();
        for (int i = 1; i <= n; i++) {
            Map<String, Object> e = new LinkedHashMap<>();
            e.put("event_id", "EVT-" + (900000 + i));
            e.put("type", types[r.nextInt(types.length)]);
            for (String f : optional) {
                if (r.nextInt(100) >= 30) continue;   // each optional field present ~30% of the time
                switch (f) {
                    case "duration_ms", "latency_ms" -> e.put(f, 10 + r.nextInt(5000));
                    case "error_code" -> e.put(f, "E" + (100 + r.nextInt(20)));
                    case "user_id" -> e.put(f, "U" + (1000 + r.nextInt(300)));
                    case "country" -> e.put(f, new String[]{"US", "DE", "FR", "JP", "BR"}[r.nextInt(5)]);
                    case "device" -> e.put(f, new String[]{"ios", "android", "web"}[r.nextInt(3)]);
                    default -> e.put(f, f + "_" + r.nextInt(30));
                }
            }
            list.add(e);
        }
        return list;
    }

    static List<Map<String, Object>> optionalUsers(Random r, int n) {
        String[] depts = {"Sales", "Engineering", "Finance", "Legal", "Marketing"};
        List<Map<String, Object>> list = new ArrayList<>();
        for (int i = 1; i <= n; i++) {
            Map<String, Object> u = new LinkedHashMap<>();
            u.put("id", i);
            u.put("name", "user" + i);
            u.put("department", depts[r.nextInt(depts.length)]);
            if (r.nextInt(100) < 70) u.put("phone", "+1-555-" + (1000 + r.nextInt(8999)));
            if (r.nextInt(100) < 50) u.put("manager_id", 1 + r.nextInt(10));
            u.put("active", r.nextBoolean());
            list.add(u);
        }
        return list;
    }

    static Map<String, Object> configTree(Random r) {
        Map<String, Object> root = new LinkedHashMap<>();
        for (String svc : List.of("auth", "billing", "search", "gateway", "reports")) {
            Map<String, Object> s = new LinkedHashMap<>();
            s.put("replicas", 1 + r.nextInt(8));
            s.put("image", "registry.local/" + svc + ":1." + r.nextInt(20));
            Map<String, Object> res = new LinkedHashMap<>();
            res.put("cpu", (1 + r.nextInt(4)) * 250 + "m");
            res.put("memory", (1 + r.nextInt(8)) * 256 + "Mi");
            s.put("resources", res);
            List<Object> env = new ArrayList<>();
            for (int j = 0; j < 3; j++) {
                Map<String, Object> kv = new LinkedHashMap<>();
                kv.put("name", svc.toUpperCase(Locale.ROOT) + "_VAR_" + j);
                kv.put("value", String.valueOf(r.nextInt(1000)));
                env.add(kv);
            }
            s.put("env", env);
            root.put(svc, s);
        }
        return root;
    }

    public static List<Row> run(long seed, String model) {
        List<Row> rows = new ArrayList<>();
        for (Map.Entry<String, Object> e : datasets(seed).entrySet()) {
            Object data = e.getValue();
            Object canon = data;
            Map<String, String[]> fmts = new LinkedHashMap<>();   // name -> {instruction, payload}
            fmts.put("JSON", new String[]{"", JSON_MAPPER.encode(data)});
            fmts.put("TOON", new String[]{com.jdogo.benchmark.util.ToonBenchmarkAdapter.TOON_INSTRUCTION, TOON_MAPPER.encode(data)});
            String std = DocCodec.encodeStandard(data);
            fmts.put("JDOGO_STANDARD", new String[]{JDogoAI.JDOGO_INSTRUCTION_CONCISE, std});
            String keys = DocCodec.encodeLegibleKeys(data);
            fmts.put("JDOGO_LEGIBLE_KEYS", new String[]{JDogoAI.instructionFor(keys), keys});
            OptimizationResult auto = JDogoAI.optimize(data, OptimizationOptions.builder()
                    .model(model).policy(OptimizationPolicy.ACCURACY_FIRST).mode(OptimizationMode.AUTO).build());
            String autoPayload = auto.rawPayload() != null && !auto.rawPayload().isEmpty() ? auto.rawPayload() : auto.encodedPayload();
            String autoPrompt = auto.formatPrompt("");
            String autoInstr = autoPrompt.startsWith("\n\nData:\n") ? "" : autoPrompt.substring(0, autoPrompt.indexOf("\n\n"));
            fmts.put("JDOGO_AUTO", new String[]{autoInstr, autoPayload});
            for (Map.Entry<String, String[]> f : fmts.entrySet()) {
                String instr = f.getValue()[0], payload = f.getValue()[1];
                int dataTok = ModelTokenizer.countTokensForModel(payload, model).tokenCount();
                int promptTok = instr.isEmpty() ? dataTok : ModelTokenizer.countTokensForModel(instr + "\n\n" + payload, model).tokenCount();
                boolean rt;
                try {
                    Class<?> top = data instanceof List<?> ? List.class : Map.class;
                    boolean json = f.getKey().equals("JSON")
                            || (f.getKey().equals("JDOGO_AUTO") && auto.selectedFormat() == FormatMode.JSON);
                    Object back = json ? JSON_MAPPER.decode(payload, top)
                            : f.getKey().equals("TOON") ? TOON_MAPPER.decode(payload, top)
                            : DocCodec.decode(payload);
                    rt = numericEquals(canon, back);
                } catch (Exception ex) {
                    rt = false;
                }
                rows.add(new Row(e.getKey(), f.getKey(), dataTok, promptTok, rt));
            }
        }
        return rows;
    }

    /** Structural equality where 5 and 5.0 count as equal (JSON numbers carry no int/float distinction). */
    static boolean numericEquals(Object a, Object b) {
        if (a instanceof Number x && b instanceof Number y) {
            return new java.math.BigDecimal(x.toString()).compareTo(new java.math.BigDecimal(y.toString())) == 0;
        }
        if (a instanceof Map<?, ?> ma && b instanceof Map<?, ?> mb) {
            if (!ma.keySet().equals(mb.keySet())) return false;
            for (Object k : ma.keySet()) if (!numericEquals(ma.get(k), mb.get(k))) return false;
            return true;
        }
        if (a instanceof List<?> la && b instanceof List<?> lb) {
            if (la.size() != lb.size()) return false;
            for (int i = 0; i < la.size(); i++) if (!numericEquals(la.get(i), lb.get(i))) return false;
            return true;
        }
        return Objects.equals(a, b);
    }

    public static String render(List<Row> rows, String model, long seed) {
        StringBuilder sb = new StringBuilder();
        sb.append("# Nested / Sparse Token Benchmark (offline)\n\n");
        sb.append("> Generated by `NestedSparseTokenBenchmark` (seed ").append(seed).append(", tokenizer of `").append(model)
                .append("`). No API calls. TOON comes from JToon 2.0.9 (TOON spec 4.4), the encoder `scripts/check_toon_reference.mjs` checks against `@toon-format/toon@4.4.0`.\n\n");
        sb.append("| Dataset | Format | Data tokens | Prompt tokens (incl. instruction) | vs TOON (prompt) | Round-trip |\n|---|---|---:|---:|---:|:---:|\n");
        Map<String, Integer> toon = new HashMap<>();
        for (Row r : rows) if (r.format().equals("TOON")) toon.put(r.dataset(), r.promptTokens());
        Map<String, int[]> totals = new LinkedHashMap<>();
        for (Row r : rows) {
            int t = toon.get(r.dataset());
            sb.append(String.format(Locale.US, "| %s | %s | %d | %d | %+.1f%% | %s |%n", r.dataset(), r.format(), r.dataTokens(),
                    r.promptTokens(), 100.0 * (r.promptTokens() - t) / t, r.roundTrip() ? "yes" : "**NO**"));
            totals.computeIfAbsent(r.format(), k -> new int[1])[0] += r.promptTokens();
        }
        int tt = totals.get("TOON")[0];
        sb.append("\n| Format | Total prompt tokens | vs TOON |\n|---|---:|---:|\n");
        for (Map.Entry<String, int[]> e : totals.entrySet()) {
            sb.append(String.format(Locale.US, "| %s | %d | %+.1f%% |%n", e.getKey(), e.getValue()[0], 100.0 * (e.getValue()[0] - tt) / tt));
        }
        return sb.toString();
    }

    public static void main(String[] args) throws Exception {
        String out = args.length > 0 ? args[0] : "benchmarks/results/NESTED_SPARSE_TOKENS.md";
        String model = args.length > 1 ? args[1] : "openai/gpt-4o-mini";
        long seed = args.length > 2 ? Long.parseLong(args[2]) : DEFAULT_SEED;
        String md = render(run(seed, model), model, seed);
        Files.createDirectories(Path.of(out).toAbsolutePath().getParent());
        Files.writeString(Path.of(out), md);
        System.out.println(md);
    }
}
