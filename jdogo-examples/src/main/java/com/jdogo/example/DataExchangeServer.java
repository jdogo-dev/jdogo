package com.jdogo.example;

import org.springframework.boot.SpringApplication;
import org.springframework.boot.SpringBootConfiguration;
import org.springframework.boot.autoconfigure.EnableAutoConfiguration;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RestController;

import java.util.ArrayList;
import java.util.List;
import java.util.Map;

/**
 * Spring Boot service for examples/data-exchange.
 *
 * <p>Nothing here mentions JDogo: {@code jdogo-spring-boot-starter} is on the classpath, so Spring's
 * own content negotiation answers {@code Accept: application/jdogo} with JDogo and anything else
 * with JSON, and reads request bodies sent as {@code Content-Type: application/jdogo}.
 */
@SpringBootConfiguration
@EnableAutoConfiguration
@RestController
public class DataExchangeServer {

    public record Order(String orderId, String customer, String status, double amount, List<String> items) {}

    public record Summary(int orders, double total) {}

    static final List<Order> ORDERS = new ArrayList<>();

    static {
        for (int i = 1; i <= 25; i++) {
            ORDERS.add(new Order(
                    "ORD-" + (1000 + i),
                    "Customer_" + (i % 5),
                    (i % 3 == 0) ? "PENDING" : (i % 2 == 0) ? "DELIVERED" : "SHIPPED",
                    49.99 + (i * 12.5),
                    List.of("SKU-" + (100 + i), "SKU-" + (200 + i))));
        }
    }

    @GetMapping("/health")
    public Map<String, String> health() {
        return Map.of("status", "UP");
    }

    @GetMapping("/orders")
    public List<Order> orders() {
        return ORDERS;
    }

    /** Accepts orders in whichever format the client sends and replies with their count and total. */
    @PostMapping("/orders/summary")
    public Summary summary(@RequestBody List<Order> orders) {
        return new Summary(orders.size(), orders.stream().mapToDouble(Order::amount).sum());
    }

    public static void main(String[] args) {
        String port = args.length > 0 ? args[0] : "8089";
        SpringApplication app = new SpringApplication(DataExchangeServer.class);
        app.setDefaultProperties(Map.of("server.port", port, "spring.main.banner-mode", "off"));
        app.run();
    }
}
