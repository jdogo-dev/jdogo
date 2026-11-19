package com.jdogo.playground;

import org.junit.jupiter.api.Test;

import java.util.List;

import static org.assertj.core.api.Assertions.assertThat;

public class Comparison200CasesTest {

    @Test
    public void testExactly200CasesDefined() {
        List<ComparisonCases.Case> cases = ComparisonCases.all();
        assertThat(cases).hasSize(200);

        long tabular = cases.stream().filter(c -> "Tabular".equals(c.group())).count();
        long nested = cases.stream().filter(c -> "Nested".equals(c.group())).count();
        long irregular = cases.stream().filter(c -> "Irregular".equals(c.group())).count();
        long edge = cases.stream().filter(c -> "Edge values".equals(c.group())).count();
        long global = cases.stream().filter(c -> "Global & Multi-Lingual".equals(c.group())).count();
        long ai = cases.stream().filter(c -> "AI Agents & Reasoning".equals(c.group())).count();
        long enterprise = cases.stream().filter(c -> "Enterprise & Scale".equals(c.group())).count();
        long hazards = cases.stream().filter(c -> "Extreme Delimiters".equals(c.group())).count();

        assertThat(tabular).isEqualTo(25);
        assertThat(nested).isEqualTo(25);
        assertThat(irregular).isEqualTo(25);
        assertThat(edge).isEqualTo(25);
        assertThat(global).isEqualTo(35);
        assertThat(ai).isEqualTo(25);
        assertThat(enterprise).isEqualTo(25);
        assertThat(hazards).isEqualTo(15);
    }

    @Test
    public void testAll200CasesRoundTripComparison() throws Exception {
        ComparisonService service = new ComparisonService();
        List<ComparisonCases.Case> cases = ComparisonCases.all();

        int jsonPass = 0;
        int jdogoPass = 0;
        int jdogoCompiledPass = 0;
        int toonPass = 0;
        int avroPass = 0;

        for (ComparisonCases.Case c : cases) {
            String json = ComparisonCases.toJson(c.data().get());
            ComparisonService.CaseResult res = service.run(c.id(), c.group(), c.title(), c.description(), json, false);

            for (ComparisonService.FormatResult f : res.formats) {
                if (f.encodeOk && f.decodeOk && f.lossless) {
                    switch (f.id) {
                        case "json" -> jsonPass++;
                        case "jdogo" -> jdogoPass++;
                        case "jdogo_compiled" -> jdogoCompiledPass++;
                        case "toon" -> toonPass++;
                        case "avro" -> avroPass++;
                    }
                }
            }
        }

        System.out.println("=================================================");
        System.out.println("   200 CASES ROUND-TRIP FIDELITY AUDIT RESULTS   ");
        System.out.println("=================================================");
        System.out.println("JSON           : " + jsonPass + " / 200");
        System.out.println("JDogo (dynamic): " + jdogoPass + " / 200");
        System.out.println("JDogo compiled : " + jdogoCompiledPass + " / 200");
        System.out.println("TOON           : " + toonPass + " / 200");
        System.out.println("Apache Avro    : " + avroPass + " / 200");
        System.out.println("=================================================");

        // JDogo must maintain 200/200 (100.0%) lossless fidelity
        assertThat(jdogoPass).isEqualTo(200);
        assertThat(jsonPass).isEqualTo(200);
    }
}
