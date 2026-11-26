package com.jdogo.playground;

import org.junit.jupiter.api.Test;

import java.util.ArrayList;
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

        long benchmarkCount = cases.stream().filter(c -> "benchmark".equals(c.set())).count();
        long correctnessCount = cases.stream().filter(c -> "correctness".equals(c.set())).count();
        assertThat(benchmarkCount).isEqualTo(60);
        assertThat(correctnessCount).isEqualTo(140);
    }

    @Test
    public void testAll200CasesRoundTripComparison() throws Exception {
        ComparisonService service = new ComparisonService();
        List<ComparisonCases.Case> cases = ComparisonCases.all();

        int jsonPass = 0;
        int jdogoPass = 0;
        int jdogoCompiledPass = 0;
        int jdogoCompiledCases = 0; // compile() applies to table-shaped data only
        int jdogoReadablePass = 0;
        int toonPass = 0;
        int avroPass = 0;

        int jdogoBenchPass = 0;
        int jdogoCorrPass = 0;
        int toonBenchPass = 0;
        int toonCorrPass = 0;

        for (ComparisonCases.Case c : cases) {
            String json = ComparisonCases.toJson(c.data().get());
            ComparisonService.CaseResult res = service.run(c.id(), c.group(), c.title(), c.description(), json, false);

            for (ComparisonService.FormatResult f : res.formats) {
                if (f.id.equals("jdogo_compiled")) jdogoCompiledCases++;
                if (f.encodeOk && f.decodeOk && f.lossless) {
                    switch (f.id) {
                        case "json" -> jsonPass++;
                        case "jdogo" -> {
                            jdogoPass++;
                            if ("benchmark".equals(c.set())) jdogoBenchPass++;
                            else if ("correctness".equals(c.set())) jdogoCorrPass++;
                        }
                        case "jdogo_compiled" -> jdogoCompiledPass++;
                        case "jdogo_readable" -> jdogoReadablePass++;
                        case "toon" -> {
                            toonPass++;
                            if ("benchmark".equals(c.set())) toonBenchPass++;
                            else if ("correctness".equals(c.set())) toonCorrPass++;
                        }
                        case "avro" -> avroPass++;
                    }
                }
            }
        }

        System.out.println("=================================================");
        System.out.println("   200 CASES ROUND-TRIP FIDELITY AUDIT RESULTS   ");
        System.out.println("=================================================");
        System.out.println("JSON           : " + jsonPass + " / 200");
        System.out.println("JDogo (dynamic): " + jdogoPass + " / 200 (Bench: " + jdogoBenchPass + "/60, Corr: " + jdogoCorrPass + "/140)");
        System.out.println("JDogo compiled : " + jdogoCompiledPass + " / " + jdogoCompiledCases + " (the cases a schema compiles for)");
        System.out.println("TOON           : " + toonPass + " / 200 (Bench: " + toonBenchPass + "/60, Corr: " + toonCorrPass + "/140)");
        System.out.println("Apache Avro    : " + avroPass + " / 200");
        System.out.println("=================================================");

        // JDogo must maintain 200/200 (100.0%) lossless fidelity, in compact and readable form
        assertThat(jdogoPass).isEqualTo(200);
        assertThat(jdogoReadablePass).as("JDogo (readable) round trips").isEqualTo(200);
        assertThat(jsonPass).isEqualTo(200);
        assertThat(jdogoCompiledPass).as("compiled-schema round trips").isEqualTo(jdogoCompiledCases);

        // Per-set assertions
        assertThat(jdogoBenchPass).as("JDogo benchmark pass count").isEqualTo(60);
        assertThat(jdogoCorrPass).as("JDogo correctness pass count").isEqualTo(140);
        assertThat(toonBenchPass).as("TOON benchmark pass count").isEqualTo(59);
        assertThat(toonCorrPass).as("TOON correctness pass count").isEqualTo(133);
    }

    @Test
    public void testExplicitOptimized200CasesRoundTrip() throws Exception {
        List<ComparisonCases.Case> cases = ComparisonCases.all();
        int pass = 0;
        List<String> failedCases = new ArrayList<>();
        for (ComparisonCases.Case c : cases) {
            Object original = c.data().get();
            try {
                String optEncoded = com.jdogo.core.doc.DocCodec.encodeOptimized(original);
                Object decoded = com.jdogo.core.doc.DocCodec.decode(optEncoded);
                if (ComparisonService.semanticEquals(original, decoded)) {
                    pass++;
                } else {
                    failedCases.add(c.id() + " (" + c.title() + ")");
                }
            } catch (Exception e) {
                failedCases.add(c.id() + " ERROR: " + e.getMessage());
            }
        }
        System.out.println("=================================================");
        System.out.println("   JDOGO OPTIMIZED DIRECT 200-CASE FIDELITY      ");
        System.out.println("=================================================");
        System.out.println("JDogo Optimized: " + pass + " / 200 passed lossless roundtrip");
        if (!failedCases.isEmpty()) {
            System.out.println("Failed Cases (" + failedCases.size() + "): " + failedCases);
        }
        System.out.println("=================================================");
        assertThat(pass).isEqualTo(200);
    }
}
