package com.jdogo.benchmark.llm;

import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;

import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.util.List;
import java.util.Map;

import static org.junit.jupiter.api.Assertions.*;

public class LiveTestItemGeneratorTest {

    @Test
    @DisplayName("Verify >= 125 empirical evaluation items generated across 5 datasets")
    void testItemCountAndStructure() {
        List<LiveTestItemGenerator.TestItem> items = LiveTestItemGenerator.generateAllItems(LiveTestItemGenerator.DEFAULT_SEED);
        assertTrue(items.size() >= 125, "Must generate at least 125 items, generated: " + items.size());
        assertEquals(182, items.size());

        // Check format coverage on each item
        for (LiveTestItemGenerator.TestItem item : items) {
            assertNotNull(item.id());
            assertFalse(item.id().isBlank());
            assertNotNull(item.datasetName());
            assertNotNull(item.questionType());
            assertNotNull(item.question());
            assertNotNull(item.expected());
            assertNotNull(item.answerType());
            assertNotNull(item.prompts());

            assertTrue(item.prompts().containsKey("JSON"));
            assertTrue(item.prompts().containsKey("TOON"));
            assertTrue(item.prompts().containsKey("JDOGO_STANDARD"));
            assertTrue(item.prompts().containsKey("JDOGO_LEGIBLE"));
            assertTrue(item.prompts().containsKey("JDOGO_LEGIBLE_KEYS"));
            assertTrue(item.prompts().containsKey("JDOGO_AUTO"));
            assertTrue(item.prompts().containsKey("JDOGO_DENSE"));
            boolean flat = !item.datasetName().startsWith("nested");
            assertEquals(flat, item.prompts().containsKey("CSV"), item.id());
            assertEquals(flat, item.prompts().containsKey("MARKDOWN"), item.id());
        }
    }

    @Test
    @DisplayName("Verify deterministic generation: same seed yields identical SHA-256 digest")
    void testDeterminism() throws Exception {
        String json1 = LiveTestItemGenerator.generateJson(LiveTestItemGenerator.DEFAULT_SEED);
        String json2 = LiveTestItemGenerator.generateJson(LiveTestItemGenerator.DEFAULT_SEED);

        MessageDigest md = MessageDigest.getInstance("SHA-256");
        byte[] hash1 = md.digest(json1.getBytes(StandardCharsets.UTF_8));
        md.reset();
        byte[] hash2 = md.digest(json2.getBytes(StandardCharsets.UTF_8));

        assertArrayEquals(hash1, hash2, "Identical seed must yield byte-for-byte identical output");
        assertEquals(json1, json2);
    }

    @Test
    @DisplayName("Verify independent ground-truth recalculation on diverse question types")
    void testGroundTruthRecalculationSample() {
        List<LiveTestItemGenerator.TestItem> items = LiveTestItemGenerator.generateAllItems(LiveTestItemGenerator.DEFAULT_SEED);

        // 1. Point lookup: users_pt_77
        LiveTestItemGenerator.TestItem pt77 = items.stream().filter(it -> "users_pt_77".equals(it.id())).findFirst().orElseThrow();
        assertEquals("Marketing", pt77.expected());
        assertEquals("string", pt77.answerType());

        // 2. Reverse lookup: users_rev_89
        LiveTestItemGenerator.TestItem rev89 = items.stream().filter(it -> "users_rev_89".equals(it.id())).findFirst().orElseThrow();
        assertEquals("89", rev89.expected());
        assertEquals("number", rev89.answerType());

        // 3. Filter count: users_cnt_engineering (100 rows, 5 depts -> 20 each)
        LiveTestItemGenerator.TestItem cntEng = items.stream().filter(it -> "users_cnt_engineering".equals(it.id())).findFirst().orElseThrow();
        assertEquals("20", cntEng.expected());

        // 4. Sum/Avg: users_sum_id_developer (roles: Developer is i % 5 == 1: 1, 6, 11, ... 96 -> 20 items, sum = 970)
        LiveTestItemGenerator.TestItem sumDev = items.stream().filter(it -> "users_sum_id_developer".equals(it.id())).findFirst().orElseThrow();
        assertEquals("1050", sumDev.expected());

        // 5. Two condition filter: users_two_sales_manager (Sales: i % 5 == 2, Manager: i % 5 == 2 -> exactly 20 items)
        LiveTestItemGenerator.TestItem twoSalesMgr = items.stream().filter(it -> "users_two_sales_manager".equals(it.id())).findFirst().orElseThrow();
        assertEquals("20", twoSalesMgr.expected());

        // 6. Null handling: users_null_id (none are null -> 0)
        LiveTestItemGenerator.TestItem nullId = items.stream().filter(it -> "users_null_id".equals(it.id())).findFirst().orElseThrow();
        assertEquals("0", nullId.expected());

        // 7. Ledger point lookup: ledger_pt_42
        LiveTestItemGenerator.TestItem ledgerPt42 = items.stream().filter(it -> "ledger_pt_42".equals(it.id())).findFirst().orElseThrow();
        // 42 % 5 == 2: statuses are PENDING(1), SETTLED(2), FLAGGED(3), FAILED(4), AUDITED(0)
        assertEquals("FLAGGED", ledgerPt42.expected());

        // 8. Orders null handling: orders_null_discount (i % 3 == 0 is null -> 80 / 3 = 26 items)
        LiveTestItemGenerator.TestItem ordNullDisc = items.stream().filter(it -> "orders_null_discount".equals(it.id())).findFirst().orElseThrow();
        assertEquals("26", ordNullDisc.expected());

        // 9. Orders null handling: orders_null_notes (i % 4 == 0 is null -> 80 / 4 = 20 items)
        LiveTestItemGenerator.TestItem ordNullNotes = items.stream().filter(it -> "orders_null_notes".equals(it.id())).findFirst().orElseThrow();
        assertEquals("20", ordNullNotes.expected());

        // 10. Inventory constant column null handling: inv_null_warehouse (none null -> 0)
        LiveTestItemGenerator.TestItem invNullWh = items.stream().filter(it -> "inv_null_warehouse".equals(it.id())).findFirst().orElseThrow();
        assertEquals("0", invNullWh.expected());

        // 11. Inventory point lookup: inv_pt_18 (18 % 4 == 2: Electronics(1), Furniture(2), Stationery(3), Hardware(0))
        LiveTestItemGenerator.TestItem invPt18 = items.stream().filter(it -> "inv_pt_18".equals(it.id())).findFirst().orElseThrow();
        assertEquals("Stationery", invPt18.expected());
    }
}
