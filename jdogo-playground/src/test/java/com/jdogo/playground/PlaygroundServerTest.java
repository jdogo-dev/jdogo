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
    void testHealthEndpoint() throws Exception {
        HttpRequest req = HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + "/api/health"))
                .GET()
                .build();
        HttpResponse<String> resp = client.send(req, HttpResponse.BodyHandlers.ofString());

        assertThat(resp.statusCode()).isEqualTo(200);
        assertThat(resp.body()).contains("\"status\":\"UP\"");
    }

    @Test
    void testStaticIndexPage() throws Exception {
        HttpRequest req = HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + "/"))
                .GET()
                .build();
        HttpResponse<String> resp = client.send(req, HttpResponse.BodyHandlers.ofString());

        assertThat(resp.statusCode()).isEqualTo(200);
        assertThat(resp.body()).contains("JDogo Studio");
        assertThat(resp.body()).contains("data format for transfer and AI");
    }

    @Test
    void testStaticLogoAsset() throws Exception {
        HttpRequest req = HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + "/assets/logo.jpg"))
                .GET()
                .build();
        HttpResponse<byte[]> resp = client.send(req, HttpResponse.BodyHandlers.ofByteArray());

        assertThat(resp.statusCode()).isEqualTo(200);
        assertThat(resp.headers().firstValue("Content-Type")).contains("image/jpeg");
        assertThat(resp.body().length).isGreaterThan(1000);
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
        // Construct oversized payload exceeding 10MB
        byte[] oversized = new byte[10 * 1024 * 1024 + 1024];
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
    void testYamlAndXmlRoundTripsAreNotClaimed() throws Exception {
        HttpResponse<String> resp = post("/api/compare", "{\"caseId\":\"t_flat_100\"}");
        com.fasterxml.jackson.databind.JsonNode formats = new com.fasterxml.jackson.databind.ObjectMapper().readTree(resp.body()).get("formats");
        for (com.fasterxml.jackson.databind.JsonNode f : formats) {
            String id = f.get("id").asText();
            boolean measured = f.get("decodeMeasured").asBoolean();
            assertThat(measured).as(id).isEqualTo(!id.equals("yaml") && !id.equals("xml"));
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
        byte[] shared = java.nio.file.Files.readAllBytes(java.nio.file.Path.of("../compute_vectors.json"));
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
    void testStudioPageAndAssetsAreServed() throws Exception {
        assertThat(client.send(HttpRequest.newBuilder().uri(URI.create("http://localhost:" + port + "/")).GET().build(),
                HttpResponse.BodyHandlers.ofString()).body()).contains("JDogo Studio").contains("/studio/studio.js");
        for (String path : new String[] {"/studio/studio.js", "/studio/studio.css", "/studio/evidence.json"}) {
            HttpResponse<String> resp = client.send(HttpRequest.newBuilder()
                    .uri(URI.create("http://localhost:" + port + path)).GET().build(), HttpResponse.BodyHandlers.ofString());
            assertThat(resp.statusCode()).as(path).isEqualTo(200);
        }
        HttpResponse<String> ev = client.send(HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + "/studio/evidence.json")).GET().build(), HttpResponse.BodyHandlers.ofString());
        assertThat(ev.body()).contains("\"transfer\"").contains("\"reading\"").contains("\"experiments\"");
    }
}
