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

    /**
     * The health response. JDOGO_RELEASE_ID (set by the deployment, for example the image tag) is included
     * so a deploy can confirm the new release is the one serving traffic.
     */
    static final String HEALTH_BODY = healthBody(System.getenv("JDOGO_RELEASE_ID"));

    static String healthBody(String release) {
        if (release == null || release.isBlank() || !release.matches("[A-Za-z0-9._:+-]{1,128}")) {
            return "{\"status\":\"UP\"}";
        }
        return "{\"status\":\"UP\",\"release\":\"" + release + "\"}";
    }

    private void registerContext(String path, HttpHandler handler) {
        com.sun.net.httpserver.HttpContext ctx = server.createContext(path, handler);
        ctx.getFilters().add(new LoggingFilter());
        ctx.getFilters().add(new RateLimitingFilter());
    }

    public synchronized void start(int port) throws IOException {
        server = HttpServer.create(new InetSocketAddress(port), 0);
        server.setExecutor(Executors.newFixedThreadPool(Math.max(4, 2 * Runtime.getRuntime().availableProcessors())));

        registerContext("/", new StaticFileHandler());
        registerContext("/api/health", exchange -> sendResponse(exchange, 200, HEALTH_BODY));
        registerContext("/api/compact", new CompactHandler());
        registerContext("/api/encode", new EncodeHandler());
        registerContext("/api/decode", new DecodeHandler());
        registerContext("/api/diff", new DiffHandler());
        registerContext("/api/tokens", new TokensHandler());
        registerContext("/api/tokens/batch", new TokensBatchHandler());
        registerContext("/api/tokens/spans", new TokenSpansHandler());
        registerContext("/api/compare/cases", new CompareCasesHandler());
        registerContext("/api/compare", new CompareHandler());
        registerContext("/api/gbnf", new GbnfHandler());
        registerContext("/api/profile", new ProfileHandler());
        registerContext("/api/columnar", new ColumnarHandler());
        registerContext("/api/llm/compare", new LlmCompareHandler());
        registerContext("/api/stress/million", new MillionStressHandler());
        registerContext("/api/compute/eval", new ComputeEvalHandler());
        registerContext("/api/compute/schemacard", new ComputeSchemaCardHandler());
        registerContext("/api/compute/ask", new ComputeAskHandler());
        registerContext("/api/test/suite", new TestSuiteHandler());
        registerContext("/api/studio/live", new StudioLiveHandler());
        registerContext("/api/studio/prompt", new StudioPromptHandler());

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

    /** Pages get the site's 404 page; missing assets get a short text body. */
    private void notFound(HttpExchange exchange, boolean page) throws IOException {
        InputStream is = page ? getClass().getResourceAsStream("/static/404.html") : null;
        if (is == null) {
            sendResponse(exchange, 404, "404 Not Found");
            return;
        }
        byte[] bytes;
        try (is) { bytes = is.readAllBytes(); }
        exchange.getResponseHeaders().set("Content-Type", "text/html; charset=utf-8");
        exchange.getResponseHeaders().set("Cache-Control", "no-cache");
        exchange.getResponseHeaders().set("X-Content-Type-Options", "nosniff");
        exchange.getResponseHeaders().set("X-Frame-Options", "DENY");
        exchange.getResponseHeaders().set("Content-Security-Policy", PAGE_CSP);
        exchange.getResponseHeaders().set("Referrer-Policy", "strict-origin-when-cross-origin");
        exchange.sendResponseHeaders(404, bytes.length);
        try (OutputStream os = exchange.getResponseBody()) {
            os.write(bytes);
        }
    }

    static final String PAGE_CSP = "default-src 'self'; style-src 'self' 'unsafe-inline'; font-src 'self'; img-src 'self' data:; "
            + "script-src 'self'; connect-src 'self'; object-src 'none'; base-uri 'self'; form-action 'self'; frame-ancestors 'none'";

    private class StaticFileHandler implements HttpHandler {
        @Override
        public void handle(HttpExchange exchange) throws IOException {
            String path = exchange.getRequestURI().normalize().getPath();
            if (path.contains("..")) {
                sendResponse(exchange, 400, "Bad Request");
                return;
            }
            // Clean URLs: "/docs/" -> "/docs/index.html", "/playground" -> "/playground.html"
            if (path.endsWith("/")) {
                path = path + "index.html";
            }
            // A path without an extension is a page ("/playground" -> playground.html) or a folder ("/docs" -> "/docs/").
            // Checked first: on the classpath a folder name can resolve to a stream of its own.
            if (!path.substring(path.lastIndexOf('/') + 1).contains(".")) {
                if (getClass().getResource("/static" + path + ".html") != null) {
                    path = path + ".html";
                } else if (getClass().getResource("/static" + path + "/index.html") != null) {
                    exchange.getResponseHeaders().set("Location", path + "/");
                    sendResponse(exchange, 301, "");
                    return;
                } else {
                    notFound(exchange, true);
                    return;
                }
            }
            InputStream is = getClass().getResourceAsStream("/static" + path);
            if (is == null) {
                notFound(exchange, path.endsWith(".html"));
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
            else if (path.endsWith(".txt")) contentType = "text/plain; charset=utf-8";
            else if (path.endsWith(".xml")) contentType = "application/xml; charset=utf-8";
            else if (path.endsWith(".woff2")) contentType = "font/woff2";

            exchange.getResponseHeaders().set("Content-Type", contentType);
            // Revalidate on every load: pages and scripts change together on each deploy
            exchange.getResponseHeaders().set("Cache-Control", "no-cache");
            exchange.getResponseHeaders().set("X-Content-Type-Options", "nosniff");
            exchange.getResponseHeaders().set("X-Frame-Options", "DENY");
            exchange.getResponseHeaders().set("Content-Security-Policy", PAGE_CSP);
            exchange.getResponseHeaders().set("Referrer-Policy", "strict-origin-when-cross-origin");
            exchange.sendResponseHeaders(200, bytes.length);
            try (OutputStream os = exchange.getResponseBody()) {
                os.write(bytes);
            }
        }
    }

    /**
     * Which direct peers may tell us the real client address (X-Real-IP / X-Forwarded-For).
     * Set with -Djdogo.trustedProxies or JDOGO_TRUSTED_PROXIES: a comma list of IP addresses, or "private"
     * for loopback and private-network addresses (a reverse proxy in the same Docker network). Default: loopback only.
     * Headers from anyone else are ignored, so a client cannot pick its own rate-limit bucket.
     */
    static boolean isTrustedProxy(java.net.InetAddress peer) {
        if (peer == null) return false;
        String conf = System.getProperty("jdogo.trustedProxies", System.getenv().getOrDefault("JDOGO_TRUSTED_PROXIES", ""));
        if (peer.isLoopbackAddress()) return true;
        for (String t : conf.split(",")) {
            String v = t.trim();
            if (v.isEmpty()) continue;
            if ("private".equalsIgnoreCase(v) && (peer.isSiteLocalAddress() || peer.isLinkLocalAddress()
                    || (peer instanceof java.net.Inet6Address && (peer.getAddress()[0] & 0xfe) == 0xfc))) return true;
            if (v.equals(peer.getHostAddress())) return true;
        }
        return false;
    }

    public static String getClientIp(HttpExchange exchange) {
        java.net.InetAddress peer = exchange.getRemoteAddress() != null ? exchange.getRemoteAddress().getAddress() : null;
        String direct = peer != null ? peer.getHostAddress() : "unknown";
        if (!isTrustedProxy(peer)) {
            return direct;
        }
        // nginx sets X-Real-IP to the address it saw, replacing anything the client sent
        String realIp = exchange.getRequestHeaders().getFirst("X-Real-IP");
        if (realIp != null && !realIp.isBlank()) {
            return realIp.trim();
        }
        // Otherwise the last X-Forwarded-For entry is the one our proxy appended; earlier entries are client-supplied
        String xff = exchange.getRequestHeaders().getFirst("X-Forwarded-For");
        if (xff != null && !xff.isBlank()) {
            String[] parts = xff.split(",");
            String last = parts[parts.length - 1].trim();
            if (!last.isEmpty()) return last;
        }
        return direct;
    }

    public static class LoggingFilter extends com.sun.net.httpserver.Filter {
        private static final java.time.format.DateTimeFormatter FMT =
                java.time.format.DateTimeFormatter.ofPattern("yyyy-MM-dd'T'HH:mm:ss.SSS'Z'")
                        .withZone(java.time.ZoneOffset.UTC);

        @Override
        public void doFilter(HttpExchange exchange, Chain chain) throws IOException {
            long start = System.currentTimeMillis();
            String method = exchange.getRequestMethod();
            String path = exchange.getRequestURI().getPath();
            String clientIp = getClientIp(exchange);
            try {
                chain.doFilter(exchange);
            } finally {
                long duration = System.currentTimeMillis() - start;
                int status = exchange.getResponseCode();
                System.out.printf("[%s] %s %s %s -> %d (%d ms)%n",
                        FMT.format(java.time.Instant.now()), clientIp, method, path, status, duration);
            }
        }

        @Override
        public String description() {
            return "Request Logging Filter";
        }
    }

    public static class RateLimitingFilter extends com.sun.net.httpserver.Filter {
        private static final int MAX_BURST = 40;
        private static final double REFILL_PER_SEC = 10.0;
        /** A bucket idle this long has refilled completely, so forgetting it changes nothing. */
        private static final long IDLE_MS = 60_000;
        private static final int SWEEP_ABOVE = 10_000;
        private static final java.util.concurrent.ConcurrentHashMap<String, TokenBucket> CLIENTS =
                new java.util.concurrent.ConcurrentHashMap<>();
        private static final java.util.concurrent.atomic.AtomicLong LAST_SWEEP = new java.util.concurrent.atomic.AtomicLong();

        /** Drop idle clients so the table cannot grow without bound. Runs at most once per second. */
        static void sweep(long now) {
            long prev = LAST_SWEEP.get();
            if (now - prev < 1000 || !LAST_SWEEP.compareAndSet(prev, now)) return;
            CLIENTS.entrySet().removeIf(e -> now - e.getValue().lastRefill > IDLE_MS);
            if (CLIENTS.size() > 4 * SWEEP_ABOVE) {
                CLIENTS.clear(); // a flood of distinct addresses: start over rather than run out of memory
            }
        }

        static int trackedClients() {
            return CLIENTS.size();
        }

        private static class TokenBucket {
            double tokens = MAX_BURST;
            volatile long lastRefill = System.currentTimeMillis();

            synchronized boolean tryAcquire() {
                long now = System.currentTimeMillis();
                double elapsedSec = (now - lastRefill) / 1000.0;
                tokens = Math.min(MAX_BURST, tokens + elapsedSec * REFILL_PER_SEC);
                lastRefill = now;
                if (tokens >= 1.0) {
                    tokens -= 1.0;
                    return true;
                }
                return false;
            }
        }

        @Override
        public void doFilter(HttpExchange exchange, Chain chain) throws IOException {
            String path = exchange.getRequestURI().getPath();
            // Health checks and every static page or asset bypass rate limiting; only the API is limited
            if ("/api/health".equals(path) || !path.startsWith("/api/")) {
                chain.doFilter(exchange);
                return;
            }

            String clientIp = getClientIp(exchange);
            if (CLIENTS.size() > SWEEP_ABOVE) sweep(System.currentTimeMillis());
            TokenBucket bucket = CLIENTS.computeIfAbsent(clientIp, k -> new TokenBucket());
            if (!bucket.tryAcquire()) {
                exchange.getResponseHeaders().set("Retry-After", "2");
                sendResponse(exchange, 429, "{\"error\":\"Too many requests in a short time. Try again in a few seconds.\"}");
                return;
            }
            chain.doFilter(exchange);
        }

        @Override
        public String description() {
            return "Per-Client Rate Limiting Filter";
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

    /**
     * POST {"data": any JSON value, "mode": "compact" | "readable" | "typed"}: the full text the SDKs write for
     * that mode (DocCodec, not the optimizer), with token counts and sizes next to minified JSON's.
     */
    private class EncodeHandler implements HttpHandler {
        @Override
        public void handle(HttpExchange exchange) throws IOException {
            if (!"POST".equalsIgnoreCase(exchange.getRequestMethod())) {
                sendResponse(exchange, 405, "Method Not Allowed");
                return;
            }
            try {
                com.fasterxml.jackson.databind.JsonNode req = service.getObjectMapper().readTree(readBody(exchange));
                if (req == null || !req.has("data")) {
                    sendResponse(exchange, 400, "{\"error\":\"data is required\"}");
                    return;
                }
                String dataJson = req.get("data").toString();
                Object data = service.getObjectMapper().readValue(dataJson, Object.class);
                String mode = req.path("mode").asText("compact");
                String text = switch (mode) {
                    case "compact" -> com.jdogo.core.doc.DocCodec.encode(data);
                    case "readable" -> com.jdogo.core.doc.DocCodec.encodeLegibleKeys(data);
                    case "typed" -> data == null ? "!JDOGO/2 @mode TYPED\nnull"
                            : "!JDOGO/2 @doc\n" + com.jdogo.core.doc.DocCodec.encode(data);
                    default -> throw new IllegalArgumentException("mode must be compact, readable or typed");
                };
                byte[] textBytes = text.getBytes(java.nio.charset.StandardCharsets.UTF_8);
                byte[] jsonBytes = dataJson.getBytes(java.nio.charset.StandardCharsets.UTF_8);
                ComparisonService.Tokens t = comparison.tokens(text);
                ComparisonService.Tokens j = comparison.tokens(dataJson);
                Map<String, Object> resp = new java.util.LinkedHashMap<>();
                resp.put("mode", mode);
                resp.put("text", text);
                resp.put("tokensCl100k", t.cl100k());
                resp.put("tokensO200k", t.o200k());
                resp.put("bytes", textBytes.length);
                resp.put("gzipBytes", ComparisonService.gzipSize(textBytes));
                resp.put("jsonTokensCl100k", j.cl100k());
                resp.put("jsonTokensO200k", j.o200k());
                resp.put("jsonBytes", jsonBytes.length);
                resp.put("jsonGzipBytes", ComparisonService.gzipSize(jsonBytes));
                // What a model also needs to read this text: the instruction the SDKs send with it.
                ComparisonService.Tokens in = comparison.tokens(com.jdogo.ai.JDogoAI.instructionFor(text));
                resp.put("instructionTokensCl100k", in.cl100k());
                resp.put("instructionTokensO200k", in.o200k());
                sendResponse(exchange, 200, service.getObjectMapper().writeValueAsString(resp));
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

    /** POST {"texts": ["...", ...], "encoding": "cl100k" | "o200k"}: one token count per text, in order (at most 2,000 texts). */
    private class TokensBatchHandler implements HttpHandler {
        @Override
        public void handle(HttpExchange exchange) throws IOException {
            if (!"POST".equalsIgnoreCase(exchange.getRequestMethod())) {
                sendResponse(exchange, 405, "Method Not Allowed");
                return;
            }
            try {
                com.fasterxml.jackson.databind.JsonNode req = service.getObjectMapper().readTree(readBody(exchange));
                com.fasterxml.jackson.databind.JsonNode texts = req == null ? null : req.get("texts");
                if (texts == null || !texts.isArray()) {
                    sendResponse(exchange, 400, "{\"error\":\"texts must be a list of strings\"}");
                    return;
                }
                if (texts.size() > 2000) {
                    sendResponse(exchange, 400, "{\"error\":\"At most 2,000 texts per request\"}");
                    return;
                }
                boolean o200k = "o200k".equalsIgnoreCase(req.path("encoding").asText("cl100k"));
                java.util.List<Integer> counts = new java.util.ArrayList<>(texts.size());
                for (com.fasterxml.jackson.databind.JsonNode t : texts) {
                    ComparisonService.Tokens tk = comparison.tokens(t.asText(""));
                    counts.add(o200k ? tk.o200k() : tk.cl100k());
                }
                sendResponse(exchange, 200, service.getObjectMapper().writeValueAsString(Map.of("tokens", counts)));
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
                // The plain table form (no steps, prefixes, constants or dictionaries): every header name is one cell,
                // which is what a row grammar can describe. Anything else gets the generic document grammar.
                String jdogoText = com.jdogo.core.doc.DocCodec.encodeStandard(parsed);
                java.util.List<String> cols = plainTableColumns(jdogoText);
                String gbnf = cols != null
                        ? com.jdogo.ai.optimizer.JDogoGbnfGenerator.generateTableGrammar(cols)
                        : com.jdogo.ai.optimizer.JDogoGbnfGenerator.generateGenericGrammar();
                java.util.Map<String, Object> resp = new java.util.LinkedHashMap<>();
                resp.put("kind", cols != null ? "table" : "generic");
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

    /** Column names when the text is a table whose header holds only plain names (one cell each), else null. */
    static java.util.List<String> plainTableColumns(String jdogoText) {
        if (jdogoText == null || !jdogoText.startsWith("@")) return null;
        int lineEnd = jdogoText.indexOf('\n');
        String names = (lineEnd > 0 ? jdogoText.substring(0, lineEnd) : jdogoText).substring(1);
        // Nested objects, lists, constants, dictionaries, steps, affixes, quoted names, record lines: not one cell per name
        if (names.isEmpty() || !names.matches("[^{}\\[\\]=@^$+?:\"]+")) return null;
        return java.util.Arrays.asList(names.split(","));
    }

    private static String sanitizeError(String msg) {
        if (msg == null) return "Unknown error";
        // The result is placed inside a JSON string: drop backslashes and control characters as well as quotes
        return msg.replace("\\", "/").replace("\"", "'").replaceAll("[\\p{Cntrl}]", " ");
    }
}
