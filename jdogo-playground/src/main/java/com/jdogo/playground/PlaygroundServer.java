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
import java.util.Map;
import java.util.concurrent.Executors;

public class PlaygroundServer {

    private final PlaygroundService service = new PlaygroundService();
    private final ComparisonService comparison = new ComparisonService();
    private final Object comparisonLock = new Object();   // timings are only meaningful when runs do not overlap
    private HttpServer server;

    public static void main(String[] args) throws Exception {
        int port = 8080;
        if (args.length > 0) {
            try {
                port = Integer.parseInt(args[0]);
            } catch (NumberFormatException ignored) {}
        }
        PlaygroundServer playgroundServer = new PlaygroundServer();
        playgroundServer.start(port);
        System.out.println("🐕 JDogo Playground running at: http://localhost:" + playgroundServer.getPort());
        System.out.println("Press Ctrl+C to exit.");
    }

    public synchronized void start(int port) throws IOException {
        server = HttpServer.create(new InetSocketAddress(port), 0);
        server.setExecutor(Executors.newCachedThreadPool());

        server.createContext("/", new StaticFileHandler());
        server.createContext("/api/health", exchange -> sendResponse(exchange, 200, "{\"status\":\"UP\"}"));
        server.createContext("/api/compact", new CompactHandler());
        server.createContext("/api/decode", new DecodeHandler());
        server.createContext("/api/diff", new DiffHandler());
        server.createContext("/api/tokens", new TokensHandler());
        server.createContext("/api/compare/cases", new CompareCasesHandler());
        server.createContext("/api/compare", new CompareHandler());
        server.createContext("/api/gbnf", new GbnfHandler());
        server.createContext("/api/profile", new ProfileHandler());
        server.createContext("/api/columnar", new ColumnarHandler());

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
            try {
                com.fasterxml.jackson.databind.JsonNode req = service.getObjectMapper().readTree(readBody(exchange));
                boolean full = "full".equalsIgnoreCase(req.path("perf").asText("light"));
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
                        result = comparison.run("custom", "Custom", title, "JSON pasted in the playground editor.", req.get("data").toString(), full);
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
