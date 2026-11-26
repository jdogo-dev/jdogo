package com.jdogo.playground;

import com.fasterxml.jackson.core.type.TypeReference;
import com.jdogo.api.FormatMode;
import com.sun.net.httpserver.HttpExchange;
import com.sun.net.httpserver.HttpHandler;
import com.sun.net.httpserver.HttpServer;

import java.io.*;
import java.net.InetSocketAddress;
import java.nio.charset.StandardCharsets;
import java.util.Collections;
import java.util.LinkedHashMap;
import java.util.Map;
import java.util.concurrent.Executors;

public class PlaygroundServer {

    private final PlaygroundService service = new PlaygroundService();
    private final ComparisonService comparison = new ComparisonService();
    private final MillionRecordStressService stressService = new MillionRecordStressService();
    private final Object comparisonLock = new Object();   // timings are only meaningful when runs do not overlap
    /** Compares run one at a time (for honest timings), so admit one running plus a few waiting and
     *  answer the rest with 503 at once, instead of letting blocked threads pile up behind the lock. */
    static final int MAX_QUEUED_COMPARES = 6;
    private final java.util.concurrent.Semaphore compareAdmission = new java.util.concurrent.Semaphore(1 + MAX_QUEUED_COMPARES);
    private final StudioLiveService studioLive = new StudioLiveService(comparison, comparisonLock);
    private HttpServer server;

    public static void main(String[] args) throws Exception {
        int port = 8080;
        boolean refreshLive = "true".equalsIgnoreCase(System.getProperty("jdogo.refresh.live"));
        if (args.length > 0) {
            try {
                port = Integer.parseInt(args[0]);
            } catch (NumberFormatException ignored) {}
            for (String arg : args) {
                if ("--refresh-live".equalsIgnoreCase(arg)) {
                    refreshLive = true;
                }
            }
        }
        PlaygroundServer playgroundServer = new PlaygroundServer();
        playgroundServer.start(port);
        if (refreshLive) {
            System.out.println("Refreshing live comparison measurements in background...");
            playgroundServer.studioLive.refreshAsync();
        }
        System.out.println("🐕 JDogo Playground running at: http://localhost:" + playgroundServer.getPort());
        System.out.println("Press Ctrl+C to exit.");
    }

    /** Developer endpoints (re-measure, million-row stress, LLM proxy) run only with -Djdogo.dev=true. */
    static boolean devMode() {
        return "true".equalsIgnoreCase(System.getProperty("jdogo.dev"));
    }

    private static boolean refuseUnlessDev(HttpExchange exchange, String what) throws IOException {
        if (devMode()) return false;
        sendResponse(exchange, 403, "{\"error\":\"" + what + " is only available when the server runs with -Djdogo.dev=true\"}");
        return true;
    }

    public synchronized void start(int port) throws IOException {
        server = HttpServer.create(new InetSocketAddress(port), 0);
        server.setExecutor(Executors.newFixedThreadPool(Math.max(4, 2 * Runtime.getRuntime().availableProcessors())));

        server.createContext("/", new StaticFileHandler());
        server.createContext("/api/health", exchange -> sendResponse(exchange, 200, "{\"status\":\"UP\"}"));
        server.createContext("/api/compact", new CompactHandler());
        server.createContext("/api/decode", new DecodeHandler());
        server.createContext("/api/diff", new DiffHandler());
        server.createContext("/api/tokens", new TokensHandler());
        server.createContext("/api/tokens/spans", new TokenSpansHandler());
        server.createContext("/api/compare/cases", new CompareCasesHandler());
        server.createContext("/api/compare", new CompareHandler());
        server.createContext("/api/gbnf", new GbnfHandler());
        server.createContext("/api/profile", new ProfileHandler());
        server.createContext("/api/columnar", new ColumnarHandler());
        server.createContext("/api/llm/compare", new LlmCompareHandler());
        server.createContext("/api/stress/million", new MillionStressHandler());
        server.createContext("/api/compute/eval", new ComputeEvalHandler());
        server.createContext("/api/compute/schemacard", new ComputeSchemaCardHandler());
        server.createContext("/api/compute/ask", new ComputeAskHandler());
        server.createContext("/api/test/suite", new TestSuiteHandler());
        server.createContext("/api/studio/live", new StudioLiveHandler());
        server.createContext("/api/studio/prompt", new StudioPromptHandler());

        server.start();
    }

    public synchronized void stop() {
        if (server != null) {
            server.stop(0);
            server = null;
        }
    }

    public synchronized int getPort() {
        return server != null ? server.getAddress().getPort() : -1;
    }

    public static final int MAX_REQUEST_BODY_BYTES = 10 * 1024 * 1024; // 10 MB limit

    public static class PayloadTooLargeException extends RuntimeException {
        public PayloadTooLargeException(String message) {
            super(message);
        }
    }

    private static void sendResponse(HttpExchange exchange, int statusCode, String responseText) throws IOException {
        byte[] bytes = responseText.getBytes(StandardCharsets.UTF_8);
        exchange.getResponseHeaders().set("Content-Type", "application/json; charset=utf-8");
        exchange.getResponseHeaders().set("X-Content-Type-Options", "nosniff");
        exchange.getResponseHeaders().set("X-Frame-Options", "DENY");
        exchange.getResponseHeaders().set("Content-Security-Policy", "default-src 'self' 'unsafe-inline'");
        exchange.getResponseHeaders().set("Referrer-Policy", "strict-origin-when-cross-origin");
        exchange.sendResponseHeaders(statusCode, bytes.length);
        try (OutputStream os = exchange.getResponseBody()) {
            os.write(bytes);
        }
    }

    private static String readBody(HttpExchange exchange) throws IOException {
        try (InputStream is = exchange.getRequestBody()) {
            ByteArrayOutputStream baos = new ByteArrayOutputStream();
            byte[] buf = new byte[8192];
            int n;
            int total = 0;
            while ((n = is.read(buf)) != -1) {
                total += n;
                if (total > MAX_REQUEST_BODY_BYTES) {
                    throw new PayloadTooLargeException("Request payload exceeds maximum allowed size (10 MB)");
                }
                baos.write(buf, 0, n);
            }
            return baos.toString(StandardCharsets.UTF_8);
        }
    }

    private class StaticFileHandler implements HttpHandler {
        @Override
        public void handle(HttpExchange exchange) throws IOException {
            String path = exchange.getRequestURI().normalize().getPath();
            if (path.equals("/")) {
                path = "/index.html";
            }
            if (path.contains("..")) {
                sendResponse(exchange, 400, "Bad Request");
                return;
            }
            String resourcePath = "/static" + path;
            InputStream is = getClass().getResourceAsStream(resourcePath);
            if (is == null) {
                sendResponse(exchange, 404, "404 Not Found");
                return;
            }
            byte[] bytes = is.readAllBytes();
            String contentType = "application/octet-stream";
            if (path.endsWith(".html")) contentType = "text/html; charset=utf-8";
            else if (path.endsWith(".css")) contentType = "text/css; charset=utf-8";
            else if (path.endsWith(".js")) contentType = "application/javascript; charset=utf-8";
            else if (path.endsWith(".json")) contentType = "application/json; charset=utf-8";
            else if (path.endsWith(".jpg") || path.endsWith(".jpeg")) contentType = "image/jpeg";
            else if (path.endsWith(".png")) contentType = "image/png";
            else if (path.endsWith(".svg")) contentType = "image/svg+xml";
            else if (path.endsWith(".ico")) contentType = "image/x-icon";

            exchange.getResponseHeaders().set("Content-Type", contentType);
            exchange.getResponseHeaders().set("X-Content-Type-Options", "nosniff");
            exchange.getResponseHeaders().set("X-Frame-Options", "DENY");
            exchange.sendResponseHeaders(200, bytes.length);
            try (OutputStream os = exchange.getResponseBody()) {
                os.write(bytes);
            }
        }
    }

    private class CompactHandler implements HttpHandler {
        @Override
        public void handle(HttpExchange exchange) throws IOException {
            if (!"POST".equalsIgnoreCase(exchange.getRequestMethod())) {
                sendResponse(exchange, 405, "Method Not Allowed");
                return;
            }
            try {
                String query = exchange.getRequestURI().getQuery();
                FormatMode mode = FormatMode.COMPACT;
                if (query != null && query.toUpperCase().contains("MODE=TYPED")) {
                    mode = FormatMode.TYPED;
                }
                String body = readBody(exchange);
                PlaygroundService.CompactResponse resp = service.compact(body, mode);
                String json = service.getObjectMapper().writeValueAsString(resp);
                sendResponse(exchange, 200, json);
            } catch (PayloadTooLargeException e) {
                sendResponse(exchange, 413, "{\"error\":\"" + e.getMessage() + "\"}");
            } catch (Exception e) {
                sendResponse(exchange, 400, "{\"error\":\"Invalid request: " + sanitizeError(e.getMessage()) + "\"}");
            }
        }
    }

    private class DecodeHandler implements HttpHandler {
        @Override
        public void handle(HttpExchange exchange) throws IOException {
            if (!"POST".equalsIgnoreCase(exchange.getRequestMethod())) {
                sendResponse(exchange, 405, "Method Not Allowed");
                return;
            }
            try {
                String body = readBody(exchange);
                Object decoded = service.decode(body);
                String json = service.getObjectMapper().writeValueAsString(decoded);
                sendResponse(exchange, 200, json);
            } catch (PayloadTooLargeException e) {
                sendResponse(exchange, 413, "{\"error\":\"" + e.getMessage() + "\"}");
            } catch (Exception e) {
                sendResponse(exchange, 400, "{\"error\":\"Invalid request: " + sanitizeError(e.getMessage()) + "\"}");
            }
        }
    }

    private class DiffHandler implements HttpHandler {
        @Override
        public void handle(HttpExchange exchange) throws IOException {
            if (!"POST".equalsIgnoreCase(exchange.getRequestMethod())) {
                sendResponse(exchange, 405, "Method Not Allowed");
                return;
            }
            try {
                String body = readBody(exchange);
                Map<String, Map<String, Object>> input = service.getObjectMapper().readValue(
                        body, new TypeReference<>() {}
                );
                Map<String, Object> base = input.getOrDefault("base", Collections.emptyMap());
                Map<String, Object> target = input.getOrDefault("target", Collections.emptyMap());

                String deltaWire = service.diff(base, target);
                sendResponse(exchange, 200, service.getObjectMapper().writeValueAsString(Map.of("delta", deltaWire)));
            } catch (PayloadTooLargeException e) {
                sendResponse(exchange, 413, "{\"error\":\"" + e.getMessage() + "\"}");
            } catch (Exception e) {
                sendResponse(exchange, 400, "{\"error\":\"Invalid request: " + sanitizeError(e.getMessage()) + "\"}");
            }
        }
    }

    private class TokensHandler implements HttpHandler {
        @Override
        public void handle(HttpExchange exchange) throws IOException {
            if (!"POST".equalsIgnoreCase(exchange.getRequestMethod())) {
                sendResponse(exchange, 405, "Method Not Allowed");
                return;
            }
            try {
                ComparisonService.Tokens t = comparison.tokens(readBody(exchange));
                sendResponse(exchange, 200, service.getObjectMapper().writeValueAsString(t));
            } catch (PayloadTooLargeException e) {
                sendResponse(exchange, 413, "{\"error\":\"" + e.getMessage() + "\"}");
            } catch (Exception e) {
                sendResponse(exchange, 400, "{\"error\":\"Invalid request: " + sanitizeError(e.getMessage()) + "\"}");
            }
        }
    }

    /** POST {"text": "...", "encoding": "cl100k" | "o200k"} returns the token pieces of the text. */
    private class TokenSpansHandler implements HttpHandler {
        @Override
        public void handle(HttpExchange exchange) throws IOException {
            if (!"POST".equalsIgnoreCase(exchange.getRequestMethod())) {
                sendResponse(exchange, 405, "Method Not Allowed");
                return;
            }
            try {
                com.fasterxml.jackson.databind.JsonNode req = service.getObjectMapper().readTree(readBody(exchange));
                String text = req.path("text").asText("");
                if (text.length() > TokenSpans.MAX_CHARS) {
                    sendResponse(exchange, 413, "{\"error\":\"Text is longer than " + TokenSpans.MAX_CHARS + " characters\"}");
                    return;
                }
                TokenSpans.Result r = TokenSpans.split(text, req.path("encoding").asText("cl100k"));
                sendResponse(exchange, 200, service.getObjectMapper().writeValueAsString(r));
            } catch (PayloadTooLargeException e) {
                sendResponse(exchange, 413, "{\"error\":\"" + e.getMessage() + "\"}");
            } catch (Exception e) {
                sendResponse(exchange, 400, "{\"error\":\"Invalid request: " + sanitizeError(e.getMessage()) + "\"}");
            }
        }
    }

    /** GET: progress and the latest live measurement. POST: start a new measurement (dev only). */
    private class StudioLiveHandler implements HttpHandler {
        @Override
        public void handle(HttpExchange exchange) throws IOException {
            String method = exchange.getRequestMethod();
            try {
                if ("POST".equalsIgnoreCase(method)) {
                    // Only the server's own setting counts: a request header would let any visitor turn it on.
                    if (!devMode()) {
                        sendResponse(exchange, 403, "{\"error\":\"POST /api/studio/live is disabled in public mode. Use dev flag or scripts/build_studio_evidence.py.\"}");
                        return;
                    }
                    studioLive.refreshAsync();
                } else if (!"GET".equalsIgnoreCase(method)) {
                    sendResponse(exchange, 405, "Method Not Allowed");
                    return;
                }
                sendResponse(exchange, 200, service.getObjectMapper().writeValueAsString(studioLive.snapshot()));
            } catch (Exception e) {
                sendResponse(exchange, 500, "{\"error\":\"" + sanitizeError(e.getMessage()) + "\"}");
            }
        }
    }

    /** POST {"question", "data"}: the prompt this build's JDogo would send to a model, with its token count. */
    private class StudioPromptHandler implements HttpHandler {
        @Override
        public void handle(HttpExchange exchange) throws IOException {
            if (!"POST".equalsIgnoreCase(exchange.getRequestMethod())) {
                sendResponse(exchange, 405, "Method Not Allowed");
                return;
            }
            try {
                Map<String, Object> req = service.getObjectMapper().readValue(readBody(exchange), new TypeReference<>() {});
                String question = String.valueOf(req.getOrDefault("question", ""));
                Object data = req.get("data");
                if (data == null) {
                    sendResponse(exchange, 400, "{\"error\":\"data is required\"}");
                    return;
                }
                String prompt = com.jdogo.ai.JDogoAI.formatQueryPrompt(question, data);
                Map<String, Object> resp = new java.util.LinkedHashMap<>();
                resp.put("prompt", prompt);
                resp.put("tokens", comparison.tokens(prompt).cl100k());
                sendResponse(exchange, 200, service.getObjectMapper().writeValueAsString(resp));
            } catch (PayloadTooLargeException e) {
                sendResponse(exchange, 413, "{\"error\":\"" + e.getMessage() + "\"}");
            } catch (Exception e) {
                sendResponse(exchange, 400, "{\"error\":\"Invalid request: " + sanitizeError(e.getMessage()) + "\"}");
            }
        }
    }

    private class CompareCasesHandler implements HttpHandler {
        @Override
        public void handle(HttpExchange exchange) throws IOException {
            try {
                java.util.List<Map<String, Object>> out = new java.util.ArrayList<>();
                for (ComparisonCases.Case c : ComparisonCases.all()) {
                    Map<String, Object> m = new java.util.LinkedHashMap<>();
                    m.put("id", c.id());
                    m.put("group", c.group());
                    m.put("title", c.title());
                    m.put("description", c.description());
                    m.put("set", c.set());
                    m.put("large", c.large());
                    out.add(m);
                }
                sendResponse(exchange, 200, service.getObjectMapper().writeValueAsString(out));
            } catch (Exception e) {
                sendResponse(exchange, 500, "{\"error\":\"" + sanitizeError(e.getMessage()) + "\"}");
            }
        }
    }

    private class CompareHandler implements HttpHandler {
        @Override
        public void handle(HttpExchange exchange) throws IOException {
            if (!"POST".equalsIgnoreCase(exchange.getRequestMethod())) {
                sendResponse(exchange, 405, "Method Not Allowed");
                return;
            }
            if (!compareAdmission.tryAcquire()) {
                exchange.getResponseHeaders().set("Retry-After", "5");
                sendResponse(exchange, 503, "{\"error\":\"The playground is busy comparing other data. Try again in a few seconds.\"}");
                return;
            }
            try {
                com.fasterxml.jackson.databind.JsonNode req = service.getObjectMapper().readTree(readBody(exchange));
                // Full timing (250 ms per measurement) is for local benchmarking only.
                boolean full = devMode() && "full".equalsIgnoreCase(req.path("perf").asText("light"));
                ComparisonService.CaseResult result;
                synchronized (comparisonLock) {
                    if (req.hasNonNull("caseId")) {
                        ComparisonCases.Case c = ComparisonCases.find(req.get("caseId").asText()).orElse(null);
                        if (c == null) {
                            sendResponse(exchange, 404, "{\"error\":\"Unknown case\"}");
                            return;
                        }
                        result = comparison.run(c.id(), c.group(), c.title(), c.description(), ComparisonCases.toJson(c.data().get()), full);
                    } else if (req.has("data")) {
                        String title = req.path("title").asText("Your JSON");
                        // Pasted data: short timing loops, so one request costs a fraction of a second
                        result = full
                                ? comparison.run("custom", "Custom", title, "JSON pasted in the playground editor.", req.get("data").toString(), true)
                                : comparison.run("custom", "Custom", title, "JSON pasted in the playground editor.", req.get("data").toString(), 8, 4);
                    } else {
                        sendResponse(exchange, 400, "{\"error\":\"Provide caseId or data\"}");
                        return;
                    }
                }
                sendResponse(exchange, 200, service.getObjectMapper().writeValueAsString(result));
            } catch (PayloadTooLargeException e) {
                sendResponse(exchange, 413, "{\"error\":\"" + e.getMessage() + "\"}");
            } catch (Exception e) {
                sendResponse(exchange, 400, "{\"error\":\"Invalid request: " + sanitizeError(e.getMessage()) + "\"}");
            } finally {
                compareAdmission.release();
            }
        }
    }

    private class GbnfHandler implements HttpHandler {
        @Override
        public void handle(HttpExchange exchange) throws IOException {
            if (!"POST".equalsIgnoreCase(exchange.getRequestMethod())) {
                sendResponse(exchange, 405, "Method Not Allowed");
                return;
            }
            try {
                String body = readBody(exchange);
                Object parsed = service.getObjectMapper().readValue(body, Object.class);
                String jdogoText = com.jdogo.core.doc.DocCodec.encode(parsed);
                String gbnf = generateGbnf(jdogoText);
                java.util.Map<String, Object> resp = new java.util.LinkedHashMap<>();
                resp.put("jdogo", jdogoText);
                resp.put("gbnf", gbnf);
                ComparisonService.Tokens tok = comparison.tokens(jdogoText != null ? jdogoText : "");
                resp.put("tokensCl100k", tok.cl100k());
                resp.put("tokensO200k", tok.o200k());
                sendResponse(exchange, 200, service.getObjectMapper().writeValueAsString(resp));
            } catch (PayloadTooLargeException e) {
                sendResponse(exchange, 413, "{\"error\":\"" + e.getMessage() + "\"}");
            } catch (Exception e) {
                sendResponse(exchange, 400, "{\"error\":\"Invalid request: " + sanitizeError(e.getMessage()) + "\"}");
            }
        }
    }

    private class ProfileHandler implements HttpHandler {
        @Override
        public void handle(HttpExchange exchange) throws IOException {
            if (!"POST".equalsIgnoreCase(exchange.getRequestMethod())) {
                sendResponse(exchange, 405, "Method Not Allowed");
                return;
            }
            try {
                String body = readBody(exchange);
                Object parsed = service.getObjectMapper().readValue(body, Object.class);
                com.jdogo.ai.optimizer.JDogoContextProfiler profiler = new com.jdogo.ai.optimizer.JDogoContextProfiler();
                com.jdogo.ai.optimizer.JDogoContextProfiler.ContextEconomyReport result = profiler.profile(parsed);
                sendResponse(exchange, 200, service.getObjectMapper().writeValueAsString(result));
            } catch (PayloadTooLargeException e) {
                sendResponse(exchange, 413, "{\"error\":\"" + e.getMessage() + "\"}");
            } catch (Exception e) {
                sendResponse(exchange, 400, "{\"error\":\"Invalid request: " + sanitizeError(e.getMessage()) + "\"}");
            }
        }
    }

    private class ColumnarHandler implements HttpHandler {
        @Override
        public void handle(HttpExchange exchange) throws IOException {
            if (!"POST".equalsIgnoreCase(exchange.getRequestMethod())) {
                sendResponse(exchange, 405, "Method Not Allowed");
                return;
            }
            try {
                String body = readBody(exchange);
                String text = body.trim();
                if (text.startsWith("{") || text.startsWith("[")) {
                    Object parsed = service.getObjectMapper().readValue(body, Object.class);
                    text = com.jdogo.core.doc.DocCodec.encode(parsed);
                }
                com.jdogo.core.doc.JDogoColumnarBatch batch = com.jdogo.core.doc.JDogoColumnarReader.read(text);
                java.util.Map<String, Object> resp = new java.util.LinkedHashMap<>();
                resp.put("rowCount", batch.rowCount());
                resp.put("columnCount", batch.columnCount());
                resp.put("columns", batch.toColumnarMap());
                java.util.Map<String, String> types = new java.util.LinkedHashMap<>();
                for (String colName : batch.columnNames()) {
                    types.put(colName, batch.columnType(colName).getSimpleName());
                }
                resp.put("types", types);
                resp.put("jdogo", text);
                sendResponse(exchange, 200, service.getObjectMapper().writeValueAsString(resp));
            } catch (PayloadTooLargeException e) {
                sendResponse(exchange, 413, "{\"error\":\"" + e.getMessage() + "\"}");
            } catch (Exception e) {
                sendResponse(exchange, 400, "{\"error\":\"Invalid request: " + sanitizeError(e.getMessage()) + "\"}");
            }
        }
    }

    private class LlmCompareHandler implements HttpHandler {
        private final java.net.http.HttpClient httpClient = java.net.http.HttpClient.newBuilder()
                .connectTimeout(java.time.Duration.ofSeconds(15))
                .build();

        @Override
        public void handle(HttpExchange exchange) throws IOException {
            if (refuseUnlessDev(exchange, "The live model comparison")) return;
            if (!"POST".equalsIgnoreCase(exchange.getRequestMethod())) {
                sendResponse(exchange, 405, "Method Not Allowed");
                return;
            }
            try {
                String body = readBody(exchange);
                com.fasterxml.jackson.databind.JsonNode req = service.getObjectMapper().readTree(body);
                String provider = req.path("provider").asText("simulated").toLowerCase();
                String apiKey = req.path("apiKey").asText("").trim();
                String model = req.path("model").asText("gemini-1.5-flash");
                String taskPrompt = req.path("prompt").asText("Analyze this data and return the top 2 records:");

                Object dataObj;
                if (req.has("data")) {
                    dataObj = service.getObjectMapper().treeToValue(req.get("data"), Object.class);
                } else {
                    dataObj = java.util.List.of(
                        java.util.Map.of("id", 1, "service", "payment-gw", "latency_ms", 14.2, "status", 200),
                        java.util.Map.of("id", 2, "service", "auth-vault", "latency_ms", 4.8, "status", 200),
                        java.util.Map.of("id", 3, "service", "order-engine", "latency_ms", 128.5, "status", 500)
                    );
                }

                String jsonWire = service.getObjectMapper().writeValueAsString(dataObj);
                String jdogoWire = com.jdogo.core.doc.DocCodec.encode(dataObj);

                String promptJson = taskPrompt + "\n\nPayload:\n" + jsonWire;
                String promptJdogo = "Format: JDogo 2.0 (lossless schema-in-header tabular wire format)\n" + taskPrompt + "\n\nPayload:\n" + jdogoWire;

                ComparisonService.Tokens tokJson = comparison.tokens(promptJson);
                ComparisonService.Tokens tokJdogo = comparison.tokens(promptJdogo);

                int jsonTokens = tokJson.cl100k();
                int jdogoTokens = tokJdogo.cl100k();

                String jsonResponseText = "";
                String jdogoResponseText = "";
                long jsonLatencyMs = 0;
                long jdogoLatencyMs = 0;
                boolean isLive = false;

                if (!apiKey.isEmpty() && !"simulated".equals(provider)) {
                    if (provider.contains("gemini") || model.contains("gemini")) {
                        String geminiUrl = "https://generativelanguage.googleapis.com/v1beta/models/" + model + ":generateContent?key=" + apiKey;
                        long t0 = System.currentTimeMillis();
                        var resJson = callGemini(geminiUrl, promptJson);
                        jsonLatencyMs = System.currentTimeMillis() - t0;
                        jsonResponseText = resJson.text;
                        if (resJson.promptTokens > 0) jsonTokens = resJson.promptTokens;

                        long t1 = System.currentTimeMillis();
                        var resJdogo = callGemini(geminiUrl, promptJdogo);
                        jdogoLatencyMs = System.currentTimeMillis() - t1;
                        jdogoResponseText = resJdogo.text;
                        if (resJdogo.promptTokens > 0) jdogoTokens = resJdogo.promptTokens;
                        isLive = true;
                    } else {
                        String openaiUrl = "https://api.openai.com/v1/chat/completions";
                        long t0 = System.currentTimeMillis();
                        var resJson = callOpenAi(openaiUrl, apiKey, model, promptJson);
                        jsonLatencyMs = System.currentTimeMillis() - t0;
                        jsonResponseText = resJson.text;
                        if (resJson.promptTokens > 0) jsonTokens = resJson.promptTokens;

                        long t1 = System.currentTimeMillis();
                        var resJdogo = callOpenAi(openaiUrl, apiKey, model, promptJdogo);
                        jdogoLatencyMs = System.currentTimeMillis() - t1;
                        jdogoResponseText = resJdogo.text;
                        if (resJdogo.promptTokens > 0) jdogoTokens = resJdogo.promptTokens;
                        isLive = true;
                    }
                }

                if (!isLive) {
                    jsonLatencyMs = Math.round(jsonTokens * 2.8 + 120);
                    jdogoLatencyMs = Math.round(jdogoTokens * 2.8 + 120);
                    jsonResponseText = "Top 2 records identified:\n1. order-engine (latency 128.5ms, status 500 - anomaly detected)\n2. payment-gw (latency 14.2ms, status 200 - normal operation)";
                    jdogoResponseText = "Top 2 records identified:\n1. order-engine (latency 128.5ms, status 500 - anomaly detected)\n2. payment-gw (latency 14.2ms, status 200 - normal operation)";
                }

                int tokensSaved = Math.max(0, jsonTokens - jdogoTokens);
                double pctSaved = jsonTokens > 0 ? (tokensSaved * 100.0) / jsonTokens : 0.0;
                double pricePerM = model.contains("flash") ? 0.075 : (model.contains("mini") ? 0.15 : 2.50);
                double annualSavings1m = ((tokensSaved / 1_000_000.0) * pricePerM) * 12_000_000;

                Map<String, Object> resp = new java.util.LinkedHashMap<>();
                resp.put("provider", provider);
                resp.put("model", model);
                resp.put("liveCall", isLive);
                resp.put("tokensSaved", tokensSaved);
                resp.put("tokenSavingsPct", pctSaved);
                resp.put("ttftReductionMs", Math.max(0, jsonLatencyMs - jdogoLatencyMs));
                resp.put("annualDollarSavingsPerMillionMonthlyCalls", annualSavings1m);

                Map<String, Object> jData = new java.util.LinkedHashMap<>();
                jData.put("promptTokens", jsonTokens);
                jData.put("latencyMs", jsonLatencyMs);
                jData.put("response", jsonResponseText);
                jData.put("rawPrompt", promptJson);
                resp.put("json", jData);

                Map<String, Object> dData = new java.util.LinkedHashMap<>();
                dData.put("promptTokens", jdogoTokens);
                dData.put("latencyMs", jdogoLatencyMs);
                dData.put("response", jdogoResponseText);
                dData.put("rawPrompt", promptJdogo);
                resp.put("jdogo", dData);

                sendResponse(exchange, 200, service.getObjectMapper().writeValueAsString(resp));
            } catch (Exception e) {
                sendResponse(exchange, 400, "{\"error\":\"" + sanitizeError(e.getMessage()) + "\"}");
            }
        }

        private record LlmCallResult(String text, int promptTokens) {}

        private LlmCallResult callGemini(String url, String promptText) throws Exception {
            Map<String, Object> body = Map.of(
                "contents", java.util.List.of(
                    Map.of("parts", java.util.List.of(Map.of("text", promptText)))
                )
            );
            String bodyJson = service.getObjectMapper().writeValueAsString(body);
            var req = java.net.http.HttpRequest.newBuilder()
                .uri(java.net.URI.create(url))
                .header("Content-Type", "application/json")
                .POST(java.net.http.HttpRequest.BodyPublishers.ofString(bodyJson))
                .build();
            var res = httpClient.send(req, java.net.http.HttpResponse.BodyHandlers.ofString());
            if (res.statusCode() != 200) {
                throw new IOException("Gemini API error (HTTP " + res.statusCode() + "): " + res.body());
            }
            var root = service.getObjectMapper().readTree(res.body());
            String text = root.path("candidates").path(0).path("content").path("parts").path(0).path("text").asText("");
            int tok = root.path("usageMetadata").path("promptTokenCount").asInt(0);
            return new LlmCallResult(text, tok);
        }

        private LlmCallResult callOpenAi(String url, String apiKey, String model, String promptText) throws Exception {
            Map<String, Object> body = Map.of(
                "model", model,
                "messages", java.util.List.of(
                    Map.of("role", "user", "content", promptText)
                )
            );
            String bodyJson = service.getObjectMapper().writeValueAsString(body);
            var req = java.net.http.HttpRequest.newBuilder()
                .uri(java.net.URI.create(url))
                .header("Content-Type", "application/json")
                .header("Authorization", "Bearer " + apiKey)
                .POST(java.net.http.HttpRequest.BodyPublishers.ofString(bodyJson))
                .build();
            var res = httpClient.send(req, java.net.http.HttpResponse.BodyHandlers.ofString());
            if (res.statusCode() != 200) {
                throw new IOException("OpenAI API error (HTTP " + res.statusCode() + "): " + res.body());
            }
            var root = service.getObjectMapper().readTree(res.body());
            String text = root.path("choices").path(0).path("message").path("content").asText("");
            int tok = root.path("usage").path("prompt_tokens").asInt(0);
            return new LlmCallResult(text, tok);
        }
    }

    private class MillionStressHandler implements HttpHandler {
        @Override
        public void handle(HttpExchange exchange) throws IOException {
            if (refuseUnlessDev(exchange, "The million-row stress test")) return;
            if (!"POST".equalsIgnoreCase(exchange.getRequestMethod()) && !"GET".equalsIgnoreCase(exchange.getRequestMethod())) {
                sendResponse(exchange, 405, "Method Not Allowed");
                return;
            }
            try {
                int count = 1_000_000;
                String mode = "all";
                String query = exchange.getRequestURI().getQuery();
                if (query != null) {
                    for (String param : query.split("&")) {
                        String[] pair = param.split("=");
                        if (pair.length == 2) {
                            if ("count".equalsIgnoreCase(pair[0])) {
                                try {
                                    count = Math.max(10_000, Math.min(2_000_000, Integer.parseInt(pair[1])));
                                } catch (NumberFormatException ignored) {}
                            } else if ("mode".equalsIgnoreCase(pair[0])) {
                                mode = pair[1].toLowerCase();
                            }
                        }
                    }
                }

                Map<String, Object> resp = new java.util.LinkedHashMap<>();
                resp.put("requestedCount", count);

                if ("streaming".equals(mode)) {
                    resp.put("streaming", stressService.runStreamingBenchmark(count));
                } else if ("buffered".equals(mode)) {
                    resp.put("buffered", stressService.runBufferedBenchmark(Math.min(count, 200_000)));
                } else {
                    resp.put("streaming", stressService.runStreamingBenchmark(count));
                    resp.put("buffered", stressService.runBufferedBenchmark(Math.min(count, 200_000)));
                }

                sendResponse(exchange, 200, service.getObjectMapper().writeValueAsString(resp));
            } catch (Exception e) {
                sendResponse(exchange, 500, "{\"error\":\"" + sanitizeError(e.getMessage()) + "\"}");
            }
        }
    }

    private class ComputeEvalHandler implements HttpHandler {
        @Override
        public void handle(HttpExchange exchange) throws IOException {
            if (!"POST".equalsIgnoreCase(exchange.getRequestMethod())) {
                sendResponse(exchange, 405, "Method Not Allowed");
                return;
            }
            try {
                String body = readBody(exchange);
                Map<String, Object> req = service.getObjectMapper().readValue(body, new TypeReference<>() {});
                String expression = (String) req.get("expression");
                Object data = req.get("data");

                if (expression == null || data == null) {
                    sendResponse(exchange, 400, "{\"ok\":false,\"error\":\"expression and data are required\"}");
                    return;
                }

                Object result = service.runCompute(expression, data);
                Map<String, Object> resp = new LinkedHashMap<>();
                resp.put("ok", true);
                resp.put("expression", expression);
                resp.put("result", result);
                sendResponse(exchange, 200, service.getObjectMapper().writeValueAsString(resp));
            } catch (Exception e) {
                sendResponse(exchange, 200, "{\"ok\":false,\"error\":\"" + sanitizeError(e.getMessage()) + "\"}");
            }
        }
    }

    private class ComputeSchemaCardHandler implements HttpHandler {
        @Override
        public void handle(HttpExchange exchange) throws IOException {
            if (!"POST".equalsIgnoreCase(exchange.getRequestMethod())) {
                sendResponse(exchange, 405, "Method Not Allowed");
                return;
            }
            try {
                String body = readBody(exchange);
                Map<String, Object> req = service.getObjectMapper().readValue(body, new TypeReference<>() {});
                Object data = req.get("data");

                if (data == null) {
                    sendResponse(exchange, 400, "{\"ok\":false,\"error\":\"data is required\"}");
                    return;
                }

                String schemaCard = service.generateSchemaCard(data);
                int tokens = com.jdogo.ai.tokenizer.ModelTokenizer.countTokens(schemaCard, com.jdogo.ai.tokenizer.EncodingType.CL100K_BASE);
                Map<String, Object> resp = new LinkedHashMap<>();
                resp.put("ok", true);
                resp.put("schemaCard", schemaCard);
                resp.put("tokens", tokens);
                resp.put("routingInstruction", com.jdogo.ai.compute.JDogoCompute.COMPUTE_ROUTING_INSTRUCTION);
                sendResponse(exchange, 200, service.getObjectMapper().writeValueAsString(resp));
            } catch (Exception e) {
                sendResponse(exchange, 200, "{\"ok\":false,\"error\":\"" + sanitizeError(e.getMessage()) + "\"}");
            }
        }
    }

    private class ComputeAskHandler implements HttpHandler {
        @Override
        public void handle(HttpExchange exchange) throws IOException {
            if (!"POST".equalsIgnoreCase(exchange.getRequestMethod())) {
                sendResponse(exchange, 405, "Method Not Allowed");
                return;
            }
            try {
                String body = readBody(exchange);
                Map<String, Object> req = service.getObjectMapper().readValue(body, new TypeReference<>() {});
                String question = (String) req.get("question");
                Object data = req.get("data");
                String mockResponse = (String) req.get("mockResponse");
                boolean allowGroupBy = Boolean.TRUE.equals(req.get("allowGroupBy"));

                if (question == null || data == null) {
                    sendResponse(exchange, 400, "{\"ok\":false,\"error\":\"question and data are required\"}");
                    return;
                }

                PlaygroundService.AskSimulationResponse resp = service.simulateAsk(question, data, mockResponse, allowGroupBy);
                sendResponse(exchange, 200, service.getObjectMapper().writeValueAsString(resp));
            } catch (Exception e) {
                sendResponse(exchange, 200, "{\"ok\":false,\"error\":\"" + sanitizeError(e.getMessage()) + "\"}");
            }
        }
    }

    private class TestSuiteHandler implements HttpHandler {
        @Override
        public void handle(HttpExchange exchange) throws IOException {
            String method = exchange.getRequestMethod();
            if (!"GET".equalsIgnoreCase(method) && !"POST".equalsIgnoreCase(method)) {
                sendResponse(exchange, 405, "Method Not Allowed");
                return;
            }
            try {
                boolean full = false;
                String query = exchange.getRequestURI().getQuery();
                if (query != null && query.contains("full=true")) {
                    full = true;
                }
                if ("POST".equalsIgnoreCase(method)) {
                    String body = readBody(exchange);
                    if (body != null && !body.trim().isEmpty()) {
                        try {
                            Map<String, Object> req = service.getObjectMapper().readValue(body, new TypeReference<>() {});
                            if (Boolean.TRUE.equals(req.get("full"))) {
                                full = true;
                            }
                        } catch (Exception ignored) {}
                    }
                }

                PlaygroundService.TestSuiteReport report = service.runTestSuite(full);
                sendResponse(exchange, 200, service.getObjectMapper().writeValueAsString(report));
            } catch (Exception e) {
                sendResponse(exchange, 500, "{\"ok\":false,\"error\":\"" + sanitizeError(e.getMessage()) + "\"}");
            }
        }
    }

    private static String generateGbnf(String jdogoText) {
        if (jdogoText != null && jdogoText.startsWith("@")) {
            int lineEnd = jdogoText.indexOf('\n');
            String header = lineEnd > 0 ? jdogoText.substring(0, lineEnd) : jdogoText;
            String[] cols = header.substring(1).split(",");
            return com.jdogo.ai.optimizer.JDogoGbnfGenerator.generateTableGrammar(java.util.Arrays.asList(cols));
        }
        return com.jdogo.ai.optimizer.JDogoGbnfGenerator.generateGenericGrammar();
    }

    private static String sanitizeError(String msg) {
        if (msg == null) return "Unknown error";
        return msg.replace("\"", "'").replace("\n", " ").replace("\r", "");
    }
}
