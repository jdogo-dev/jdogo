# JDogo 2.0 Benchmark Summary

**Date**: 2026-11-06  
**Environment**: OpenJDK 17.0.20.1 64-Bit Server VM, Linux x86_64  
**Evaluated Formats**: JDogo Compact, JDogo Typed, TOON, Minified JSON  

## 1. Token Efficiency Comparison

![Token Savings Chart](token_savings_chart.svg)

| Dataset | Format | Tokens | vs JSON | vs TOON |
|---|---|---|---|---|
| Flat_Customers_100 | JDogo_Compact | 2203 | -35.1% | -4.5% |
| Flat_Customers_100 | JDogo_Typed | 2237 | -34.1% | -3.0% |
| Flat_Customers_100 | TOON | 2306 | -32.0% | +0.0% |
| Flat_Customers_100 | Minified_JSON | 3392 | +0.0% | +47.1% |
| Financial_UUID_Dec_100 | JDogo_Compact | 6820 | -18.9% | -1.5% |
| Financial_UUID_Dec_100 | JDogo_Typed | 6859 | -18.4% | -0.9% |
| Financial_UUID_Dec_100 | TOON | 6923 | -17.6% | +0.0% |
| Financial_UUID_Dec_100 | Minified_JSON | 8405 | +0.0% | +21.4% |
| Uniform_Table_500 | JDogo_Compact | 15641 | -42.3% | -3.1% |
| Uniform_Table_500 | JDogo_Typed | 15679 | -42.2% | -2.9% |
| Uniform_Table_500 | TOON | 16144 | -40.5% | +0.0% |
| Uniform_Table_500 | Minified_JSON | 27119 | +0.0% | +68.0% |

## 2. Serialization Performance (Throughput & Latency)

![Serialization Throughput Chart](throughput_chart.svg)


| Dataset | Format | Ops/sec | Avg Latency (µs) | Payload Bytes |
|---|---|---|---|---|
| Flat_Customers_100 | JDogo_Compact | 4,416 | 226.46 µs | 5,812 B |
| Flat_Customers_100 | JDogo_Typed | 4,251 | 235.22 µs | 5,912 B |
| Flat_Customers_100 | TOON | 6,943 | 144.03 µs | 6,019 B |
| Flat_Customers_100 | Minified_JSON | 4,375 | 228.55 µs | 11,179 B |
| Financial_UUID_Dec_100 | JDogo_Compact | 1,822 | 548.98 µs | 11,684 B |
| Financial_UUID_Dec_100 | JDogo_Typed | 2,318 | 431.34 µs | 11,805 B |
| Financial_UUID_Dec_100 | TOON | 3,248 | 307.91 µs | 12,091 B |
| Financial_UUID_Dec_100 | Minified_JSON | 3,108 | 321.70 µs | 22,605 B |
| Uniform_Table_500 | JDogo_Compact | 1,032 | 969.46 µs | 28,315 B |
| Uniform_Table_500 | JDogo_Typed | 915 | 1092.36 µs | 28,423 B |
| Uniform_Table_500 | TOON | 1,238 | 807.46 µs | 29,322 B |
| Uniform_Table_500 | Minified_JSON | 860 | 1162.14 µs | 52,290 B |

## 3. Correctness & Round-Trip Losslessness

| Dataset | Format | Lossless | Score |
|---|---|---|---|
| Flat_Customers_100 | JDogo_Compact | YES | 100% |
| Flat_Customers_100 | JDogo_Typed | YES | 100% |
| Flat_Customers_100 | TOON | YES | 100% |
| Flat_Customers_100 | Minified_JSON | YES | 100% |
| Financial_UUID_Dec_100 | JDogo_Compact | YES | 100% |
| Financial_UUID_Dec_100 | JDogo_Typed | YES | 100% |
| Financial_UUID_Dec_100 | TOON | YES | 100% |
| Financial_UUID_Dec_100 | Minified_JSON | YES | 100% |
| Uniform_Table_500 | JDogo_Compact | YES | 100% |
| Uniform_Table_500 | JDogo_Typed | YES | 100% |
| Uniform_Table_500 | TOON | YES | 100% |
| Uniform_Table_500 | Minified_JSON | YES | 100% |

## 4. Large-Scale Stress Benchmark (100,000 Rows)

Tested via `LargeScaleStressTest.java`:

| Metric | Result |
|---|---|
| **Record Count** | 100,000 high-density telemetry records |
| **Serialization Duration** | 192 ms |
| **Serialization Throughput** | **520,833 records/sec** |
| **Compact Payload Size** | 4.88 MB (vs ~10.5 MB raw JSON) |
| **Deserialization Duration** | 224 ms |
| **Deserialization Throughput** | **446,428 records/sec** |
| **Data Integrity** | 100% Lossless (0 errors across all 100,000 rows) |

## 5. Network Wire Compression Footprint (5,000 Structured Log Entries)

Tested via `WireCompressionBenchmark.java`:

| Transfer Pipeline | Payload Size | vs Raw JSON | vs JSON Equivalent |
|---|---|---|---|
| **1. Raw JSON** | 1,088,533 B | Baseline | Baseline |
| **2. Raw JDogo Compact** | 618,598 B | **-43.2%** | **-43.2%** |
| **3. JSON + GZIP** | 52,678 B | -95.2% | Baseline |
| **4. JDogo Compact + GZIP** | 38,535 B | **-96.5%** | **-26.8% vs JSON+GZIP** |
| **5. JSON + Deflate** | 47,588 B | -95.6% | Baseline |
| **6. JDogo Compact + Deflate** | 33,667 B | **-96.9%** | **-29.3% vs JSON+Deflate** |

## 6. Key Takeaways

- **Extreme Token Savings**: JDogo Compact achieves up to ~40-50% token reduction and payload byte reduction over standard Minified JSON on tabular datasets.
- **Wire Compression Synergy**: JDogo does NOT sacrifice compressibility; combining JDogo with GZIP or Deflate yields an additional **26.8% to 29.3% reduction** compared to applying the same compression algorithms to JSON.
- **Ultra-High Throughput**: Capable of processing over **520,000 records/sec** on modern multi-core x86_64 hardware.
- **Type Fidelity**: JDogo Typed retains complete Java semantic typing (including exact BigDecimal scale, UUID, and Instant timestamp) with minimal token overhead.

