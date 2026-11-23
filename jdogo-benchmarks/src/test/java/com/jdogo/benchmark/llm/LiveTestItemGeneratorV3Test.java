package com.jdogo.benchmark.llm;

import org.junit.jupiter.api.Test;

import java.util.List;
import java.util.Map;

import static org.junit.jupiter.api.Assertions.*;

class LiveTestItemGeneratorV3Test {

    @Test
    void answersCannotBeGuessed() {
        List<LiveTestItemGenerator.TestItem> items = LiveTestItemGeneratorV3.generate(LiveTestItemGeneratorV3.DEFAULT_SEED);
        assertEquals(74, items.size());
        Map<String, Double> share = LiveTestItemGeneratorV3.maxSameAnswerShare(items);
        share.forEach((ds, s) -> assertTrue(s <= LiveTestItemGeneratorV3.MAX_SAME_ANSWER_SHARE, ds + ": one answer covers " + s));
        for (var t : items) {
            // nested_orders keeps the v2 questions unchanged (comparable with earlier logs), incl. its null questions
            if (!t.datasetName().equals("nested_orders")) assertNotEquals("0", t.expected(), t.id());
            assertTrue(t.prompts().containsKey("JSON") && t.prompts().containsKey("TOON") && t.prompts().containsKey("JDOGO_AUTO"), t.id());
            if (t.datasetName().equals("nested_orders")) {
                assertTrue(t.prompts().containsKey("JDOGO_NESTED_GUIDE") && t.prompts().containsKey("JDOGO_CHILD_TABLE"), t.id());
            } else {
                assertTrue(t.prompts().containsKey("CSV"), t.id());
            }
        }
    }

    @Test
    void rowGuideFlattensNestedHeaders() {
        String g = LiveTestItemGeneratorV3.rowGuide("@order_id,customer{id,address{city}},items[]{sku,qty}\nA,1,X,[s,1]\nB,2,Y,[t,2]");
        assertEquals("Data is a table of 2 rows, one per line after the '@' header line. Each row's cells, in order: order_id, id, city, items."
                + " items is a list in [ ] with one entry per ';'; each entry is sku,qty.", g);
    }
}
