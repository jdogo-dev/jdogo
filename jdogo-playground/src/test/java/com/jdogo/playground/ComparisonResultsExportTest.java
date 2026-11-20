package com.jdogo.playground;

import com.fasterxml.jackson.databind.ObjectMapper;
import com.fasterxml.jackson.databind.SerializationFeature;
import org.junit.jupiter.api.Test;

import java.io.File;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

/**
 * Exports per-case, per-format results of the 200-case suite to
 * target/benchmarks/results.json so published numbers come from measurement only.
 */
public class ComparisonResultsExportTest {

    @Test
    public void exportResults() throws Exception {
        ComparisonService service = new ComparisonService();
        List<Map<String, Object>> rows = new ArrayList<>();
        Map<String, Integer> passes = new LinkedHashMap<>();

        for (ComparisonCases.Case c : ComparisonCases.all()) {
            String json = ComparisonCases.toJson(c.data().get());
            ComparisonService.CaseResult res = service.run(c.id(), c.group(), c.title(), c.description(), json, false);
            Map<String, Object> row = new LinkedHashMap<>();
            row.put("id", c.id());
            row.put("group", c.group());
            row.put("title", c.title());
            Map<String, Object> formats = new LinkedHashMap<>();
            for (ComparisonService.FormatResult f : res.formats) {
                boolean ok = f.encodeOk && f.decodeOk && f.lossless;
                passes.merge(f.id, ok ? 1 : 0, Integer::sum);
                Map<String, Object> fr = new LinkedHashMap<>();
                fr.put("pass", ok);
                fr.put("encodeOk", f.encodeOk);
                fr.put("decodeOk", f.decodeOk);
                fr.put("lossless", f.lossless);
                fr.put("error", f.error);
                fr.put("note", f.note);
                formats.put(f.id, fr);
            }
            row.put("formats", formats);
            rows.add(row);
        }

        Map<String, Object> out = new LinkedHashMap<>();
        out.put("totalCases", rows.size());
        out.put("passes", passes);
        out.put("cases", rows);

        File dir = new File("target/benchmarks");
        dir.mkdirs();
        new ObjectMapper().enable(SerializationFeature.INDENT_OUTPUT)
                .writeValue(new File(dir, "results.json"), out);
        System.out.println("PASSES " + passes);
    }
}
