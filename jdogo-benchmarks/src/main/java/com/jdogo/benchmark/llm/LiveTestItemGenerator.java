package com.jdogo.benchmark.llm;

import com.jdogo.ai.JDogoAI;
import com.jdogo.ai.OptimizationMode;
import com.jdogo.ai.OptimizationOptions;
import com.jdogo.ai.OptimizationPolicy;
import com.jdogo.ai.OptimizationResult;
import com.jdogo.api.FormatMode;
import com.jdogo.api.JDogoConfig;
import com.jdogo.api.JDogoMapper;
import com.jdogo.core.doc.DocCodec;
import com.jdogo.core.mapper.JDogoCoreMapper;

import java.io.File;
import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.security.MessageDigest;
import java.util.*;

/**
 * Deterministic seeded test item generator producing >= 125 empirical evaluation items
 * across 5 realistic enterprise datasets and 6 analytical question types.
 */
public class LiveTestItemGenerator {

    public static final long DEFAULT_SEED = 20261122L;
    public static final String GENERATOR_VERSION = "2.1.0";

    private static final JDogoMapper JSON_MAPPER = JDogoCoreMapper.create(JDogoConfig.builder().formatMode(FormatMode.JSON).build());
    private static final JDogoMapper TOON_MAPPER = com.jdogo.benchmark.util.ToonBenchmarkAdapter.TOON_MAPPER;

    public static final List<String> CANARY_MODELS = List.of(
            "google/gemini-2.5-flash",
            "openai/gpt-4o-mini",
            "anthropic/claude-haiku-5.5",
            "mistralai/mistral-large-4-0",
            "deepseek/deepseek-v4.1-flash"
    );

    public record TestItem(
            String id,
            String datasetName,
            String questionType,
            String question,
            String expected,
            String answerType,
            Map<String, Object> prompts,
            List<String> expectedIds,
            List<String> columnsUsed
    ) {
        public TestItem(String id, String datasetName, String questionType, String question, String expected, String answerType, Map<String, Object> prompts) {
            this(id, datasetName, questionType, question, expected, answerType, prompts, null, null);
        }

        public TestItem(String id, String datasetName, String questionType, String question, String expected, String answerType, Map<String, Object> prompts, List<String> expectedIds) {
            this(id, datasetName, questionType, question, expected, answerType, prompts, expectedIds, null);
        }
    }

    // --- Datasets ---

    public static List<Map<String, Object>> generateUsers(int n) {
        String[] depts = {"Engineering", "Sales", "Marketing", "Finance", "Legal"};
        String[] roles = {"Developer", "Manager", "Analyst", "Lead", "Director"};
        List<Map<String, Object>> rows = new ArrayList<>(n);
        for (int i = 1; i <= n; i++) {
            Map<String, Object> m = new LinkedHashMap<>();
            m.put("id", i);
            m.put("username", "user_" + i);
            m.put("email", "employee" + i + "@corp.com");
            m.put("department", depts[i % depts.length]);
            m.put("role", roles[i % roles.length]);
            m.put("active", (i % 2 == 0));
            rows.add(m);
        }
        return rows;
    }

    public static List<Map<String, Object>> generateLedger(int n) {
        String[] statuses = {"PENDING", "SETTLED", "FLAGGED", "FAILED", "AUDITED"};
        List<Map<String, Object>> rows = new ArrayList<>(n);
        for (int i = 1; i <= n; i++) {
            Map<String, Object> m = new LinkedHashMap<>();
            m.put("tx_id", "TX_" + (100000 + i));
            m.put("account_from", "ACC_" + (i % 25));
            m.put("account_to", "ACC_" + ((i + 7) % 25));
            m.put("amount", (double) (100 * i) + 0.50);
            m.put("status", statuses[i % statuses.length]);
            rows.add(m);
        }
        return rows;
    }

    public static List<Map<String, Object>> generatePeople(int n, Random rng) {
        String[] firsts = {"Alice", "Bob", "Charlie", "David", "Emma", "Frank", "Grace", "Henry", "Ivy", "Jack"};
        String[] lasts = {"Smith", "Johnson", "Williams", "Brown", "Jones", "Garcia", "Miller", "Davis", "Rodriguez", "Martinez"};
        String[] cities = {"New York", "London", "Paris", "Tokyo", "Berlin", "Sydney"};
        List<Map<String, Object>> rows = new ArrayList<>(n);
        for (int i = 1; i <= n; i++) {
            String f = firsts[(i - 1) % firsts.length];
            String l = lasts[((i - 1) / firsts.length) % lasts.length];
            Map<String, Object> m = new LinkedHashMap<>();
            m.put("id", i);
            m.put("first_name", f);
            m.put("last_name", l);
            m.put("email", (f + "." + l + (i > 10 ? String.valueOf(i) : "")).toLowerCase(Locale.ROOT) + "@acme.io");
            m.put("city", cities[i % cities.length]);
            m.put("salary", 50000 + ((i * 1370) % 70000));
            m.put("manager", (i % 7 == 0));
            rows.add(m);
        }
        return rows;
    }

    public static List<Map<String, Object>> generateOrders(int n, Random rng) {
        String[] statuses = {"SHIPPED", "DELIVERED", "RETURNED", "CANCELLED"};
        List<Map<String, Object>> rows = new ArrayList<>(n);
        for (int i = 1; i <= n; i++) {
            Map<String, Object> m = new LinkedHashMap<>();
            m.put("order_id", "550e8400-e29b-41d4-a716-44665544" + String.format(Locale.ROOT, "%04d", i));
            m.put("customer_id", "CUST_" + (10 + (i % 40)));
            m.put("amount", 25.0 + (i % 30) * 12.5);
            m.put("discount", (i % 3 == 0) ? null : (double) (5 * (i % 5)));
            String note;
            if (i % 4 == 0) note = null;
            else if (i % 4 == 1) note = "Fragile, handle \"with care\"";
            else if (i % 4 == 2) note = "Rush order, deliver before 5pm";
            else note = "Standard delivery, leave at door";
            m.put("notes", note);
            m.put("status", statuses[i % statuses.length]);
            rows.add(m);
        }
        return rows;
    }

    public static List<Map<String, Object>> generateInventory(int n, Random rng) {
        String[] cats = {"Electronics", "Furniture", "Stationery", "Hardware"};
        List<Map<String, Object>> rows = new ArrayList<>(n);
        for (int i = 1; i <= n; i++) {
            Map<String, Object> m = new LinkedHashMap<>();
            m.put("sku", "SKU-" + (1000 + i));
            m.put("warehouse", "WH-EAST"); // constant column
            m.put("category", cats[i % cats.length]);
            m.put("quantity", (i / 2) * 5 + 10); // adjacent repeated values
            m.put("reorder", (i % 3 == 0));
            m.put("unit_cost", 10.0 + (i % 10) * 2.5);
            rows.add(m);
        }
        return rows;
    }

    // --- Item Builder ---

    // Deterministic seeded PRNG for reproducible benchmark datasets (non-security context).
    @SuppressWarnings("java:S2245")
    public static List<TestItem> generateAllItems(long seed) {
        Random rng = new Random(seed);
        List<TestItem> allItems = new ArrayList<>(182);

        allItems.addAll(buildItemsForUsers(generateUsers(100), rng));
        allItems.addAll(buildItemsForLedger(generateLedger(100), rng));
        allItems.addAll(buildItemsForPeople(generatePeople(90, rng), rng));
        allItems.addAll(buildItemsForOrders(generateOrders(80, rng), rng));
        allItems.addAll(buildItemsForInventory(generateInventory(80, rng), rng));
        // Non-uniform shapes (TOON falls back to its list form here); seeds fixed so items stay stable
        allItems.addAll(buildItemsForNestedOrders(NestedSparseTokenBenchmark.nestedOrders(new Random(seed + 11), 60)));
        allItems.addAll(buildItemsForSparseEvents(NestedSparseTokenBenchmark.sparseEvents(new Random(seed + 12), 100)));

        return allItems;
    }

    static Map<String, Object> encodeDatasetPrompts(List<Map<String, Object>> dataset, String question) {
        String jsonPayload = JSON_MAPPER.encode(dataset);
        String toonPayload;
        try {
            toonPayload = TOON_MAPPER.encode(dataset);
        } catch (Exception e) {
            toonPayload = jsonPayload;
        }
        String standardPayload = DocCodec.encodeStandard(dataset);
        String legiblePayload = DocCodec.encodeLegible(dataset);
        String legibleKeysPayload = DocCodec.encodeLegibleKeys(dataset, question);

        Map<String, Object> prompts = new LinkedHashMap<>();
        prompts.put("JSON", OptimizationResult.layout("", jsonPayload, question));
        prompts.put("TOON", OptimizationResult.layout(com.jdogo.benchmark.util.ToonBenchmarkAdapter.TOON_INSTRUCTION, toonPayload, question));
        prompts.put("JDOGO_STANDARD", OptimizationResult.layout(JDogoAI.JDOGO_INSTRUCTION_CONCISE, standardPayload, question));
        prompts.put("JDOGO_LEGIBLE", OptimizationResult.layout(JDogoAI.JDOGO_INSTRUCTION_CONCISE, legiblePayload, question));
        prompts.put("JDOGO_LEGIBLE_KEYS", OptimizationResult.layout(JDogoAI.instructionFor(legibleKeysPayload), legibleKeysPayload, question));
        // Candidate: wide sparse rows as one dense table instead of "@:" hybrid rows (equal to
        // LEGIBLE_KEYS on every dataset that is not wide and sparse).
        String densePayload = DocCodec.encodeLegibleKeysDense(dataset, question);
        prompts.put("JDOGO_DENSE", OptimizationResult.layout(JDogoAI.instructionFor(densePayload), densePayload, question));
        // Instruction-free baselines models already know; only for flat lists of objects.
        String csv = BaselineFormats.csv(dataset);
        if (csv != null) prompts.put("CSV", OptimizationResult.layout("", csv, question));
        String md = BaselineFormats.markdown(dataset);
        if (md != null) prompts.put("MARKDOWN", OptimizationResult.layout("", md, question));

        Map<String, String> autoByModel = new LinkedHashMap<>();
        for (String modelId : CANARY_MODELS) {
            OptimizationResult res = JDogoAI.analyze(dataset, OptimizationOptions.builder()
                    .model(modelId)
                    .policy(OptimizationPolicy.ACCURACY_FIRST)
                    .mode(OptimizationMode.AUTO)
                    .question(question)
                    .build());
            autoByModel.put(modelId, res.formatPrompt(question));
        }
        prompts.put("JDOGO_AUTO", autoByModel);
        return prompts;
    }

    // --- Specific Dataset Items (26 items each) ---

    private static List<TestItem> buildItemsForUsers(List<Map<String, Object>> data, Random rng) {
        List<TestItem> items = new ArrayList<>(26);
        // Point lookups (5)
        int[] pointIds = {12, 35, 50, 77, 93};
        for (int id : pointIds) {
            Map<String, Object> row = data.get(id - 1);
            String q = "Find the user where id is " + id + ". What is their department? Respond with only the department name.";
            String exp = String.valueOf(row.get("department"));
            items.add(new TestItem("users_pt_" + id, "users", "point_lookup", q, exp, "string", encodeDatasetPrompts(data, q)));
        }
        // Reverse lookups (5)
        int[] revIds = {7, 24, 48, 66, 89};
        for (int id : revIds) {
            String uname = "user_" + id;
            String q = "Find the user where username is " + uname + ". What is their id? Respond with only the numeric id.";
            items.add(new TestItem("users_rev_" + id, "users", "reverse_lookup", q, String.valueOf(id), "number", encodeDatasetPrompts(data, q)));
        }
        // Filter counts (5)
        String[] depts = {"Engineering", "Sales", "Marketing", "Finance", "Legal"};
        for (String dept : depts) {
            long count = data.stream().filter(r -> dept.equals(r.get("department"))).count();
            String q = "How many users belong to the " + dept + " department? Respond with only the count.";
            items.add(new TestItem("users_cnt_" + dept.toLowerCase(Locale.ROOT), "users", "filter_count", q, String.valueOf(count), "number", encodeDatasetPrompts(data, q)));
        }
        // Sum or average (4)
        for (String role : List.of("Developer", "Manager", "Analyst", "Lead")) {
            long sumId = data.stream().filter(r -> role.equals(r.get("role"))).mapToLong(r -> ((Number) r.get("id")).longValue()).sum();
            String q = "What is the sum of ids for all users with role " + role + "? Respond with only the numeric sum.";
            items.add(new TestItem("users_sum_id_" + role.toLowerCase(Locale.ROOT), "users", "sum_or_avg", q, String.valueOf(sumId), "number", encodeDatasetPrompts(data, q)));
        }
        // Two condition filter (4)
        String[][] pairs = {{"Sales", "Manager"}, {"Engineering", "Developer"}, {"Marketing", "Analyst"}, {"Finance", "Lead"}};
        for (String[] p : pairs) {
            long count = data.stream().filter(r -> p[0].equals(r.get("department")) && p[1].equals(r.get("role"))).count();
            String q = "How many users are in department " + p[0] + " with role " + p[1] + "? Respond with only the count.";
            items.add(new TestItem("users_two_" + p[0].toLowerCase(Locale.ROOT) + "_" + p[1].toLowerCase(Locale.ROOT), "users", "two_condition_filter", q, String.valueOf(count), "number", encodeDatasetPrompts(data, q)));
        }
        // Null handling (3)
        for (String col : List.of("id", "email", "department")) {
            long noVal = data.stream().filter(r -> r.get(col) == null).count();
            String q = "How many users have no " + col + " (missing or null)? Respond with only the count.";
            items.add(new TestItem("users_null_" + col, "users", "null_handling", q, String.valueOf(noVal), "number", encodeDatasetPrompts(data, q)));
        }
        return items;
    }

    private static List<TestItem> buildItemsForLedger(List<Map<String, Object>> data, Random rng) {
        List<TestItem> items = new ArrayList<>(26);
        // Point lookups (5)
        int[] ids = {5, 23, 42, 68, 95};
        for (int i : ids) {
            String tx = "TX_" + (100000 + i);
            Map<String, Object> row = data.get(i - 1);
            String q = "Find the transaction where tx_id is " + tx + ". What is its status? Respond with only the status value.";
            String exp = String.valueOf(row.get("status"));
            items.add(new TestItem("ledger_pt_" + i, "ledger", "point_lookup", q, exp, "string", encodeDatasetPrompts(data, q)));
        }
        // Reverse lookups (5)
        int[] revIds = {11, 33, 57, 72, 88};
        for (int i : revIds) {
            Map<String, Object> row = data.get(i - 1);
            double amt = (double) row.get("amount");
            String q = "Find the transaction where amount is " + String.format(Locale.ROOT, "%.2f", amt) + ". What is its tx_id? Respond with only the tx_id.";
            String exp = String.valueOf(row.get("tx_id"));
            items.add(new TestItem("ledger_rev_" + i, "ledger", "reverse_lookup", q, exp, "string", encodeDatasetPrompts(data, q)));
        }
        // Filter counts (5)
        for (String st : List.of("PENDING", "SETTLED", "FLAGGED", "FAILED", "AUDITED")) {
            long count = data.stream().filter(r -> st.equals(r.get("status"))).count();
            String q = "How many transactions have status " + st + "? Respond with only the count.";
            items.add(new TestItem("ledger_cnt_" + st.toLowerCase(Locale.ROOT), "ledger", "filter_count", q, String.valueOf(count), "number", encodeDatasetPrompts(data, q)));
        }
        // Sum or average (4)
        for (String st : List.of("PENDING", "SETTLED", "FLAGGED", "AUDITED")) {
            double sum = data.stream().filter(r -> st.equals(r.get("status"))).mapToDouble(r -> ((Number) r.get("amount")).doubleValue()).sum();
            String q = "What is the total sum of amounts for transactions with status " + st + "? Respond with only the numeric sum.";
            String exp = String.format(Locale.ROOT, "%.2f", sum);
            items.add(new TestItem("ledger_sum_" + st.toLowerCase(Locale.ROOT), "ledger", "sum_or_avg", q, exp, "number", encodeDatasetPrompts(data, q)));
        }
        // Two condition filter (4)
        String[][] pairs = {{"ACC_1", "SETTLED"}, {"ACC_2", "FLAGGED"}, {"ACC_3", "FAILED"}, {"ACC_4", "AUDITED"}};
        for (String[] p : pairs) {
            long count = data.stream().filter(r -> p[0].equals(r.get("account_from")) && p[1].equals(r.get("status"))).count();
            String q = "How many transactions are from account " + p[0] + " with status " + p[1] + "? Respond with only the count.";
            items.add(new TestItem("ledger_two_" + p[0] + "_" + p[1].toLowerCase(Locale.ROOT), "ledger", "two_condition_filter", q, String.valueOf(count), "number", encodeDatasetPrompts(data, q)));
        }
        // Null handling (3)
        for (String col : List.of("tx_id", "status", "amount")) {
            long count = data.stream().filter(r -> r.get(col) == null).count();
            String q = "How many transactions have no " + col + " (missing or null)? Respond with only the count.";
            items.add(new TestItem("ledger_null_" + col, "ledger", "null_handling", q, String.valueOf(count), "number", encodeDatasetPrompts(data, q)));
        }
        return items;
    }

    private static List<TestItem> buildItemsForPeople(List<Map<String, Object>> data, Random rng) {
        List<TestItem> items = new ArrayList<>(26);
        // Point lookups (5)
        int[] ids = {10, 25, 45, 60, 85};
        for (int id : ids) {
            Map<String, Object> row = data.get(id - 1);
            String q = "Find the person where id is " + id + ". What is their city? Respond with only the city name.";
            String exp = String.valueOf(row.get("city"));
            items.add(new TestItem("people_pt_" + id, "people", "point_lookup", q, exp, "string", encodeDatasetPrompts(data, q)));
        }
        // Reverse lookups (5)
        int[] revIds = {8, 19, 37, 54, 73};
        for (int id : revIds) {
            Map<String, Object> row = data.get(id - 1);
            String email = String.valueOf(row.get("email"));
            String q = "Find the person where email is " + email + ". What is their id? Respond with only the numeric id.";
            items.add(new TestItem("people_rev_" + id, "people", "reverse_lookup", q, String.valueOf(id), "number", encodeDatasetPrompts(data, q)));
        }
        // Filter counts (5)
        String[] cities = {"New York", "London", "Paris", "Tokyo", "Berlin"};
        for (String c : cities) {
            long count = data.stream().filter(r -> c.equals(r.get("city"))).count();
            String q = "How many people live in " + c + "? Respond with only the count.";
            items.add(new TestItem("people_cnt_" + c.toLowerCase(Locale.ROOT).replace(" ", "_"), "people", "filter_count", q, String.valueOf(count), "number", encodeDatasetPrompts(data, q)));
        }
        // Sum or average (4)
        for (String c : List.of("London", "Paris", "Tokyo", "Berlin")) {
            double avg = data.stream().filter(r -> c.equals(r.get("city"))).mapToDouble(r -> ((Number) r.get("salary")).doubleValue()).average().orElse(0.0);
            String q = "What is the average salary of people living in " + c + "? Respond with only the numeric average.";
            String exp = String.format(Locale.ROOT, "%.2f", avg);
            items.add(new TestItem("people_avg_" + c.toLowerCase(Locale.ROOT), "people", "sum_or_avg", q, exp, "number", encodeDatasetPrompts(data, q)));
        }
        // Two condition filter (4)
        String[] testCities = {"New York", "London", "Paris", "Sydney"};
        for (String c : testCities) {
            long count = data.stream().filter(r -> c.equals(r.get("city")) && Boolean.TRUE.equals(r.get("manager"))).count();
            String q = "How many people in " + c + " are managers? Respond with only the count.";
            items.add(new TestItem("people_two_" + c.toLowerCase(Locale.ROOT).replace(" ", "_") + "_mgr", "people", "two_condition_filter", q, String.valueOf(count), "number", encodeDatasetPrompts(data, q)));
        }
        // Null handling (3)
        for (String col : List.of("email", "salary", "city")) {
            long count = data.stream().filter(r -> r.get(col) == null).count();
            String q = "How many people have no " + col + " (missing or null)? Respond with only the count.";
            items.add(new TestItem("people_null_" + col, "people", "null_handling", q, String.valueOf(count), "number", encodeDatasetPrompts(data, q)));
        }
        return items;
    }

    private static List<TestItem> buildItemsForOrders(List<Map<String, Object>> data, Random rng) {
        List<TestItem> items = new ArrayList<>(26);
        // Point lookups (5)
        int[] ids = {6, 21, 38, 55, 74};
        for (int i : ids) {
            Map<String, Object> row = data.get(i - 1);
            String oid = String.valueOf(row.get("order_id"));
            String q = "Find the order where order_id is " + oid + ". What is its status? Respond with only the status value.";
            String exp = String.valueOf(row.get("status"));
            items.add(new TestItem("orders_pt_" + i, "orders", "point_lookup", q, exp, "string", encodeDatasetPrompts(data, q)));
        }
        // Reverse lookups (5)
        int[] revIds = {14, 29, 43, 62, 79};
        for (int i : revIds) {
            Map<String, Object> row = data.get(i - 1);
            String cid = String.valueOf(row.get("customer_id"));
            String oid = String.valueOf(row.get("order_id"));
            String q = "Find the order for customer " + cid + " where order_id ends with '" + String.format(Locale.ROOT, "%04d", i) + "'. What is its status? Respond with only the status.";
            String exp = String.valueOf(row.get("status"));
            items.add(new TestItem("orders_rev_" + i, "orders", "reverse_lookup", q, exp, "string", encodeDatasetPrompts(data, q)));
        }
        // Filter counts (5)
        for (String st : List.of("SHIPPED", "DELIVERED", "RETURNED", "CANCELLED")) {
            long count = data.stream().filter(r -> st.equals(r.get("status"))).count();
            String q = "How many orders have status " + st + "? Respond with only the count.";
            items.add(new TestItem("orders_cnt_" + st.toLowerCase(Locale.ROOT), "orders", "filter_count", q, String.valueOf(count), "number", encodeDatasetPrompts(data, q)));
        }
        long cust10Count = data.stream().filter(r -> "CUST_10".equals(r.get("customer_id"))).count();
        String qCust = "How many orders were placed by customer CUST_10? Respond with only the count.";
        items.add(new TestItem("orders_cnt_cust10", "orders", "filter_count", qCust, String.valueOf(cust10Count), "number", encodeDatasetPrompts(data, qCust)));

        // Sum or average (4)
        for (String st : List.of("SHIPPED", "DELIVERED", "RETURNED", "CANCELLED")) {
            double sum = data.stream().filter(r -> st.equals(r.get("status"))).mapToDouble(r -> ((Number) r.get("amount")).doubleValue()).sum();
            String q = "What is the total sum of amounts for orders with status " + st + "? Respond with only the numeric sum.";
            String exp = String.format(Locale.ROOT, "%.2f", sum);
            items.add(new TestItem("orders_sum_" + st.toLowerCase(Locale.ROOT), "orders", "sum_or_avg", q, exp, "number", encodeDatasetPrompts(data, q)));
        }
        // Two condition filter (4)
        String[][] pairs = {{"SHIPPED", "Fragile, handle \"with care\""}, {"DELIVERED", "Rush order, deliver before 5pm"},
                {"CANCELLED", "Standard delivery, leave at door"}, {"RETURNED", "Fragile, handle \"with care\""}};
        for (int k = 0; k < pairs.length; k++) {
            String st = pairs[k][0], note = pairs[k][1];
            long count = data.stream().filter(r -> st.equals(r.get("status")) && note.equals(r.get("notes"))).count();
            String q = "How many orders have status " + st + " and notes matching '" + note + "'? Respond with only the count.";
            items.add(new TestItem("orders_two_" + k, "orders", "two_condition_filter", q, String.valueOf(count), "number", encodeDatasetPrompts(data, q)));
        }
        // Null handling (3)
        long noDiscount = data.stream().filter(r -> r.get("discount") == null).count();
        String qNoDisc = "How many orders have no discount (missing or null discount)? Respond with only the count.";
        items.add(new TestItem("orders_null_discount", "orders", "null_handling", qNoDisc, String.valueOf(noDiscount), "number", encodeDatasetPrompts(data, qNoDisc)));

        long noNotes = data.stream().filter(r -> r.get("notes") == null).count();
        String qNoNotes = "How many orders have no notes (missing or null notes)? Respond with only the count.";
        items.add(new TestItem("orders_null_notes", "orders", "null_handling", qNoNotes, String.valueOf(noNotes), "number", encodeDatasetPrompts(data, qNoNotes)));

        long hasNotes = data.stream().filter(r -> r.get("notes") != null).count();
        String qHasNotes = "How many orders have non-null notes? Respond with only the count.";
        items.add(new TestItem("orders_not_null_notes", "orders", "null_handling", qHasNotes, String.valueOf(hasNotes), "number", encodeDatasetPrompts(data, qHasNotes)));

        return items;
    }

    private static List<TestItem> buildItemsForInventory(List<Map<String, Object>> data, Random rng) {
        List<TestItem> items = new ArrayList<>(26);
        // Point lookups (5)
        int[] ids = {3, 18, 39, 56, 75};
        for (int i : ids) {
            String sku = "SKU-" + (1000 + i);
            Map<String, Object> row = data.get(i - 1);
            String q = "Find the item where sku is " + sku + ". What is its category? Respond with only the category name.";
            String exp = String.valueOf(row.get("category"));
            items.add(new TestItem("inv_pt_" + i, "inventory", "point_lookup", q, exp, "string", encodeDatasetPrompts(data, q)));
        }
        // Reverse lookups (5)
        int[] revIds = {9, 27, 44, 63, 78};
        for (int i : revIds) {
            Map<String, Object> row = data.get(i - 1);
            String sku = String.valueOf(row.get("sku"));
            int qty = ((Number) row.get("quantity")).intValue();
            String q = "Find the item where sku is " + sku + ". What is its quantity? Respond with only the numeric quantity.";
            items.add(new TestItem("inv_rev_" + i, "inventory", "reverse_lookup", q, String.valueOf(qty), "number", encodeDatasetPrompts(data, q)));
        }
        // Filter counts (5)
        for (String cat : List.of("Electronics", "Furniture", "Stationery", "Hardware")) {
            long count = data.stream().filter(r -> cat.equals(r.get("category"))).count();
            String q = "How many inventory items are in category " + cat + "? Respond with only the count.";
            items.add(new TestItem("inv_cnt_" + cat.toLowerCase(Locale.ROOT), "inventory", "filter_count", q, String.valueOf(count), "number", encodeDatasetPrompts(data, q)));
        }
        long reorderCount = data.stream().filter(r -> Boolean.TRUE.equals(r.get("reorder"))).count();
        String qReorder = "How many inventory items are marked for reorder? Respond with only the count.";
        items.add(new TestItem("inv_cnt_reorder", "inventory", "filter_count", qReorder, String.valueOf(reorderCount), "number", encodeDatasetPrompts(data, qReorder)));

        // Sum or average (4)
        for (String cat : List.of("Electronics", "Furniture", "Stationery", "Hardware")) {
            long sumQty = data.stream().filter(r -> cat.equals(r.get("category"))).mapToLong(r -> ((Number) r.get("quantity")).longValue()).sum();
            String q = "What is the total quantity of items in category " + cat + "? Respond with only the numeric sum.";
            items.add(new TestItem("inv_sum_qty_" + cat.toLowerCase(Locale.ROOT), "inventory", "sum_or_avg", q, String.valueOf(sumQty), "number", encodeDatasetPrompts(data, q)));
        }
        // Two condition filter (4)
        String[] cats = {"Electronics", "Furniture", "Stationery", "Hardware"};
        for (String cat : cats) {
            long count = data.stream().filter(r -> cat.equals(r.get("category")) && Boolean.TRUE.equals(r.get("reorder"))).count();
            String q = "How many items in category " + cat + " have reorder set to true? Respond with only the count.";
            items.add(new TestItem("inv_two_" + cat.toLowerCase(Locale.ROOT), "inventory", "two_condition_filter", q, String.valueOf(count), "number", encodeDatasetPrompts(data, q)));
        }
        // Null handling (3)
        for (String col : List.of("warehouse", "sku", "category")) {
            long count = data.stream().filter(r -> r.get(col) == null).count();
            String q = "How many items have no " + col + " (missing or null)? Respond with only the count.";
            items.add(new TestItem("inv_null_" + col, "inventory", "null_handling", q, String.valueOf(count), "number", encodeDatasetPrompts(data, q)));
        }
        return items;
    }

    @SuppressWarnings("unchecked")
    static List<TestItem> buildItemsForNestedOrders(List<Map<String, Object>> data) {
        List<TestItem> items = new ArrayList<>(26);
        java.util.function.Function<Map<String, Object>, Map<String, Object>> cust = r -> (Map<String, Object>) r.get("customer");
        java.util.function.Function<Map<String, Object>, String> city = r -> String.valueOf(((Map<String, Object>) cust.apply(r).get("address")).get("city"));
        java.util.function.Function<Map<String, Object>, List<Map<String, Object>>> lines = r -> (List<Map<String, Object>>) r.get("items");
        String d = "nested_orders";
        for (int i : new int[]{4, 17, 29, 41, 58}) {
            Map<String, Object> r = data.get(i - 1);
            String q = "Find the order where order_id is " + r.get("order_id") + ". In which city is its customer's address? Respond with only the city name.";
            items.add(new TestItem("nest_pt_" + i, d, "point_lookup", q, city.apply(r), "string", encodeDatasetPrompts(data, q), null, List.of("order_id", "customer.address.city")));
        }
        // reverse lookup: customer names that occur exactly once
        Map<String, Long> nameCount = new HashMap<>();
        for (Map<String, Object> r : data) nameCount.merge(String.valueOf(cust.apply(r).get("name")), 1L, Long::sum);
        int added = 0;
        for (Map<String, Object> r : data) {
            String name = String.valueOf(cust.apply(r).get("name"));
            if (nameCount.get(name) != 1 || added >= 5 || (data.indexOf(r) % 7) != 3) continue;
            String q = "Which order belongs to the customer named " + name + "? Respond with only the order_id.";
            items.add(new TestItem("nest_rev_" + (data.indexOf(r) + 1), d, "reverse_lookup", q, String.valueOf(r.get("order_id")), "string", encodeDatasetPrompts(data, q), null, List.of("customer.name", "order_id")));
            added++;
        }
        for (String st : List.of("SHIPPED", "DELIVERED", "PENDING", "CANCELLED")) {
            List<String> ids = data.stream().filter(r -> st.equals(r.get("status"))).map(r -> String.valueOf(r.get("order_id"))).toList();
            String q = "How many orders have status " + st + "? Respond with only the count.";
            items.add(new TestItem("nest_cnt_" + st.toLowerCase(Locale.ROOT), d, "filter_count", q, String.valueOf(ids.size()), "number", encodeDatasetPrompts(data, q), ids, List.of("status")));
        }
        List<String> multiIds = data.stream().filter(r -> lines.apply(r).size() >= 3).map(r -> String.valueOf(r.get("order_id"))).toList();
        String qMulti = "How many orders have 3 or more line items? Respond with only the count.";
        items.add(new TestItem("nest_cnt_3plus_items", d, "filter_count", qMulti, String.valueOf(multiIds.size()), "number", encodeDatasetPrompts(data, qMulti), multiIds, List.of("items")));
        for (String sku : List.of("SKU-1005", "SKU-1012", "SKU-1020", "SKU-1033")) {
            long qty = 0;
            for (Map<String, Object> r : data) for (Map<String, Object> li : lines.apply(r)) if (sku.equals(li.get("sku"))) qty += ((Number) li.get("qty")).longValue();
            String q = "What is the total qty of line items with sku " + sku + " across all orders? Respond with only the numeric sum.";
            items.add(new TestItem("nest_sum_" + sku.toLowerCase(Locale.ROOT).replace("-", ""), d, "sum_or_avg", q, String.valueOf(qty), "number", encodeDatasetPrompts(data, q), null, List.of("items.sku", "items.qty")));
        }
        String[][] pairs = {{"DELIVERED", "Berlin"}, {"SHIPPED", "Tokyo"}, {"PENDING", "Paris"}, {"CANCELLED", "London"}};
        for (String[] pr : pairs) {
            List<String> ids = data.stream().filter(r -> pr[0].equals(r.get("status")) && pr[1].equals(city.apply(r))).map(r -> String.valueOf(r.get("order_id"))).toList();
            String q = "How many orders with status " + pr[0] + " have a customer address in " + pr[1] + "? Respond with only the count.";
            items.add(new TestItem("nest_two_" + pr[0].toLowerCase(Locale.ROOT) + "_" + pr[1].toLowerCase(Locale.ROOT), d, "two_condition_filter", q, String.valueOf(ids.size()), "number", encodeDatasetPrompts(data, q), ids, List.of("status", "customer.address.city")));
        }
        for (String[] col : new String[][]{{"customer name", "name"}, {"zip code", "zip"}, {"status", "status"}}) {
            List<String> ids = data.stream().filter(r -> {
                Map<String, Object> cu = cust.apply(r);
                Object v = switch (col[1]) {
                    case "name" -> cu.get("name");
                    case "zip" -> ((Map<String, Object>) cu.get("address")).get("zip");
                    default -> r.get("status");
                };
                return v == null;
            }).map(r -> String.valueOf(r.get("order_id"))).toList();
            String q = "How many orders have no " + col[0] + " (missing or null)? Respond with only the count.";
            List<String> cUsed = switch (col[1]) {
                case "name" -> List.of("customer.name");
                case "zip" -> List.of("customer.address.zip");
                default -> List.of("status");
            };
            items.add(new TestItem("nest_null_" + col[1], d, "null_handling", q, String.valueOf(ids.size()), "number", encodeDatasetPrompts(data, q), ids, cUsed));
        }
        return items;
    }

    private static List<TestItem> buildItemsForSparseEvents(List<Map<String, Object>> data) {
        List<TestItem> items = new ArrayList<>(26);
        String d = "sparse_events";
        for (int i : new int[]{6, 23, 47, 71, 94}) {
            Map<String, Object> r = data.get(i - 1);
            String q = "Find the event where event_id is " + r.get("event_id") + ". What is its type? Respond with only the type.";
            items.add(new TestItem("sparse_pt_" + i, d, "point_lookup", q, String.valueOf(r.get("type")), "string", encodeDatasetPrompts(data, q)));
        }
        // reverse lookup by a latency_ms value that occurs exactly once
        Map<Object, Long> latCount = new HashMap<>();
        for (Map<String, Object> r : data) if (r.containsKey("latency_ms")) latCount.merge(r.get("latency_ms"), 1L, Long::sum);
        int added = 0;
        for (Map<String, Object> r : data) {
            if (!r.containsKey("latency_ms") || latCount.get(r.get("latency_ms")) != 1 || added >= 5) continue;
            String q = "Which event has latency_ms " + r.get("latency_ms") + "? Respond with only the event_id.";
            items.add(new TestItem("sparse_rev_" + r.get("event_id"), d, "reverse_lookup", q, String.valueOf(r.get("event_id")), "string", encodeDatasetPrompts(data, q)));
            added++;
        }
        for (String t : List.of("click", "view", "error", "purchase", "signup")) {
            long c = data.stream().filter(r -> t.equals(r.get("type"))).count();
            String q = "How many events have type " + t + "? Respond with only the count.";
            items.add(new TestItem("sparse_cnt_" + t, d, "filter_count", q, String.valueOf(c), "number", encodeDatasetPrompts(data, q)));
        }
        for (String t : List.of("view", "click", "purchase", "error")) {
            long sum = data.stream().filter(r -> t.equals(r.get("type")) && r.get("duration_ms") != null)
                    .mapToLong(r -> ((Number) r.get("duration_ms")).longValue()).sum();
            String q = "What is the total duration_ms of events with type " + t + "? Ignore events without duration_ms. Respond with only the numeric sum.";
            items.add(new TestItem("sparse_sum_" + t, d, "sum_or_avg", q, String.valueOf(sum), "number", encodeDatasetPrompts(data, q)));
        }
        String[][] pairs = {{"view", "JP"}, {"click", "US"}, {"error", "DE"}, {"purchase", "BR"}};
        for (String[] pr : pairs) {
            long c = data.stream().filter(r -> pr[0].equals(r.get("type")) && pr[1].equals(r.get("country"))).count();
            String q = "How many events of type " + pr[0] + " have country " + pr[1] + "? Respond with only the count.";
            items.add(new TestItem("sparse_two_" + pr[0] + "_" + pr[1].toLowerCase(Locale.ROOT), d, "two_condition_filter", q, String.valueOf(c), "number", encodeDatasetPrompts(data, q)));
        }
        for (String col : List.of("user_id", "device", "country")) {
            long c = data.stream().filter(r -> r.get(col) == null).count();
            String q = "How many events have no " + col + " (missing or null)? Respond with only the count.";
            items.add(new TestItem("sparse_null_" + col, d, "null_handling", q, String.valueOf(c), "number", encodeDatasetPrompts(data, q)));
        }
        return items;
    }

    public static String generateJson(long seed) {
        List<TestItem> items = generateAllItems(seed);
        Map<String, Object> root = new LinkedHashMap<>();
        root.put("version", GENERATOR_VERSION);
        root.put("generator", LiveTestItemGenerator.class.getName());
        root.put("seed", seed);
        root.put("items_count", items.size());

        List<Map<String, Object>> list = new ArrayList<>(items.size());
        for (TestItem item : items) {
            Map<String, Object> m = new LinkedHashMap<>();
            m.put("id", item.id());
            m.put("dataset_name", item.datasetName());
            m.put("question_type", item.questionType());
            m.put("question", item.question());
            m.put("expected", item.expected());
            m.put("answer_type", item.answerType());
            m.put("prompts", item.prompts());
            list.add(m);
        }
        root.put("test_cases", list);
        return JSON_MAPPER.encode(root);
    }

    public static void exportToFile(String targetPath, long seed) throws IOException {
        String json = generateJson(seed);
        File outFile = new File(targetPath);
        if (outFile.getParentFile() != null) {
            outFile.getParentFile().mkdirs();
        }
        Files.writeString(Path.of(targetPath), json);
        System.out.println("Exported " + generateAllItems(seed).size() + " items to " + targetPath + " (seed=" + seed + ")");
    }

    public static void main(String[] args) throws Exception {
        String path = (args.length > 0) ? args[0] : "scripts/live_test_items.json";
        long seed = (args.length > 1) ? Long.parseLong(args[1]) : DEFAULT_SEED;
        exportToFile(path, seed);
    }
}
