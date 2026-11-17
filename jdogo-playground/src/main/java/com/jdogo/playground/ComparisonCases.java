package com.jdogo.playground;

import com.fasterxml.jackson.databind.ObjectMapper;

import java.math.BigDecimal;
import java.math.BigInteger;
import java.util.*;
import java.util.function.Supplier;

/**
 * Deterministic edge-case corpus for the format comparison section.
 * Exactly 100 comprehensive cases across Tabular, Nested, Irregular, and Edge values groups.
 * Every case is built as a plain Map/List tree (insertion ordered) and serialised to JSON.
 */
public final class ComparisonCases {

    public record Case(String id, String group, String title, String description, boolean large, Supplier<Object> data) {}

    private static final ObjectMapper MAPPER = new ObjectMapper();
    private static final List<Case> CASES = new ArrayList<>(100);

    static {
        // ============================================================ 1. Tabular (25 cases)
        add("t_flat_100", "Tabular", "Flat table, 100 rows", "Uniform rows: ids, names, emails, floats, booleans, dates.", false, () -> flatRows(100));
        add("t_flat_2000", "Tabular", "Flat table, 2,000 rows", "Same shape at scale. Used for the throughput numbers.", true, () -> flatRows(2000));
        add("t_flat_5000", "Tabular", "Flat table, 5,000 rows", "High volume stress test for scale throughput.", true, () -> flatRows(5000));
        add("t_wide_30", "Tabular", "Wide table, 30 columns", "50 rows x 30 columns of mixed types.", false, () -> wide(30, 50));
        add("t_wide_60", "Tabular", "Wide table, 60 columns", "40 rows x 60 columns of mixed numbers and short strings.", false, () -> wide(60, 40));
        add("t_wide_120", "Tabular", "Wide table, 120 columns", "25 rows x 120 columns of telemetry metrics.", false, () -> wide(120, 25));
        add("t_timeseries", "Tabular", "Time series, 500 points", "Sequential timestamps, drifting values, constant sensor id, mostly OK status.", false, () -> timeSeries(500));
        add("t_timeseries_2000", "Tabular", "Time series, 2,000 points", "High-frequency telemetry stream with repeating sensor tags.", true, () -> timeSeries(2000));
        add("t_sparse", "Tabular", "Sparse table (40% null)", "100 rows where roughly 40% of cells are null.", false, () -> sparse(100, 4));
        add("t_sparse_20", "Tabular", "Sparse table (20% null)", "100 rows with 20% null cells.", false, () -> sparse(100, 2));
        add("t_sparse_80", "Tabular", "Extremely sparse (80% null)", "100 rows where 80% of cells are null/absent.", false, () -> sparse(100, 8));
        add("t_redundant", "Tabular", "Highly repetitive values", "300 rows drawing from only 3 distinct strings per column.", false, ComparisonCases::redundant);
        add("t_single_row", "Tabular", "Single-row table", "One element array: no repetition to exploit.", false, () -> List.of(obj("a", 1, "b", "two", "c", true)));
        add("t_two_rows", "Tabular", "Two-row table", "Minimal multi-row table.", false, () -> List.of(obj("id", 1, "val", 10), obj("id", 2, "val", 20)));
        add("t_monotonic_id", "Tabular", "Monotonic auto-increment IDs", "Strict sequential IDs exploiting integer delta compression.", false, () -> monotonic(300));
        add("t_sensor_telemetry", "Tabular", "IoT sensor telemetry", "Device sensor readings with timestamp, temp, humidity, battery.", false, () -> sensorTelemetry(250));
        add("t_financial_blotter", "Tabular", "Trade execution blotter", "Stock trade blotter with symbol, price, quantity, side, fee.", false, () -> financialBlotter(200));
        add("t_server_logs", "Tabular", "Web server access logs", "HTTP access logs with ip, method, path, status, latency_ms.", false, () -> serverLogs(200));
        add("t_ecommerce_skus", "Tabular", "E-commerce product catalog", "Product SKUs with title, category, price, stock, active.", false, () -> ecommerceSkus(150));
        add("t_user_directory", "Tabular", "User account directory", "User directory with username, email, active status, signup epoch.", false, () -> userDirectory(150));
        add("t_geo_tracking", "Tabular", "GPS vehicle tracking", "Fleet telematics with vehicle_id, lat, lng, altitude, speed_kmh.", false, () -> geoTracking(200));
        add("t_boolean_flags", "Tabular", "Boolean feature flag matrix", "20 boolean flags across 100 customer tenants.", false, () -> booleanFlags(100, 20));
        add("t_constant_columns", "Tabular", "Constant column hoists", "5 of 8 columns are identical across all rows.", false, () -> constantColumns(300));
        add("t_low_cardinality", "Tabular", "Low-cardinality categorical", "Categorical strings drawing from 4 enum values.", false, () -> lowCardinality(300));
        add("t_prefixed_urls", "Tabular", "Common prefixed URLs", "API endpoint paths sharing common domain prefix.", false, () -> prefixedUrls(200));

        // ============================================================ 2. Nested & Hierarchical (25 cases)
        add("n_orders", "Nested", "Orders with nested objects", "customer.address.geo is a uniform 3-level child object.", false, ComparisonCases::orders);
        add("n_patients", "Nested", "Patients with arrays of objects", "conditions[] and meds[] are uniform arrays of child objects.", false, ComparisonCases::patients);
        add("n_chat", "Nested", "Chat with tool calls", "tool_calls[].function.arguments with free-form arguments.", false, ComparisonCases::chat);
        add("n_deep_8", "Nested", "Single object, 8 levels deep", "One object nested eight levels with scalars at every level.", false, () -> deep(8));
        add("n_deep_16", "Nested", "Single object, 16 levels deep", "Deeply nested object 16 levels deep.", false, () -> deep(16));
        add("n_deep_32", "Nested", "Single object, 32 levels deep", "Extreme nesting stress test (32 levels).", false, () -> deep(32));
        add("n_tree", "Nested", "Recursive tree", "Each node has children[] of the same shape, depth 4, branching 3.", false, () -> tree(4, 3, new int[]{0}));
        add("n_matrix", "Nested", "Numeric matrix (embeddings-like)", "100 vectors x 32 floats as arrays of numbers.", false, () -> matrix(100, 32));
        add("n_matrix_rag", "Nested", "Dense RAG vector matrix", "200 embedding vectors x 64 dimensions.", false, () -> matrix(200, 64));
        add("n_github_pr", "Nested", "GitHub Pull Request payload", "PR with repository, author, reviewers, labels, and commits.", false, ComparisonCases::githubPr);
        add("n_k8s_manifest", "Nested", "Kubernetes Pod manifest", "K8s Deployment spec with containers, volumes, limits, and probes.", false, ComparisonCases::k8sManifest);
        add("n_aws_iam", "Nested", "AWS IAM Policy document", "IAM policy with Statement[], Action[], Resource[], and Condition{}.", false, ComparisonCases::awsIam);
        add("n_graphql_resp", "Nested", "GraphQL query response", "data.viewer.repositories.nodes[] with issues and milestones.", false, ComparisonCases::graphqlResp);
        add("n_invoice_nested", "Nested", "Billing invoice with line items", "Invoice with client, tax_summary, and line_items[].", false, ComparisonCases::invoiceNested);
        add("n_otel_trace", "Nested", "OpenTelemetry distributed trace", "Trace with spans[], attributes{}, and span events[].", false, ComparisonCases::otelTrace);
        add("n_fhir_bundle", "Nested", "Healthcare FHIR Patient Bundle", "FHIR Bundle containing Patient, Encounter, and Observation resources.", false, ComparisonCases::fhirBundle);
        add("n_rag_chunks", "Nested", "RAG retrieval chunks with metadata", "Document chunks with text, dense embeddings, and source metadata.", false, ComparisonCases::ragChunks);
        add("n_agent_swarm", "Nested", "Multi-agent swarm state", "Swarm coordination state with agent memory, task DAG, and active tools.", false, ComparisonCases::agentSwarm);
        add("n_nested_arrays_3d", "Nested", "3D numeric tensor array", "3D multidimensional nested array of coordinates.", false, ComparisonCases::tensor3D);
        add("n_hetero_arrays", "Nested", "Heterogeneous nested arrays", "Array containing primitive lists and object maps.", false, ComparisonCases::heteroArrays);
        add("n_single_nested", "Nested", "Single nested object inside array", "1-element list containing 1 nested object.", false, () -> List.of(obj("user", obj("id", 42, "name", "Alice"))));
        add("n_sibling_objects", "Nested", "10 Sibling sub-objects", "Single top-level object containing 10 distinct child objects.", false, ComparisonCases::siblingObjects);
        add("n_knowledge_graph", "Nested", "Knowledge graph with nodes & edges", "Graph topology with nodes[], edges[], and entity properties.", false, ComparisonCases::knowledgeGraph);
        add("n_workflow_dag", "Nested", "Workflow DAG execution state", "Workflow DAG with tasks[], dependencies[], and retry policies.", false, ComparisonCases::workflowDag);
        add("n_json_schema", "Nested", "Valid JSON Schema document", "Metaschema document describing a complex entity validation rule.", false, ComparisonCases::jsonSchema);

        // ============================================================ 3. Irregular & Mixed (25 cases)
        add("i_hetero_rows", "Irregular", "Heterogeneous rows", "Each row has a different subset of keys.", false, ComparisonCases::hetero);
        add("i_mixed_column", "Irregular", "Mixed types in one column", "A column holding int, string, bool, null, object and array.", false, ComparisonCases::mixedColumn);
        add("i_mixed_array", "Irregular", "Mixed-type array", "[1, \"a\", null, true, {...}, [...]].", false, () -> Arrays.asList(1, "a", null, true, obj("k", "v"), Arrays.asList(1, 2, 3), 2.5, ""));
        add("i_dynamic_keys", "Irregular", "Dynamic keys (map of records)", "200 entries keyed by id, each with the same value shape.", false, ComparisonCases::dynamicKeys);
        add("i_config", "Irregular", "Config-style single object", "A service config: scalars, small arrays, nested sections.", false, ComparisonCases::config);
        add("i_rag_sparse", "Irregular", "Sparse RAG chunks", "Document chunks where only a fraction have vector embeddings.", false, ComparisonCases::ragSparse);
        add("i_interleaved_types", "Irregular", "Interleaved schema rows", "Alternating rows of Type A (metrics) and Type B (alerts).", false, ComparisonCases::interleavedTypes);
        add("i_nested_primitives", "Irregular", "Nested primitive arrays", "Objects with int[], string[], and bool[] fields.", false, ComparisonCases::nestedPrimitives);
        add("i_null_in_array", "Irregular", "Arrays with embedded nulls", "Arrays containing interspersed null entries [1, null, 2, null, 3].", false, ComparisonCases::nullInArray);
        add("i_empty_nested", "Irregular", "Empty nested containers", "Objects containing empty maps {} and empty arrays [].", false, ComparisonCases::emptyNested);
        add("i_partial_schema", "Irregular", "Schema evolution / partial keys", "First 50 rows have schema X, next 50 rows have schema X+Y.", false, ComparisonCases::partialSchema);
        add("i_deeply_mixed", "Irregular", "Alternating array and map levels", "Alternating levels of arrays containing maps containing arrays.", false, ComparisonCases::deeplyMixed);
        add("i_variant_records", "Irregular", "Discriminated union records", "Rows with polymorphic type discriminator (IMAGE, TEXT, AUDIO).", false, ComparisonCases::variantRecords);
        add("i_key_superset", "Irregular", "Random key superset", "100 rows where each row picks a random 5 of 20 possible keys.", false, ComparisonCases::keySuperset);
        add("i_array_of_maps_and_scalars", "Irregular", "Maps mixed with scalars in list", "List containing both map items and bare scalar items.", false, ComparisonCases::arrayMapsAndScalars);
        add("i_singleton_lists", "Irregular", "Singleton lists [[1], [2], [3]]", "List of 1-element arrays.", false, ComparisonCases::singletonLists);
        add("i_rag_metadata_map", "Irregular", "Dynamic metadata property map", "Map of 50 dynamic metadata attributes of arbitrary types.", false, ComparisonCases::ragMetadataMap);
        add("i_matrix_ragged", "Irregular", "Jagged / ragged 2D matrix", "2D array where rows have varying lengths (1 to 10 elements).", false, ComparisonCases::matrixRagged);
        add("i_multitype_tuples", "Irregular", "Fixed heterogeneous tuples", "List of 4-element tuples like [\"GET\", 200, 14.5, true].", false, ComparisonCases::multitypeTuples);
        add("i_numeric_keys", "Irregular", "Numeric string keys in map", "Object with string keys that look like numbers (\"101\", \"102\").", false, ComparisonCases::numericKeys);
        add("i_booleans_and_strings", "Irregular", "Boolean true vs string 'true'", "Column with alternating boolean true/false and string 'true'/'false'.", false, ComparisonCases::booleansAndStrings);
        add("i_numbers_and_strings", "Irregular", "Numeric 123 vs string '123'", "Column mixing number 123 and string '123'.", false, ComparisonCases::numbersAndStrings);
        add("i_null_and_string_null", "Irregular", "Literal null vs string 'null'", "Column mixing literal null and string 'null'.", false, ComparisonCases::nullAndStringNull);
        add("i_empty_string_vs_null", "Irregular", "Empty string '' vs null", "Column distinguishing empty string '' from null.", false, ComparisonCases::emptyStringVsNull);
        add("i_sparse_matrix", "Irregular", "Sparse 20x20 numerical matrix", "20x20 matrix where 90% of entries are 0.0.", false, ComparisonCases::sparseMatrix);

        // ============================================================ 4. Edge Values & Hazards (25 cases)
        add("e_empty_array", "Edge values", "Empty array", "[]", false, ArrayList::new);
        add("e_empty_object", "Edge values", "Empty object", "{}", false, LinkedHashMap::new);
        add("e_empty_rows", "Edge values", "Array of empty objects", "[{}, {}, {}]", false, () -> Arrays.asList(new LinkedHashMap<>(), new LinkedHashMap<>(), new LinkedHashMap<>()));
        add("e_scalar_string", "Edge values", "Top-level string", "A bare string value.", false, () -> "hello, world | with \"quotes\"");
        add("e_scalar_number", "Edge values", "Top-level number", "A bare number value.", false, () -> 42);
        add("e_scalar_null", "Edge values", "Top-level null", "null", false, () -> null);
        add("e_scalar_bool", "Edge values", "Top-level boolean", "true", false, () -> true);
        add("e_special_strings", "Edge values", "Delimiter and quote hazards", "Commas, pipes, quotes, backslashes, newlines, tabs, colons, brackets, markers.", false, ComparisonCases::specialStrings);
        add("e_ambiguous_strings", "Edge values", "Strings that look like other types", "\"null\", \"true\", \"false\", \"123\", \"007\", \"1e5\", \"\", \" padded \".", false, ComparisonCases::ambiguousStrings);
        add("e_unicode", "Edge values", "Unicode and emoji", "CJK, Arabic, accents, emoji, combining marks.", false, ComparisonCases::unicode);
        add("e_numbers", "Edge values", "Number extremes", "2^53+1, Long.MAX, 1e308, tiny floats, long decimals, negative zero, 3.0 vs 3.", false, ComparisonCases::numbers);
        add("e_odd_keys", "Edge values", "Unusual key names", "Keys with dots, spaces, unicode, colons, empty string, numeric-like, leading @ or ~.", false, ComparisonCases::oddKeys);
        add("e_long_text", "Edge values", "Long free text", "10 rows holding multi-sentence paragraphs with newlines.", false, ComparisonCases::longText);
        add("e_delimiter_storm", "Edge values", "Delimiter sequence storm", "Strings with consecutive ,;{}[]@=^~: combinations.", false, ComparisonCases::delimiterStorm);
        add("e_backslash_hell", "Edge values", "Escaped backslash combinations", "Strings with \\\\, \\\", \\n, \\t, \\r and unicode escapes.", false, ComparisonCases::backslashHell);
        add("e_rle_carat_literal", "Edge values", "Literal carat '^' string cell", "Cell containing '^' which must quote to avoid RLE repeat collision.", false, ComparisonCases::rleCaratLiteral);
        add("e_tilde_literal", "Edge values", "Literal tilde '~' string cell", "Cell containing '~' which must quote to avoid null collision.", false, ComparisonCases::tildeLiteral);
        add("e_at_literal", "Edge values", "Literal at '@' string cell", "Cell containing '@' which must quote to avoid header collision.", false, ComparisonCases::atLiteral);
        add("e_scientific_notation", "Edge values", "Extreme scientific notation", "1.23E-10, 6.022e23, -9.99e+99, 1e-300.", false, ComparisonCases::scientificNotation);
        add("e_high_precision_decimal", "Edge values", "50-digit high precision decimal", "High precision BigDecimal with 50 decimal digits.", false, ComparisonCases::highPrecisionDecimal);
        add("e_bigint_massive", "Edge values", "Massive 200-bit BigInteger", "Huge 200-bit integers beyond standard 64-bit Long.", false, ComparisonCases::bigintMassive);
        add("e_whitespace_keys", "Edge values", "Whitespace-padded keys", "Map keys with leading and trailing spaces and tabs.", false, ComparisonCases::whitespaceKeys);
        add("e_surrogate_pairs", "Edge values", "Surrogate pairs and compound emojis", "Astral plane unicode characters and skin-tone emoji modifiers.", false, ComparisonCases::surrogatePairs);
        add("e_control_chars", "Edge values", "ASCII control characters (0x01-0x1F)", "Strings containing ASCII control codes 0x01-0x1F.", false, ComparisonCases::controlChars);
        add("e_single_char_tokens", "Edge values", "Single character tokens", "Single character string cells '0', '1', 't', 'f', '-', '+', 'a'.", false, ComparisonCases::singleCharTokens);
    }

    private ComparisonCases() {}

    public static List<Case> all() {
        return Collections.unmodifiableList(CASES);
    }

    public static Optional<Case> find(String id) {
        return CASES.stream().filter(c -> c.id().equals(id)).findFirst();
    }

    public static String toJson(Object data) throws Exception {
        return MAPPER.writeValueAsString(data);
    }

    private static void add(String id, String group, String title, String desc, boolean large, Supplier<Object> data) {
        CASES.add(new Case(id, group, title, desc, large, data));
    }

    // ------------------------------------------------------------------ helpers
    private static Map<String, Object> obj(Object... kv) {
        Map<String, Object> m = new LinkedHashMap<>();
        for (int i = 0; i < kv.length; i += 2) m.put((String) kv[i], kv[i + 1]);
        return m;
    }

    private static final String[] FIRST = {"Ada", "Bob", "Carla", "Dev", "Eve", "Farid", "Gina", "Hugo", "Iris", "Jon"};
    private static final String[] LAST = {"Lovelace", "Chen", "Ruiz", "Patel", "Novak", "Haddad", "Rossi", "Kim", "Okafor", "Smith"};
    private static final String[] CITY = {"London", "Paris", "Berlin", "Madrid", "Cairo", "Lisbon", "Oslo", "Rome"};

    private static List<Object> flatRows(int n) {
        Random r = new Random(1);
        List<Object> rows = new ArrayList<>(n);
        for (int i = 0; i < n; i++) {
            String f = FIRST[r.nextInt(FIRST.length)], l = LAST[r.nextInt(LAST.length)];
            rows.add(obj(
                    "id", 10000 + i,
                    "name", f + " " + l,
                    "email", f.toLowerCase() + "." + l.toLowerCase() + i + "@example.com",
                    "age", 18 + r.nextInt(60),
                    "score", Math.round(r.nextDouble() * 10000) / 100.0,
                    "active", r.nextInt(4) != 0,
                    "city", CITY[r.nextInt(CITY.length)],
                    "signup", String.format("2025-%02d-%02d", 1 + r.nextInt(12), 1 + r.nextInt(28))));
        }
        return rows;
    }

    private static List<Object> wide(int cols, int rowCount) {
        Random r = new Random(2);
        List<Object> rows = new ArrayList<>(rowCount);
        for (int i = 0; i < rowCount; i++) {
            Map<String, Object> m = new LinkedHashMap<>(cols);
            for (int c = 0; c < cols; c++) {
                String key = "col_" + c;
                m.put(key, c % 3 == 0 ? (Object) r.nextInt(1000) : c % 3 == 1 ? "v" + r.nextInt(20) : (Object) (Math.round(r.nextDouble() * 1000) / 10.0));
            }
            rows.add(m);
        }
        return rows;
    }

    private static List<Object> timeSeries(int count) {
        Random r = new Random(3);
        List<Object> rows = new ArrayList<>(count);
        long t = 1_760_000_000L;
        double v = 21.5;
        for (int i = 0; i < count; i++) {
            v += (r.nextDouble() - 0.5) * 0.4;
            rows.add(obj("ts", t + i, "sensor", "temp-01", "value", Math.round(v * 100) / 100.0, "status", r.nextInt(25) == 0 ? "WARN" : "OK"));
        }
        return rows;
    }

    private static List<Object> sparse(int count, int nullProbOutOfTen) {
        Random r = new Random(4);
        List<Object> rows = new ArrayList<>(count);
        for (int i = 0; i < count; i++) {
            rows.add(obj(
                    "id", i,
                    "a", r.nextInt(10) < nullProbOutOfTen ? null : (Object) r.nextInt(500),
                    "b", r.nextInt(10) < nullProbOutOfTen ? null : "text-" + r.nextInt(50),
                    "c", r.nextInt(10) < nullProbOutOfTen ? null : (Object) (r.nextInt(2) == 0),
                    "d", r.nextInt(10) < nullProbOutOfTen ? null : (Object) (Math.round(r.nextDouble() * 1000) / 10.0),
                    "e", r.nextInt(10) < nullProbOutOfTen ? null : CITY[r.nextInt(CITY.length)]));
        }
        return rows;
    }

    private static List<Object> redundant() {
        String[] s1 = {"PENDING", "ACTIVE", "CLOSED"}, s2 = {"EU-WEST", "US-EAST", "AP-SOUTH"}, s3 = {"standard", "premium", "enterprise"};
        Random r = new Random(5);
        List<Object> rows = new ArrayList<>(300);
        for (int i = 0; i < 300; i++) rows.add(obj("status", s1[r.nextInt(3)], "region", s2[r.nextInt(3)], "tier", s3[r.nextInt(3)], "flag", r.nextBoolean()));
        return rows;
    }

    private static List<Object> monotonic(int n) {
        List<Object> rows = new ArrayList<>(n);
        long startTs = 1700000000L;
        for (int i = 0; i < n; i++) {
            rows.add(obj("id", 1000 + i, "ts", startTs + i * 10L, "seq", i * 5, "label", "item-" + i));
        }
        return rows;
    }

    private static List<Object> sensorTelemetry(int n) {
        Random r = new Random(11);
        List<Object> rows = new ArrayList<>(n);
        for (int i = 0; i < n; i++) {
            rows.add(obj(
                    "dev_id", "sensor-" + (100 + (i % 5)),
                    "timestamp", 1710000000L + i * 15L,
                    "temp_c", Math.round((20.0 + r.nextDouble() * 10.0) * 10.0) / 10.0,
                    "humidity_pct", Math.round((40.0 + r.nextDouble() * 25.0) * 10.0) / 10.0,
                    "pressure_hpa", Math.round((1010.0 + r.nextDouble() * 15.0) * 10.0) / 10.0,
                    "battery_pct", 100 - (i / 10),
                    "alert", r.nextInt(50) == 0));
        }
        return rows;
    }

    private static List<Object> financialBlotter(int n) {
        String[] symbols = {"AAPL", "MSFT", "GOOGL", "NVDA", "AMZN"};
        String[] exchanges = {"NASDAQ", "NYSE", "BATS"};
        Random r = new Random(12);
        List<Object> rows = new ArrayList<>(n);
        for (int i = 0; i < n; i++) {
            rows.add(obj(
                    "order_id", "ORD-" + (100000 + i),
                    "symbol", symbols[r.nextInt(symbols.length)],
                    "side", r.nextBoolean() ? "BUY" : "SELL",
                    "price", Math.round((100.0 + r.nextDouble() * 400.0) * 100.0) / 100.0,
                    "quantity", (1 + r.nextInt(20)) * 50,
                    "exchange", exchanges[r.nextInt(exchanges.length)],
                    "fee", Math.round(r.nextDouble() * 2.5 * 100.0) / 100.0));
        }
        return rows;
    }

    private static List<Object> serverLogs(int n) {
        String[] methods = {"GET", "POST", "PUT", "DELETE"};
        String[] paths = {"/api/v1/auth", "/api/v2/items", "/api/v1/checkout", "/health", "/metrics"};
        int[] statuses = {200, 200, 201, 204, 400, 404, 500};
        Random r = new Random(13);
        List<Object> rows = new ArrayList<>(n);
        for (int i = 0; i < n; i++) {
            rows.add(obj(
                    "ip", "192.168.1." + (10 + (i % 40)),
                    "method", methods[r.nextInt(methods.length)],
                    "path", paths[r.nextInt(paths.length)],
                    "status", statuses[r.nextInt(statuses.length)],
                    "bytes_sent", 200 + r.nextInt(4000),
                    "duration_ms", Math.round(r.nextDouble() * 150.0 * 10.0) / 10.0));
        }
        return rows;
    }

    private static List<Object> ecommerceSkus(int n) {
        String[] cats = {"Electronics", "Home & Garden", "Clothing", "Books", "Toys"};
        Random r = new Random(14);
        List<Object> rows = new ArrayList<>(n);
        for (int i = 0; i < n; i++) {
            rows.add(obj(
                    "sku", "SKU-" + (5000 + i),
                    "title", "Product item " + i,
                    "category", cats[r.nextInt(cats.length)],
                    "price", Math.round((9.99 + r.nextDouble() * 200.0) * 100.0) / 100.0,
                    "stock", r.nextInt(500),
                    "active", r.nextInt(10) != 0));
        }
        return rows;
    }

    private static List<Object> userDirectory(int n) {
        Random r = new Random(15);
        List<Object> rows = new ArrayList<>(n);
        for (int i = 0; i < n; i++) {
            String f = FIRST[r.nextInt(FIRST.length)];
            rows.add(obj(
                    "user_id", "usr_" + (8000 + i),
                    "username", f.toLowerCase() + "_" + i,
                    "email", f.toLowerCase() + i + "@company.internal",
                    "role", r.nextBoolean() ? "ADMIN" : "MEMBER",
                    "active", true,
                    "created_epoch", 1680000000L + i * 3600L));
        }
        return rows;
    }

    private static List<Object> geoTracking(int n) {
        Random r = new Random(16);
        List<Object> rows = new ArrayList<>(n);
        for (int i = 0; i < n; i++) {
            rows.add(obj(
                    "vehicle_id", "fleet-v-" + (10 + (i % 8)),
                    "lat", Math.round((48.0 + r.nextDouble() * 4.0) * 10000.0) / 10000.0,
                    "lng", Math.round((11.0 + r.nextDouble() * 4.0) * 10000.0) / 10000.0,
                    "altitude_m", Math.round((300.0 + r.nextDouble() * 150.0) * 10.0) / 10.0,
                    "speed_kmh", Math.round(r.nextDouble() * 120.0 * 10.0) / 10.0));
        }
        return rows;
    }

    private static List<Object> booleanFlags(int rowsCount, int colsCount) {
        Random r = new Random(17);
        List<Object> rows = new ArrayList<>(rowsCount);
        for (int i = 0; i < rowsCount; i++) {
            Map<String, Object> m = new LinkedHashMap<>();
            m.put("tenant_id", "tenant_" + i);
            for (int c = 1; c <= colsCount; c++) {
                m.put("flag_" + c, r.nextBoolean());
            }
            rows.add(m);
        }
        return rows;
    }

    private static List<Object> constantColumns(int n) {
        Random r = new Random(18);
        List<Object> rows = new ArrayList<>(n);
        for (int i = 0; i < n; i++) {
            rows.add(obj(
                    "cluster", "prod-eu-west-1",
                    "env", "production",
                    "datacenter", "dc-fra-01",
                    "protocol", "HTTPS",
                    "port", 443,
                    "req_id", "req_" + i,
                    "user", "user_" + (i % 20),
                    "latency", r.nextInt(100)));
        }
        return rows;
    }

    private static List<Object> lowCardinality(int n) {
        String[] statuses = {"QUEUED", "PROCESSING", "COMPLETED", "FAILED"};
        String[] priorities = {"LOW", "MEDIUM", "HIGH", "CRITICAL"};
        Random r = new Random(19);
        List<Object> rows = new ArrayList<>(n);
        for (int i = 0; i < n; i++) {
            rows.add(obj(
                    "job_id", i,
                    "status", statuses[r.nextInt(statuses.length)],
                    "priority", priorities[r.nextInt(priorities.length)],
                    "worker", "worker-" + (i % 4)));
        }
        return rows;
    }

    private static List<Object> prefixedUrls(int n) {
        String prefix = "https://api.cloud.corp.internal/v2/services/";
        List<Object> rows = new ArrayList<>(n);
        for (int i = 0; i < n; i++) {
            rows.add(obj("endpoint_id", i, "url", prefix + "service-" + (i % 10) + "/resource-" + i));
        }
        return rows;
    }

    private static List<Object> orders() {
        Random r = new Random(6);
        List<Object> rows = new ArrayList<>(60);
        for (int i = 0; i < 60; i++) {
            String f = FIRST[r.nextInt(FIRST.length)];
            rows.add(obj(
                    "order_id", "ord-" + (9100 + i),
                    "customer", obj("name", f + " " + LAST[r.nextInt(LAST.length)], "tier", r.nextBoolean() ? "GOLD" : "STD",
                            "address", obj("city", CITY[r.nextInt(CITY.length)], "country", "XX",
                                    "geo", obj("lat", Math.round((30 + r.nextDouble() * 30) * 100) / 100.0, "lng", Math.round((r.nextDouble() * 20 - 5) * 100) / 100.0))),
                    "payment", obj("method", r.nextBoolean() ? "card" : "paypal", "status", "CAPTURED"),
                    "total", Math.round(r.nextDouble() * 50000) / 100.0));
        }
        return rows;
    }

    private static List<Object> patients() {
        String[][] cond = {{"E11.9", "Type 2 diabetes"}, {"I10", "Hypertension"}, {"J45.909", "Asthma"}, {"N18.3", "CKD stage 3"}, {"E78.5", "Hyperlipidemia"}};
        String[] meds = {"Metformin", "Lisinopril", "Albuterol", "Losartan", "Atorvastatin"};
        Random r = new Random(7);
        List<Object> rows = new ArrayList<>(60);
        for (int i = 0; i < 60; i++) {
            List<Object> cs = new ArrayList<>();
            int nc = 1 + r.nextInt(3);
            for (int k = 0; k < nc; k++) {
                String[] c = cond[r.nextInt(cond.length)];
                cs.add(obj("code", c[0], "display", c[1], "onset", 2008 + r.nextInt(16)));
            }
            rows.add(obj(
                    "patient_id", "pt-" + (5000 + i),
                    "name", obj("given", FIRST[r.nextInt(FIRST.length)], "family", LAST[r.nextInt(LAST.length)]),
                    "birth_year", 1940 + r.nextInt(60),
                    "conditions", cs,
                    "vitals", obj("bp", obj("sys", 105 + r.nextInt(40), "dia", 65 + r.nextInt(25)), "hr", 55 + r.nextInt(40)),
                    "meds", List.of(obj("name", meds[r.nextInt(meds.length)], "dose_mg", 10 * (1 + r.nextInt(50))))));
        }
        return rows;
    }

    private static List<Object> chat() {
        List<Object> m = new ArrayList<>();
        m.add(obj("id", "msg_01", "role", "system", "content", "You are a travel-booking agent. Use tools; never invent prices.", "tool_calls", null, "usage", obj("prompt_tokens", 42, "completion_tokens", 0)));
        m.add(obj("id", "msg_02", "role", "user", "content", "Find me a flight from Berlin to Lisbon next Friday under 200 EUR.", "tool_calls", null, "usage", obj("prompt_tokens", 58, "completion_tokens", 0)));
        m.add(obj("id", "msg_03", "role", "assistant", "content", null, "tool_calls", List.of(obj("id", "call_a1", "type", "function", "function", obj("name", "search_flights", "arguments", obj("origin", "BER", "destination", "LIS", "date", "2026-11-20", "max_price", 200, "currency", "EUR")))), "usage", obj("prompt_tokens", 96, "completion_tokens", 41)));
        m.add(obj("id", "msg_04", "role", "tool", "content", "3 results: TP1233 148 EUR, FR5521 119 EUR, LH1166 187 EUR", "tool_calls", null, "usage", obj("prompt_tokens", 160, "completion_tokens", 0)));
        m.add(obj("id", "msg_05", "role", "assistant", "content", null, "tool_calls", List.of(
                obj("id", "call_b2", "type", "function", "function", obj("name", "check_baggage_policy", "arguments", obj("carrier", "FR", "fare", "basic", "bags", 1))),
                obj("id", "call_b3", "type", "function", "function", obj("name", "get_airport_transfer", "arguments", obj("airport", "LIS", "mode", "metro")))), "usage", obj("prompt_tokens", 232, "completion_tokens", 63)));
        m.add(obj("id", "msg_06", "role", "tool", "content", "FR basic: 1 cabin bag only; checked bag 35 EUR", "tool_calls", null, "usage", obj("prompt_tokens", 270, "completion_tokens", 0)));
        m.add(obj("id", "msg_07", "role", "tool", "content", "Metro red line, 20 min, 1.85 EUR", "tool_calls", null, "usage", obj("prompt_tokens", 292, "completion_tokens", 0)));
        m.add(obj("id", "msg_08", "role", "assistant", "content", "Best option: FR5521 at 119 EUR (cabin bag only). Metro to center is 1.85 EUR.", "tool_calls", null, "usage", obj("prompt_tokens", 318, "completion_tokens", 38)));
        return m;
    }

    private static Object deep(int depth) {
        Map<String, Object> node = obj("leaf", "end", "level", depth);
        for (int d = depth - 1; d >= 1; d--) {
            node = obj("level", d, "label", "L" + d, "child", node);
        }
        return node;
    }

    private static Object tree(int depth, int branching, int[] counter) {
        int id = counter[0]++;
        Map<String, Object> n = obj("id", id, "name", "node-" + id, "weight", (id * 37 % 100) / 10.0);
        if (depth > 0) {
            List<Object> kids = new ArrayList<>();
            for (int i = 0; i < branching; i++) kids.add(tree(depth - 1, branching, counter));
            n.put("children", kids);
        } else {
            n.put("children", new ArrayList<>());
        }
        return n;
    }

    private static List<Object> matrix(int rowsCount, int colsCount) {
        Random r = new Random(8);
        List<Object> rows = new ArrayList<>(rowsCount);
        for (int i = 0; i < rowsCount; i++) {
            List<Object> v = new ArrayList<>(colsCount);
            for (int k = 0; k < colsCount; k++) v.add(Math.round((r.nextDouble() * 2 - 1) * 10000) / 10000.0);
            rows.add(v);
        }
        return rows;
    }

    private static Object githubPr() {
        return obj(
                "number", 142,
                "title", "feat: implement high performance compiled schema",
                "state", "open",
                "user", obj("login", "octocat", "id", 1, "site_admin", false),
                "labels", List.of(obj("name", "enhancement", "color", "a2eeef"), obj("name", "v2.0", "color", "0e8a16")),
                "head", obj("ref", "feature/fast-codec", "sha", "6dcb09b5b57875f334f61aebed695e2e4193db5e"),
                "base", obj("ref", "main", "sha", "7d4b4a1b5b57875f334f61aebed695e2e4193db5e"),
                "draft", false,
                "comments", 4,
                "reviewers", List.of(obj("login", "reviewer1", "state", "APPROVED"), obj("login", "reviewer2", "state", "COMMENTED")));
    }

    private static Object k8sManifest() {
        return obj(
                "apiVersion", "v1",
                "kind", "Pod",
                "metadata", obj("name", "api-gateway-7b948", "namespace", "production", "labels", obj("app", "gateway", "tier", "backend")),
                "spec", obj(
                        "restartPolicy", "Always",
                        "containers", List.of(obj(
                                "name", "gateway",
                                "image", "registry.internal/api-gateway:v2.4.1",
                                "ports", List.of(obj("containerPort", 8080, "protocol", "TCP")),
                                "resources", obj("limits", obj("cpu", "500m", "memory", "512Mi"), "requests", obj("cpu", "250m", "memory", "256Mi"))))),
                "status", obj("phase", "Running", "podIP", "10.244.2.54", "hostIP", "192.168.10.12"));
    }

    private static Object awsIam() {
        return obj(
                "Version", "2012-10-17",
                "Statement", List.of(
                        obj(
                                "Sid", "S3BucketAccess",
                                "Effect", "Allow",
                                "Action", List.of("s3:GetObject", "s3:ListBucket"),
                                "Resource", List.of("arn:aws:s3:::analytics-store", "arn:aws:s3:::analytics-store/*")),
                        obj(
                                "Sid", "KmsDecrypt",
                                "Effect", "Allow",
                                "Action", "kms:Decrypt",
                                "Resource", "arn:aws:kms:eu-west-1:123456789012:key/abc-123",
                                "Condition", obj("StringEquals", obj("kms:CallerAccount", "123456789012")))));
    }

    private static Object graphqlResp() {
        return obj("data", obj("viewer", obj(
                "login", "developer",
                "repositories", obj(
                        "totalCount", 2,
                        "nodes", List.of(
                                obj("name", "jdogo-core", "stargazers", obj("totalCount", 1250), "isPrivate", false),
                                obj("name", "jdogo-playground", "stargazers", obj("totalCount", 420), "isPrivate", false))))));
    }

    private static Object invoiceNested() {
        return obj(
                "invoice_id", "INV-2026-0042",
                "date", "2026-11-17",
                "client", obj("name", "Acme Corp", "vat_id", "EU123456789", "address", obj("street", "Tech Blvd 42", "city", "Berlin", "country", "DE")),
                "line_items", List.of(
                        obj("sku", "CLOUD-SRV", "desc", "Enterprise Inference Cluster", "qty", 2, "unit_price", 1450.0, "total", 2900.0),
                        obj("sku", "SUP-247", "desc", "Priority 24/7 SLA Support", "qty", 1, "unit_price", 500.0, "total", 500.0)),
                "tax", obj("rate_pct", 19.0, "amount", 646.0),
                "grand_total", 4046.0);
    }

    private static Object otelTrace() {
        return obj(
                "trace_id", "4bf92f3577b34da6a3ce929d0e0e4736",
                "spans", List.of(
                        obj("span_id", "00f067aa0ba902b7", "parent_id", null, "name", "HTTP GET /checkout", "duration_ms", 45.2, "attributes", obj("http.status_code", 200, "net.peer.ip", "10.0.1.4")),
                        obj("span_id", "5fb3f0fa47ee3466", "parent_id", "00f067aa0ba902b7", "name", "SELECT * FROM inventory", "duration_ms", 12.8, "attributes", obj("db.system", "postgresql", "db.rows", 4))));
    }

    private static Object fhirBundle() {
        return obj(
                "resourceType", "Bundle",
                "type", "searchset",
                "total", 1,
                "entry", List.of(obj(
                        "resource", obj(
                                "resourceType", "Patient",
                                "id", "pat-00129",
                                "active", true,
                                "name", List.of(obj("use", "official", "family", "Smith", "given", List.of("John", "Robert"))),
                                "gender", "male",
                                "birthDate", "1974-12-25"))));
    }

    private static Object ragChunks() {
        return obj("query", "How does JDogo compare to Avro?", "results", List.of(
                obj("doc_id", "doc_991", "score", 0.942, "text", "JDogo reaches 311 MB/s encode outperforming Avro.", "metadata", obj("source", "benchmark.md", "tokens", 85)),
                obj("doc_id", "doc_992", "score", 0.887, "text", "Avro requires schema generation and pre-compilation.", "metadata", obj("source", "architecture.md", "tokens", 64))));
    }

    private static Object agentSwarm() {
        return obj(
                "swarm_id", "swarm-alpha-7",
                "goal", "Generate financial quarterly summary",
                "agents", List.of(
                        obj("id", "agent-researcher", "role", "Research", "status", "DONE", "memory", obj("documents_read", 14)),
                        obj("id", "agent-writer", "role", "Author", "status", "RUNNING", "memory", obj("draft_words", 850))));
    }

    private static Object tensor3D() {
        return List.of(
                List.of(List.of(1.0, 2.0), List.of(3.0, 4.0)),
                List.of(List.of(5.0, 6.0), List.of(7.0, 8.0)));
    }

    private static List<Object> heteroArrays() {
        return List.of(
                List.of(1, 2, 3),
                obj("key", "val", "flag", true),
                List.of("alpha", "beta"),
                obj("name", "sample"));
    }

    private static Object siblingObjects() {
        Map<String, Object> root = new LinkedHashMap<>();
        for (int i = 1; i <= 10; i++) {
            root.put("module_" + i, obj("id", i, "status", "ONLINE", "uptime_s", i * 3600));
        }
        return root;
    }

    private static Object knowledgeGraph() {
        return obj(
                "nodes", List.of(
                        obj("id", "n1", "label", "JDogo", "type", "FORMAT"),
                        obj("id", "n2", "label", "Avro", "type", "FORMAT"),
                        obj("id", "n3", "label", "LLM", "type", "CONSUMER")),
                "edges", List.of(
                        obj("source", "n1", "target", "n3", "relation", "FEEDS_PROMPT"),
                        obj("source", "n2", "target", "n3", "relation", "REQUIRES_DECODE")));
    }

    private static Object workflowDag() {
        return obj(
                "workflow_id", "dag-etl-pipeline",
                "tasks", List.of(
                        obj("id", "extract", "depends_on", List.of(), "retries", 3),
                        obj("id", "transform", "depends_on", List.of("extract"), "retries", 1),
                        obj("id", "load", "depends_on", List.of("transform"), "retries", 2)));
    }

    private static Object jsonSchema() {
        return obj(
                "$schema", "https://json-schema.org/draft/2020-12/schema",
                "title", "Product",
                "type", "object",
                "properties", obj(
                        "productId", obj("type", "integer"),
                        "productName", obj("type", "string"),
                        "price", obj("type", "number", "exclusiveMinimum", 0)),
                "required", List.of("productId", "productName", "price"));
    }

    private static List<Object> hetero() {
        String[] pool = {"id", "name", "email", "phone", "city", "age", "vip", "notes", "score", "tags"};
        Random r = new Random(9);
        List<Object> rows = new ArrayList<>(60);
        for (int i = 0; i < 60; i++) {
            Map<String, Object> m = new LinkedHashMap<>();
            m.put("id", i);
            for (String k : pool) {
                if (k.equals("id") || r.nextInt(3) != 0) continue;
                m.put(k, switch (k) {
                    case "name" -> FIRST[r.nextInt(FIRST.length)];
                    case "email" -> "u" + i + "@example.com";
                    case "phone" -> "+49" + (1000000 + r.nextInt(8999999));
                    case "city" -> CITY[r.nextInt(CITY.length)];
                    case "age" -> 18 + r.nextInt(60);
                    case "vip" -> r.nextBoolean();
                    case "notes" -> "note " + r.nextInt(100);
                    case "score" -> Math.round(r.nextDouble() * 1000) / 10.0;
                    default -> List.of("a", "b");
                });
            }
            rows.add(m);
        }
        return rows;
    }

    private static List<Object> mixedColumn() {
        List<Object> rows = new ArrayList<>(48);
        Object[] vals = {1, "two", true, null, obj("k", "v"), Arrays.asList(1, 2), 3.5, "x"};
        for (int i = 0; i < 48; i++) rows.add(obj("id", i, "value", vals[i % vals.length], "label", "row-" + i));
        return rows;
    }

    private static Object dynamicKeys() {
        Random r = new Random(10);
        Map<String, Object> m = new LinkedHashMap<>();
        for (int i = 0; i < 200; i++) m.put("user-" + (7000 + i), obj("plan", r.nextBoolean() ? "free" : "pro", "seats", 1 + r.nextInt(20), "active", r.nextBoolean()));
        return m;
    }

    private static Object config() {
        return obj(
                "service", "payments-api", "version", "3.14.2", "port", 8443, "debug", false,
                "tls", obj("enabled", true, "min_version", "1.3", "ciphers", List.of("TLS_AES_128_GCM_SHA256", "TLS_AES_256_GCM_SHA384")),
                "limits", obj("rps", 1200, "burst", 300, "timeout_ms", 2500),
                "upstreams", List.of(obj("name", "ledger", "url", "https://ledger.internal:9000", "retries", 3), obj("name", "fraud", "url", "https://fraud.internal:9100", "retries", 1)),
                "feature_flags", obj("new_checkout", true, "beta_ui", false, "max_cart", 50),
                "owner", null);
    }

    private static List<Object> ragSparse() {
        List<Object> rows = new ArrayList<>(40);
        for (int i = 0; i < 40; i++) {
            rows.add(obj(
                    "chunk_id", i,
                    "text", "Sample chunk text " + i,
                    "embedding", (i % 3 == 0) ? List.of(0.12, 0.45, -0.67) : null));
        }
        return rows;
    }

    private static List<Object> interleavedTypes() {
        List<Object> rows = new ArrayList<>(40);
        for (int i = 0; i < 40; i++) {
            if (i % 2 == 0) {
                rows.add(obj("kind", "METRIC", "metric_name", "cpu_usage", "val", 78.4));
            } else {
                rows.add(obj("kind", "ALERT", "severity", "WARNING", "msg", "High CPU threshold exceeded"));
            }
        }
        return rows;
    }

    private static List<Object> nestedPrimitives() {
        List<Object> rows = new ArrayList<>(20);
        for (int i = 0; i < 20; i++) {
            rows.add(obj(
                    "id", i,
                    "tags", List.of("tagA", "tagB", "tagC"),
                    "counts", List.of(10, 20, 30),
                    "flags", List.of(true, false, true)));
        }
        return rows;
    }

    private static List<Object> nullInArray() {
        return List.of(
                Arrays.asList(1, null, 2, null, 3),
                Arrays.asList("a", null, "b", null),
                Arrays.asList(null, true, false, null));
    }

    private static Object emptyNested() {
        return obj(
                "empty_map", new LinkedHashMap<>(),
                "empty_list", new ArrayList<>(),
                "nested_empty", obj("inner_map", new LinkedHashMap<>(), "inner_list", new ArrayList<>()));
    }

    private static List<Object> partialSchema() {
        List<Object> rows = new ArrayList<>(60);
        for (int i = 0; i < 60; i++) {
            Map<String, Object> m = obj("id", i, "common", "data_" + i);
            if (i >= 30) {
                m.put("extended_attr", "ext_" + i);
                m.put("bonus_metric", i * 1.5);
            }
            rows.add(m);
        }
        return rows;
    }

    private static Object deeplyMixed() {
        return List.of(
                obj("arr", List.of(obj("inner_arr", List.of(1, 2, 3)))),
                obj("arr", List.of(obj("inner_arr", List.of(4, 5, 6)))));
    }

    private static List<Object> variantRecords() {
        return List.of(
                obj("type", "IMAGE", "url", "https://img.example.com/1.jpg", "width", 1920, "height", 1080),
                obj("type", "TEXT", "body", "Hello world narrative", "word_count", 3),
                obj("type", "AUDIO", "duration_sec", 45.2, "sample_rate", 44100));
    }

    private static List<Object> keySuperset() {
        Random r = new Random(22);
        List<Object> rows = new ArrayList<>(50);
        for (int i = 0; i < 50; i++) {
            Map<String, Object> m = new LinkedHashMap<>();
            m.put("id", i);
            for (int k = 1; k <= 20; k++) {
                if (r.nextInt(4) == 0) m.put("k" + k, "val_" + k);
            }
            rows.add(m);
        }
        return rows;
    }

    private static List<Object> arrayMapsAndScalars() {
        return List.of(100, obj("name", "Alice"), 200, obj("name", "Bob"), "literal_str");
    }

    private static List<Object> singletonLists() {
        return List.of(List.of(1), List.of(2), List.of(3), List.of(4));
    }

    private static Object ragMetadataMap() {
        Map<String, Object> m = new LinkedHashMap<>();
        for (int i = 0; i < 50; i++) {
            m.put("meta_key_" + i, (i % 2 == 0) ? (Object) ("val_" + i) : (Object) (i * 10));
        }
        return m;
    }

    private static List<Object> matrixRagged() {
        return List.of(
                List.of(1, 2),
                List.of(3, 4, 5, 6),
                List.of(7),
                List.of(8, 9, 10));
    }

    private static List<Object> multitypeTuples() {
        return List.of(
                List.of("GET", 200, 14.5, true),
                List.of("POST", 201, 88.2, true),
                List.of("DELETE", 404, 2.1, false));
    }

    private static Object numericKeys() {
        return obj("101", "Item A", "102", "Item B", "200", "Status OK", "404", "Not Found");
    }

    private static List<Object> booleansAndStrings() {
        return List.of(
                obj("id", 1, "flag", true),
                obj("id", 2, "flag", "true"),
                obj("id", 3, "flag", false),
                obj("id", 4, "flag", "false"));
    }

    private static List<Object> numbersAndStrings() {
        return List.of(
                obj("id", 1, "value", 123),
                obj("id", 2, "value", "123"),
                obj("id", 3, "value", 45.6),
                obj("id", 4, "value", "45.6"));
    }

    private static List<Object> nullAndStringNull() {
        return List.of(
                obj("id", 1, "value", null),
                obj("id", 2, "value", "null"),
                obj("id", 3, "value", "None"));
    }

    private static List<Object> emptyStringVsNull() {
        return List.of(
                obj("id", 1, "value", ""),
                obj("id", 2, "value", null),
                obj("id", 3, "value", "   "));
    }

    private static List<Object> sparseMatrix() {
        List<Object> rows = new ArrayList<>(20);
        for (int r = 0; r < 20; r++) {
            List<Object> col = new ArrayList<>(20);
            for (int c = 0; c < 20; c++) {
                col.add((r == c) ? (r + 1.0) : 0.0);
            }
            rows.add(col);
        }
        return rows;
    }

    private static List<Object> specialStrings() {
        String[] s = {"a,b,c", "x|y|z", "he said \"hi\"", "back\\slash", "line1\nline2", "tab\there", "key: value", "[brackets]", "{braces}", "@header,like", "#hash", "- dash item", "~tilde", "a=b;c=d", "semi;colon", "slash/slash", "mixed, \"quote\" | pipe \\ end"};
        List<Object> rows = new ArrayList<>(s.length);
        for (int i = 0; i < s.length; i++) rows.add(obj("id", i, "text", s[i], "note", "plain"));
        return rows;
    }

    private static List<Object> ambiguousStrings() {
        String[] s = {"null", "true", "false", "123", "007", "1e5", "-0", "3.0", "", " padded ", "0x1F", "NaN", "Infinity", "~", "[]", "{}"};
        List<Object> rows = new ArrayList<>(s.length);
        for (int i = 0; i < s.length; i++) rows.add(obj("id", i, "value", s[i]));
        return rows;
    }

    private static List<Object> unicode() {
        String[] s = {"こんにちは世界", "مرحبا بالعالم", "Zażółć gęślą jaźń", "naïve café résumé", "😀🚀🔥", "👩‍💻 family 👨‍👩‍👧", "e\u0301 (combining)", "Привет, мир", "한국어 텍스트", "\u200bzero-width"};
        List<Object> rows = new ArrayList<>(s.length);
        for (int i = 0; i < s.length; i++) rows.add(obj("id", i, "text", s[i]));
        return rows;
    }

    private static List<Object> numbers() {
        List<Object> rows = new ArrayList<>();
        Object[] vals = {
                new BigInteger("9007199254740993"), Long.MAX_VALUE, Long.MIN_VALUE, new BigDecimal("1e308"), new BigDecimal("0.0000001"),
                new BigDecimal("123456789.123456789"), -5, 0, new BigDecimal("3.0"), 3, new BigDecimal("0.1"), new BigDecimal("1.7976931348623157E308")};
        for (int i = 0; i < vals.length; i++) rows.add(obj("id", i, "n", vals[i]));
        return rows;
    }

    private static List<Object> oddKeys() {
        List<Object> rows = new ArrayList<>();
        for (int i = 0; i < 4; i++) {
            rows.add(obj("a.b", i, "with space", "s" + i, "ключ", "u" + i, "colon:key", i * 2, "", "empty-key-" + i, "123", i, "@id", "at" + i, "~tilde", "t" + i, "dash-key", i));
        }
        return rows;
    }

    private static List<Object> longText() {
        String para = "JDogo reduces repeated structure so a model reads data, not syntax. In production traces, most tokens go to field names, quotes and braces.\nEvery row repeats them, which is why compact tabular encodings help. ";
        List<Object> rows = new ArrayList<>(10);
        for (int i = 0; i < 10; i++) rows.add(obj("id", i, "title", "Article " + i, "body", para.repeat(2 + i % 3) + "Item " + i + "."));
        return rows;
    }

    private static List<Object> delimiterStorm() {
        return List.of(
                obj("hazard", ",;{}[]@=^~:"),
                obj("hazard", "][}{;;,,::^^~~@@=="),
                obj("hazard", "a,b;c{d}e[f]g@h=i^j~k:l"));
    }

    private static List<Object> backslashHell() {
        return List.of(
                obj("escapes", "\\\\"),
                obj("escapes", "\\\"quoted\\\""),
                obj("escapes", "line1\nline2\ttab\rreturn"),
                obj("escapes", "\u0000\u001F"));
    }

    private static List<Object> rleCaratLiteral() {
        return List.of(
                obj("id", 1, "symbol", "^"),
                obj("id", 2, "symbol", "^"),
                obj("id", 3, "symbol", "^^^"));
    }

    private static List<Object> tildeLiteral() {
        return List.of(
                obj("id", 1, "mark", "~"),
                obj("id", 2, "mark", "~~"),
                obj("id", 3, "mark", "~home"));
    }

    private static List<Object> atLiteral() {
        return List.of(
                obj("id", 1, "handle", "@admin"),
                obj("id", 2, "handle", "@@"),
                obj("id", 3, "handle", "@"));
    }

    private static List<Object> scientificNotation() {
        return List.of(
                obj("val", 1.23E-10),
                obj("val", 6.022e23),
                obj("val", -9.99e+99),
                obj("val", 1.0e-300));
    }

    private static List<Object> highPrecisionDecimal() {
        return List.of(
                obj("pi", new BigDecimal("3.141592653589793238462643383279502884197169399375105820974944592307816406286")),
                obj("e", new BigDecimal("2.718281828459045235360287471352662497757247093699959574966967627724076630353")));
    }

    private static List<Object> bigintMassive() {
        return List.of(
                obj("big1", new BigInteger("999999999999999999999999999999999999999999999999999999999999")),
                obj("big2", new BigInteger("-123456789012345678901234567890123456789012345678901234567890")));
    }

    private static List<Object> whitespaceKeys() {
        return List.of(
                obj("  spaced_key  ", 1, "\tleading_tab", 2, "trailing_newline\n", 3));
    }

    private static List<Object> surrogatePairs() {
        return List.of(
                obj("id", 1, "emoji", "👨‍👩‍👧‍👦"),
                obj("id", 2, "emoji", "🏴󠁧󠁢󠁳󠁣󠁴󠁿"),
                obj("id", 3, "emoji", "𠜎𠜱𠝹𠱓"));
    }

    private static List<Object> controlChars() {
        return List.of(
                obj("ctrl", "\u0001\u0002\u0003\u0004"),
                obj("ctrl", "\u001b[31mred\u001b[0m"));
    }

    private static List<Object> singleCharTokens() {
        return List.of(
                obj("char", "0"),
                obj("char", "1"),
                obj("char", "t"),
                obj("char", "f"),
                obj("char", "-"),
                obj("char", "+"),
                obj("char", "a"));
    }
}
