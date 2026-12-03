package com.jdogo.playground;

import org.junit.jupiter.api.AfterAll;
import org.junit.jupiter.api.BeforeAll;
import org.junit.jupiter.api.Test;

import java.net.URI;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;

import static org.assertj.core.api.Assertions.assertThat;

class PlaygroundServerTest {

    private static PlaygroundServer server;
    private static int port;
    private static HttpClient client;

    @BeforeAll
    static void setUp() throws Exception {
        server = new PlaygroundServer();
        // Bind to port 0 for ephemeral port allocation
        server.start(0);
        port = server.getPort();
        client = HttpClient.newHttpClient();
    }

    @AfterAll
    static void tearDown() {
        if (server != null) {
            server.stop();
        }
    }

    @Test
    void healthReportsTheReleaseOnlyWhenItIsSafe() {
        org.assertj.core.api.Assertions.assertThat(PlaygroundServer.healthBody("a1b2c3d4e5f6-42"))
                .isEqualTo("{\"status\":\"UP\",\"release\":\"a1b2c3d4e5f6-42\"}");
        org.assertj.core.api.Assertions.assertThat(PlaygroundServer.healthBody(null)).isEqualTo("{\"status\":\"UP\"}");
        org.assertj.core.api.Assertions.assertThat(PlaygroundServer.healthBody("x\",\"evil\":\"1")).isEqualTo("{\"status\":\"UP\"}");
    }

    @Test
    void testHealthEndpoint() throws Exception {
        HttpRequest req = HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + "/api/health"))
                .GET()
                .build();
        HttpResponse<String> resp = client.send(req, HttpResponse.BodyHandlers.ofString());

        assertThat(resp.statusCode()).isEqualTo(200);
        assertThat(resp.body()).contains("\"status\":\"UP\"");
    }

    private HttpResponse<String> get(String path, String... headers) throws Exception {
        HttpRequest.Builder b = HttpRequest.newBuilder().uri(URI.create("http://localhost:" + port + path)).GET();
        for (int i = 0; i + 1 < headers.length; i += 2) b.header(headers[i], headers[i + 1]);
        return client.send(b.build(), HttpResponse.BodyHandlers.ofString());
    }

    @Test
    void rootNamesTheApiAndServesNoWebsite() throws Exception {
        HttpResponse<String> root = get("/");
        assertThat(root.statusCode()).isEqualTo(200);
        assertThat(root.headers().firstValue("Content-Type").orElse("")).startsWith("application/json");
        assertThat(root.body()).contains("\"service\":\"jdogo-playground-api\"").doesNotContain("<html");
        for (String path : new String[] {"/playground", "/docs/", "/site/site.css", "/studio/evidence.json", "/no-such-page"}) {
            HttpResponse<String> resp = get(path);
            assertThat(resp.statusCode()).as(path).isEqualTo(404);
            assertThat(resp.body()).as(path).contains("https://jdogo.dev").doesNotContain("<html");
        }
    }

    @Test
    void openApiDescribesExactlyTheEndpointsTheServerAnswers() throws Exception {
        HttpResponse<String> resp = get("/api/openapi.json");
        assertThat(resp.statusCode()).isEqualTo(200);
        com.fasterxml.jackson.databind.JsonNode spec = new com.fasterxml.jackson.databind.ObjectMapper().readTree(resp.body());
        assertThat(spec.get("openapi").asText()).startsWith("3.");
        java.util.Set<String> documented = new java.util.TreeSet<>();
        spec.get("paths").fieldNames().forEachRemaining(documented::add);
        java.util.Set<String> served = new java.util.TreeSet<>(server.registeredPaths);
        served.remove("/");
        assertThat(documented).isEqualTo(served);
    }

    @Test
    void aSpoofedXRealIpDoesNotEscapeTheRateLimit() throws Exception {
        // From a trusted proxy (loopback here) the rightmost X-Forwarded-For entry is the client; a client-sent
        // X-Real-IP is ignored unless JDOGO_TRUST_X_REAL_IP=true, so random values cannot mint fresh buckets.
        // Send in parallel against a lightweight endpoint so a slower CI host cannot refill the bucket between calls.
        long limited = java.util.stream.IntStream.range(0, 80).parallel().filter(i -> {
            try {
                HttpResponse<String> r = get("/api/openapi.json", "X-Forwarded-For", "10.77.0.1", "X-Real-IP", "198.51.100." + (i % 250 + 1));
                return r.statusCode() == 429;
            } catch (Exception e) {
                throw new RuntimeException(e);
            }
        }).count();
        assertThat(limited).isPositive();
    }

    @Test
    void ipv6ClientsShareOneBucketPerSlash64() {
        assertThat(PlaygroundServer.RateLimitingFilter.bucketKey("2001:db8:1:2:aaaa::1"))
                .isEqualTo(PlaygroundServer.RateLimitingFilter.bucketKey("2001:db8:1:2:ffff:ffff:ffff:ffff"))
                .isEqualTo("2001:0db8:0001:0002::/64");
        assertThat(PlaygroundServer.RateLimitingFilter.bucketKey("203.0.113.9")).isEqualTo("203.0.113.9");
    }

    @Test
    void aFloodOfAddressesEvictsTheOldestNotEveryone() {
        // Two hours ahead: another test sweeps with a clock one hour ahead, and sweeps run at most once a second
        long now = System.currentTimeMillis() + 7_200_000L;
        PlaygroundServer.RateLimitingFilter.seed("keep-me", now);   // recently seen, idle less than a minute
        for (int i = 0; i < 41_000; i++) PlaygroundServer.RateLimitingFilter.seed("flood-" + i, now - 30_000 + (i % 1000));
        PlaygroundServer.RateLimitingFilter.sweep(now + 2_000);
        assertThat(PlaygroundServer.RateLimitingFilter.trackedClients()).isBetween(1, 20_001);
        assertThat(PlaygroundServer.RateLimitingFilter.tracks("keep-me")).isTrue();
    }

    @Test
    void workBeyondTheQueueRunsOnTheSheddingPool() throws Exception {
        java.util.concurrent.ThreadPoolExecutor pool = PlaygroundServer.newExecutor(1, 1);
        java.util.concurrent.CountDownLatch hold = new java.util.concurrent.CountDownLatch(1);
        java.util.concurrent.CompletableFuture<String> overflow = new java.util.concurrent.CompletableFuture<>();
        try {
            pool.execute(() -> { try { hold.await(); } catch (InterruptedException ignored) { } }); // the worker
            pool.execute(() -> { });                                                               // the queue
            pool.execute(() -> overflow.complete(Thread.currentThread().getName()));               // beyond it
            assertThat(overflow.get(5, java.util.concurrent.TimeUnit.SECONDS)).startsWith(PlaygroundServer.OVERFLOW_THREAD);
        } finally {
            hold.countDown();
            pool.shutdown();
        }
    }

    @Test
    void cspReportsAreAcceptedAndLoggedAsOneCleanLine() throws Exception {
        String legacy = "{\"csp-report\":{\"document-uri\":\"https://jdogo.dev/\",\"effective-directive\":\"script-src\",\"blocked-uri\":\"inline\"}}";
        String modern = "[{\"type\":\"csp-violation\",\"body\":{\"documentURL\":\"https://jdogo.dev/docs\",\"effectiveDirective\":\"connect-src\",\"blockedURL\":\"https://evil.example/\\n[x]\"}}]";
        for (String[] r : new String[][] {{legacy, "application/csp-report"}, {modern, "application/reports+json"}}) {
            HttpResponse<String> resp = client.send(HttpRequest.newBuilder().uri(URI.create("http://localhost:" + port + "/api/csp-report"))
                    .header("Content-Type", r[1]).POST(HttpRequest.BodyPublishers.ofString(r[0])).build(), HttpResponse.BodyHandlers.ofString());
            assertThat(resp.statusCode()).isEqualTo(204);
        }
        assertThat(PlaygroundServer.CspReportHandler.lines(legacy)).containsExactly("[csp] page=https://jdogo.dev/ directive=script-src blocked=inline");
        assertThat(PlaygroundServer.CspReportHandler.lines(modern)).singleElement().asString().doesNotContain("\n").contains("directive=connect-src");
        assertThat(PlaygroundServer.CspReportHandler.lines("not json")).isEmpty();
    }

    @Test
    void bodiesOverTheLimitAreRefused() throws Exception {
        assertThat(PlaygroundServer.MAX_REQUEST_BODY_BYTES).isEqualTo(1 << 20);
        HttpResponse<String> resp = post("/api/encode", "{\"data\":\"" + "x".repeat((1 << 20) + 10) + "\"}");
        assertThat(resp.statusCode()).isEqualTo(413);
    }

    @Test
    void apiResponsesForbidRenderingAnything() throws Exception {
        HttpResponse<String> resp = get("/api/health");
        assertThat(resp.headers().firstValue("Content-Security-Policy")).contains("default-src 'none'; frame-ancestors 'none'");
        assertThat(resp.headers().firstValue("Referrer-Policy")).contains("strict-origin-when-cross-origin");
        assertThat(resp.headers().firstValue("Cache-Control")).contains("no-store");
    }

    @Test
    void corsAllowsOnlyTheWebsiteOrigins() throws Exception {
        HttpResponse<String> site = get("/api/compare/cases", "Origin", "https://jdogo.dev");
        assertThat(site.statusCode()).isEqualTo(200);
        assertThat(site.headers().firstValue("Access-Control-Allow-Origin")).contains("https://jdogo.dev");
        assertThat(site.headers().allValues("Vary")).anyMatch(v -> v.contains("Origin"));
        assertThat(site.headers().firstValue("Access-Control-Allow-Credentials")).isEmpty();

        HttpResponse<String> other = get("/api/compare/cases", "Origin", "https://evil.example");
        assertThat(other.headers().firstValue("Access-Control-Allow-Origin")).isEmpty();
    }

    @Test
    void corsPreflightIsAnsweredWithoutSpendingTheRateLimit() throws Exception {
        for (int i = 0; i < 60; i++) {
            HttpResponse<String> pre = client.send(HttpRequest.newBuilder()
                    .uri(URI.create("http://localhost:" + port + "/api/encode"))
                    .method("OPTIONS", HttpRequest.BodyPublishers.noBody())
                    .header("Origin", "https://jdogo.dev")
                    .header("Access-Control-Request-Method", "POST")
                    .header("Access-Control-Request-Headers", "content-type").build(), HttpResponse.BodyHandlers.ofString());
            assertThat(pre.statusCode()).as("preflight " + i).isEqualTo(204);
            assertThat(pre.headers().firstValue("Access-Control-Allow-Methods").orElse("")).contains("POST");
            assertThat(pre.headers().firstValue("Access-Control-Allow-Headers").orElse("").toLowerCase()).contains("content-type");
        }
        HttpResponse<String> denied = client.send(HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + "/api/encode"))
                .method("OPTIONS", HttpRequest.BodyPublishers.noBody())
                .header("Origin", "https://evil.example")
                .header("Access-Control-Request-Method", "POST").build(), HttpResponse.BodyHandlers.ofString());
        assertThat(denied.statusCode()).isEqualTo(403);
        assertThat(denied.headers().firstValue("Access-Control-Allow-Origin")).isEmpty();
    }

    @Test
    void testCompactEndpoint() throws Exception {
        String json = """
                [
                  {"id": 1, "name": "Alice", "role": "admin"},
                  {"id": 2, "name": "Bob", "role": "developer"}
                ]
                """;

        HttpRequest req = HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + "/api/compact?mode=COMPACT"))
                .header("Content-Type", "application/json")
                .POST(HttpRequest.BodyPublishers.ofString(json))
                .build();
        HttpResponse<String> resp = client.send(req, HttpResponse.BodyHandlers.ofString());

        assertThat(resp.statusCode()).isEqualTo(200);
        assertThat(resp.body()).contains("payload");
        assertThat(resp.body()).contains("@id,name,role");
        assertThat(resp.body()).contains("tokenReductionPct");
    }

    @Test
    void testDecodeEndpoint() throws Exception {
        String jdogoPayload = "@id,name\n1|Alice\n2|Bob";

        HttpRequest req = HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + "/api/decode"))
                .header("Content-Type", "text/plain")
                .POST(HttpRequest.BodyPublishers.ofString(jdogoPayload))
                .build();
        HttpResponse<String> resp = client.send(req, HttpResponse.BodyHandlers.ofString());

        assertThat(resp.statusCode()).isEqualTo(200);
        assertThat(resp.body()).contains("Alice");
        assertThat(resp.body()).contains("Bob");
    }

    @Test
    void testDiffEndpoint() throws Exception {
        String diffBody = """
                {
                  "base": {"user": "alice", "score": 10},
                  "target": {"user": "alice", "score": 25, "active": true}
                }
                """;

        HttpRequest req = HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + "/api/diff"))
                .header("Content-Type", "application/json")
                .POST(HttpRequest.BodyPublishers.ofString(diffBody))
                .build();
        HttpResponse<String> resp = client.send(req, HttpResponse.BodyHandlers.ofString());

        assertThat(resp.statusCode()).isEqualTo(200);
        assertThat(resp.body()).contains("!JDOGO/2 @mode DELTA");
        assertThat(resp.body()).contains("score=25");
    }

    @Test
    void testSecurityHeadersPresent() throws Exception {
        HttpRequest req = HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + "/api/health"))
                .GET()
                .build();
        HttpResponse<String> resp = client.send(req, HttpResponse.BodyHandlers.ofString());

        assertThat(resp.statusCode()).isEqualTo(200);
        assertThat(resp.headers().firstValue("X-Content-Type-Options")).contains("nosniff");
        assertThat(resp.headers().firstValue("X-Frame-Options")).contains("DENY");
        assertThat(resp.headers().firstValue("Content-Security-Policy")).isPresent();
    }

    @Test
    void testPayloadTooLargeReturns413() throws Exception {
        // Just over the limit (1 MB by default): the server drops the rest and answers 413 instead of
        // cutting the upload off, so the client reliably reads the answer.
        byte[] oversized = new byte[PlaygroundServer.MAX_REQUEST_BODY_BYTES + 64 * 1024];
        java.util.Arrays.fill(oversized, (byte) 'A');

        HttpRequest req = HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + "/api/decode"))
                .header("Content-Type", "text/plain")
                .POST(HttpRequest.BodyPublishers.ofByteArray(oversized))
                .build();
        HttpResponse<String> resp = client.send(req, HttpResponse.BodyHandlers.ofString());

        assertThat(resp.statusCode()).isEqualTo(413);
        assertThat(resp.body()).contains("Request payload exceeds maximum allowed size");
    }

    @Test
    void testStaticPathTraversalBlocked() throws Exception {
        HttpRequest req = HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + "/api/static/../../../../etc/passwd"))
                .GET()
                .build();
        HttpResponse<String> resp = client.send(req, HttpResponse.BodyHandlers.ofString());

        // Either 404 or 400, strictly must not expose files
        assertThat(resp.statusCode()).isIn(400, 404);
    }

    private HttpResponse<String> post(String path, String body) throws Exception {
        return client.send(HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + path))
                .header("Content-Type", "application/json")
                .POST(HttpRequest.BodyPublishers.ofString(body))
                .build(), HttpResponse.BodyHandlers.ofString());
    }

    @Test
    void testCompareCasesList() throws Exception {
        HttpResponse<String> resp = client.send(HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + "/api/compare/cases")).GET().build(),
                HttpResponse.BodyHandlers.ofString());
        assertThat(resp.statusCode()).isEqualTo(200);
        assertThat(resp.body()).contains("t_flat_100").contains("e_empty_array");

        com.fasterxml.jackson.databind.JsonNode cases = new com.fasterxml.jackson.databind.ObjectMapper().readTree(resp.body());
        assertThat(cases.isArray()).isTrue();
        assertThat(cases.size()).isEqualTo(200);
        int bench = 0;
        int corr = 0;
        for (com.fasterxml.jackson.databind.JsonNode c : cases) {
            assertThat(c.has("set")).isTrue();
            String set = c.get("set").asText();
            if ("benchmark".equals(set)) bench++;
            else if ("correctness".equals(set)) corr++;
        }
        assertThat(bench).isEqualTo(60);
        assertThat(corr).isEqualTo(140);
    }

    @Test
    void testStudioLivePublicPostForbidden() throws Exception {
        HttpResponse<String> resp = post("/api/studio/live", "{}");
        assertThat(resp.statusCode()).isEqualTo(403);
        assertThat(resp.body()).contains("POST /api/studio/live is disabled in public mode");
    }

    @Test
    void testCompareCase() throws Exception {
        HttpResponse<String> resp = post("/api/compare", "{\"caseId\":\"t_flat_100\",\"perf\":\"light\"}");
        assertThat(resp.statusCode()).isEqualTo(200);
        assertThat(resp.body()).contains("jdogo").contains("toon").contains("avro").contains("lossless");
    }

    @Test
    void testCompareFullTimingIsDevOnlyAndPastedDataIsCheap() throws Exception {
        HttpResponse<String> full = post("/api/compare", "{\"caseId\":\"t_flat_100\",\"perf\":\"full\"}");
        assertThat(full.statusCode()).isEqualTo(200);
        assertThat(full.body()).containsPattern("\"timingBudgetMs\"\\s*:\\s*35\\b");
        HttpResponse<String> pasted = post("/api/compare", "{\"data\":[{\"id\":1,\"a\":\"x\"},{\"id\":2,\"a\":\"y\"}]}");
        assertThat(pasted.statusCode()).isEqualTo(200);
        assertThat(pasted.body()).containsPattern("\"timingBudgetMs\"\\s*:\\s*8\\b");
    }

    @Test
    void testOnlyXmlRoundTripsAreNotClaimed() throws Exception {
        // YAML is written and read by a YAML library, so its round trip is measured; XML has no reader
        HttpResponse<String> resp = post("/api/compare", "{\"caseId\":\"t_flat_100\"}");
        com.fasterxml.jackson.databind.JsonNode formats = new com.fasterxml.jackson.databind.ObjectMapper().readTree(resp.body()).get("formats");
        for (com.fasterxml.jackson.databind.JsonNode f : formats) {
            String id = f.get("id").asText();
            boolean measured = f.get("decodeMeasured").asBoolean();
            assertThat(measured).as(id).isEqualTo(!id.equals("xml"));
            if (!measured) assertThat(f.get("lossless").asBoolean()).as(id).isFalse();
        }
    }

    @Test
    void testTokensEndpoint() throws Exception {
        HttpResponse<String> resp = post("/api/tokens", "hello world");
        assertThat(resp.statusCode()).isEqualTo(200);
        assertThat(resp.body()).contains("cl100k").contains("o200k");
    }

    @Test
    void testComputeEvalEndpoint() throws Exception {
        String payload = "{\"expression\":\"count where active = true\",\"data\":[{\"dept\":\"Eng\",\"active\":true},{\"dept\":\"Eng\",\"active\":false}]}";
        HttpResponse<String> resp = post("/api/compute/eval", payload);
        assertThat(resp.statusCode()).isEqualTo(200);
        assertThat(resp.body()).contains("true").contains("result").contains("1.0");
    }

    @Test
    void testComputeSchemaCardEndpoint() throws Exception {
        String payload = "{\"data\":[{\"dept\":\"Eng\",\"salary\":150000},{\"dept\":\"Sales\",\"salary\":100000}]}";
        HttpResponse<String> resp = post("/api/compute/schemacard", payload);
        assertThat(resp.statusCode()).isEqualTo(200);
        assertThat(resp.body()).contains("schemaCard").contains("Table: 2 rows").contains("tokens");
    }

    @Test
    void testComputeAskEndpoint() throws Exception {
        String payload = "{\"question\":\"How many engineers?\",\"data\":[{\"dept\":\"Engineering\",\"salary\":150000,\"active\":true},{\"dept\":\"Legal\",\"salary\":120000,\"active\":false}]}";
        HttpResponse<String> resp = post("/api/compute/ask", payload);
        assertThat(resp.statusCode()).isEqualTo(200);
        assertThat(resp.body())
                .contains("\"ok\"")
                .contains("true")
                .contains("\"routeChosen\"")
                .contains("\"compute\"")
                .contains("\"tokenReductionPct\"")
                .contains("\"result\"");
    }

    @Test
    void testTestSuiteEndpoint() throws Exception {
        HttpRequest req = HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + "/api/test/suite"))
                .GET()
                .build();
        HttpResponse<String> resp = client.send(req, HttpResponse.BodyHandlers.ofString());
        assertThat(resp.statusCode()).isEqualTo(200);
        assertThat(resp.body())
                .contains("\"allPassed\"")
                .contains("true")
                .contains("JDogo Compute AST Conformance")
                .contains("200-Case Lossless Fidelity Matrix")
                .contains("AI Ask Pipeline & Safety Fallback Guards")
                .contains("Streaming Throughput & Bounded Memory")
                .contains("Universal Format Codecs & Spec Compliance");
    }

    @Test
    void testTokenSpansJoinBackToTheInput() throws Exception {
        // Multi-byte characters can end mid-token; the pieces must still be valid text that joins back exactly.
        String text = "{\"name\":\"Zoë Ünal\",\"city\":\"東京\"}\n@id,name\n1,Ana";
        String body = new com.fasterxml.jackson.databind.ObjectMapper()
                .writeValueAsString(java.util.Map.of("text", text, "encoding", "cl100k"));
        HttpResponse<String> resp = post("/api/tokens/spans", body);
        assertThat(resp.statusCode()).isEqualTo(200);

        com.fasterxml.jackson.databind.JsonNode json = new com.fasterxml.jackson.databind.ObjectMapper().readTree(resp.body());
        StringBuilder joined = new StringBuilder();
        json.get("pieces").forEach(p -> joined.append(p.asText()));
        assertThat(joined.toString()).isEqualTo(text);
        assertThat(json.get("encoding").asText()).isEqualTo("cl100k_base");
        assertThat(json.get("tokens").asInt()).isGreaterThanOrEqualTo(json.get("pieces").size());
    }

    @Test
    void testTokenSpansRejectsOversizedText() throws Exception {
        String body = "{\"text\":\"" + "a".repeat(TokenSpans.MAX_CHARS + 1) + "\"}";
        HttpResponse<String> resp = post("/api/tokens/spans", body);
        assertThat(resp.statusCode()).isEqualTo(413);
    }

    /** The playground's self-test reads its own copy of the shared compute vectors; it must not drift. */
    @Test
    void bundledComputeVectorsMatchTheSharedFile() throws Exception {
        byte[] bundled;
        try (java.io.InputStream is = getClass().getResourceAsStream("/compute_vectors.json")) {
            bundled = is.readAllBytes();
        }
        byte[] shared = java.nio.file.Files.readAllBytes(java.nio.file.Path.of("../spec/fixtures/compute_vectors.json"));
        assertThat(new String(bundled, java.nio.charset.StandardCharsets.UTF_8))
                .as("copy compute_vectors.json into jdogo-playground/src/main/resources")
                .isEqualTo(new String(shared, java.nio.charset.StandardCharsets.UTF_8));
    }

    @Test
    void testStudioLiveReportsItsState() throws Exception {
        // Tests start the server without main(), so no background measurement runs; GET only reports.
        HttpResponse<String> resp = client.send(HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + "/api/studio/live")).GET().build(), HttpResponse.BodyHandlers.ofString());
        assertThat(resp.statusCode()).isEqualTo(200);
        assertThat(resp.body()).contains("\"state\"").contains("\"total\" : " + ComparisonCases.all().size());
    }

    @Test
    void testStudioPromptMatchesTheSdk() throws Exception {
        String payload = "{\"question\":\"How many rows?\",\"data\":[{\"id\":1,\"city\":\"Paris\"},{\"id\":2,\"city\":\"Oslo\"}]}";
        HttpResponse<String> resp = post("/api/studio/prompt", payload);
        assertThat(resp.statusCode()).isEqualTo(200);
        com.fasterxml.jackson.databind.JsonNode json = new com.fasterxml.jackson.databind.ObjectMapper().readTree(resp.body());
        java.util.List<Object> rows = new com.fasterxml.jackson.databind.ObjectMapper().readValue(
                "[{\"id\":1,\"city\":\"Paris\"},{\"id\":2,\"city\":\"Oslo\"}]", new com.fasterxml.jackson.core.type.TypeReference<>() {});
        String expected = com.jdogo.ai.JDogoAI.formatQueryPrompt("How many rows?", rows);
        assertThat(json.get("prompt").asText()).isEqualTo(expected).contains("@id,city");
        assertThat(json.get("tokens").asInt()).isPositive();
    }

    @Test
    void testEncodeReturnsTheSdkTextForEachMode() throws Exception {
        String data = "[{\"id\":1,\"city\":\"Cairo\"},{\"id\":2,\"city\":\"Lima\"}]";
        for (String mode : new String[] {"compact", "readable", "typed"}) {
            HttpResponse<String> resp = client.send(HttpRequest.newBuilder()
                    .uri(URI.create("http://localhost:" + port + "/api/encode"))
                    .POST(HttpRequest.BodyPublishers.ofString("{\"mode\":\"" + mode + "\",\"data\":" + data + "}")).build(),
                    HttpResponse.BodyHandlers.ofString());
            assertThat(resp.statusCode()).as(mode).isEqualTo(200);
            com.fasterxml.jackson.databind.JsonNode json = new com.fasterxml.jackson.databind.ObjectMapper().readTree(resp.body());
            String text = json.get("text").asText();
            String expected = switch (mode) {
                case "readable" -> com.jdogo.core.doc.DocCodec.encodeLegibleKeys(new com.fasterxml.jackson.databind.ObjectMapper().readValue(data, Object.class));
                case "typed" -> "!JDOGO/2 @doc\n" + com.jdogo.core.doc.DocCodec.encode(new com.fasterxml.jackson.databind.ObjectMapper().readValue(data, Object.class));
                default -> com.jdogo.core.doc.DocCodec.encode(new com.fasterxml.jackson.databind.ObjectMapper().readValue(data, Object.class));
            };
            assertThat(text).as(mode).isEqualTo(expected);
            // typed adds a first line, so on a two-row table it can tie with JSON
            assertThat(json.get("tokensCl100k").asInt()).isPositive().isLessThanOrEqualTo(json.get("jsonTokensCl100k").asInt());
        }
        HttpResponse<String> bad = client.send(HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + "/api/encode"))
                .POST(HttpRequest.BodyPublishers.ofString("{\"mode\":\"nope\",\"data\":[1]}")).build(),
                HttpResponse.BodyHandlers.ofString());
        assertThat(bad.statusCode()).isEqualTo(400);
        assertThat(bad.body()).contains("mode must be compact, readable or typed");
    }

    @Test
    void testGrammarMatchesOneCellPerColumn() throws Exception {
        assertThat(PlaygroundServer.plainTableColumns("@id,name,city\n1,a,b")).containsExactly("id", "name", "city");
        // Forms that are not one cell per name fall back to the generic grammar
        for (String header : new String[] {"@id+,n\n1,a", "@s=open,n\n1", "@c{n,m},id\na,b,1", "@city@Paris;Oslo\n0", "@:id\n1", "@=a,b\n1,2"}) {
            assertThat(PlaygroundServer.plainTableColumns(header)).as(header).isNull();
        }
        HttpResponse<String> resp = client.send(HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + "/api/gbnf"))
                .POST(HttpRequest.BodyPublishers.ofString("[{\"id\":1,\"s\":\"open\"},{\"id\":2,\"s\":\"open\"},{\"id\":3,\"s\":\"open\"}]")).build(),
                HttpResponse.BodyHandlers.ofString());
        assertThat(resp.body()).contains("\"kind\" : \"table\"").contains("header ::= \\\"@id,s\\\"");
    }

    @Test
    void testForwardedAddressesAreTrustedOnlyFromProxies() throws Exception {
        java.net.InetAddress loop = java.net.InetAddress.getByName("127.0.0.1");
        java.net.InetAddress lan = java.net.InetAddress.getByName("172.18.0.5");
        java.net.InetAddress internet = java.net.InetAddress.getByName("203.0.113.9");
        String before = System.getProperty("jdogo.trustedProxies");
        try {
            System.clearProperty("jdogo.trustedProxies");
            assertThat(PlaygroundServer.isTrustedProxy(loop)).isTrue();
            assertThat(PlaygroundServer.isTrustedProxy(lan)).isFalse();
            assertThat(PlaygroundServer.isTrustedProxy(internet)).isFalse();
            System.setProperty("jdogo.trustedProxies", "private");
            assertThat(PlaygroundServer.isTrustedProxy(lan)).isTrue();
            assertThat(PlaygroundServer.isTrustedProxy(internet)).isFalse();
            System.setProperty("jdogo.trustedProxies", "203.0.113.9");
            assertThat(PlaygroundServer.isTrustedProxy(internet)).isTrue();
            assertThat(PlaygroundServer.isTrustedProxy(null)).isFalse();
        } finally {
            if (before == null) System.clearProperty("jdogo.trustedProxies"); else System.setProperty("jdogo.trustedProxies", before);
        }
    }

    @Test
    void testIdleRateLimitBucketsAreForgotten() throws Exception {
        client.send(HttpRequest.newBuilder().uri(URI.create("http://localhost:" + port + "/api/tokens"))
                .POST(HttpRequest.BodyPublishers.ofString("x")).build(), HttpResponse.BodyHandlers.ofString());
        assertThat(PlaygroundServer.RateLimitingFilter.trackedClients()).isPositive();
        // A sweep far in the future finds every bucket idle
        PlaygroundServer.RateLimitingFilter.sweep(System.currentTimeMillis() + 3_600_000L);
        assertThat(PlaygroundServer.RateLimitingFilter.trackedClients()).isZero();
    }

    @Test
    void testTokenBatchCountsEachTextInOrder() throws Exception {
        HttpResponse<String> resp = post("/api/tokens/batch", "{\"texts\":[\"hello world\",\"\",\"@id,name\\n1,Ada\"],\"encoding\":\"o200k\"}");
        assertThat(resp.statusCode()).isEqualTo(200);
        com.fasterxml.jackson.databind.JsonNode tokens = new com.fasterxml.jackson.databind.ObjectMapper().readTree(resp.body()).get("tokens");
        assertThat(tokens.size()).isEqualTo(3);
        assertThat(tokens.get(0).asInt()).isEqualTo(2);
        assertThat(tokens.get(1).asInt()).isZero();
        assertThat(tokens.get(2).asInt()).isPositive();
        assertThat(post("/api/tokens/batch", "{\"texts\":\"nope\"}").statusCode()).isEqualTo(400);
    }
}
