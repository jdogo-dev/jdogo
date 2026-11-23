package com.jdogo.benchmark.llm;

import com.jdogo.core.doc.DocEscaper;

import java.util.ArrayList;
import java.util.LinkedHashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;

/**
 * Plain CSV and Markdown table baselines for flat lists of objects. Models read both without an
 * instruction, so they are the fair "why not just CSV?" comparison. Missing and null fields are both
 * written as an empty cell. Returns null for data that is not a flat list of objects.
 */
public final class BaselineFormats {

    private BaselineFormats() {}

    /** RFC 4180 CSV: header line of the union of keys (first-seen order), then one row per object. */
    public static String csv(List<Map<String, Object>> rows) {
        List<String> cols = flatColumns(rows);
        if (cols == null) return null;
        StringBuilder sb = new StringBuilder();
        appendCsvLine(sb, new ArrayList<>(cols));
        for (Map<String, Object> r : rows) {
            List<String> cells = new ArrayList<>(cols.size());
            for (String c : cols) cells.add(cell(r.get(c)));
            sb.append('\n');
            appendCsvLine(sb, cells);
        }
        return sb.toString();
    }

    /** GitHub-style Markdown table; '|' inside a cell is escaped as '\|', newlines become spaces. */
    public static String markdown(List<Map<String, Object>> rows) {
        List<String> cols = flatColumns(rows);
        if (cols == null) return null;
        StringBuilder sb = new StringBuilder();
        appendMdLine(sb, cols);
        sb.append('\n').append('|');
        for (int i = 0; i < cols.size(); i++) sb.append("---|");
        for (Map<String, Object> r : rows) {
            List<String> cells = new ArrayList<>(cols.size());
            for (String c : cols) cells.add(cell(r.get(c)));
            sb.append('\n');
            appendMdLine(sb, cells);
        }
        return sb.toString();
    }

    private static List<String> flatColumns(List<Map<String, Object>> rows) {
        if (rows == null || rows.isEmpty()) return null;
        Set<String> cols = new LinkedHashSet<>();
        for (Map<String, Object> r : rows) {
            for (Map.Entry<String, Object> e : r.entrySet()) {
                Object v = e.getValue();
                if (v instanceof Map<?, ?> || v instanceof Iterable<?> || (v != null && v.getClass().isArray())) return null;
                cols.add(e.getKey());
            }
        }
        return new ArrayList<>(cols);
    }

    private static String cell(Object v) {
        if (v == null) return "";
        if (v instanceof Number n) {
            StringBuilder sb = new StringBuilder();
            DocEscaper.appendNumToken(sb, n);
            return sb.toString();
        }
        return String.valueOf(v);
    }

    private static void appendCsvLine(StringBuilder sb, List<String> cells) {
        for (int i = 0; i < cells.size(); i++) {
            if (i > 0) sb.append(',');
            String s = cells.get(i);
            boolean quote = s.indexOf(',') >= 0 || s.indexOf('"') >= 0 || s.indexOf('\n') >= 0 || s.indexOf('\r') >= 0
                    || (!s.isEmpty() && (s.charAt(0) == ' ' || s.charAt(s.length() - 1) == ' '));
            if (quote) sb.append('"').append(s.replace("\"", "\"\"")).append('"');
            else sb.append(s);
        }
    }

    private static void appendMdLine(StringBuilder sb, List<String> cells) {
        sb.append('|');
        for (String s : cells) sb.append(s.replace("|", "\\|").replace("\r", " ").replace("\n", " ")).append('|');
    }
}
