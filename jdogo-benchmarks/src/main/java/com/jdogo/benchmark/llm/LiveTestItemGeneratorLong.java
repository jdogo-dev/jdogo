package com.jdogo.benchmark.llm;

import com.jdogo.ai.JDogoAI;
import com.jdogo.ai.OptimizationMode;
import com.jdogo.ai.OptimizationOptions;
import com.jdogo.ai.OptimizationPolicy;
import com.jdogo.ai.OptimizationResult;
import com.jdogo.api.FormatMode;
import com.jdogo.api.JDogoConfig;
import com.jdogo.api.JDogoMapper;
import com.jdogo.core.mapper.JDogoCoreMapper;

import java.io.File;
import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.*;

/**
 * Deterministic generator for scale benchmark items (e.g., 500 and 2,000 rows).
 * Fixes username space exhaustion for large N and validates ID uniqueness.
 */
public final class LiveTestItemGeneratorLong {

    public static final String GENERATOR_VERSION = "scale-1.0.0";
    public static final long DEFAULT_SEED = 20261126L;
    public static final List<Integer> DEFAULT_SIZES = List.of(500, 2000);

    private static final JDogoMapper JSON_MAPPER = JDogoCoreMapper.create(JDogoConfig.builder().formatMode(FormatMode.JSON).build());

    private LiveTestItemGeneratorLong() {}

    // ------------------------------------------------------------------ Datasets

    public static List<Map<String, Object>> generateLedger(Random r, int n) {
        String[] st = {"SETTLED", "PENDING", "FLAGGED", "FAILED", "REVERSED"};
        int[] w = {9, 5, 3, 2, 1};
        Set<Integer> used = new HashSet<>();
        List<Map<String, Object>> out = new ArrayList<>(n);
        for (int i = 0; i < n; i++) {
            int tx;
            do { tx = 100000 + r.nextInt(900000); } while (!used.add(tx));
            Map<String, Object> m = new LinkedHashMap<>();
            m.put("tx_id", "TX_" + tx);
            m.put("account_from", "ACC_" + r.nextInt(12));
            m.put("account_to", "ACC_" + r.nextInt(12));
            m.put("amount", (r.nextInt(500000) + 100) / 100.0);
            m.put("status", LiveTestItemGeneratorV3.pick(r, st, w));
            out.add(m);
        }
        if (out.stream().map(m -> m.get("tx_id")).distinct().count() != n) {
            throw new IllegalStateException("Duplicate tx_id generated");
        }
        return out;
    }

    public static List<Map<String, Object>> generateUsers(Random r, int n) {
        String[] first = {"ana", "bo", "chen", "dina", "emre", "femi", "gita", "hugo", "ines", "jon", "kemal", "lea", "milo", "nora", "omar", "pia"};
        String[] dept = {"Engineering", "Sales", "Support", "Finance", "Legal"};
        int[] dw = {8, 5, 4, 2, 1};
        String[] role = {"Engineer", "Manager", "Analyst", "Director"};
        int[] rw = {6, 3, 3, 1};
        List<Map<String, Object>> out = new ArrayList<>(n);
        Set<String> names = new HashSet<>();
        for (int i = 1; i <= n; i++) {
            String u;
            // 3-digit suffix (10 to 999) giving 16 * 990 = 15,840 possible unique usernames
            do {
                u = first[r.nextInt(first.length)] + "_" + (10 + r.nextInt(990));
            } while (!names.add(u));

            Map<String, Object> m = new LinkedHashMap<>();
            m.put("id", 1000 + i * 7 + r.nextInt(7));
            m.put("username", u);
            m.put("email", u.replace("_", ".") + "@corp.example");
            m.put("department", LiveTestItemGeneratorV3.pick(r, dept, dw));
            m.put("role", LiveTestItemGeneratorV3.pick(r, role, rw));
            m.put("active", r.nextInt(4) != 0);
            out.add(m);
        }
        if (out.stream().map(m -> m.get("id")).distinct().count() != n) {
            throw new IllegalStateException("Duplicate user id generated");
        }
        if (out.stream().map(m -> m.get("username")).distinct().count() != n) {
            throw new IllegalStateException("Duplicate username generated");
        }
        return out;
    }

    public static List<Map<String, Object>> generateInventory(Random r, int n) {
        String[] cat = {"Hardware", "Cables", "Storage", "Displays", "Audio"};
        int[] cw = {7, 6, 4, 2, 1};
        Set<Integer> used = new HashSet<>();
        List<Map<String, Object>> out = new ArrayList<>(n);
        for (int i = 0; i < n; i++) {
            int sku;
            do { sku = 2000 + r.nextInt(8000); } while (!used.add(sku));
            Map<String, Object> m = new LinkedHashMap<>();
            m.put("sku", "SKU-" + sku);
            m.put("warehouse", "WH-NORTH");
            m.put("category", LiveTestItemGeneratorV3.pick(r, cat, cw));
            m.put("quantity", r.nextInt(400));
            m.put("unit_cost", (r.nextInt(30000) + 99) / 100.0);
            m.put("reorder", r.nextInt(3) == 0);
            out.add(m);
        }
        if (out.stream().map(m -> m.get("sku")).distinct().count() != n) {
            throw new IllegalStateException("Duplicate sku generated");
        }
        return out;
    }

    private static String fmtNum(Object v) {
        double d = ((Number) v).doubleValue();
        return d == Math.rint(d) ? String.valueOf((long) d) : String.valueOf(d);
    }

    // ------------------------------------------------------------------ Prompts

    public static Map<String, Object> encodePrompts(List<Map<String, Object>> dataset, String question) {
        String jsonPayload = JSON_MAPPER.encode(dataset);
        Map<String, Object> prompts = new LinkedHashMap<>();
        prompts.put("JSON", OptimizationResult.layout("", jsonPayload, question));

        // In-repo TOON placeholder; replaced with reference @toon-format/toon@4.4.0 via toon_reference_prompts.mjs
        try {
            JDogoMapper toonMapper = JDogoCoreMapper.create(JDogoConfig.builder().formatMode(FormatMode.TOON).build());
            prompts.put("TOON", OptimizationResult.layout(JDogoAI.TOON_INSTRUCTION, toonMapper.encode(dataset), question));
        } catch (Exception e) {
            prompts.put("TOON", OptimizationResult.layout(JDogoAI.TOON_INSTRUCTION, jsonPayload, question));
        }

        String csv = BaselineFormats.csv(dataset);
        if (csv != null) {
            prompts.put("CSV", OptimizationResult.layout("", csv, question));
        }

        Map<String, String> autoByModel = new LinkedHashMap<>();
        for (String modelId : LiveTestItemGenerator.CANARY_MODELS) {
            OptimizationResult res = JDogoAI.optimize(dataset, OptimizationOptions.builder()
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

    // ------------------------------------------------------------------ Scale Questions

    public static List<Map<String, Object>> generateItems(long seed, List<Integer> sizes) {
        List<Map<String, Object>> cases = new ArrayList<>();

        for (int size : sizes) {
            // Ledger
            List<Map<String, Object>> ledger = generateLedger(new Random(seed + 1 + size), size);
            // Users
            List<Map<String, Object>> users = generateUsers(new Random(seed + 2 + size), size);
            // Inventory (retry if max unit_cost for Audio is tied)
            List<Map<String, Object>> inventory;
            int attempt = 0;
            while (true) {
                inventory = generateInventory(new Random(seed + 3 + size + (attempt * 1000L)), size);
                double maxAudio = -1.0;
                int maxAudioCount = 0;
                for (Map<String, Object> m : inventory) {
                    if ("Audio".equals(m.get("category"))) {
                        double cost = ((Number) m.get("unit_cost")).doubleValue();
                        if (cost > maxAudio) {
                            maxAudio = cost;
                            maxAudioCount = 1;
                        } else if (Math.abs(cost - maxAudio) < 1e-9) {
                            maxAudioCount++;
                        }
                    }
                }
                if (maxAudioCount == 1) break;
                attempt++;
            }

            // Q1: ledger point lookup at 10% depth
            int idx10 = (int) Math.round(0.10 * (size - 1));
            Map<String, Object> row10 = ledger.get(idx10);
            String q1 = "What is the amount of transaction " + row10.get("tx_id") + "? Respond with only the number.";
            cases.add(buildItem("scale_" + size + "_l_pt_10", "ledger", "point_lookup", q1, fmtNum(row10.get("amount")), "number", size, 0.10, null, encodePrompts(ledger, q1)));

            // Q2: ledger point lookup at 50% depth
            int idx50 = (int) Math.round(0.50 * (size - 1));
            Map<String, Object> row50 = ledger.get(idx50);
            String q2 = "What is the amount of transaction " + row50.get("tx_id") + "? Respond with only the number.";
            cases.add(buildItem("scale_" + size + "_l_pt_50", "ledger", "point_lookup", q2, fmtNum(row50.get("amount")), "number", size, 0.50, null, encodePrompts(ledger, q2)));

            // Q3: ledger point lookup at 90% depth
            int idx90 = (int) Math.round(0.90 * (size - 1));
            Map<String, Object> row90 = ledger.get(idx90);
            String q3 = "What is the amount of transaction " + row90.get("tx_id") + "? Respond with only the number.";
            cases.add(buildItem("scale_" + size + "_l_pt_90", "ledger", "point_lookup", q3, fmtNum(row90.get("amount")), "number", size, 0.90, null, encodePrompts(ledger, q3)));

            // Q4: ledger filter count (status REVERSED)
            List<String> revIds = ledger.stream().filter(m -> "REVERSED".equals(m.get("status"))).map(m -> String.valueOf(m.get("tx_id"))).toList();
            String q4 = "How many transactions have status REVERSED? Respond with only the count.";
            cases.add(buildItem("scale_" + size + "_l_cnt_rev", "ledger", "filter_count", q4, String.valueOf(revIds.size()), "number", size, null, revIds, encodePrompts(ledger, q4)));

            // Q5: users reverse lookup at 50% depth
            int uIdx50 = (int) Math.round(0.50 * (size - 1));
            Map<String, Object> uRow50 = users.get(uIdx50);
            String q5 = "What is the username of the user with id " + uRow50.get("id") + "? Respond with only the username.";
            cases.add(buildItem("scale_" + size + "_u_rev_50", "users", "reverse_lookup", q5, (String) uRow50.get("username"), "string", size, 0.50, null, encodePrompts(users, q5)));

            // Q6: users filter count (Legal)
            List<String> legalIds = users.stream().filter(m -> "Legal".equals(m.get("department"))).map(m -> String.valueOf(m.get("id"))).toList();
            String q6 = "How many users are in department Legal? Respond with only the count.";
            cases.add(buildItem("scale_" + size + "_u_cnt_legal", "users", "filter_count", q6, String.valueOf(legalIds.size()), "number", size, null, legalIds, encodePrompts(users, q6)));

            // Q7: users two-condition count (Finance + Director)
            List<String> finDirIds = users.stream().filter(m -> "Finance".equals(m.get("department")) && "Director".equals(m.get("role"))).map(m -> String.valueOf(m.get("id"))).toList();
            String q7 = "How many users in department Finance have role Director? Respond with only the count.";
            cases.add(buildItem("scale_" + size + "_u_two_findir", "users", "two_condition_filter", q7, String.valueOf(finDirIds.size()), "number", size, null, finDirIds, encodePrompts(users, q7)));

            // Q8: inventory point lookup at 90% depth
            int invIdx90 = (int) Math.round(0.90 * (size - 1));
            Map<String, Object> invRow90 = inventory.get(invIdx90);
            String q8 = "What is the unit_cost of " + invRow90.get("sku") + "? Respond with only the number.";
            cases.add(buildItem("scale_" + size + "_i_pt_90", "inventory", "point_lookup", q8, fmtNum(invRow90.get("unit_cost")), "number", size, 0.90, null, encodePrompts(inventory, q8)));

            // Q9: inventory two-condition count (Audio + reorder)
            List<String> audioReoSkus = inventory.stream().filter(m -> "Audio".equals(m.get("category")) && Boolean.TRUE.equals(m.get("reorder"))).map(m -> String.valueOf(m.get("sku"))).toList();
            String q9 = "How many items in category Audio are marked for reorder? Respond with only the count.";
            cases.add(buildItem("scale_" + size + "_i_two_audioreo", "inventory", "two_condition_filter", q9, String.valueOf(audioReoSkus.size()), "number", size, null, audioReoSkus, encodePrompts(inventory, q9)));

            // Q10: inventory max (highest unit_cost in Audio)
            double maxCost = -1.0;
            for (Map<String, Object> m : inventory) {
                if ("Audio".equals(m.get("category"))) {
                    maxCost = Math.max(maxCost, ((Number) m.get("unit_cost")).doubleValue());
                }
            }
            String q10 = "What is the highest unit_cost among items in category Audio? Respond with only the number.";
            cases.add(buildItem("scale_" + size + "_i_max_cost", "inventory", "max", q10, fmtNum(maxCost), "number", size, null, null, encodePrompts(inventory, q10)));
        }

        return cases;
    }

    private static Map<String, Object> buildItem(
            String id,
            String datasetName,
            String questionType,
            String question,
            String expected,
            String answerType,
            int rows,
            Double depth,
            List<String> expectedIds,
            Map<String, Object> prompts
    ) {
        Map<String, Object> m = new LinkedHashMap<>();
        m.put("id", id);
        m.put("dataset_name", datasetName);
        m.put("question_type", questionType);
        m.put("question", question);
        m.put("expected", expected);
        m.put("answer_type", answerType);
        m.put("rows", rows);
        if (depth != null) {
            m.put("depth", depth);
        }
        if (expectedIds != null) {
            m.put("expected_ids", expectedIds);
        }
        m.put("prompts", prompts);
        return m;
    }

    public static void main(String[] args) throws Exception {
        String path = (args.length > 0) ? args[0] : "review/scale/items_scale.json";
        long seed = (args.length > 1) ? Long.parseLong(args[1]) : DEFAULT_SEED;
        List<Integer> sizes = DEFAULT_SIZES;
        if (args.length > 2) {
            sizes = Arrays.stream(args[2].split(",")).map(String::trim).map(Integer::parseInt).toList();
        }

        List<Map<String, Object>> cases = generateItems(seed, sizes);

        Map<String, Object> root = new LinkedHashMap<>();
        root.put("version", GENERATOR_VERSION);
        root.put("generator", LiveTestItemGeneratorLong.class.getName());
        root.put("seed", seed);
        root.put("sizes", sizes);
        root.put("items_count", cases.size());
        root.put("test_cases", cases);

        File f = new File(path);
        if (f.getParentFile() != null) {
            f.getParentFile().mkdirs();
        }
        Files.writeString(Path.of(path), JSON_MAPPER.encode(root));
        System.out.println("Exported " + cases.size() + " scale items across sizes " + sizes + " to " + path + " (seed=" + seed + ")");
    }
}
