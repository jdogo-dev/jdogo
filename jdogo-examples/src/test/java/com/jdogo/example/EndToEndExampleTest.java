package com.jdogo.example;

import static org.junit.jupiter.api.Assertions.*;

import org.junit.jupiter.api.Test;

public class EndToEndExampleTest {

    @Test
    public void testRunEndToEndExample() {
        assertDoesNotThrow(() -> EndToEndAiExample.run());
    }
}
