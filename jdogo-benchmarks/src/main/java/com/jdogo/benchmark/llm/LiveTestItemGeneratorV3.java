package com.jdogo.benchmark.llm;

import com.jdogo.ai.JDogoAI;
import com.jdogo.ai.OptimizationResult;
import com.jdogo.api.FormatMode;
import com.jdogo.api.JDogoConfig;
import com.jdogo.api.JDogoMapper;
import com.jdogo.core.doc.DocCodec;
import com.jdogo.core.mapper.JDogoCoreMapper;

import java.nio.file.Files;
import java.nio.file.Path;
import java.util.*;
import java.util.function.Predicate;

/**
 * Benchmark items v3: questions a model can only answer by reading the table.
 *
 * <p>The v2 flat datasets ({@link LiveTestItemGenerator}) repeat values in cycles of 5, so "20" is
 * the answer to a third of their questions and non-reasoning models scored by guessing. Here every
 * flat dataset is drawn at random with uneven weights (60 rows), and only questions with checkable,
 * varied answers are kept: point and reverse lookups, and counts that are small and distinct. No
 * whole-table sums (non-reasoning models cannot do them in any format) and no "how many are null"
 * questions whose answer is always 0.
 *
 * <p>The nested_orders questions of v2 are included with extra prompt variants that test ways to cut
 * the output a reasoning model spends reading nested rows: a row-layout guide, labelled list items,
 * and a separate child table.
 */
public final class LiveTestItemGeneratorV3 {

    public static final String GENERATOR_VERSION = "3.0.0";
    public static final long DEFAULT_SEED = 20261123L;
    /** No expected answer may be shared by more than this share of one dataset's questions. */
    public static final double MAX_SAME_ANSWER_SHARE = 0.2;

    private static final JDogoMapper JSON = JDogoCoreMapper.create(JDogoConfig.builder().formatMode(FormatMode.JSON).build());

    private LiveTestItemGeneratorV3() {}

    // ------------------------------------------------------------------ datasets

    static <T> T pick(Random r, T[] vals, int[] weights) {
        int total = Arrays.stream(weights).sum(), x = r.nextInt(total);
        for (int i = 0; i < vals.length; i++) { x -= weights[i]; if (x < 0) return vals[i]; }
        return vals[vals.length - 1];
    }

    static List<Map<String, Object>> ledger(Random r, int n) {
        String[] st = {"SETTLED", "PENDING", "FLAGGED", "FAILED", "REVERSED"};
        int[] w = {9, 5, 3, 2, 1};
        Set<Integer> used = new HashSet<>();
        List<Map<String, Object>> out = new ArrayList<>();
        for (int i = 0; i < n; i++) {
            int tx;
            do { tx = 100000 + r.nextInt(900000); } while (!used.add(tx));
            Map<String, Object> m = new LinkedHashMap<>();
            m.put("tx_id", "TX_" + tx);
            m.put("account_from", "ACC_" + r.nextInt(12));
            m.put("account_to", "ACC_" + r.nextInt(12));
            m.put("amount", (r.nextInt(500000) + 100) / 100.0);
            m.put("status", pick(r, st, w));
            out.add(m);
        }
        return out;
    }

    static List<Map<String, Object>> users(Random r, int n) {
        String[] first = {"ana", "bo", "chen", "dina", "emre", "femi", "gita", "hugo", "ines", "jon", "kemal", "lea", "milo", "nora", "omar", "pia"};
        String[] dept = {"Engineering", "Sales", "Support", "Finance", "Legal"};
        int[] dw = {8, 5, 4, 2, 1};
        String[] role = {"Engineer", "Manager", "Analyst", "Director"};
        int[] rw = {6, 3, 3, 1};
        List<Map<String, Object>> out = new ArrayList<>();
        Set<String> names = new HashSet<>();
        for (int i = 1; i <= n; i++) {
            String u;
            do { u = first[r.nextInt(first.length)] + "_" + (10 + r.nextInt(90)); } while (!names.add(u));
            Map<String, Object> m = new LinkedHashMap<>();
            m.put("id", 1000 + i * 7 + r.nextInt(7));
            m.put("username", u);
            m.put("email", u.replace("_", ".") + "@corp.example");
            m.put("department", pick(r, dept, dw));
            m.put("role", pick(r, role, rw));
            m.put("active", r.nextInt(4) != 0);
            out.add(m);
        }
        return out;
    }

    static List<Map<String, Object>> inventory(Random r, int n) {
        String[] cat = {"Hardware", "Cables", "Storage", "Displays", "Audio"};
        int[] cw = {7, 6, 4, 2, 1};
        Set<Integer> used = new HashSet<>();
        List<Map<String, Object>> out = new ArrayList<>();
        for (int i = 0; i < n; i++) {
            int sku;
            do { sku = 2000 + r.nextInt(8000); } while (!used.add(sku));
            Map<String, Object> m = new LinkedHashMap<>();
            m.put("sku", "SKU-" + sku);
            m.put("warehouse", "WH-NORTH");
            m.put("category", pick(r, cat, cw));
            m.put("quantity", r.nextInt(400));
            m.put("unit_cost", (r.nextInt(30000) + 99) / 100.0);
            m.put("reorder", r.nextInt(3) == 0);
            out.add(m);
        }
        return out;
    }

    // ------------------------------------------------------------------ questions

    private record Q(String id, String type, String question, String expected, String answerType, List<String> expectedIds, List<String> columnsUsed) {
        Q(String id, String type, String question, String expected, String answerType) {
            this(id, type, question, expected, answerType, null, null);
        }
    }

    /** Picks up to k candidate count questions with distinct answers in [lo, hi]. */
    private static void addCounts(List<Q> out, List<Map<String, Object>> data, List<Object[]> candidates, int k, int lo, int hi, String idCol) {
        Set<Long> seen = new HashSet<>();
        for (Object[] c : candidates) {
            if (k == 0) break;
            @SuppressWarnings("unchecked") Predicate<Map<String, Object>> p = (Predicate<Map<String, Object>>) c[3];
            @SuppressWarnings("unchecked") List<String> cols = c.length > 4 ? (List<String>) c[4] : null;
            List<String> ids = data.stream().filter(p).map(m -> String.valueOf(m.get(idCol))).toList();
            long n = ids.size();
            if (n < lo || n > hi || !seen.add(n)) continue;
            out.add(new Q((String) c[0], (String) c[1], (String) c[2], String.valueOf(n), "number", ids, cols));
            k--;
        }
    }

    private static List<Integer> rows(Random r, int n, int k) {
        List<Integer> idx = new ArrayList<>();
        for (int i = 0; i < n; i++) idx.add(i);
        Collections.shuffle(idx, r);
        return idx.subList(0, k);
    }

    static List<Q> ledgerQuestions(List<Map<String, Object>> d, Random r) {
        List<Q> q = new ArrayList<>();
        for (int i : rows(r, d.size(), 4)) {
            Map<String, Object> m = d.get(i);
            q.add(new Q("l3_pt_" + i, "point_lookup", "Find the transaction where tx_id is " + m.get("tx_id") + ". What is its amount? Respond with only the number.", fmtNum(m.get("amount")), "number", null, List.of("tx_id", "amount")));
        }
        for (int i : rows(r, d.size(), 4)) {
            Map<String, Object> m = d.get(i);
            q.add(new Q("l3_rev_" + i, "reverse_lookup", "Find the transaction with amount " + fmtNum(m.get("amount")) + ". What is its tx_id? Respond with only the tx_id.", (String) m.get("tx_id"), "string", null, List.of("amount", "tx_id")));
        }
        List<Object[]> one = new ArrayList<>(), two = new ArrayList<>();
        for (String st : List.of("PENDING", "FLAGGED", "FAILED", "REVERSED", "SETTLED"))
            one.add(new Object[]{"l3_cnt_" + st.toLowerCase(Locale.ROOT), "filter_count", "How many transactions have status " + st + "? Respond with only the count.", (Predicate<Map<String, Object>>) m -> st.equals(m.get("status")), List.of("status")});
        for (int a = 0; a < 12; a++) for (String st : List.of("SETTLED", "PENDING")) {
            String acc = "ACC_" + a;
            two.add(new Object[]{"l3_two_" + a + "_" + st.toLowerCase(Locale.ROOT), "two_condition_filter", "How many transactions are from account " + acc + " with status " + st + "? Respond with only the count.",
                    (Predicate<Map<String, Object>>) m -> acc.equals(m.get("account_from")) && st.equals(m.get("status")), List.of("account_from", "status")});
        }
        Collections.shuffle(two, r);
        addCounts(q, d, one, 4, 1, 40, "tx_id");
        addCounts(q, d, two, 4, 1, 9, "tx_id");
        return q;
    }

    static List<Q> userQuestions(List<Map<String, Object>> d, Random r) {
        List<Q> q = new ArrayList<>();
        for (int i : rows(r, d.size(), 4)) {
            Map<String, Object> m = d.get(i);
            q.add(new Q("u3_pt_" + i, "point_lookup", "Find the user with email " + m.get("email") + ". What is their department? Respond with only the department name.", (String) m.get("department"), "string", null, List.of("email", "department")));
        }
        for (int i : rows(r, d.size(), 4)) {
            Map<String, Object> m = d.get(i);
            q.add(new Q("u3_rev_" + i, "reverse_lookup", "Find the user whose username is " + m.get("username") + ". What is their id? Respond with only the numeric id.", String.valueOf(m.get("id")), "number", null, List.of("username", "id")));
        }
        List<Object[]> one = new ArrayList<>(), two = new ArrayList<>();
        for (String dp : List.of("Legal", "Finance", "Support", "Sales", "Engineering"))
            one.add(new Object[]{"u3_cnt_" + dp.toLowerCase(Locale.ROOT), "filter_count", "How many users are in the " + dp + " department? Respond with only the count.", (Predicate<Map<String, Object>>) m -> dp.equals(m.get("department")), List.of("department")});
        for (String dp : List.of("Engineering", "Sales", "Support", "Finance")) for (String ro : List.of("Manager", "Analyst", "Director", "Engineer")) {
            two.add(new Object[]{"u3_two_" + dp.toLowerCase(Locale.ROOT) + "_" + ro.toLowerCase(Locale.ROOT), "two_condition_filter", "How many users are in department " + dp + " with role " + ro + "? Respond with only the count.",
                    (Predicate<Map<String, Object>>) m -> dp.equals(m.get("department")) && ro.equals(m.get("role")), List.of("department", "role")});
            two.add(new Object[]{"u3_inact_" + dp.toLowerCase(Locale.ROOT) + "_" + ro.toLowerCase(Locale.ROOT), "two_condition_filter", "How many inactive users (active is false) are in department " + dp + " with role " + ro + "? Respond with only the count.",
                    (Predicate<Map<String, Object>>) m -> dp.equals(m.get("department")) && ro.equals(m.get("role")) && Boolean.FALSE.equals(m.get("active")), List.of("department", "role", "active")});
        }
        Collections.shuffle(two, r);
        addCounts(q, d, one, 4, 1, 40, "id");
        addCounts(q, d, two, 4, 1, 9, "id");
        return q;
    }

    static List<Q> inventoryQuestions(List<Map<String, Object>> d, Random r) {
        List<Q> q = new ArrayList<>();
        for (int i : rows(r, d.size(), 4)) {
            Map<String, Object> m = d.get(i);
            q.add(new Q("i3_pt_" + i, "point_lookup", "Find the item with sku " + m.get("sku") + ". What is its quantity? Respond with only the number.", String.valueOf(m.get("quantity")), "number", null, List.of("sku", "quantity")));
        }
        for (int i : rows(r, d.size(), 4)) {
            Map<String, Object> m = d.get(i);
            q.add(new Q("i3_rev_" + i, "reverse_lookup", "Find the item with unit_cost " + fmtNum(m.get("unit_cost")) + ". What is its sku? Respond with only the sku.", (String) m.get("sku"), "string", null, List.of("unit_cost", "sku")));
        }
        List<Object[]> one = new ArrayList<>(), two = new ArrayList<>();
        for (String c : List.of("Audio", "Displays", "Storage", "Cables", "Hardware"))
            one.add(new Object[]{"i3_cnt_" + c.toLowerCase(Locale.ROOT), "filter_count", "How many items are in category " + c + "? Respond with only the count.", (Predicate<Map<String, Object>>) m -> c.equals(m.get("category")), List.of("category")});
        for (String c : List.of("Hardware", "Cables", "Storage", "Displays")) for (int t : List.of(50, 100, 200)) {
            two.add(new Object[]{"i3_two_" + c.toLowerCase(Locale.ROOT) + "_lt" + t, "two_condition_filter", "How many items in category " + c + " have quantity below " + t + "? Respond with only the count.",
                    (Predicate<Map<String, Object>>) m -> c.equals(m.get("category")) && ((Number) m.get("quantity")).intValue() < t, List.of("category", "quantity")});
            two.add(new Object[]{"i3_reo_" + c.toLowerCase(Locale.ROOT) + "_lt" + t, "two_condition_filter", "How many items in category " + c + " are marked for reorder and have quantity below " + t + "? Respond with only the count.",
                    (Predicate<Map<String, Object>>) m -> c.equals(m.get("category")) && Boolean.TRUE.equals(m.get("reorder")) && ((Number) m.get("quantity")).intValue() < t, List.of("category", "reorder", "quantity")});
        }
        Collections.shuffle(two, r);
        addCounts(q, d, one, 4, 1, 40, "sku");
        addCounts(q, d, two, 4, 1, 9, "sku");
        return q;
    }

    private static String fmtNum(Object v) {
        double d = ((Number) v).doubleValue();
        return d == Math.rint(d) ? String.valueOf((long) d) : String.valueOf(d);
    }

    // ------------------------------------------------------------------ nested prompt variants

    /** Column layout of a JDogo header, flattened the way the row cells are written. */
    static String rowGuide(String payload) {
        int nl = payload.indexOf('\n');
        String header = payload.substring(1, nl < 0 ? payload.length() : nl);
        List<String> cells = new ArrayList<>();
        List<String> lists = new ArrayList<>();
        int[] pos = {0};
        flatten(header, pos, cells, lists, "");
        int rowsN = 0;
        for (String line : payload.substring(nl + 1).split("\n")) if (!line.isEmpty()) rowsN++;
        StringBuilder sb = new StringBuilder("Data is a table of " + rowsN + " rows, one per line after the '@' header line. Each row's cells, in order: "
                + String.join(", ", cells) + ".");
        for (String l : lists) sb.append(' ').append(l);
        return sb.toString();
    }

    private static String readName(String h, int[] p) {
        int s = p[0];
        while (p[0] < h.length() && "{},[]?^$=".indexOf(h.charAt(p[0])) < 0) p[0]++;
        String name = h.substring(s, p[0]);
        // skip affix / constant specs
        while (p[0] < h.length() && "^$=".indexOf(h.charAt(p[0])) >= 0) {
            p[0]++;
            while (p[0] < h.length() && h.charAt(p[0]) != ',' && h.charAt(p[0]) != '}') p[0]++;
        }
        return name;
    }

    private static void flatten(String h, int[] p, List<String> cells, List<String> lists, String owner) {
        while (p[0] < h.length()) {
            String name = readName(h, p);
            if (p[0] < h.length() && h.charAt(p[0]) == '[') {
                p[0] += 2; // "[]"
                if (h.charAt(p[0]) == '?') p[0]++;
                p[0]++; // '{'
                List<String> sub = new ArrayList<>();
                flatten(h, p, sub, lists, name);
                cells.add(name);
                lists.add(name + " is a list in [ ] with one entry per ';'; each entry is " + String.join(",", sub) + ".");
            } else if (p[0] < h.length() && (h.charAt(p[0]) == '{' || h.charAt(p[0]) == '?')) {
                if (h.charAt(p[0]) == '?') p[0]++;
                p[0]++;
                flatten(h, p, cells, lists, name);
            } else {
                cells.add(name);
            }
            if (p[0] < h.length() && h.charAt(p[0]) == ',') { p[0]++; continue; }
            if (p[0] < h.length() && h.charAt(p[0]) == '}') { p[0]++; return; }
        }
    }

    /** Rows with the list column written as [name=value name=value;...] (labelled items). */
    @SuppressWarnings("unchecked")
    static String labelledItems(List<Map<String, Object>> data, String listCol) {
        List<Map<String, Object>> parent = new ArrayList<>();
        for (Map<String, Object> m : data) { Map<String, Object> c = new LinkedHashMap<>(m); c.remove(listCol); parent.add(c); }
        String base = DocCodec.encodeLegibleKeys(parent);
        String[] lines = base.split("\n");
        StringBuilder sb = new StringBuilder(lines[0]).append(',').append(listCol);
        for (int i = 0; i < data.size(); i++) {
            sb.append('\n').append(lines[i + 1]).append(",[");
            int j = 0;
            for (Map<String, Object> it : (List<Map<String, Object>>) data.get(i).get(listCol)) {
                if (j++ > 0) sb.append(';');
                int k = 0;
                for (Map.Entry<String, Object> e : it.entrySet()) {
                    if (k++ > 0) sb.append(' ');
                    sb.append(e.getKey()).append('=').append(e.getValue() instanceof Double dd && dd == Math.rint(dd) ? String.valueOf(dd.longValue()) : e.getValue());
                }
            }
            sb.append(']');
        }
        return sb.toString();
    }

    /** Parent table without the list column, then a child table: one line per list entry, keyed by the parent's first column. */
    @SuppressWarnings("unchecked")
    static String[] childTable(List<Map<String, Object>> data, String listCol) {
        String key = data.get(0).keySet().iterator().next();
        List<Map<String, Object>> parent = new ArrayList<>(), child = new ArrayList<>();
        for (Map<String, Object> m : data) {
            Map<String, Object> c = new LinkedHashMap<>(m);
            c.remove(listCol);
            parent.add(c);
            for (Map<String, Object> it : (List<Map<String, Object>>) m.get(listCol)) {
                Map<String, Object> row = new LinkedHashMap<>();
                row.put(key, m.get(key));
                row.putAll(it);
                child.add(row);
            }
        }
        String p = DocCodec.encodeLegibleKeys(parent), ch = DocCodec.encodeLegibleKeys(child);
        String instr = "Two tables follow. Table 1 has one row per order (" + parent.size() + " rows); Table 2 has one row per entry of "
                + listCol + " (" + child.size() + " rows), linked to Table 1 by " + key + ". In each table the first line (after '@') names the columns, then one row per line; "
                + "'col{a,b}': the object's fields a, b fill that many cells in the row.";
        return new String[]{instr, "Table 1:\n" + p + "\n\nTable 2 (" + listCol + "):\n" + ch};
    }

    static void addNestedVariants(Map<String, Object> prompts, List<Map<String, Object>> data, String question) {
        String keys = DocCodec.encodeLegibleKeys(data, question);
        prompts.put("JDOGO_NESTED_GUIDE", OptimizationResult.layout(rowGuide(keys), keys, question));
        String lab = labelledItems(data, "items");
        String labInstr = rowGuide(keys).replaceAll("items is a list in \\[ \\] with one entry per ';'; each entry is [^.]*\\.",
                "items is a list in [ ] with one entry per ';'; each entry lists its fields as name=value separated by spaces.");
        prompts.put("JDOGO_LABELLED_ITEMS", OptimizationResult.layout(labInstr, lab, question));
        String[] ct = childTable(data, "items");
        prompts.put("JDOGO_CHILD_TABLE", OptimizationResult.layout(ct[0], ct[1], question));
    }

    // ------------------------------------------------------------------ assembly

    // Deterministic seeded PRNG for reproducible benchmark datasets (non-security context).
    @SuppressWarnings("java:S2245")
    public static List<LiveTestItemGenerator.TestItem> generate(long seed) {
        List<LiveTestItemGenerator.TestItem> items = new ArrayList<>();
        Random r = new Random(seed);
        List<Map<String, Object>> l = ledger(new Random(seed + 1), 60), u = users(new Random(seed + 2), 60), inv = inventory(new Random(seed + 3), 60);
        addFlat(items, "ledger3", l, ledgerQuestions(l, r));
        addFlat(items, "users3", u, userQuestions(u, r));
        addFlat(items, "inventory3", inv, inventoryQuestions(inv, r));
        // v2 nested_orders: same data and questions, plus the nested variants
        List<Map<String, Object>> nested = NestedSparseTokenBenchmark.nestedOrders(
                new Random(seed == DEFAULT_SEED ? (LiveTestItemGenerator.DEFAULT_SEED + 11) : (seed + 11)), 60);
        for (LiveTestItemGenerator.TestItem t : LiveTestItemGenerator.buildItemsForNestedOrders(nested)) {
            Map<String, Object> prompts = new LinkedHashMap<>(t.prompts());
            addNestedVariants(prompts, nested, t.question());
            items.add(new LiveTestItemGenerator.TestItem(t.id(), t.datasetName(), t.questionType(), t.question(), t.expected(), t.answerType(), prompts, t.expectedIds(), t.columnsUsed()));
        }
        return items;
    }

    private static void addFlat(List<LiveTestItemGenerator.TestItem> items, String ds, List<Map<String, Object>> data, List<Q> qs) {
        for (Q q : qs) items.add(new LiveTestItemGenerator.TestItem(q.id(), ds, q.type(), q.question(), q.expected(), q.answerType(),
                LiveTestItemGenerator.encodeDatasetPrompts(data, q.question()), q.expectedIds(), q.columnsUsed()));
    }

    /** Share of a dataset's questions taken by its most common expected answer. */
    public static Map<String, Double> maxSameAnswerShare(List<LiveTestItemGenerator.TestItem> items) {
        Map<String, Map<String, Integer>> by = new LinkedHashMap<>();
        for (var t : items) by.computeIfAbsent(t.datasetName(), k -> new HashMap<>()).merge(t.expected(), 1, Integer::sum);
        Map<String, Double> out = new LinkedHashMap<>();
        by.forEach((ds, m) -> out.put(ds, Collections.max(m.values()) / (double) m.values().stream().mapToInt(Integer::intValue).sum()));
        return out;
    }

    public static void main(String[] args) throws Exception {
        String path = args.length > 0 ? args[0] : "scripts/live_test_items_v3.json";
        long seed = args.length > 1 ? Long.parseLong(args[1]) : DEFAULT_SEED;
        List<LiveTestItemGenerator.TestItem> items = generate(seed);
        boolean emitIds = Boolean.getBoolean("jdogo.emitExpectedIds");
        boolean emitCols = Boolean.getBoolean("jdogo.emitColumnsUsed");
        List<Map<String, Object>> list = new ArrayList<>();
        for (var t : items) {
            Map<String, Object> m = new LinkedHashMap<>();
            m.put("id", t.id());
            m.put("dataset_name", t.datasetName());
            m.put("question_type", t.questionType());
            m.put("question", t.question());
            m.put("expected", t.expected());
            m.put("answer_type", t.answerType());
            if (emitIds && t.expectedIds() != null) {
                m.put("expected_ids", t.expectedIds());
            }
            if (emitCols && t.columnsUsed() != null) {
                m.put("columns_used", t.columnsUsed());
            }
            m.put("prompts", t.prompts());
            list.add(m);
        }
        Map<String, Object> root = new LinkedHashMap<>();
        root.put("version", GENERATOR_VERSION);
        root.put("generator", LiveTestItemGeneratorV3.class.getName());
        root.put("seed", seed);
        root.put("items_count", items.size());
        root.put("test_cases", list);
        Files.writeString(Path.of(path), JSON.encode(root));
        System.out.println("Exported " + items.size() + " items to " + path + "; max same-answer share " + maxSameAnswerShare(items));
    }
}
