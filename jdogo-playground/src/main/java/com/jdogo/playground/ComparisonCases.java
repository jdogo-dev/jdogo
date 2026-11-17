package com.jdogo.playground;

import com.fasterxml.jackson.databind.ObjectMapper;

import java.util.*;
import java.util.function.Supplier;

/**
 * Deterministic edge-case corpus for the format comparison section.
 * Every case is built as a plain Map/List tree (insertion ordered) and serialised to JSON.
 */
public final class ComparisonCases {

    public record Case(String id, String group, String title, String description, boolean large, Supplier<Object> data) {}

    private static final ObjectMapper MAPPER = new ObjectMapper();
    private static final List<Case> CASES = new ArrayList<>();

    static {
        // ------------------------------------------------------------ Tabular
        add("t_flat_100", "Tabular", "Flat table, 100 rows", "Uniform rows: ids, names, emails, floats, booleans, dates.", false, () -> flatRows(100));
        add("t_flat_2000", "Tabular", "Flat table, 2,000 rows", "Same shape at scale. Used for the throughput numbers.", true, () -> flatRows(2000));
        add("t_wide_60", "Tabular", "Wide table, 60 columns", "40 rows x 60 columns of mixed numbers and short strings.", false, ComparisonCases::wide);
        add("t_timeseries", "Tabular", "Time series, 500 points", "Sequential timestamps, drifting values, constant sensor id, mostly OK status.", false, ComparisonCases::timeSeries);
        add("t_sparse", "Tabular", "Sparse table (40% null)", "100 rows where roughly 40% of cells are null.", false, ComparisonCases::sparse);
        add("t_redundant", "Tabular", "Highly repetitive values", "300 rows drawing from only 3 distinct strings per column.", false, ComparisonCases::redundant);
        add("t_single_row", "Tabular", "Single-row table", "One element array: no repetition to exploit.", false, () -> List.of(obj("a", 1, "b", "two", "c", true)));

        // ------------------------------------------------------------ Nested
        add("n_orders", "Nested", "Orders with nested objects", "customer.address.geo is a uniform 3-level child object.", false, ComparisonCases::orders);
        add("n_patients", "Nested", "Patients with arrays of objects", "conditions[] and meds[] are uniform arrays of child objects.", false, ComparisonCases::patients);
        add("n_chat", "Nested", "Chat with tool calls", "tool_calls[].function.arguments with free-form arguments.", false, ComparisonCases::chat);
        add("n_deep_8", "Nested", "Single object, 8 levels deep", "One object nested eight levels with scalars at every level.", false, ComparisonCases::deep);
        add("n_tree", "Nested", "Recursive tree", "Each node has children[] of the same shape, depth 4, branching 3.", false, () -> tree(4, 3, new int[]{0}));
        add("n_matrix", "Nested", "Numeric matrix (embeddings-like)", "100 vectors x 32 floats as arrays of numbers.", false, ComparisonCases::matrix);

        // ---------------------------------------------------------- Irregular
        add("i_hetero_rows", "Irregular", "Heterogeneous rows", "Each row has a different subset of keys.", false, ComparisonCases::hetero);
        add("i_mixed_column", "Irregular", "Mixed types in one column", "A column holding int, string, bool, null, object and array.", false, ComparisonCases::mixedColumn);
        add("i_mixed_array", "Irregular", "Mixed-type array", "[1, \"a\", null, true, {...}, [...]].", false, () -> Arrays.asList(1, "a", null, true, obj("k", "v"), Arrays.asList(1, 2, 3), 2.5, ""));
        add("i_dynamic_keys", "Irregular", "Dynamic keys (map of records)", "200 entries keyed by id, each with the same value shape.", false, ComparisonCases::dynamicKeys);
        add("i_config", "Irregular", "Config-style single object", "A service config: scalars, small arrays, nested sections.", false, ComparisonCases::config);

        // -------------------------------------------------------- Edge values
        add("e_empty_array", "Edge values", "Empty array", "[]", false, ArrayList::new);
        add("e_empty_object", "Edge values", "Empty object", "{}", false, LinkedHashMap::new);
        add("e_empty_rows", "Edge values", "Array of empty objects", "[{}, {}, {}]", false, () -> Arrays.asList(new LinkedHashMap<>(), new LinkedHashMap<>(), new LinkedHashMap<>()));
        add("e_scalar_string", "Edge values", "Top-level string", "A bare string value.", false, () -> "hello, world | with \"quotes\"");
        add("e_scalar_number", "Edge values", "Top-level number", "A bare number value.", false, () -> 42);
        add("e_scalar_null", "Edge values", "Top-level null", "null", false, () -> null);
        add("e_special_strings", "Edge values", "Delimiter and quote hazards", "Commas, pipes, quotes, backslashes, newlines, tabs, colons, brackets, markers.", false, ComparisonCases::specialStrings);
        add("e_ambiguous_strings", "Edge values", "Strings that look like other types", "\"null\", \"true\", \"123\", \"007\", \"1e5\", \"\", \" padded \".", false, ComparisonCases::ambiguousStrings);
        add("e_unicode", "Edge values", "Unicode and emoji", "CJK, Arabic, accents, emoji, combining marks.", false, ComparisonCases::unicode);
        add("e_numbers", "Edge values", "Number extremes", "2^53+1, Long.MAX, 1e308, tiny floats, long decimals, negative zero, 3.0 vs 3.", false, ComparisonCases::numbers);
        add("e_odd_keys", "Edge values", "Unusual key names", "Keys with dots, spaces, unicode, colons, empty string, numeric-like, leading @ or ~.", false, ComparisonCases::oddKeys);
        add("e_long_text", "Edge values", "Long free text", "10 rows holding multi-sentence paragraphs with newlines.", false, ComparisonCases::longText);
    }

    private ComparisonCases() {}

    public static List<Case> all() {
        return Collections.unmodifiableList(CASES);
    }

    public static Optional<Case> find(String id) {
        return CASES.stream().filter(c -> c.id().equals(id)).findFirst();
    }

    public static String toJson(Object data) throws Exception {
        return MAPPER.writeValueAsString(data);
    }

    private static void add(String id, String group, String title, String desc, boolean large, Supplier<Object> data) {
        CASES.add(new Case(id, group, title, desc, large, data));
    }

    // ------------------------------------------------------------------ helpers
    private static Map<String, Object> obj(Object... kv) {
        Map<String, Object> m = new LinkedHashMap<>();
        for (int i = 0; i < kv.length; i += 2) m.put((String) kv[i], kv[i + 1]);
        return m;
    }

    private static final String[] FIRST = {"Ada", "Bob", "Carla", "Dev", "Eve", "Farid", "Gina", "Hugo", "Iris", "Jon"};
    private static final String[] LAST = {"Lovelace", "Chen", "Ruiz", "Patel", "Novak", "Haddad", "Rossi", "Kim", "Okafor", "Smith"};
    private static final String[] CITY = {"London", "Paris", "Berlin", "Madrid", "Cairo", "Lisbon", "Oslo", "Rome"};

    private static List<Object> flatRows(int n) {
        Random r = new Random(1);
        List<Object> rows = new ArrayList<>();
        for (int i = 0; i < n; i++) {
            String f = FIRST[r.nextInt(FIRST.length)], l = LAST[r.nextInt(LAST.length)];
            rows.add(obj(
                    "id", 10000 + i,
                    "name", f + " " + l,
                    "email", f.toLowerCase() + "." + l.toLowerCase() + i + "@example.com",
                    "age", 18 + r.nextInt(60),
                    "score", Math.round(r.nextDouble() * 10000) / 100.0,
                    "active", r.nextInt(4) != 0,
                    "city", CITY[r.nextInt(CITY.length)],
                    "signup", String.format("2025-%02d-%02d", 1 + r.nextInt(12), 1 + r.nextInt(28))));
        }
        return rows;
    }

    private static List<Object> wide() {
        Random r = new Random(2);
        List<Object> rows = new ArrayList<>();
        for (int i = 0; i < 40; i++) {
            Map<String, Object> m = new LinkedHashMap<>();
            for (int c = 0; c < 60; c++) {
                String key = "col_" + c;
                m.put(key, c % 3 == 0 ? (Object) r.nextInt(1000) : c % 3 == 1 ? "v" + r.nextInt(20) : (Object) (Math.round(r.nextDouble() * 1000) / 10.0));
            }
            rows.add(m);
        }
        return rows;
    }

    private static List<Object> timeSeries() {
        Random r = new Random(3);
        List<Object> rows = new ArrayList<>();
        long t = 1_760_000_000L;
        double v = 21.5;
        for (int i = 0; i < 500; i++) {
            v += (r.nextDouble() - 0.5) * 0.4;
            rows.add(obj("ts", t + i, "sensor", "temp-01", "value", Math.round(v * 100) / 100.0, "status", r.nextInt(25) == 0 ? "WARN" : "OK"));
        }
        return rows;
    }

    private static List<Object> sparse() {
        Random r = new Random(4);
        List<Object> rows = new ArrayList<>();
        for (int i = 0; i < 100; i++) {
            rows.add(obj(
                    "id", i,
                    "a", r.nextInt(10) < 4 ? null : (Object) r.nextInt(500),
                    "b", r.nextInt(10) < 4 ? null : "text-" + r.nextInt(50),
                    "c", r.nextInt(10) < 4 ? null : (Object) (r.nextInt(2) == 0),
                    "d", r.nextInt(10) < 4 ? null : (Object) (Math.round(r.nextDouble() * 1000) / 10.0),
                    "e", r.nextInt(10) < 4 ? null : CITY[r.nextInt(CITY.length)]));
        }
        return rows;
    }

    private static List<Object> redundant() {
        String[] s1 = {"PENDING", "ACTIVE", "CLOSED"}, s2 = {"EU-WEST", "US-EAST", "AP-SOUTH"}, s3 = {"standard", "premium", "enterprise"};
        Random r = new Random(5);
        List<Object> rows = new ArrayList<>();
        for (int i = 0; i < 300; i++) rows.add(obj("status", s1[r.nextInt(3)], "region", s2[r.nextInt(3)], "tier", s3[r.nextInt(3)], "flag", r.nextBoolean()));
        return rows;
    }

    private static List<Object> orders() {
        Random r = new Random(6);
        List<Object> rows = new ArrayList<>();
        for (int i = 0; i < 60; i++) {
            String f = FIRST[r.nextInt(FIRST.length)];
            rows.add(obj(
                    "order_id", "ord-" + (9100 + i),
                    "customer", obj("name", f + " " + LAST[r.nextInt(LAST.length)], "tier", r.nextBoolean() ? "GOLD" : "STD",
                            "address", obj("city", CITY[r.nextInt(CITY.length)], "country", "XX",
                                    "geo", obj("lat", Math.round((30 + r.nextDouble() * 30) * 100) / 100.0, "lng", Math.round((r.nextDouble() * 20 - 5) * 100) / 100.0))),
                    "payment", obj("method", r.nextBoolean() ? "card" : "paypal", "status", "CAPTURED"),
                    "total", Math.round(r.nextDouble() * 50000) / 100.0));
        }
        return rows;
    }

    private static List<Object> patients() {
        String[][] cond = {{"E11.9", "Type 2 diabetes"}, {"I10", "Hypertension"}, {"J45.909", "Asthma"}, {"N18.3", "CKD stage 3"}, {"E78.5", "Hyperlipidemia"}};
        String[] meds = {"Metformin", "Lisinopril", "Albuterol", "Losartan", "Atorvastatin"};
        Random r = new Random(7);
        List<Object> rows = new ArrayList<>();
        for (int i = 0; i < 60; i++) {
            List<Object> cs = new ArrayList<>();
            int nc = 1 + r.nextInt(3);
            for (int k = 0; k < nc; k++) {
                String[] c = cond[r.nextInt(cond.length)];
                cs.add(obj("code", c[0], "display", c[1], "onset", 2008 + r.nextInt(16)));
            }
            rows.add(obj(
                    "patient_id", "pt-" + (5000 + i),
                    "name", obj("given", FIRST[r.nextInt(FIRST.length)], "family", LAST[r.nextInt(LAST.length)]),
                    "birth_year", 1940 + r.nextInt(60),
                    "conditions", cs,
                    "vitals", obj("bp", obj("sys", 105 + r.nextInt(40), "dia", 65 + r.nextInt(25)), "hr", 55 + r.nextInt(40)),
                    "meds", List.of(obj("name", meds[r.nextInt(meds.length)], "dose_mg", 10 * (1 + r.nextInt(50))))));
        }
        return rows;
    }

    private static List<Object> chat() {
        List<Object> m = new ArrayList<>();
        m.add(obj("id", "msg_01", "role", "system", "content", "You are a travel-booking agent. Use tools; never invent prices.", "tool_calls", null, "usage", obj("prompt_tokens", 42, "completion_tokens", 0)));
        m.add(obj("id", "msg_02", "role", "user", "content", "Find me a flight from Berlin to Lisbon next Friday under 200 EUR.", "tool_calls", null, "usage", obj("prompt_tokens", 58, "completion_tokens", 0)));
        m.add(obj("id", "msg_03", "role", "assistant", "content", null, "tool_calls", List.of(obj("id", "call_a1", "type", "function", "function", obj("name", "search_flights", "arguments", obj("origin", "BER", "destination", "LIS", "date", "2026-11-20", "max_price", 200, "currency", "EUR")))), "usage", obj("prompt_tokens", 96, "completion_tokens", 41)));
        m.add(obj("id", "msg_04", "role", "tool", "content", "3 results: TP1233 148 EUR, FR5521 119 EUR, LH1166 187 EUR", "tool_calls", null, "usage", obj("prompt_tokens", 160, "completion_tokens", 0)));
        m.add(obj("id", "msg_05", "role", "assistant", "content", null, "tool_calls", List.of(
                obj("id", "call_b2", "type", "function", "function", obj("name", "check_baggage_policy", "arguments", obj("carrier", "FR", "fare", "basic", "bags", 1))),
                obj("id", "call_b3", "type", "function", "function", obj("name", "get_airport_transfer", "arguments", obj("airport", "LIS", "mode", "metro")))), "usage", obj("prompt_tokens", 232, "completion_tokens", 63)));
        m.add(obj("id", "msg_06", "role", "tool", "content", "FR basic: 1 cabin bag only; checked bag 35 EUR", "tool_calls", null, "usage", obj("prompt_tokens", 270, "completion_tokens", 0)));
        m.add(obj("id", "msg_07", "role", "tool", "content", "Metro red line, 20 min, 1.85 EUR", "tool_calls", null, "usage", obj("prompt_tokens", 292, "completion_tokens", 0)));
        m.add(obj("id", "msg_08", "role", "assistant", "content", "Best option: FR5521 at 119 EUR (cabin bag only). Metro to center is 1.85 EUR.", "tool_calls", null, "usage", obj("prompt_tokens", 318, "completion_tokens", 38)));
        return m;
    }

    private static Object deep() {
        Map<String, Object> node = obj("leaf", "end", "n", 8);
        for (int d = 7; d >= 1; d--) node = obj("level", d, "label", "L" + d, "child", node);
        return node;
    }

    private static Object tree(int depth, int branching, int[] counter) {
        int id = counter[0]++;
        Map<String, Object> n = obj("id", id, "name", "node-" + id, "weight", (id * 37 % 100) / 10.0);
        if (depth > 0) {
            List<Object> kids = new ArrayList<>();
            for (int i = 0; i < branching; i++) kids.add(tree(depth - 1, branching, counter));
            n.put("children", kids);
        } else {
            n.put("children", new ArrayList<>());
        }
        return n;
    }

    private static List<Object> matrix() {
        Random r = new Random(8);
        List<Object> rows = new ArrayList<>();
        for (int i = 0; i < 100; i++) {
            List<Object> v = new ArrayList<>();
            for (int k = 0; k < 32; k++) v.add(Math.round((r.nextDouble() * 2 - 1) * 10000) / 10000.0);
            rows.add(v);
        }
        return rows;
    }

    private static List<Object> hetero() {
        String[] pool = {"id", "name", "email", "phone", "city", "age", "vip", "notes", "score", "tags"};
        Random r = new Random(9);
        List<Object> rows = new ArrayList<>();
        for (int i = 0; i < 60; i++) {
            Map<String, Object> m = new LinkedHashMap<>();
            m.put("id", i);
            for (String k : pool) {
                if (k.equals("id") || r.nextInt(3) != 0) continue;
                m.put(k, switch (k) {
                    case "name" -> FIRST[r.nextInt(FIRST.length)];
                    case "email" -> "u" + i + "@example.com";
                    case "phone" -> "+49" + (1000000 + r.nextInt(8999999));
                    case "city" -> CITY[r.nextInt(CITY.length)];
                    case "age" -> 18 + r.nextInt(60);
                    case "vip" -> r.nextBoolean();
                    case "notes" -> "note " + r.nextInt(100);
                    case "score" -> Math.round(r.nextDouble() * 1000) / 10.0;
                    default -> List.of("a", "b");
                });
            }
            rows.add(m);
        }
        return rows;
    }

    private static List<Object> mixedColumn() {
        List<Object> rows = new ArrayList<>();
        Object[] vals = {1, "two", true, null, obj("k", "v"), Arrays.asList(1, 2), 3.5, "x"};
        for (int i = 0; i < 48; i++) rows.add(obj("id", i, "value", vals[i % vals.length], "label", "row-" + i));
        return rows;
    }

    private static Object dynamicKeys() {
        Random r = new Random(10);
        Map<String, Object> m = new LinkedHashMap<>();
        for (int i = 0; i < 200; i++) m.put("user-" + (7000 + i), obj("plan", r.nextBoolean() ? "free" : "pro", "seats", 1 + r.nextInt(20), "active", r.nextBoolean()));
        return m;
    }

    private static Object config() {
        return obj(
                "service", "payments-api", "version", "3.14.2", "port", 8443, "debug", false,
                "tls", obj("enabled", true, "min_version", "1.3", "ciphers", List.of("TLS_AES_128_GCM_SHA256", "TLS_AES_256_GCM_SHA384")),
                "limits", obj("rps", 1200, "burst", 300, "timeout_ms", 2500),
                "upstreams", List.of(obj("name", "ledger", "url", "https://ledger.internal:9000", "retries", 3), obj("name", "fraud", "url", "https://fraud.internal:9100", "retries", 1)),
                "feature_flags", obj("new_checkout", true, "beta_ui", false, "max_cart", 50),
                "owner", null);
    }

    private static List<Object> specialStrings() {
        String[] s = {"a,b,c", "x|y|z", "he said \"hi\"", "back\\slash", "line1\nline2", "tab\there", "key: value", "[brackets]", "{braces}", "@header,like", "#hash", "- dash item", "~tilde", "a=b;c=d", "semi;colon", "slash/slash", "mixed, \"quote\" | pipe \\ end"};
        List<Object> rows = new ArrayList<>();
        for (int i = 0; i < s.length; i++) rows.add(obj("id", i, "text", s[i], "note", "plain"));
        return rows;
    }

    private static List<Object> ambiguousStrings() {
        String[] s = {"null", "true", "false", "123", "007", "1e5", "-0", "3.0", "", " padded ", "0x1F", "NaN", "Infinity", "~", "[]", "{}"};
        List<Object> rows = new ArrayList<>();
        for (int i = 0; i < s.length; i++) rows.add(obj("id", i, "value", s[i]));
        return rows;
    }

    private static List<Object> unicode() {
        String[] s = {"こんにちは世界", "مرحبا بالعالم", "Zażółć gęślą jaźń", "naïve café résumé", "😀🚀🔥", "👩‍💻 family 👨‍👩‍👧", "e\u0301 (combining)", "Привет, мир", "한국어 텍스트", "\u200bzero-width"};
        List<Object> rows = new ArrayList<>();
        for (int i = 0; i < s.length; i++) rows.add(obj("id", i, "text", s[i]));
        return rows;
    }

    private static List<Object> numbers() {
        List<Object> rows = new ArrayList<>();
        Object[] vals = {
                new java.math.BigInteger("9007199254740993"), Long.MAX_VALUE, Long.MIN_VALUE, new java.math.BigDecimal("1e308"), new java.math.BigDecimal("0.0000001"),
                new java.math.BigDecimal("123456789.123456789"), -5, 0, new java.math.BigDecimal("3.0"), 3, new java.math.BigDecimal("0.1"), new java.math.BigDecimal("1.7976931348623157E308")};
        for (int i = 0; i < vals.length; i++) rows.add(obj("id", i, "n", vals[i]));
        return rows;
    }

    private static List<Object> oddKeys() {
        List<Object> rows = new ArrayList<>();
        for (int i = 0; i < 4; i++) {
            rows.add(obj("a.b", i, "with space", "s" + i, "ключ", "u" + i, "colon:key", i * 2, "", "empty-key-" + i, "123", i, "@id", "at" + i, "~tilde", "t" + i, "dash-key", i));
        }
        return rows;
    }

    private static List<Object> longText() {
        String para = "JDogo reduces repeated structure so a model reads data, not syntax. In production traces, most tokens go to field names, quotes and braces.\nEvery row repeats them, which is why compact tabular encodings help. ";
        List<Object> rows = new ArrayList<>();
        for (int i = 0; i < 10; i++) rows.add(obj("id", i, "title", "Article " + i, "body", para.repeat(2 + i % 3) + "Item " + i + "."));
        return rows;
    }
}
