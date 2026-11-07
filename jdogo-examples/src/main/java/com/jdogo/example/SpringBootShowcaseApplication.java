package com.jdogo.example;

import com.jdogo.api.FormatMode;
import com.jdogo.api.JDogoConfig;
import com.jdogo.api.JDogoMapper;
import com.jdogo.core.mapper.JDogoCoreMapper;
import com.jdogo.spring.boot.JDogoAutoConfiguration;
import com.jdogo.spring.boot.JDogoHttpMessageConverter;
import com.jdogo.spring.boot.JDogoProperties;

import java.io.ByteArrayInputStream;
import java.io.ByteArrayOutputStream;
import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.List;

/**
 * Spring Boot Content Negotiation Showcase for JDogo 2.0.
 * Demonstrates dual-format REST endpoints dynamically serving standard JSON
 * for legacy web clients and ultra-compact JDogo for AI agents and high-throughput microservices.
 */
public class SpringBootShowcaseApplication {

    public record Product(String sku, String name, double price, int stock, List<String> tags) {}

    public static class HttpResponse {
        private final int status;
        private final String contentType;
        private final byte[] body;

        public HttpResponse(int status, String contentType, byte[] body) {
            this.status = status;
            this.contentType = contentType;
            this.body = body;
        }

        public int getStatus() {
            return status;
        }

        public String getContentType() {
            return contentType;
        }

        public byte[] getBody() {
            return body;
        }

        public String getBodyAsString() {
            return new String(body, StandardCharsets.UTF_8);
        }
    }

    public static class ProductRestController {
        private final JDogoHttpMessageConverter jdogoConverter;
        private final JDogoMapper jsonMapper;
        private final List<Product> database = new ArrayList<>();

        public ProductRestController() {
            JDogoProperties props = new JDogoProperties();
            props.setFormatMode(FormatMode.COMPACT);
            JDogoAutoConfiguration autoConfig = new JDogoAutoConfiguration(props);
            this.jdogoConverter = autoConfig.jdogoHttpMessageConverter(autoConfig.jdogoMapper());
            this.jsonMapper = JDogoCoreMapper.create(JDogoConfig.builder().formatMode(FormatMode.JSON).build());

            // Seed initial catalogue
            database.add(new Product("PROD-001", "Ultra High-Performance NVMe SSD", 199.99, 45, List.of("storage", "hardware")));
            database.add(new Product("PROD-002", "Ergonomic Mechanical Keyboard", 129.50, 80, List.of("peripherals", "office")));
            database.add(new Product("PROD-003", "4K Ultra-Wide Curved Monitor", 649.00, 20, List.of("display", "peripherals")));
        }

        /**
         * Simulates Spring MVC Content-Negotiation dispatcher logic:
         * Reads Accept header and serializes with the appropriate HttpMessageConverter.
         */
        public HttpResponse getProducts(String acceptHeader) throws IOException {
            if (acceptHeader != null && (acceptHeader.contains("application/jdogo") || acceptHeader.contains("application/x-jdogo"))) {
                ByteArrayOutputStream out = new ByteArrayOutputStream();
                jdogoConverter.write(database, JDogoHttpMessageConverter.MEDIA_TYPE_JDOGO, out);
                return new HttpResponse(200, "application/jdogo;charset=UTF-8", out.toByteArray());
            } else {
                // Default to JSON
                String jsonStr = jsonMapper.encode(database);
                return new HttpResponse(200, "application/json;charset=UTF-8", jsonStr.getBytes(StandardCharsets.UTF_8));
            }
        }

        /**
         * Simulates receiving a POST request with either JSON or JDogo body.
         */
        public HttpResponse createProduct(String contentType, byte[] requestBody) throws Exception {
            Product product;
            if (contentType != null && (contentType.contains("application/jdogo") || contentType.contains("application/x-jdogo"))) {
                product = jdogoConverter.read(Product.class, new ByteArrayInputStream(requestBody));
            } else {
                product = jsonMapper.decode(new String(requestBody, StandardCharsets.UTF_8), Product.class);
            }
            database.add(product);
            return new HttpResponse(201, "application/json", "{\"status\":\"created\"}".getBytes(StandardCharsets.UTF_8));
        }

        public List<Product> getDatabase() {
            return database;
        }
    }
}
