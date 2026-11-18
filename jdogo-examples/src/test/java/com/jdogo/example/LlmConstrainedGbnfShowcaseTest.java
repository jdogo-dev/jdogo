package com.jdogo.example;

import com.jdogo.core.doc.JDogoColumnarBatch;
import org.junit.jupiter.api.Test;

import java.util.List;

import static org.junit.jupiter.api.Assertions.*;

public class LlmConstrainedGbnfShowcaseTest {

    @Test
    public void testGrammarGenerationAndIngestion() {
        String grammar = LlmConstrainedGbnfShowcase.generateGrammarForModel();
        assertNotNull(grammar);
        assertTrue(grammar.contains("@eventId,ipAddress,severity,blocked") || grammar.contains("eventId"));
        assertTrue(grammar.contains("int-val"));
        assertTrue(grammar.contains("bool-val"));

        String llmOutput = """
                @eventId,ipAddress,severity,blocked
                evt_101,192.168.0.1,3,true
                evt_102,10.0.0.1,1,false
                """;

        List<LlmConstrainedGbnfShowcase.SecurityEvent> events = LlmConstrainedGbnfShowcase.ingestLlmOutput(llmOutput);
        assertEquals(2, events.size());
        assertEquals("evt_101", events.get(0).eventId());
        assertEquals(3, events.get(0).severity());
        assertTrue(events.get(0).blocked());

        JDogoColumnarBatch batch = LlmConstrainedGbnfShowcase.ingestColumnarVectors(llmOutput);
        assertEquals(2, batch.rowCount());
        int[] severities = batch.getIntColumn("severity");
        assertNotNull(severities);
        assertEquals(3, severities[0]);
        assertEquals(1, severities[1]);
    }
}
