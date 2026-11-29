package com.jdogo.example;

import com.fasterxml.jackson.databind.ObjectMapper;
import com.jdogo.api.FormatMode;
import com.jdogo.api.JDogoConfig;
import com.jdogo.api.JDogoMapper;
import com.jdogo.core.mapper.JDogoCoreMapper;
import com.jdogo.spring.boot.JDogoAutoConfiguration;
import com.jdogo.spring.boot.JDogoHttpMessageConverter;
import com.jdogo.spring.boot.JDogoProperties;
import com.sun.net.httpserver.HttpExchange;
import com.sun.net.httpserver.HttpHandler;
import com.sun.net.httpserver.HttpServer;

import java.io.ByteArrayOutputStream;
import java.io.IOException;
import java.io.OutputStream;
import java.net.InetSocketAddress;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.List;
import java.util.concurrent.Executors;

/**
 * Lightweight HTTP service demonstrating Spring Boot Content Negotiation for JDogo.
 * Serves dual-format REST responses: application/jdogo for token-efficient agent/service traffic,
 * and application/json for standard HTTP clients.
 */
public class DataExchangeServer {

    public record Order(String orderId, String customer, String status, double amount, List<String> items) {}

    private final List<Order> orders = new ArrayList<>();
    private final JDogoHttpMessageConverter jdogoConverter;
    private final ObjectMapper jsonMapper = new ObjectMapper();
    private HttpServer server;

    public DataExchangeServer() {
        JDogoProperties props = new JDogoProperties();
        props.setFormatMode(FormatMode.COMPACT);
        JDogoAutoConfiguration autoConfig = new JDogoAutoConfiguration(props);
        this.jdogoConverter = autoConfig.jdogoHttpMessageConverter(autoConfig.jdogoMapper());

        // Seed sample orders
        for (int i = 1; i <= 25; i++) {
            orders.add(new Order(
                    "ORD-" + (1000 + i),
                    "Customer_" + (i % 5),
                    (i % 3 == 0) ? "PENDING" : (i % 2 == 0) ? "DELIVERED" : "SHIPPED",
                    49.99 + (i * 12.5),
                    List.of("SKU-" + (100 + i), "SKU-" + (200 + i))
            ));
        }
    }

    public void start(int port) throws IOException {
        server = HttpServer.create(new InetSocketAddress(port), 0);
        server.setExecutor(Executors.newCachedThreadPool());

        server.createContext("/health", exchange -> {
            byte[] resp = "{\"status\":\"UP\"}".getBytes(StandardCharsets.UTF_8);
            exchange.getResponseHeaders().set("Content-Type", "application/json");
            exchange.sendResponseHeaders(200, resp.length);
            try (OutputStream os = exchange.getResponseBody()) {
                os.write(resp);
            }
        });

        server.createContext("/orders", new HttpHandler() {
            @Override
            public void handle(HttpExchange exchange) throws IOException {
                if (!"GET".equalsIgnoreCase(exchange.getRequestMethod())) {
                    exchange.sendResponseHeaders(405, -1);
                    return;
                }

                String accept = exchange.getRequestHeaders().getFirst("Accept");
                byte[] body;
                String contentType;

                if (accept != null && (accept.contains("application/jdogo") || accept.contains("application/x-jdogo"))) {
                    ByteArrayOutputStream baos = new ByteArrayOutputStream();
                    jdogoConverter.write(orders, JDogoHttpMessageConverter.MEDIA_TYPE_JDOGO, baos);
                    body = baos.toByteArray();
                    contentType = "application/jdogo; charset=utf-8";
                } else {
                    body = jsonMapper.writeValueAsBytes(orders);
                    contentType = "application/json; charset=utf-8";
                }

                exchange.getResponseHeaders().set("Content-Type", contentType);
                exchange.sendResponseHeaders(200, body.length);
                try (OutputStream os = exchange.getResponseBody()) {
                    os.write(body);
                }
            }
        });

        server.start();
        System.out.println("DataExchangeServer running on port " + port);
    }

    public void stop() {
        if (server != null) {
            server.stop(0);
        }
    }

    public static void main(String[] args) throws Exception {
        int port = args.length > 0 ? Integer.parseInt(args[0]) : 8089;
        DataExchangeServer s = new DataExchangeServer();
        s.start(port);
    }
}
