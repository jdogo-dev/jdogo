package com.jdogo.benchmark;

import java.math.BigDecimal;
import java.math.BigInteger;
import java.time.Duration;
import java.time.Instant;
import java.time.LocalDate;
import java.util.ArrayList;
import java.util.List;
import java.util.UUID;

public final class BenchmarkDatasetFactory {

    public record CustomerRecord(
            int id,
            String name,
            String email,
            String tier,
            BigDecimal balance,
            boolean active
    ) {}

    public record FinancialRecord(
            UUID transactionId,
            String accountFrom,
            String accountTo,
            BigDecimal amount,
            BigInteger blockHeight,
            Instant timestamp,
            Duration latency,
            String status
    ) {}

    public record UniformTableRow(
            int c1, int c2, int c3,
            double d1, double d2,
            String s1, String s2,
            boolean flag
    ) {}

    private BenchmarkDatasetFactory() {}

    public static List<CustomerRecord> createCustomerDataset(int count) {
        List<CustomerRecord> list = new ArrayList<>(count);
        String[] tiers = {"FREE", "BRONZE", "SILVER", "GOLD", "PLATINUM"};
        for (int i = 1; i <= count; i++) {
            list.add(new CustomerRecord(
                    i,
                    "Customer_" + i,
                    "customer" + i + "@example.com",
                    tiers[i % tiers.length],
                    new BigDecimal(100 * i + ".50"),
                    i % 2 == 0
            ));
        }
        return list;
    }

    public static List<FinancialRecord> createFinancialDataset(int count) {
        List<FinancialRecord> list = new ArrayList<>(count);
        Instant base = Instant.parse("2026-11-01T00:00:00Z");
        for (int i = 1; i <= count; i++) {
            list.add(new FinancialRecord(
                    UUID.nameUUIDFromBytes(("tx-" + i).getBytes()),
                    "ACC_FROM_" + (i % 20),
                    "ACC_TO_" + ((i + 7) % 20),
                    new BigDecimal(1250 * i + ".9900"),
                    BigInteger.valueOf(10_000_000L + i),
                    base.plusSeconds(i * 60L),
                    Duration.ofMillis(120 + (i % 50)),
                    (i % 10 == 0) ? "FLAGGED" : "SETTLED"
            ));
        }
        return list;
    }

    public static List<UniformTableRow> createUniformTable(int count) {
        List<UniformTableRow> list = new ArrayList<>(count);
        for (int i = 1; i <= count; i++) {
            list.add(new UniformTableRow(
                    i, i * 2, i * 3,
                    i * 0.1, i * 0.2,
                    "val_A_" + i, "val_B_" + i,
                    i % 2 == 0
            ));
        }
        return list;
    }
}
