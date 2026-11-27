package com.jdogo.example;

import com.jdogo.example.SpringBootShowcaseApplication.HttpResponse;
import com.jdogo.example.SpringBootShowcaseApplication.Product;
import com.jdogo.example.SpringBootShowcaseApplication.ProductRestController;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;

import java.nio.charset.StandardCharsets;
import java.util.List;

import static org.assertj.core.api.Assertions.assertThat;

public class SpringBootShowcaseTest {

    private ProductRestController controller;

    @BeforeEach
    void setUp() {
        controller = new ProductRestController();
    }

    @Test
    @DisplayName("Content Negotiation: Accept: application/json returns standard JSON payload")
    void testContentNegotiationJson() throws Exception {
        HttpResponse response = controller.getProducts("application/json");

        assertThat(response.getStatus()).isEqualTo(200);
        assertThat(response.getContentType()).contains("application/json");

        String body = response.getBodyAsString();
        assertThat(body).contains("\"sku\":");
        assertThat(body).contains("PROD-001");
        assertThat(body).contains("PROD-002");
    }

    @Test
    @DisplayName("Content Negotiation: Accept: application/jdogo returns ultra-compact tabular JDogo payload")
    void testContentNegotiationJDogo() throws Exception {
        HttpResponse response = controller.getProducts("application/jdogo");

        assertThat(response.getStatus()).isEqualTo(200);
        assertThat(response.getContentType()).contains("application/jdogo");

        String body = response.getBodyAsString();
        assertThat(body).startsWith("@");
        // A 2.x document: the same text jdogo.dumps writes in Python
        Object rows = com.jdogo.core.doc.DocCodec.decode(body);
        assertThat(rows.toString()).contains("Ultra High-Performance NVMe SSD").contains("Ergonomic Mechanical Keyboard");

        // Verify compactness: JDogo body must be significantly smaller than JSON body
        HttpResponse jsonResponse = controller.getProducts("application/json");
        assertThat(response.getBody().length).isLessThan(jsonResponse.getBody().length);
    }

    @Test
    @DisplayName("Request Body Ingestion: Ingest product posted as JDogo compact stream")
    void testIngestJDogoPayload() throws Exception {
        String jdogoPayload = "@sku,name,price,stock,tags\nPROD-999|Wireless Noise Cancelling Headphones|299.95|15|[audio,wireless]";
        HttpResponse postResponse = controller.createProduct("application/jdogo", jdogoPayload.getBytes(StandardCharsets.UTF_8));

        assertThat(postResponse.getStatus()).isEqualTo(201);
        List<Product> products = controller.getDatabase();
        assertThat(products).hasSize(4);
        Product newlyAdded = products.stream().filter(p -> "PROD-999".equals(p.sku())).findFirst().orElseThrow();
        assertThat(newlyAdded.name()).isEqualTo("Wireless Noise Cancelling Headphones");
        assertThat(newlyAdded.price()).isEqualTo(299.95);
        assertThat(newlyAdded.stock()).isEqualTo(15);
    }
}
