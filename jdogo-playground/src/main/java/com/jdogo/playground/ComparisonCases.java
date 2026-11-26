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

    public record Case(String id, String group, String title, String description, String set, boolean large, Supplier<Object> data) {
        public Case(String id, String group, String title, String description, boolean large, Supplier<Object> data) {
            this(id, group, title, description, BENCHMARK_IDS.contains(id) ? "benchmark" : "correctness", large, data);
        }
    }

    /**
     * Realistic production payloads (about 60 cases). Token, size, gzip and speed
     * figures come from this set only. All other cases belong to the "correctness" set.
     */
    public static final Set<String> BENCHMARK_IDS = Set.of(
        // 1. Tabular (12 cases)
        "t_flat_100", "t_flat_2000", "t_wide_30", "t_wide_60", "t_timeseries", "t_sparse_20",
        "t_sensor_telemetry", "t_financial_blotter", "t_server_logs", "t_ecommerce_skus",
        "t_user_directory", "t_geo_tracking",
        // 2. Nested & Hierarchical (13 cases)
        "n_orders", "n_patients", "n_chat", "n_matrix", "n_github_pr", "n_k8s_manifest",
        "n_aws_iam", "n_graphql_resp", "n_invoice_nested", "n_otel_trace", "n_fhir_bundle",
        "n_rag_chunks", "n_agent_swarm",
        // 3. Irregular & Mixed (2 cases)
        "i_config", "i_rag_sparse",
        // 5. Global & Multi-Lingual (8 cases)
        "g_arabic_ledger", "g_arabic_ehr", "g_cjk_simplified_ecommerce", "g_cjk_traditional_stocks",
        "g_cjk_japanese_logistics", "g_cjk_korean_saas", "g_hindi_upi_ledger", "g_multilingual_trade",
        // 6. AI Agents & Reasoning (12 cases)
        "a_tool_call_def", "a_tool_call_trace", "a_cot_reasoning", "a_react_loop",
        "a_rag_vector_search", "a_git_unified_diff", "a_ast_expression_tree", "a_swarm_consensus",
        "a_llm_token_usage", "a_guardrail_moderation", "a_persistent_agent_memory", "a_agent_execution_dag",
        // 7. Enterprise & Scale (13 cases)
        "s_l2_orderbook", "s_kafka_batch", "s_fix_protocol", "s_enterprise_invoice",
        "s_otel_distributed_trace", "s_k8s_cluster_state", "s_db_ddl_metadata", "s_netflow_telemetry",
        "s_cloud_iam_policy", "s_ecommerce_cart", "s_hospital_ehr_history", "s_iso8583_card_stream",
        "s_telecom_cdr"
    );

    private static final ObjectMapper MAPPER = new ObjectMapper();
    private static final List<Case> CASES = new ArrayList<>(200);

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
        // ============================================================ 5. Global & Multi-Lingual (35 cases)
        add("g_arabic_ledger", "Global & Multi-Lingual", "Arabic financial ledger", "Ledger with Arabic column names, client names, SAR/AED currency.", false, ComparisonCases::arabicLedger);
        add("g_arabic_tashkeel", "Global & Multi-Lingual", "Arabic diacritics & Tashkeel", "Arabic text with full Harakat/diacritics marks.", false, ComparisonCases::arabicTashkeel);
        add("g_arabic_punctuation", "Global & Multi-Lingual", "Arabic punctuation & digits", "Arabic comma ،, semicolon ؛, question mark ؟, Eastern Arabic digits ١٢٣.", false, ComparisonCases::arabicPunctuation);
        add("g_arabic_ehr", "Global & Multi-Lingual", "Arabic clinic EHR health records", "Patient medical diagnosis and lab observations in Arabic.", false, ComparisonCases::arabicEhr);
        add("g_cjk_simplified_ecommerce", "Global & Multi-Lingual", "Chinese Simplified e-commerce", "Order records with Chinese product titles, customer names, and courier status.", false, ComparisonCases::cjkSimplifiedEcommerce);
        add("g_cjk_traditional_stocks", "Global & Multi-Lingual", "Chinese Traditional stock order book", "Hang Seng stock exchange order book with bid/ask quotes and company names.", false, ComparisonCases::cjkTraditionalStocks);
        add("g_cjk_japanese_logistics", "Global & Multi-Lingual", "Japanese logistics tracking", "Tracking events with Kanji, Hiragana, Katakana, and Japanese postal addresses.", false, ComparisonCases::cjkJapaneseLogistics);
        add("g_cjk_japanese_telemetry", "Global & Multi-Lingual", "Japanese weather sensor telemetry", "IoT weather stations reporting temperature, humidity, pressure in Japanese.", false, ComparisonCases::cjkJapaneseTelemetry);
        add("g_cjk_korean_saas", "Global & Multi-Lingual", "Korean SaaS subscription metrics", "Korean tenant metrics, subscription tiers, and payment status in Hangul.", false, ComparisonCases::cjkKoreanSaas);
        add("g_cjk_korean_gaming", "Global & Multi-Lingual", "Korean gaming leaderboard", "MMORPG player stats with character class, guild name, and items in Hangul.", false, ComparisonCases::cjkKoreanGaming);
        add("g_hindi_upi_ledger", "Global & Multi-Lingual", "Hindi / Devanagari UPI ledger", "Indian UPI banking transactions in Devanagari script.", false, ComparisonCases::hindiUpiLedger);
        add("g_thai_hospitality", "Global & Multi-Lingual", "Thai hotel reservation records", "Hospitality reservations in Bangkok with Thai guest and room descriptions.", false, ComparisonCases::thaiHospitality);
        add("g_vietnamese_invoice", "Global & Multi-Lingual", "Vietnamese e-invoice with tonal marks", "Invoices with complex Vietnamese tonal diacritics and VNĐ currency.", false, ComparisonCases::vietnameseInvoice);
        add("g_cyrillic_telemetry", "Global & Multi-Lingual", "Cyrillic server telemetry", "Cloud server metrics and diagnostic logs in Russian Cyrillic.", false, ComparisonCases::cyrillicTelemetry);
        add("g_greek_scientific", "Global & Multi-Lingual", "Greek astronomy dataset", "Observational astronomy catalog with Greek stellar classifications and notes.", false, ComparisonCases::greekScientific);
        add("g_hebrew_bidi", "Global & Multi-Lingual", "Hebrew financial transactions", "Bank transactions with Hebrew descriptions and account titles.", false, ComparisonCases::hebrewBidi);
        add("g_multilingual_trade", "Global & Multi-Lingual", "Cross-border multilingual trade", "Single rows combining English, Arabic, Chinese, and Spanish.", false, ComparisonCases::multilingualTrade);
        add("g_turkish_casing", "Global & Multi-Lingual", "Turkish dotted & dotless I", "Turkish vocabulary testing dotted 'İ' and dotless 'ı' case pairs.", false, ComparisonCases::turkishCasing);
        add("g_german_compounds", "Global & Multi-Lingual", "German compound words with umlauts", "Lengthy German compound nouns with ä, ö, ü, and ß.", false, ComparisonCases::germanCompounds);
        add("g_french_legal", "Global & Multi-Lingual", "French legal contract extracts", "Corporate legal terminology with acute, grave, and circumflex accents.", false, ComparisonCases::frenchLegal);
        add("g_spanish_inverted", "Global & Multi-Lingual", "Spanish inverted punctuation", "Sentences with ¿, ¡, ñ, and acute accent markers.", false, ComparisonCases::spanishInverted);
        add("g_polish_ogonek", "Global & Multi-Lingual", "Polish nasal vowels & ogonek", "Polish phrases with ą, ę, ś, ć, ż, ź, and ł.", false, ComparisonCases::polishOgonek);
        add("g_scandinavian_chars", "Global & Multi-Lingual", "Scandinavian vowels (Å, Ä, Ö, Ø, Æ)", "Nordic geographic locations with Danish, Norwegian, and Swedish vowels.", false, ComparisonCases::scandinavianChars);
        add("g_currency_symbols", "Global & Multi-Lingual", "Global currency symbols matrix", "Transactions using $, €, £, ¥, ₹, ﷼, ₪, ₩, ₫, ฿, ₽, and ₴.", false, ComparisonCases::currencySymbols);
        add("g_unicode_math", "Global & Multi-Lingual", "Mathematical symbols & Greek operators", "Expressions using ∑, ∏, ∫, √, ∞, ≈, ≠, ≤, ≥, α, β, γ, λ, π.", false, ComparisonCases::unicodeMath);
        add("g_bidi_controls", "Global & Multi-Lingual", "BiDi directional control marks", "Strings embedding \\u200E (LRM), \\u200F (RLM), \\u202A-\\u202E directional marks.", false, ComparisonCases::bidiControls);
        add("g_zwj_sequences", "Global & Multi-Lingual", "Zero-Width Joiner (ZWJ) emojis", "Complex emoji sequences using U+200D (professions, flags, families).", false, ComparisonCases::zwjSequences);
        add("g_arabic_classical_poetry", "Global & Multi-Lingual", "Classical Arabic poetry verses", "Verses with intricate metrical Harakat and rhyme schemes.", false, ComparisonCases::arabicClassicalPoetry);
        add("g_cjk_classical_poetry", "Global & Multi-Lingual", "Classical Chinese Tang poetry", "Five-character and seven-character regulated Tang poetry verses.", false, ComparisonCases::cjkClassicalPoetry);
        add("g_japanese_kana_mixed", "Global & Multi-Lingual", "Mixed Full-width & Half-width Kana", "Records mixing Zenkaku Kanji/Kana and Hankaku Katakana.", false, ComparisonCases::japaneseKanaMixed);
        add("g_mixed_bidi_numbers", "Global & Multi-Lingual", "RTL text with embedded phone numbers", "Arabic sentences with Latin digits, plus signs, and phone numbers.", false, ComparisonCases::mixedBidiNumbers);
        add("g_multilingual_dates", "Global & Multi-Lingual", "Multilingual multi-calendar dates", "Timestamps formatted in Gregorian, Hijri, and Thai Buddhist calendars.", false, ComparisonCases::multilingualDates);
        add("g_multilingual_taxonomy", "Global & Multi-Lingual", "6-Language product taxonomy", "Categories translated in English, Arabic, Chinese, Japanese, French, Spanish.", false, ComparisonCases::multilingualTaxonomy);
        add("g_asian_addresses", "Global & Multi-Lingual", "Asian postal address structures", "Hierarchical address records from Japan, South Korea, and Taiwan.", false, ComparisonCases::asianAddresses);
        add("g_emoji_status_matrix", "Global & Multi-Lingual", "Unicode status indicators", "Operations matrix with status icons 🟢, 🔴, 🟡, ⚠️, 🚀, 🛡️, ⚙️.", false, ComparisonCases::emojiStatusMatrix);

        // ============================================================ 6. AI Agents & Reasoning (25 cases)
        add("a_tool_call_def", "AI Agents & Reasoning", "Tool call function schema", "Function declaration with parameter schema, types, and descriptions.", false, ComparisonCases::toolCallDef);
        add("a_tool_call_trace", "AI Agents & Reasoning", "Tool execution trace", "Invocation trace with tool_name, arguments JSON, latency_ms, and stdout.", false, ComparisonCases::toolCallTrace);
        add("a_cot_reasoning", "AI Agents & Reasoning", "Chain-of-Thought structured trace", "Explicit reasoning steps: thought, hypothesis, verification, decision.", false, ComparisonCases::cotReasoning);
        add("a_react_loop", "AI Agents & Reasoning", "ReAct loop iterations", "Iterative cycle of Action -> Observation -> Action -> Observation -> Finish.", false, ComparisonCases::reactLoop);
        add("a_rag_vector_search", "AI Agents & Reasoning", "RAG vector retrieval top-K", "Query embedding search results with chunk IDs, scores, and 64D vectors.", false, ComparisonCases::ragVectorSearch);
        add("a_git_unified_diff", "AI Agents & Reasoning", "Git unified diff hunk payload", "Structured diff with old/new paths, hunk headers, and patch additions/deletions.", false, ComparisonCases::gitUnifiedDiff);
        add("a_ast_expression_tree", "AI Agents & Reasoning", "Code Abstract Syntax Tree (AST)", "AST tree with BinaryExpression, Identifier, Literal, and operator nodes.", false, ComparisonCases::astExpressionTree);
        add("a_swarm_consensus", "AI Agents & Reasoning", "Multi-agent swarm consensus", "Voting protocol across 5 autonomous agents with rationale and weights.", false, ComparisonCases::swarmConsensus);
        add("a_llm_token_usage", "AI Agents & Reasoning", "Token accounting ledger", "Detailed token metrics: prompt, completion, cached, reasoning, and costs.", false, ComparisonCases::llmTokenUsage);
        add("a_guardrail_moderation", "AI Agents & Reasoning", "AI safety guardrail report", "Moderation scores across toxicity, hate speech, PII, and jailbreaks.", false, ComparisonCases::guardrailModeration);
        add("a_persistent_agent_memory", "AI Agents & Reasoning", "Agent episodic memory store", "Key-value memory context containing user preferences and past facts.", false, ComparisonCases::persistentAgentMemory);
        add("a_agent_execution_dag", "AI Agents & Reasoning", "Agent plan execution DAG", "Directed acyclic task plan with dependencies, prerequisites, and retry rules.", false, ComparisonCases::agentExecutionDag);
        add("a_structured_function_output", "AI Agents & Reasoning", "Strict structured function output", "JSON Schema conforming object response with strict typed constraints.", false, ComparisonCases::structuredFunctionOutput);
        add("a_code_gen_artifact", "AI Agents & Reasoning", "Code generation artifact", "Synthesized source file with language, diagnostics, and test execution results.", false, ComparisonCases::codeGenArtifact);
        add("a_reflection_correction", "AI Agents & Reasoning", "Self-reflection & error fix", "Diagnostic trace showing error capture, root-cause analysis, and patch applied.", false, ComparisonCases::reflectionCorrection);
        add("a_rag_citation_map", "AI Agents & Reasoning", "RAG source citation spans", "Document references with URL, title, byte start/end offsets, and text snippet.", false, ComparisonCases::ragCitationMap);
        add("a_model_hyperparameters", "AI Agents & Reasoning", "Model generation hyperparameters", "Sampling configs: temperature, top_p, presence_penalty, frequency_penalty.", false, ComparisonCases::modelHyperparameters);
        add("a_conversation_branching", "AI Agents & Reasoning", "Branching conversation tree", "Message history tree with alternative forks, parent IDs, and branch timestamps.", false, ComparisonCases::conversationBranching);
        add("a_semantic_cache_entry", "AI Agents & Reasoning", "Semantic prompt cache record", "Cached inference result with query vector hash, similarity score, and TTL.", false, ComparisonCases::semanticCacheEntry);
        add("a_agent_capability_manifest", "AI Agents & Reasoning", "Agent capability manifest", "Available tools, system instructions, authentication scopes, and fallback models.", false, ComparisonCases::agentCapabilityManifest);
        add("a_eval_benchmark_suite", "AI Agents & Reasoning", "LLM evaluation benchmark result", "Eval questions, reference answers, candidate completions, and judge score.", false, ComparisonCases::evalBenchmarkSuite);
        add("a_finetune_chat_sample", "AI Agents & Reasoning", "Instruction fine-tuning chat sample", "Supervised fine-tuning message thread formatted for training datasets.", false, ComparisonCases::finetuneChatSample);
        add("a_runtime_stack_dump", "AI Agents & Reasoning", "Agent runtime exception dump", "Execution stack frames, local variable inspection, and thread identifiers.", false, ComparisonCases::runtimeStackDump);
        add("a_agent_handoff_event", "AI Agents & Reasoning", "Multi-agent handoff event", "Triage agent transferring user intent and ticket state to specialist agent.", false, ComparisonCases::agentHandoffEvent);
        add("a_streaming_delta_chunk", "AI Agents & Reasoning", "SSE streaming LLM token chunk", "Chunk event with delta text, token index, logprobs, and finish_reason.", false, ComparisonCases::streamingDeltaChunk);

        // ============================================================ 7. Enterprise & Scale (25 cases)
        add("s_flat_10000", "Enterprise & Scale", "Flat table, 10,000 rows", "High-volume stress test verifying throughput at 10k uniform records.", true, () -> flatRows(10000));
        add("s_wide_200", "Enterprise & Scale", "Wide table, 200 columns", "25 rows x 200 columns of mixed numeric and string enterprise telemetry.", false, () -> wide(200, 25));
        add("s_deep_64", "Enterprise & Scale", "Single object, 64 levels deep", "Maximum nesting recursion depth test at the 64-level security boundary.", false, () -> deep(64));
        add("s_l2_orderbook", "Enterprise & Scale", "Financial Level-2 order book depth", "Order book with 100 bid levels and 100 ask levels (price, size, order_count).", false, ComparisonCases::l2OrderBook);
        add("s_kafka_batch", "Enterprise & Scale", "Kafka message batch envelope", "Partitioned batch wrapper with offsets, epoch timestamps, headers, and payload.", false, ComparisonCases::kafkaBatch);
        add("s_fix_protocol", "Enterprise & Scale", "Financial FIX protocol trade report", "Execution report translating FIX 4.4 tags (ClOrdID, Symbol, Side, Price).", false, ComparisonCases::fixProtocol);
        add("s_enterprise_invoice", "Enterprise & Scale", "Complex enterprise billing invoice", "Invoice with 50 line items, multi-jurisdiction tax lines, and discount tiers.", false, ComparisonCases::enterpriseInvoice);
        add("s_otel_distributed_trace", "Enterprise & Scale", "OpenTelemetry 50-span trace tree", "Distributed trace with 50 spans, parent IDs, timing, and error logs.", false, ComparisonCases::otelDistributedTrace);
        add("s_k8s_cluster_state", "Enterprise & Scale", "Kubernetes cluster state snapshot", "Deployments, replica sets, pods, and container conditions.", false, ComparisonCases::k8sClusterState);
        add("s_db_ddl_metadata", "Enterprise & Scale", "RDBMS database schema metadata", "Schema definition with tables, columns, primary/foreign keys, and indexes.", false, ComparisonCases::dbDdlMetadata);
        add("s_netflow_telemetry", "Enterprise & Scale", "Cisco NetFlow v9 telemetry records", "IP network traffic records: src/dst IP, ports, proto, packets, bytes, TCP flags.", false, ComparisonCases::netflowTelemetry);
        add("s_cloud_iam_policy", "Enterprise & Scale", "Multi-statement cloud IAM policy", "IAM policy with 20 statement blocks, conditions, principals, and resource ARNs.", false, ComparisonCases::cloudIamPolicy);
        add("s_raft_log_entries", "Enterprise & Scale", "Raft consensus replicated log", "Consensus log containing term numbers, commit indices, and state machine ops.", false, ComparisonCases::raftLogEntries);
        add("s_service_mesh_routes", "Enterprise & Scale", "Envoy service mesh routing config", "Virtual host routes with prefix matches, weight clusters, and retry policies.", false, ComparisonCases::serviceMeshRoutes);
        add("s_ecommerce_cart", "Enterprise & Scale", "Multi-currency shopping cart", "Cart with coupons, tiered discounts, localized taxes, and shipping estimates.", false, ComparisonCases::ecommerceCart);
        add("s_hospital_ehr_history", "Enterprise & Scale", "Longitudinal hospital EHR history", "Patient encounter history with ICD-10 diagnosis codes and medication schedules.", false, ComparisonCases::hospitalEhrHistory);
        add("s_sensor_grid_50", "Enterprise & Scale", "Power grid 50-substation sensor telemetry", "Telemetry from 50 electrical grid nodes with 3-phase voltage and power factor.", false, ComparisonCases::sensorGrid50);
        add("s_cdn_purge_audit", "Enterprise & Scale", "CDN edge cache purge audit log", "Purge batch records with 200 URL wildcard patterns and completion latencies.", false, ComparisonCases::cdnPurgeAudit);
        add("s_iso8583_card_stream", "Enterprise & Scale", "ISO 8583 banking card auth stream", "Payment authorization messages with MTI, processing codes, and PAN masks.", false, ComparisonCases::iso8583CardStream);
        add("s_cicd_pipeline_run", "Enterprise & Scale", "CI/CD matrix build execution state", "Pipeline execution with 20 matrix jobs, step timings, and artifact digests.", false, ComparisonCases::cicdPipelineRun);
        add("s_elasticsearch_dsl", "Enterprise & Scale", "Elasticsearch search request DSL", "Query DSL with bool filter must/should clauses, nested aggregations, and script scoring.", false, ComparisonCases::elasticsearchDsl);
        add("s_jwt_claims_envelope", "Enterprise & Scale", "OAuth2/OIDC JWT token claims", "Decoded token claims with issuer, audience, roles array, and tenant permissions.", false, ComparisonCases::jwtClaimsEnvelope);
        add("s_warehouse_picklist", "Enterprise & Scale", "Automated warehouse robotics picklist", "Fulfillment pick order items with warehouse zone, aisle, bin, and barcode.", false, ComparisonCases::warehousePicklist);
        add("s_telecom_cdr", "Enterprise & Scale", "Cellular Call Detail Records (CDR)", "Call log records with IMSI, IMEI, originating/terminating cell towers, duration.", false, ComparisonCases::telecomCdr);
        add("s_energy_smart_meter", "Enterprise & Scale", "Smart meter 15-minute interval data", "96 interval demand intervals (kW, kVAR, power factor) for a 24-hour cycle.", false, ComparisonCases::energySmartMeter);

        // ============================================================ 8. Extreme Delimiters & Hazards (15 cases)
        add("h_delimiter_matrix", "Extreme Delimiters", "All syntax delimiters storm", "Cells containing ,;|{}[]()=:@?+^~\"\\\\ simultaneously.", false, ComparisonCases::delimiterMatrix);
        add("h_crlf_lf_mix", "Extreme Delimiters", "Mixed CRLF and LF newlines", "Strings with alternating \\r\\n, \\r, and \\n inside value cells.", false, ComparisonCases::crlfLfMix);
        add("h_whitespace_chaos", "Extreme Delimiters", "Leading, trailing & internal whitespace", "Cells with leading/trailing spaces, tabs, and non-breaking spaces \\u00A0.", false, ComparisonCases::whitespaceChaos);
        add("h_control_codes_all", "Extreme Delimiters", "All control codes (0x00-0x1F)", "Strings containing null byte \\u0000 and bell, backspace, formfeed codes.", false, ComparisonCases::controlCodesAll);
        add("h_bidi_override_hazards", "Extreme Delimiters", "BiDi directional override markers", "Characters \\u202E (RLO), \\u202D (LRO), \\u200E (LRM) attempting visual spoofing.", false, ComparisonCases::bidiOverrideHazards);
        add("h_astral_plane_surrogates", "Extreme Delimiters", "4-byte astral plane surrogate pairs", "Characters beyond BMP: \\uD808\\uDC00 (hieroglyphs) and \\uD835\\uDC00 (math script).", false, ComparisonCases::astralPlaneSurrogates);
        add("h_ieee754_edge_floats", "Extreme Delimiters", "IEEE-754 floating point extremes", "Values 0.0, -0.0, 1e-300, 1e300, and Float.MIN_NORMAL.", false, ComparisonCases::ieee754EdgeFloats);
        add("h_zero_width_bom", "Extreme Delimiters", "Zero-width spaces & Byte Order Marks", "Strings containing \\u200B (ZWSP), \\u200C (ZWNJ), and \\uFEFF (BOM).", false, ComparisonCases::zeroWidthBom);
        add("h_punctuation_only_keys", "Extreme Delimiters", "Keys consisting purely of punctuation", "Map keys named \",\", \";\", \"|\", \"@\", \"{}\", \"::\", \"--\".", false, ComparisonCases::punctuationOnlyKeys);
        add("h_extreme_repetition_token", "Extreme Delimiters", "1,000 repeating delimiter characters", "Long runs of literal ^, literal ~, and literal | characters.", false, ComparisonCases::extremeRepetitionToken);
        add("h_json_lookalike_strings", "Extreme Delimiters", "JSON-lookalike string values", "String fields containing unparsed JSON objects and arrays as raw text.", false, ComparisonCases::jsonLookalikeStrings);
        add("h_deep_empty_trees", "Extreme Delimiters", "Deeply nested empty containers", "Multi-level arrays containing empty maps and empty sub-arrays.", false, ComparisonCases::deepEmptyTrees);
        add("h_isolated_quotes_escapes", "Extreme Delimiters", "Isolated quotes and backslashes", "Cells containing bare \", bare \\\\, and combinations like \\\" and \\\\\\\\.", false, ComparisonCases::isolatedQuotesEscapes);
        add("h_unusual_numeric_strings", "Extreme Delimiters", "Ambiguous numeric string representations", "Strings formatted as '00123', '0x1A', '192.168.1.1', and '+1-800'.", false, ComparisonCases::unusualNumericStrings);
        add("h_jdogo_framing_injection", "Extreme Delimiters", "JDogo framing injection attempts", "Strings mimicking @headers, row pipes |, and ^ repeat markers.", false, ComparisonCases::jdogoFramingInjection);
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
        String set = BENCHMARK_IDS.contains(id) ? "benchmark" : "correctness";
        CASES.add(new Case(id, group, title, desc, set, large, data));
    }

    private static void add(String id, String group, String title, String desc, String set, boolean large, Supplier<Object> data) {
        CASES.add(new Case(id, group, title, desc, set, large, data));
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

    // ============================================================
    // 5. GLOBAL & MULTI-LINGUAL METHODS (35 methods)
    // ============================================================

    private static List<Object> arabicLedger() {
        return List.of(
            obj("رقم_الحساب", "SA-908123", "اسم_العميل", "شركة الأمل للتجارة والاستثمار", "الرصيد", 154200.75, "العملة", "SAR", "الحالة", "نشط"),
            obj("رقم_الحساب", "AE-441209", "اسم_العميل", "مؤسسة النور للتقنية المالية", "الرصيد", 89450.00, "العملة", "AED", "الحالة", "نشط"),
            obj("رقم_الحساب", "EG-110293", "اسم_العميل", "مكتبة الإسكندرية الرقمية", "الرصيد", 32000.50, "العملة", "EGP", "الحالة", "معلق"),
            obj("رقم_الحساب", "QA-772184", "اسم_العميل", "الدوحة للمقاولات العامة", "الرصيد", 450000.00, "العملة", "QAR", "الحالة", "نشط")
        );
    }

    private static List<Object> arabicTashkeel() {
        return List.of(
            obj("id", 1, "text", "مُحَمَّدٌ رَسُولُ اللَّهِ", "meaning", "Prophet Muhammad", "vowels", "Fatha, Damma, Kasra"),
            obj("id", 2, "text", "الْحَمْدُ لِلَّهِ رَبِّ الْعَالَمِينَ", "meaning", "Praise be to God", "vowels", "Full Tashkeel"),
            obj("id", 3, "text", "مَدْرَسَةٌ حَدِيثَةٌ جِدًّا", "meaning", "A very modern school", "vowels", "Tanween"),
            obj("id", 4, "text", "كِتَابٌ قَيِّمٌ وَمُفِيدٌ لِلْغَايَةِ", "meaning", "A valuable book", "vowels", "Shadda + Tanween")
        );
    }

    private static List<Object> arabicPunctuation() {
        return List.of(
            obj("id", 1, "item", "تفاح، برتقال، وموز؛ متوفرة في السوق؟", "eastern_digits", "١٢٣٤٥٦٧٨٩٠", "percentage", "٪٩٩.٩"),
            obj("id", 2, "item", "التقرير المالي؛ الربع الثالث، ٢٠٢٥؟", "eastern_digits", "٩٨٧٦٥٤٣٢١٠", "percentage", "٪٨٥.٠"),
            obj("id", 3, "item", "هل استلمت الشحنة، يا سيدي؛ أم لا؟", "eastern_digits", "١٠٢٠٣٠٤٠٥٠", "percentage", "٪١٠٠.٠")
        );
    }

    private static List<Object> arabicEhr() {
        return List.of(
            obj("رقم_الملف", 10042, "اسم_المريض", "خالد أحمد مصطفى", "العمر", 45, "التشخيص", "ارتفاع ضغط الدم الشرياني", "ضغط_الدم", "130/85", "الأدوية", "أملوديبين 5 ملغ"),
            obj("رقم_الملف", 10043, "اسم_المريض", "فاطمة عمر الزهراني", "العمر", 38, "التشخيص", "سكري النوع الثاني", "ضغط_الدم", "120/80", "الأدوية", "ميتفورمين 1000 ملغ"),
            obj("رقم_الملف", 10044, "اسم_المريض", "ياسر إبراهيم المنصور", "العمر", 52, "التشخيص", "التهاب المفاصل الروماتويدي", "ضغط_الدم", "125/82", "الأدوية", "ميثوتريكسات 15 ملغ")
        );
    }

    private static List<Object> cjkSimplifiedEcommerce() {
        return List.of(
            obj("订单号", "TB20261119001", "商品名称", "无线降噪头戴耳机", "买家姓名", "张伟", "成交总额", 899.00, "快递公司", "顺丰速运", "订单状态", "已签收"),
            obj("订单号", "TB20261119002", "商品名称", "智能机械键盘 RGB", "买家姓名", "王秀英", "成交总额", 459.50, "快递公司", "中通快递", "订单状态", "配送中"),
            obj("订单号", "TB20261119003", "商品名称", "超薄电竞显示器 4K 144Hz", "买家姓名", "李强", "成交总额", 2499.00, "快递公司", "京东物流", "订单状态", "已发货")
        );
    }

    private static List<Object> cjkTraditionalStocks() {
        return List.of(
            obj("證券代碼", "00700", "公司名稱", "騰訊控股有限公司", "恒生指數權重", "8.2%", "委買價", 388.40, "委賣價", 388.60, "成交量", 12500000),
            obj("證券代碼", "09988", "公司名稱", "阿里巴巴集團控股有限公司", "恒生指數權重", "6.5%", "委買價", 82.15, "委賣價", 82.20, "成交量", 18200000),
            obj("證券代碼", "00941", "公司名稱", "中國移動有限公司", "恒生指數權重", "4.1%", "委買價", 74.30, "委賣價", 74.35, "成交量", 9100000)
        );
    }

    private static List<Object> cjkJapaneseLogistics() {
        return List.of(
            obj("荷物番号", "4123-8890-1122", "お届け先", "東京都千代田区丸の内1-1-1", "受取人", "佐藤 健一", "配送業者", "ヤマト運輸", "ステータス", "配達完了"),
            obj("荷物番号", "4123-8890-1123", "お届け先", "大阪府大阪市北区梅田2-4-9", "受取人", "鈴木 美咲", "配送業者", "佐川急便", "ステータス", "配送中"),
            obj("荷物番号", "4123-8890-1124", "お届け先", "北海道札幌市中央区北1条西2丁目", "受取人", "高橋 翔太", "配送業者", "日本郵便", "ステータス", "持ち戻り")
        );
    }

    private static List<Object> cjkJapaneseTelemetry() {
        return List.of(
            obj("センサーID", "IOT-JP-TYO-01", "設置場所", "東京スカイツリー展望台", "気温_C", 18.4, "湿度_pct", 55.2, "気圧_hPa", 1013.25, "状態", "正常稼働中"),
            obj("センサーID", "IOT-JP-KIX-02", "設置場所", "関西国際空港連絡橋", "気温_C", 19.1, "湿度_pct", 62.0, "気圧_hPa", 1012.80, "状態", "正常稼働中"),
            obj("センサーID", "IOT-JP-FUK-03", "設置場所", "福岡タワー観測ステーション", "気温_C", 21.0, "湿度_pct", 58.5, "気圧_hPa", 1014.10, "状態", "正常稼働中")
        );
    }

    private static List<Object> cjkKoreanSaas() {
        return List.of(
            obj("고객ID", "KR-TENANT-882", "회사명", "주식회사 넥스트클라우드", "구독플랜", "엔터프라이즈", "결제상태", "결제완료", "월청구액_KRW", 2500000),
            obj("고객ID", "KR-TENANT-883", "회사명", "소프트웨어솔루션즈(주)", "구독플랜", "프로페셔널", "결제상태", "결제완료", "월청구액_KRW", 850000),
            obj("고객ID", "KR-TENANT-884", "회사명", "한국데이터인텔리전스", "구독플랜", "스타트업", "결제상태", "체납", "월청구액_KRW", 190000)
        );
    }

    private static List<Object> cjkKoreanGaming() {
        return List.of(
            obj("플레이어", "불멸의기사", "직업", "워리어", "레벨", 99, "전투력", 1458900, "길드명", "아스가르드", "랭킹", 1),
            obj("플레이어", "새벽의마법사", "직업", "메이지", "레벨", 98, "전투력", 1420100, "길드명", "아스가르드", "랭킹", 2),
            obj("플레이어", "그림자암살자", "직업", "로그", "레벨", 97, "전투력", 1395000, "길드명", "바람의나라", "랭킹", 3)
        );
    }

    private static List<Object> hindiUpiLedger() {
        return List.of(
            obj("लेनदेन_आईडी", "UPI/2026/08912389", "प्राप्तकर्ता", "राजेश कुमार शर्मा", "राशि_रुपये", 4500.0, "बैंक", "भारतीय स्टेट बैंक", "स्थिति", "सफल"),
            obj("लेनदेन_आईडी", "UPI/2026/08912390", "प्राप्तकर्ता", "प्रिया पटेल", "राशि_रुपये", 1250.5, "बैंक", "एचडीएफसी बैंक", "स्थिति", "सफल"),
            obj("लेनदेन_आईडी", "UPI/2026/08912391", "प्राप्तकर्ता", "अमित वर्मा", "राशि_रुपये", 890.0, "बैंक", "पंजाब नेशनल बैंक", "स्थिति", "प्रक्रियाधीन")
        );
    }

    private static List<Object> thaiHospitality() {
        return List.of(
            obj("รหัสการจอง", "TH-BKK-2026-901", "ชื่อผู้เข้าพัก", "สมชาย วงศ์สุวรรณ", "โรงแรม", "แกรนด์ พาเลซ สุขุมวิท", "ประเภทห้อง", "ดีลักซ์ วิวเมือง", "สถานะ", "เช็คอินเรียบร้อย"),
            obj("รหัสการจอง", "TH-BKK-2026-902", "ชื่อผู้เข้าพัก", "กานดา สุขสมบูรณ์", "โรงแรม", "ริเวอร์ไซด์ รีสอร์ท แอนด์ สปา", "ประเภทห้อง", "วิลล่า ริมน้ำ", "สถานะ", "ยืนยันการจอง"),
            obj("รหัสการจอง", "TH-BKK-2026-903", "ชื่อผู้เข้าพัก", "ธีรพงศ์ รัตนเดช", "โรงแรม", "พัทยา ซีวิว โฮเทล", "ประเภทห้อง", "สวีท มองเห็นทะเล", "สถานะ", "ชำระเงินแล้ว")
        );
    }

    private static List<Object> vietnameseInvoice() {
        return List.of(
            obj("Số hóa đơn", "HD-2026-8819", "Tên công ty", "Công ty TNHH Công nghệ Á Châu", "Địa chỉ", "Quận 1, Thành phố Hồ Chí Minh", "Tổng tiền_VND", 18500000, "Trạng thái", "Đã thanh toán"),
            obj("Số hóa đơn", "HD-2026-8820", "Tên công ty", "Tập đoàn Đầu tư & Phát triển Việt", "Địa chỉ", "Quận Cầu Giấy, Thành phố Hà Nội", "Tổng tiền_VND", 42000000, "Trạng thái", "Đã thanh toán"),
            obj("Số hóa đơn", "HD-2026-8821", "Tên công ty", "Thương mại & Dịch vụ Đà Nẵng", "Địa chỉ", "Quận Hải Châu, Thành phố Đà Nẵng", "Tổng tiền_VND", 7250000, "Trạng thái", "Chờ xử lý")
        );
    }

    private static List<Object> cyrillicTelemetry() {
        return List.of(
            obj("узел", "node-ru-central-1", "хост", "srv-db-master.internal", "загрузка_цп", 42.5, "память_мб", 64512, "статус", "РАБОТАЕТ"),
            obj("узел", "node-ru-central-2", "хост", "srv-db-replica.internal", "загрузка_цп", 28.1, "память_мб", 64512, "статус", "РАБОТАЕТ"),
            obj("узел", "node-ru-central-3", "хост", "srv-cache-redis.internal", "загрузка_цп", 15.3, "память_мб", 32768, "статус", "РАБОТАЕТ")
        );
    }

    private static List<Object> greekScientific() {
        return List.of(
            obj("αστέρας", "Σείριος Α (Sirius)", "φασματικός_τύπος", "A1V", "μέγεθος", -1.46, "απόσταση_λυ", 8.6, "παρατηρήσεις", "Λαμπρότερος αστέρας νυκτερινού ουρανού"),
            obj("αστέρας", "Κάνωπος (Canopus)", "φασματικός_τύπος", "F0II", "μέγεθος", -0.74, "απόσταση_λυ", 310.0, "παρατηρήσεις", "Υπεργίγαντας"),
            obj("αστέρας", "Αρκτούρος (Arcturus)", "φασματικός_τύπος", "K0III", "μέγεθος", -0.05, "απόσταση_λυ", 36.7, "παρατηρήσεις", "Ερυθρός γίγαντας Βοώτη")
        );
    }

    private static List<Object> hebrewBidi() {
        return List.of(
            obj("מספר_חשבון", "IL-012-998811", "שם_לקוח", "דוד כהן ושותפיו", "סכום_שח", 18450.00, "סוג_פעולה", "העברה בנקאית", "סטטוס", "אושר בהצלחה"),
            obj("מספר_חשבון", "IL-012-998812", "שם_לקוח", "שרה לוי בע\"מ", "סכום_שח", 9200.50, "סוג_פעולה", "זיכוי ספק", "סטטוס", "אושר בהצלחה"),
            obj("מספר_חשבון", "IL-012-998813", "שם_לקוח", "טכנולוגיות המחר", "סכום_שח", 45000.00, "סוג_פעולה", "חיוב ישיר", "סטטוס", "ממתין לאישור")
        );
    }

    private static List<Object> multilingualTrade() {
        return List.of(
            obj("trade_id", "TRD-881", "exporter", "Shenzhen Electronics Ltd (深圳市电子有限公司)", "importer", "مؤسسة الرياض للتوريدات الكهربائية", "item", "OLED Panels (شاشات أوليد)", "currency", "USD", "amount", 85000.0, "incoterm", "CIF Dammam (ميناء الدمام)"),
            obj("trade_id", "TRD-882", "exporter", "Bayerische Motoren Werke AG (München)", "importer", "Tokyo Auto Trading Corp (東京自動車トレーディング)", "item", "Electric Inverters (電気インバーター)", "currency", "EUR", "amount", 142000.0, "incoterm", "FOB Hamburg Port")
        );
    }

    private static List<Object> turkishCasing() {
        return List.of(
            obj("id", 1, "upper_dotted", "İSTANBUL", "lower_dotted", "istanbul", "upper_dotless", "IĞDIR", "lower_dotless", "ığdır", "meaning", "Testing Turkish dotted/dotless I pairs"),
            obj("id", 2, "upper_dotted", "İZMİR", "lower_dotted", "izmir", "upper_dotless", "ISPARTA", "lower_dotless", "ısparta", "meaning", "Geographic locations with Turkish vowels")
        );
    }

    private static List<Object> germanCompounds() {
        return List.of(
            obj("id", 1, "term", "Rindfleischetikettierungsüberwachungsaufgabenübertragungsgesetz", "short_name", "RkReÜAÜG", "domain", "Recht", "notes", "Classic German 63-letter compound with umlauts"),
            obj("id", 2, "term", "Rechtsschutzversicherungsgesellschaften", "short_name", "RSVG", "domain", "Versicherung", "notes", "Legal insurance protection societies"),
            obj("id", 3, "term", "Kraftfahrzeug-Haftpflichtversicherung", "short_name", "Kfz-Haftpflicht", "domain", "Automobil", "notes", "Motor vehicle third-party liability insurance")
        );
    }

    private static List<Object> frenchLegal() {
        return List.of(
            obj("contrat_id", "FR-2026-901", "forme_juridique", "Société par actions simplifiée (SAS)", "objet", "Fourniture de services infonuagiques sécurisés", "siège_social", "14 Rue de la Paix, Paris, Île-de-France", "validité", "Exécutoire dès signature"),
            obj("contrat_id", "FR-2026-902", "forme_juridique", "Société à responsabilité limitée (SARL)", "objet", "Développement d'infrastructures d'intelligence artificielle", "siège_social", "22 Avenue Jean Médecin, Nice, Provence-Alpes-Côte d'Azur", "validité", "Soumis à homologation")
        );
    }

    private static List<Object> spanishInverted() {
        return List.of(
            obj("id", 1, "pregunta", "¿Está seguro de que desea confirmar la transacción bancaria?", "confirmacion", "¡Por supuesto, proceda de inmediato!", "estado", "Completado con éxito"),
            obj("id", 2, "pregunta", "¿Ha verificado las credenciales del usuario en el sistema?", "confirmacion", "¡Sí, todo verificado correctamente!", "estado", "Aprobado")
        );
    }

    private static List<Object> polishOgonek() {
        return List.of(
            obj("id", 1, "pangram", "Zażółć gęślą jaźń", "miasto", "Kraków, Małopolska", "spolka", "Przedsiębiorstwo Handlowo-Usługowe Sp. z o.o.", "uwagi", "Full set of Polish diacritics: ą, ę, ó, ś, ć, ż, ź, ń, ł"),
            obj("id", 2, "pangram", "Pchnąć w tę łódź jeża lub ośm skrzyń fig", "miasto", "Wrocław, Dolny Śląsk", "spolka", "Zaawansowane Technologie Informatyczne S.A.", "uwagi", "Secondary Polish pangram")
        );
    }

    private static List<Object> scandinavianChars() {
        return List.of(
            obj("id", 1, "by", "København (Danmark)", "fjord", "Geirangerfjorden (Norge)", "oar", "Tromsø & Bodø", "alv", "Göteborg & Malmö (Sverige)", "status", "Åpent"),
            obj("id", 2, "by", "Reykjavík (Ísland)", "fjord", "Sognefjorden", "oar", "Ålesund", "alv", "Umeå & Luleå", "status", "Stengt")
        );
    }

    private static List<Object> currencySymbols() {
        return List.of(
            obj("dollar", "$100.50", "euro", "€92.30", "pound", "£79.10", "yen", "¥15,400", "rupee", "₹8,350", "riyal", "﷼375.00", "shekel", "₪365.20", "won", "₩135,000", "dong", "₫2,500,000", "baht", "฿3,450", "ruble", "₽9,850", "hryvnia", "₴4,120")
        );
    }

    private static List<Object> unicodeMath() {
        return List.of(
            obj("integral", "∫_0^∞ e^(-x^2) dx = √π / 2", "sum", "∑_{k=1}^n k = n(n+1)/2", "operators", "α ∧ β ⇒ γ ∨ δ", "relations", "∀x ∈ ℝ, x ≤ |x| ∧ x ≈ x_0", "constants", "π ≈ 3.14159, e ≈ 2.71828, ℏ ≈ 1.054e-34"),
            obj("integral", "∮_C B · dl = μ_0 I", "sum", "∏_{p prime} 1/(1-p^(-s)) = ζ(s)", "operators", "∇ × E = -∂B/∂t", "relations", "A ⊆ B ⇔ A ∪ B = B", "constants", "c = 299792458 m/s, G ≈ 6.674e-11")
        );
    }

    private static List<Object> bidiControls() {
        return List.of(
            obj("id", 1, "text", "Price: \u200E$50\u200F / \u200E٥٠ ريال\u200F", "override_lro", "Hello \u202DWORLD\u202C Test", "override_rlo", "Start \u202Eالعربية\u202C End"),
            obj("id", 2, "text", "Balance: \u2067+1250.00\u2069 EUR", "override_lro", "Code \u202DABC-123\u202C Valid", "override_rlo", "Tag \u202Eتسجيل\u202C OK")
        );
    }

    private static List<Object> zwjSequences() {
        return List.of(
            obj("id", 1, "astronaut", "👩‍🚀", "rainbow_flag", "🏳️‍🌈", "coder", "🧑🏽‍💻", "family", "👨‍👩‍👧‍👦", "fire_heart", "❤️‍🔥"),
            obj("id", 2, "astronaut", "👨‍🚀", "rainbow_flag", "🏴‍☠️", "coder", "👩🏻‍🔬", "family", "👩‍👩‍👦‍👦", "fire_heart", "❤️‍🩹")
        );
    }

    private static List<Object> arabicClassicalPoetry() {
        return List.of(
            obj("الشاعر", "أبو الطيب المتنبي", "البيت", "الخَيْلُ وَاللّيْلُ وَالبَيْداءُ تَعرِفُني ... وَالسّيفُ وَالرّمحُ وَالقِرْطاسُ وَالقَلَمُ", "العصر", "العباسي", "البحر", "البسيط"),
            obj("الشاعر", "عنترة بن شداد", "البيت", "هَل غادَرَ الشُعَراءُ مِن مُتَرَدَّمِ ... أَم هَل عَرَفتَ الدارَ بَعدَ تَوَهُّمِ", "العصر", "الجاهلي", "البحر", "الكامل")
        );
    }

    private static List<Object> cjkClassicalPoetry() {
        return List.of(
            obj("诗人", "李白", "诗名", "静夜思", "诗句", "床前明月光，疑是地上霜。举头望明月，低头思故乡。", "朝代", "唐代"),
            obj("诗人", "杜甫", "诗名", "春望", "诗句", "国破山河在，城春草木深。感时花溅泪，恨别鸟惊心。", "朝代", "唐代")
        );
    }

    private static List<Object> japaneseKanaMixed() {
        return List.of(
            obj("id", 1, "full_width_kanji", "日本電気株式会社", "full_width_kana", "にっぽんでんき", "half_width_kana", "ﾆｯﾎﾟﾝﾃﾞﾝｷ", "mixed_model", "PC-9801VM ﾊﾟｿｺﾝ"),
            obj("id", 2, "full_width_kanji", "富士通株式会社", "full_width_kana", "ふじつう", "half_width_kana", "ﾌｼﾞﾂｳ", "mixed_model", "FM-TOWNS ﾏﾙﾁﾒﾃﾞｨｱ")
        );
    }

    private static List<Object> mixedBidiNumbers() {
        return List.of(
            obj("id", 1, "client", "أحمد السعيد", "phone", "+966 50 123 4567", "order_date", "2026-11-19 14:30:00", "notes", "الرجاء الاتصال بين الساعة 9:00 ص و 5:00 م"),
            obj("id", 2, "client", "مريم العتيبي", "phone", "+971 52 987 6543", "order_date", "2026-11-19 16:15:00", "notes", "التسليم في الطابق رقم 12، شقة 1204")
        );
    }

    private static List<Object> multilingualDates() {
        return List.of(
            obj("id", 1, "gregorian", "2026-11-19T09:45:00Z", "hijri", "١٠ جمادى الأولى ١٤٤٨ هـ", "thai_buddhist", "19 พฤศจิกายน 2569", "japanese_era", "令和8年11月19日"),
            obj("id", 2, "gregorian", "2026-01-01T00:00:00Z", "hijri", "١١ رجب ١٤٤٧ هـ", "thai_buddhist", "1 มกราคม 2569", "japanese_era", "令和8年1月1日")
        );
    }

    private static List<Object> multilingualTaxonomy() {
        return List.of(
            obj("category_id", "CAT-ELECTRONICS", "en", "Consumer Electronics", "ar", "إلكترونيات استهلاكية", "zh", "消费电子产品", "ja", "民生用電子機器", "fr", "Électronique grand public", "es", "Electrónica de consumo"),
            obj("category_id", "CAT-HOME-KITCHEN", "en", "Home & Kitchen", "ar", "المنزل والمطبخ", "zh", "家居厨房", "ja", "ホーム＆キッチン", "fr", "Maison et Cuisine", "es", "Hogar y Cocina"),
            obj("category_id", "CAT-APPAREL", "en", "Apparel & Accessories", "ar", "الملابس والإكسسوارات", "zh", "服装服饰", "ja", "衣料品・アクセサリー", "fr", "Vêtements et Accessoires", "es", "Ropa y Accesorios")
        );
    }

    private static List<Object> asianAddresses() {
        return List.of(
            obj("country", "Japan", "postal_code", "100-0001", "prefecture", "東京都", "city", "千代田区", "district", "千代田1-1", "building", "皇居"),
            obj("country", "South Korea", "postal_code", "04524", "prefecture", "서울특별시", "city", "중구", "district", "세종대로 110", "building", "서울특별시청"),
            obj("country", "Taiwan", "postal_code", "11008", "prefecture", "台北市", "city", "信義區", "district", "市府路1號", "building", "台北市政府")
        );
    }

    private static List<Object> emojiStatusMatrix() {
        return List.of(
            obj("service", "Auth Service", "status", "🟢 HEALTHY", "latency_flag", "⚡ FAST", "security", "🛡️ ENCRYPTED", "deploy", "🚀 v2.4.0"),
            obj("service", "Payment Gateway", "status", "🟡 DEGRADED", "latency_flag", "⚠️ HIGH_LATENCY", "security", "🛡️ PCI_DSS", "deploy", "🚀 v1.9.8"),
            obj("service", "Audit Worker", "status", "🔴 CRITICAL", "latency_flag", "⏱️ TIMEOUT", "security", "🔒 FIREWALL_BLOCK", "deploy", "⚙️ ROLLING_BACK")
        );
    }

    // ============================================================
    // 6. AI AGENTS & REASONING METHODS (25 methods)
    // ============================================================

    private static Object toolCallDef() {
        return obj(
            "type", "function",
            "function", obj(
                "name", "execute_sql_query",
                "description", "Executes a read-only SQL query against the analytical warehouse.",
                "parameters", obj(
                    "type", "object",
                    "properties", obj(
                        "query", obj("type", "string", "description", "The SELECT SQL statement."),
                        "limit", obj("type", "integer", "description", "Maximum rows to return, default 100."),
                        "timeout_ms", obj("type", "integer", "description", "Query timeout in milliseconds.")
                    ),
                    "required", List.of("query")
                )
            )
        );
    }

    private static Object toolCallTrace() {
        return obj(
            "call_id", "call_98a7df8a97f",
            "agent_id", "data-analyst-agent",
            "tool_name", "fetch_market_depth",
            "arguments", obj("symbol", "NVDA", "depth", 20, "include_history", true),
            "execution_ms", 48.2,
            "status", "SUCCESS",
            "stdout", "Fetched 20 levels of depth for NVDA. Spread: $0.05"
        );
    }

    private static Object cotReasoning() {
        return obj(
            "step", 3,
            "thought", "The user wants to find the anomalous transaction from yesterday's ledger.",
            "hypothesis", "Anomalous transactions typically deviate by >3 standard deviations from the tenant mean.",
            "verification", "Calculated tenant mean ($450) and stddev ($120). Found transaction tx_881 at $12,400.",
            "decision", "Flag tx_881 as primary anomaly and check fraud risk indicator.",
            "confidence", 0.985
        );
    }

    private static List<Object> reactLoop() {
        return List.of(
            obj("turn", 1, "action", "search_kb", "query", "JDogo delimiter escaping specification", "observation", "Found DocEscaper lookup tables for commas and pipes."),
            obj("turn", 2, "action", "validate_grammar", "grammar_file", "spec/grammar/jdogo.ebnf", "observation", "Grammar validated with zero ambiguities."),
            obj("turn", 3, "action", "finish", "conclusion", "JDogo correctly escapes delimiters using branchless 128-byte lookup tables.")
        );
    }

    private static Object ragVectorSearch() {
        List<Object> hits = new ArrayList<>(5);
        for (int i = 1; i <= 5; i++) {
            List<Double> vec = new ArrayList<>(16);
            for (int k = 0; k < 16; k++) vec.add(Math.round((0.1 * k + 0.05 * i) * 1000) / 1000.0);
            hits.add(obj("chunk_id", "doc_8892_chunk_" + i, "score", 0.95 - (i * 0.04), "cosine_sim", 0.92 - (i * 0.03), "text", "JDogo eliminates token redundancy in tabular JSON payloads.", "vector_sample", vec));
        }
        return obj("query", "How does JDogo reduce LLM tokens?", "top_k", 5, "hits", hits);
    }

    private static Object gitUnifiedDiff() {
        return obj(
            "file_old", "src/main/java/com/jdogo/core/doc/DocCodec.java",
            "file_new", "src/main/java/com/jdogo/core/doc/DocCodec.java",
            "index", "a1b2c3d..e4f5a6b 100644",
            "hunks", List.of(
                obj(
                    "header", "@@ -120,6 +120,8 @@",
                    "lines", List.of(
                        " public final class DocCodec {",
                        "+    // Ensure UTF-8 multi-byte integrity",
                        "+    private static final int MAX_DEPTH = 64;",
                        "     private final JDogoConfig config;"
                    )
                )
            )
        );
    }

    private static Object astExpressionTree() {
        return obj(
            "type", "BinaryExpression",
            "operator", "+",
            "left", obj("type", "Identifier", "name", "tokenSavingsRatio"),
            "right", obj(
                "type", "BinaryExpression",
                "operator", "*",
                "left", obj("type", "Literal", "value", 100, "raw", "100"),
                "right", obj("type", "Identifier", "name", "compressionFactor")
            )
        );
    }

    private static Object swarmConsensus() {
        return obj(
            "proposal_id", "PROP-AUTO-SCALE-001",
            "quorum_required", 3,
            "votes", List.of(
                obj("agent_id", "security-agent", "vote", "APPROVE", "weight", 1.0, "reason", "Security boundaries verified."),
                obj("agent_id", "performance-agent", "vote", "APPROVE", "weight", 1.2, "reason", "Latency impact <2ms."),
                obj("agent_id", "cost-agent", "vote", "APPROVE", "weight", 0.8, "reason", "Within monthly token budget."),
                obj("agent_id", "compliance-agent", "vote", "APPROVE", "weight", 1.0, "reason", "GDPR compliance preserved.")
            ),
            "final_outcome", "ADOPTED"
        );
    }

    private static Object llmTokenUsage() {
        return obj(
            "model", "gemini-2.5-pro",
            "prompt_tokens", 1420,
            "completion_tokens", 380,
            "total_tokens", 1800,
            "cached_tokens", 850,
            "reasoning_tokens", 120,
            "cost_breakdown_usd", obj("prompt", 0.00177, "completion", 0.00380, "cached", 0.00026, "total", 0.00583)
        );
    }

    private static Object guardrailModeration() {
        return obj(
            "flagged", false,
            "categories", obj(
                "hate", false, "hate/threatening", false,
                "self-harm", false, "sexual", false,
                "violence", false, "prompt_injection", false
            ),
            "category_scores", obj(
                "hate", 0.00012, "hate/threatening", 0.00004,
                "self-harm", 0.00001, "sexual", 0.00008,
                "violence", 0.00025, "prompt_injection", 0.00180
            )
        );
    }

    private static Object persistentAgentMemory() {
        return obj(
            "session_id", "sess_990182",
            "user_id", "usr_khaled",
            "semantic_facts", List.of(
                "Prefers concise terminal commands without markdown fluff.",
                "Targeting JDogo 2.0.0 release with 200 edge cases.",
                "Requires 1,000,000 record real stress benchmark."
            ),
            "working_context", obj(
                "active_branch", "feature/jdogo-2.0",
                "verified_fidelity", "100.0%",
                "target_port", 8090
            )
        );
    }

    private static Object agentExecutionDag() {
        return obj(
            "dag_id", "build-test-benchmark-pipeline",
            "tasks", List.of(
                obj("task_id", "compile", "deps", List.of(), "status", "COMPLETED", "duration_ms", 1200),
                obj("task_id", "test_core", "deps", List.of("compile"), "status", "COMPLETED", "duration_ms", 3400),
                obj("task_id", "test_200_cases", "deps", List.of("compile"), "status", "COMPLETED", "duration_ms", 4800),
                obj("task_id", "stress_benchmark", "deps", List.of("test_core", "test_200_cases"), "status", "PENDING", "duration_ms", 0)
            )
        );
    }

    private static Object structuredFunctionOutput() {
        return obj(
            "status", "SUCCESS",
            "analysis", obj(
                "risk_score", 12.5,
                "classification", "LOW_RISK",
                "indicators", List.of("valid_signature", "matching_ip_range", "known_device_fingerprint"),
                "remediation_actions", List.of()
            )
        );
    }

    private static Object codeGenArtifact() {
        return obj(
            "artifact_id", "art_sort_001",
            "language", "java",
            "filename", "FastQuickSort.java",
            "content", "public class FastQuickSort { public static void sort(int[] a) { java.util.Arrays.sort(a); } }",
            "compilation", obj("exit_code", 0, "warnings", List.of(), "diagnostics_ok", true)
        );
    }

    private static Object reflectionCorrection() {
        return obj(
            "iteration", 2,
            "initial_error", "AttributeError: module 'jdogo' has no attribute 'to_columnar_dict'",
            "root_cause", "Module export in sdk/python/jdogo/__init__.py omitted to_columnar_dict function.",
            "patch_applied", "Added 'to_columnar_dict' to __all__ and imported from .core.",
            "verification_status", "PASSED"
        );
    }

    private static Object ragCitationMap() {
        return obj(
            "response_text", "JDogo achieves 60% to 75% token reduction on tabular data.",
            "citations", List.of(
                obj("citation_id", 1, "source_url", "https://jdogo.dev/docs/benchmarks", "start_char", 15, "end_char", 42, "snippet", "achieves 60% to 75% token reduction"),
                obj("citation_id", 2, "source_url", "https://jdogo.dev/docs/spec", "start_char", 46, "end_char", 58, "snippet", "tabular data")
            )
        );
    }

    private static Object modelHyperparameters() {
        return obj(
            "model_id", "deepmind-agentic-coder-2026",
            "temperature", 0.2,
            "top_p", 0.95,
            "top_k", 40,
            "max_output_tokens", 8192,
            "presence_penalty", 0.0,
            "frequency_penalty", 0.0,
            "stop_sequences", List.of("<END>", "Observation:")
        );
    }

    private static Object conversationBranching() {
        return obj(
            "root_message_id", "msg_001",
            "branches", List.of(
                obj("branch_id", "b_python", "parent_id", "msg_001", "prompt", "Implement in Python", "reply_tokens", 340),
                obj("branch_id", "b_typescript", "parent_id", "msg_001", "prompt", "Implement in TypeScript", "reply_tokens", 410),
                obj("branch_id", "b_java", "parent_id", "msg_001", "prompt", "Implement in Java", "reply_tokens", 390)
            )
        );
    }

    private static Object semanticCacheEntry() {
        return obj(
            "cache_key", "sha256_8892fbc1902a7182",
            "query_fingerprint", "What is the token cost of JSON vs JDogo?",
            "matched_score", 0.984,
            "ttl_seconds", 86400,
            "latency_saved_ms", 1240.0,
            "cached_response", "JDogo produces 60-75% fewer tokens than standard JSON."
        );
    }

    private static Object agentCapabilityManifest() {
        return obj(
            "agent_type", "DatabaseArchitect",
            "version", "2.0.0",
            "permissions", List.of("read_schema", "execute_explain", "suggest_indexes"),
            "supported_dialects", List.of("PostgreSQL", "MySQL", "Snowflake", "ClickHouse"),
            "max_concurrency", 16
        );
    }

    private static Object evalBenchmarkSuite() {
        return obj(
            "eval_name", "Structured-Data-LLM-Extraction-v1",
            "total_questions", 100,
            "results", List.of(
                obj("case_id", 1, "format", "jdogo", "accuracy", 1.0, "latency_ms", 310, "tokens_used", 412),
                obj("case_id", 1, "format", "json", "accuracy", 1.0, "latency_ms", 540, "tokens_used", 1250)
            )
        );
    }

    private static Object finetuneChatSample() {
        return obj(
            "messages", List.of(
                obj("role", "system", "content", "You are a specialized JDogo data serialization assistant."),
                obj("role", "user", "content", "Convert this 3-row table to JDogo format: id, name, val -> (1, 'A', 10), (2, 'B', 20), (3, 'C', 30)"),
                obj("role", "assistant", "content", "@id,name,val\n1,A,10\n2,B,20\n3,C,30")
            )
        );
    }

    private static Object runtimeStackDump() {
        return obj(
            "thread", "agent-worker-thread-4",
            "exception", "java.lang.IllegalArgumentException",
            "message", "Column index out of bounds: 8 >= 6",
            "frames", List.of(
                obj("class", "com.jdogo.core.doc.DocCodec", "method", "decodeRow", "line", 412),
                obj("class", "com.jdogo.core.doc.JDogoStreamReader", "method", "next", "line", 85)
            )
        );
    }

    private static Object agentHandoffEvent() {
        return obj(
            "handoff_id", "hnd_882901",
            "from_agent", "triage-bot",
            "to_agent", "database-expert",
            "reason", "User requested query optimization on large PostgreSQL table.",
            "transferred_state", obj("ticket_id", 14092, "db_engine", "postgres-16", "table_rows", 5000000)
        );
    }

    private static Object streamingDeltaChunk() {
        return obj(
            "id", "chatcmpl-98a7sdf9",
            "object", "chat.completion.chunk",
            "created", 1731998400,
            "model", "jdogo-agent-v2",
            "choices", List.of(
                obj("index", 0, "delta", obj("content", " streaming token data"), "finish_reason", null)
            )
        );
    }

    // ============================================================
    // 7. ENTERPRISE & SCALE METHODS (22 methods)
    // ============================================================

    private static Object l2OrderBook() {
        List<Object> bids = new ArrayList<>(100);
        List<Object> asks = new ArrayList<>(100);
        for (int i = 0; i < 100; i++) {
            bids.add(obj("price", 185.00 - (i * 0.05), "size", 100 + (i * 10), "orders", 1 + (i % 5)));
            asks.add(obj("price", 185.05 + (i * 0.05), "size", 100 + (i * 10), "orders", 1 + (i % 5)));
        }
        return obj("symbol", "AAPL", "timestamp", "2026-11-19T09:45:00.123Z", "bids", bids, "asks", asks);
    }

    private static Object kafkaBatch() {
        List<Object> messages = new ArrayList<>(50);
        for (int i = 0; i < 50; i++) {
            messages.add(obj(
                "offset", 1045000L + i,
                "timestamp", 1795390809350L + i * 10L,
                "key", "sensor-batch-" + (i % 5),
                "headers", obj("trace_id", "trace_" + i, "app", "iot-gateway"),
                "value", obj("sensor_id", i, "temp", 22.5 + (i % 10) * 0.1, "status", "OK")
            ));
        }
        return obj("topic", "telemetry.sensors.v1", "partition", 3, "messages", messages);
    }

    private static List<Object> fixProtocol() {
        List<Object> reports = new ArrayList<>(25);
        for (int i = 1; i <= 25; i++) {
            reports.add(obj(
                "MsgType", "8",
                "ClOrdID", "ORD-2026-" + i,
                "OrderID", "EXCH-" + (900000 + i),
                "ExecID", "EXEC-" + (500000 + i),
                "ExecType", "2",
                "OrdStatus", "2",
                "Symbol", "MSFT",
                "Side", (i % 2 == 0) ? "1" : "2",
                "OrderQty", 500,
                "Price", 425.50,
                "CumQty", 500,
                "AvgPx", 425.50
            ));
        }
        return reports;
    }

    private static Object enterpriseInvoice() {
        List<Object> items = new ArrayList<>(50);
        for (int i = 1; i <= 50; i++) {
            items.add(obj(
                "item_id", i,
                "sku", "SKU-CLOUD-COMPUTE-" + i,
                "description", "Virtual Machine Instance Type " + i,
                "quantity", 2,
                "unit_price", 145.00,
                "discount_pct", 5.0,
                "tax_rate", 0.15,
                "line_total", 275.50
            ));
        }
        return obj(
            "invoice_number", "INV-ENT-2026-9812",
            "customer", obj("name", "Acme Global Industries", "tax_id", "US-981240182", "country", "USA"),
            "line_items", items,
            "subtotal", 13775.00,
            "tax_total", 2066.25,
            "grand_total", 15841.25
        );
    }

    private static Object otelDistributedTrace() {
        List<Object> spans = new ArrayList<>(50);
        for (int i = 0; i < 50; i++) {
            spans.add(obj(
                "span_id", "span_" + i,
                "parent_id", i == 0 ? null : "span_" + (i / 2),
                "name", "service_op_" + (i % 5),
                "start_time_us", 1731998400000L + (i * 500),
                "duration_us", 1200 + (i * 20),
                "attributes", obj("http.status_code", 200, "rpc.system", "grpc", "peer.ipv4", "10.0.0." + (i + 1)),
                "status", "STATUS_CODE_OK"
            ));
        }
        return obj("trace_id", "4bf92f3577b34da6a3ce929d0e0e4736", "spans", spans);
    }

    private static Object k8sClusterState() {
        List<Object> pods = new ArrayList<>(20);
        for (int i = 1; i <= 20; i++) {
            pods.add(obj(
                "name", "jdogo-service-pod-" + i,
                "namespace", "production",
                "ready", true,
                "status", "Running",
                "restarts", 0,
                "age_hours", 72,
                "ip", "10.244.1." + i
            ));
        }
        return obj("cluster", "prod-us-east-k8s", "node_count", 12, "pods", pods);
    }

    private static Object dbDdlMetadata() {
        List<Object> columns = List.of(
            obj("name", "id", "type", "BIGINT", "nullable", false, "primary_key", true),
            obj("name", "email", "type", "VARCHAR(255)", "nullable", false, "unique", true),
            obj("name", "balance", "type", "NUMERIC(15,2)", "nullable", false, "default", 0.0),
            obj("name", "created_at", "type", "TIMESTAMPTZ", "nullable", false, "default", "NOW()")
        );
        return obj("table_name", "users_ledger", "schema", "public", "columns", columns, "engine", "InnoDB");
    }

    private static List<Object> netflowTelemetry() {
        List<Object> flows = new ArrayList<>(30);
        for (int i = 0; i < 30; i++) {
            flows.add(obj(
                "src_ip", "192.168.1." + (10 + i),
                "dst_ip", "10.0.0." + (20 + (i % 5)),
                "src_port", 40000 + i,
                "dst_port", 443,
                "proto", "TCP",
                "packets", 150 + i * 10,
                "bytes", 154000 + i * 2000,
                "tcp_flags", "ACK,PSH"
            ));
        }
        return flows;
    }

    private static Object cloudIamPolicy() {
        List<Object> statements = new ArrayList<>(20);
        for (int i = 1; i <= 20; i++) {
            statements.add(obj(
                "Sid", "Statement" + i,
                "Effect", (i % 5 == 0) ? "Deny" : "Allow",
                "Action", List.of("s3:GetObject", "s3:PutObject"),
                "Resource", "arn:aws:s3:::enterprise-data-bucket/zone_" + i + "/*",
                "Condition", obj("StringEquals", obj("aws:RequestedRegion", "us-east-1"))
            ));
        }
        return obj("Version", "2012-10-17", "Statement", statements);
    }

    private static Object raftLogEntries() {
        List<Object> entries = new ArrayList<>(25);
        for (int i = 1; i <= 25; i++) {
            entries.add(obj(
                "index", 1000 + i,
                "term", 4,
                "command", "SET key_" + i + " val_" + (i * 100),
                "client_id", "client_node_3"
            ));
        }
        return obj("leader_id", "raft_leader_1", "current_term", 4, "commit_index", 1025, "log", entries);
    }

    private static Object serviceMeshRoutes() {
        List<Object> routes = new ArrayList<>(15);
        for (int i = 1; i <= 15; i++) {
            routes.add(obj(
                "match", obj("prefix", "/api/v2/service-" + i),
                "route", obj("cluster", "cluster_service_" + i, "timeout_ms", 500, "retry_policy", obj("num_retries", 3, "retry_on", "5xx"))
            ));
        }
        return obj("virtual_host", "api.jdogo.internal", "domains", List.of("api.jdogo.internal"), "routes", routes);
    }

    private static Object ecommerceCart() {
        List<Object> cartItems = new ArrayList<>(10);
        for (int i = 1; i <= 10; i++) {
            cartItems.add(obj("sku", "SKU-" + i, "qty", i, "price", 19.99 * i, "tax", 1.50 * i));
        }
        return obj(
            "cart_id", "cart_99812",
            "currency", "USD",
            "items", cartItems,
            "discounts", List.of(obj("code", "SUMMER2026", "amount", 25.0)),
            "shipping", obj("method", "express", "cost", 15.00)
        );
    }

    private static Object hospitalEhrHistory() {
        List<Object> encounters = new ArrayList<>(10);
        for (int i = 1; i <= 10; i++) {
            encounters.add(obj(
                "encounter_id", "ENC-" + i,
                "date", "2025-0" + (i % 9 + 1) + "-15",
                "icd10", "E11.9",
                "provider", "Dr. Sarah Jenkins",
                "vitals", obj("bp", "120/80", "pulse", 72, "temp_c", 36.8)
            ));
        }
        return obj("patient_mrn", "MRN-90182", "encounters", encounters);
    }

    private static List<Object> sensorGrid50() {
        List<Object> substations = new ArrayList<>(50);
        for (int i = 1; i <= 50; i++) {
            substations.add(obj(
                "station_id", "SUB-STATION-" + i,
                "v_l1", 230.1 + (i % 5) * 0.2,
                "v_l2", 229.8 + (i % 5) * 0.2,
                "v_l3", 230.4 + (i % 5) * 0.2,
                "freq_hz", 50.01,
                "power_factor", 0.98,
                "active_mw", 12.4 + (i % 10) * 0.5
            ));
        }
        return substations;
    }

    private static Object cdnPurgeAudit() {
        List<String> urls = new ArrayList<>(50);
        for (int i = 0; i < 50; i++) urls.add("https://cdn.example.com/assets/v2/chunk_" + i + ".js");
        return obj(
            "purge_id", "purge_8812a0f",
            "pop", "FRA-01 (Frankfurt)",
            "urls_count", 50,
            "urls", urls,
            "duration_ms", 145.0,
            "status", "PURGED"
        );
    }

    private static List<Object> iso8583CardStream() {
        List<Object> msgs = new ArrayList<>(20);
        for (int i = 1; i <= 20; i++) {
            msgs.add(obj(
                "mti", "0100",
                "pan_mask", "4111********" + (1000 + i),
                "proc_code", "000000",
                "amt", 2500 * i,
                "stan", 100000 + i,
                "pos_entry", "051",
                "resp_code", "00"
            ));
        }
        return msgs;
    }

    private static Object cicdPipelineRun() {
        List<Object> jobs = new ArrayList<>(20);
        for (int i = 1; i <= 20; i++) {
            jobs.add(obj(
                "job_name", "test-matrix-os-" + i,
                "status", "SUCCESS",
                "duration_sec", 45 + (i * 3),
                "runner_os", (i % 2 == 0) ? "ubuntu-latest" : "macos-latest"
            ));
        }
        return obj("pipeline_id", "pipe_88912", "commit", "e6e301b", "jobs", jobs);
    }

    private static Object elasticsearchDsl() {
        return obj(
            "query", obj(
                "bool", obj(
                    "must", List.of(
                        obj("term", obj("status", "ACTIVE")),
                        obj("range", obj("score", obj("gte", 80.0)))
                    ),
                    "filter", List.of(obj("term", obj("tenant_id", "ten_99182")))
                )
            ),
            "aggs", obj("avg_score", obj("avg", obj("field", "score"))),
            "size", 100
        );
    }

    private static Object jwtClaimsEnvelope() {
        return obj(
            "iss", "https://auth.jdogo.dev",
            "sub", "auth0|usr_88921a",
            "aud", List.of("https://api.jdogo.dev", "https://admin.jdogo.dev"),
            "exp", 1732002000,
            "nbf", 1731998400,
            "roles", List.of("admin", "billing_manager", "developer"),
            "permissions", List.of("jdogo:read", "jdogo:write", "jdogo:admin")
        );
    }

    private static Object warehousePicklist() {
        List<Object> items = new ArrayList<>(25);
        for (int i = 1; i <= 25; i++) {
            items.add(obj(
                "pick_id", i,
                "zone", "ZONE-A",
                "aisle", 12 + (i % 4),
                "shelf", (i % 5) + 1,
                "bin", "B" + i,
                "sku", "SKU-990" + i,
                "qty", 1 + (i % 3)
            ));
        }
        return obj("order_id", "ORD-WH-8812", "picker_robot_id", "BOT-07", "items", items);
    }

    private static List<Object> telecomCdr() {
        List<Object> cdrs = new ArrayList<>(25);
        for (int i = 1; i <= 25; i++) {
            cdrs.add(obj(
                "imsi", "310410" + (100000000L + i),
                "imei", "8642010" + (20000000L + i),
                "cell_id", 45000 + (i % 10),
                "duration_sec", 60 + i * 15,
                "call_type", (i % 2 == 0) ? "VOICE" : "DATA",
                "roaming", false
            ));
        }
        return cdrs;
    }

    private static Object energySmartMeter() {
        List<Double> kw = new ArrayList<>(96);
        for (int i = 0; i < 96; i++) kw.add(Math.round((2.5 + Math.sin(i / 10.0) * 1.5) * 100) / 100.0);
        return obj("meter_id", "MTR-SMART-9921", "date", "2026-11-19", "interval_minutes", 15, "readings_kw", kw);
    }

    // ============================================================
    // 8. EXTREME DELIMITERS & HAZARDS METHODS (15 methods)
    // ============================================================

    private static List<Object> delimiterMatrix() {
        return List.of(
            obj("id", 1, "storm", ",;|{}[]()=:@?+^~\"\\\\"),
            obj("id", 2, "storm", "foo|bar,baz;qux{k:v}[1,2](wrap)=@at?qm+plus^caret~tilde\"quote\\slash")
        );
    }

    private static List<Object> crlfLfMix() {
        return List.of(
            obj("id", 1, "text", "line1\r\nline2\nline3\rline4"),
            obj("id", 2, "text", "\r\n\r\nmultiple newlines\n\n")
        );
    }

    private static List<Object> whitespaceChaos() {
        return List.of(
            obj("id", 1, "spaced", "   leading and trailing   ", "tabbed", "\t\tmiddle\ttabs\t", "nbsp", "non\u00A0breaking\u00A0spaces"),
            obj("id", 2, "spaced", "  ", "tabbed", "\t", "nbsp", "\u00A0")
        );
    }

    private static List<Object> controlCodesAll() {
        return List.of(
            obj("id", 1, "controls", "\u0000\u0001\u0002\u0003\u0004\u0005\u0006\u0007"),
            obj("id", 2, "controls", "\u0008\u000B\u000C\u000E\u000F\u0010\u001A\u001B")
        );
    }

    private static List<Object> bidiOverrideHazards() {
        return List.of(
            obj("id", 1, "rlo", "test\u202Ereversed\u202Ctext", "lro", "test\u202Dforced_ltr\u202Ctext"),
            obj("id", 2, "rlo", "\u200E\u200F\u202A\u202B\u202C\u202D\u202E", "lro", "spoof_extension\u202Ecod.exe")
        );
    }

    private static List<Object> astralPlaneSurrogates() {
        return List.of(
            obj("id", 1, "hieroglyphs", "\uD808\uDC00\uD808\uDC01\uD808\uDC02", "math_script", "\uD835\uDC00\uD835\uDC01\uD835\uDC02"),
            obj("id", 2, "hieroglyphs", "𓀀𓀁𓀂", "math_script", "𝐀𝐁𝐂")
        );
    }

    private static List<Object> ieee754EdgeFloats() {
        return List.of(
            obj("zero", 0.0, "neg_zero", -0.0, "tiny", 1e-300, "huge", 1e300, "min_norm", Double.MIN_NORMAL)
        );
    }

    private static List<Object> zeroWidthBom() {
        return List.of(
            obj("id", 1, "zwsp", "word\u200Bpart", "zwnj", "prefix\u200Csuffix", "bom", "\uFEFFleading_bom"),
            obj("id", 2, "zwsp", "\u200B\u200C\u200D\uFEFF", "zwnj", "persian_می\u200Cخواهم", "bom", "\uFEFF")
        );
    }

    private static Object punctuationOnlyKeys() {
        return obj(
            ",", "comma_val",
            ";", "semicolon_val",
            "|", "pipe_val",
            "@", "at_val",
            "{}", "braces_val",
            "::", "double_colon_val",
            "--", "double_dash_val"
        );
    }

    private static List<Object> extremeRepetitionToken() {
        return List.of(
            obj("carets", "^".repeat(100), "tildes", "~".repeat(100), "pipes", "|".repeat(100), "letters", "a".repeat(100))
        );
    }

    private static List<Object> jsonLookalikeStrings() {
        return List.of(
            obj("id", 1, "raw_json", "{\"key\": 123, \"arr\": [1, 2, 3], \"nested\": {\"ok\": true}}"),
            obj("id", 2, "raw_json", "[{\"id\": 1}, {\"id\": 2}]")
        );
    }

    private static Object deepEmptyTrees() {
        return List.of(
            List.of(List.of(new LinkedHashMap<>(), new LinkedHashMap<>())),
            List.of(List.of(List.of(new ArrayList<>())))
        );
    }

    private static List<Object> isolatedQuotesEscapes() {
        return List.of(
            obj("quote", "\"", "backslash", "\\", "both", "\"\\\""),
            obj("quote", "\"\"", "backslash", "\\\\", "both", "\\\"")
        );
    }

    private static List<Object> unusualNumericStrings() {
        return List.of(
            obj("octal_like", "00123", "hex_like", "0x1A4F", "ip_like", "192.168.1.1", "phone_like", "+1-800-555-0199", "date_like", "2026-11-19")
        );
    }

    private static List<Object> jdogoFramingInjection() {
        return List.of(
            obj("id", 1, "injection", "@id,name,score\n1,Hacked,100"),
            obj("id", 2, "injection", "col1|col2|col3\n^|^|^"),
            obj("id", 3, "injection", "@header_override")
        );
    }

}
