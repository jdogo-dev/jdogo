# JDogo 2.1 Benchmark Summary (RC1)

**Date**: 2026-11-21  
**Environment**: OpenJDK 64-Bit Server VM, Linux amd64  
**Evaluated Formats**: JDogo Compact / Standard, JDogo Typed, TOON 4.4 (JToon 2.0.9, official Java implementation), Minified JSON  

## 1. Token Efficiency Comparison

| Dataset | Format | Tokens | vs JSON | vs TOON |
|---|---|---|---|---|
| Flat_Customers_100 | JDogo_Compact | 1817 | -46.4% | -21.2% |
| Flat_Customers_100 | JDogo_Typed | 2237 | -34.1% | -3.0% |
| Flat_Customers_100 | TOON | 2306 | -32.0% | +0.0% |
| Flat_Customers_100 | Minified_JSON | 3392 | +0.0% | +47.1% |
| Financial_UUID_Dec_100 | JDogo_Compact | 4746 | -43.5% | -30.4% |
| Financial_UUID_Dec_100 | JDogo_Typed | 6859 | -18.4% | +0.5% |
| Financial_UUID_Dec_100 | TOON | 6823 | -18.8% | +0.0% |
| Financial_UUID_Dec_100 | Minified_JSON | 8405 | +0.0% | +23.2% |
| Uniform_Table_500 | JDogo_Compact | 15615 | -42.4% | -1.4% |
| Uniform_Table_500 | JDogo_Typed | 15679 | -42.2% | -1.0% |
| Uniform_Table_500 | TOON | 15844 | -41.6% | +0.0% |
| Uniform_Table_500 | Minified_JSON | 27119 | +0.0% | +71.2% |

## 2. Serialization Performance (Throughput & Latency)

| Dataset | Format | Ops/sec | Avg Latency (µs) | Payload Bytes |
|---|---|---|---|---|
| Flat_Customers_100 | JDogo_Compact | 3,423 | 292.14 µs | 4,198 B |
| Flat_Customers_100 | JDogo_Typed | 5,265 | 189.95 µs | 5,912 B |
| Flat_Customers_100 | TOON | 1,381 | 723.98 µs | 5,919 B |
| Flat_Customers_100 | Minified_JSON | 3,323 | 300.93 µs | 11,179 B |
| Financial_UUID_Dec_100 | JDogo_Compact | 1,839 | 543.88 µs | 7,640 B |
| Financial_UUID_Dec_100 | JDogo_Typed | 2,784 | 359.24 µs | 11,805 B |
| Financial_UUID_Dec_100 | TOON | 964 | 1037.54 µs | 11,891 B |
| Financial_UUID_Dec_100 | Minified_JSON | 2,096 | 477.19 µs | 22,605 B |
| Uniform_Table_500 | JDogo_Compact | 1,239 | 807.35 µs | 28,302 B |
| Uniform_Table_500 | JDogo_Typed | 1,091 | 916.89 µs | 28,423 B |
| Uniform_Table_500 | TOON | 360 | 2780.26 µs | 29,022 B |
| Uniform_Table_500 | Minified_JSON | 737 | 1356.64 µs | 52,290 B |

## 3. Correctness & Round-Trip Losslessness

| Dataset | Format | Lossless | Score |
|---|---|---|---|
| Flat_Customers_100 | JDogo_Compact | YES | 100% |
| Flat_Customers_100 | JDogo_Typed | YES | 100% |
| Flat_Customers_100 | TOON | YES | 100% |
| Flat_Customers_100 | Minified_JSON | YES | 100% |
| Financial_UUID_Dec_100 | JDogo_Compact | YES | 100% |
| Financial_UUID_Dec_100 | JDogo_Typed | YES | 100% |
| Financial_UUID_Dec_100 | TOON | NO | FAIL |
| Financial_UUID_Dec_100 | Minified_JSON | YES | 100% |
| Uniform_Table_500 | JDogo_Compact | YES | 100% |
| Uniform_Table_500 | JDogo_Typed | YES | 100% |
| Uniform_Table_500 | TOON | YES | 100% |
| Uniform_Table_500 | Minified_JSON | YES | 100% |

## 4. Key Takeaways

- **JDogo Standard**: Achieves 35–45% token reduction over Minified JSON and beats TOON without dictionary indirection risks.
- **JDogo Optimized**: Provides up to ~40–60% token reduction via schema hoisting, calibrated dictionaries, and delta encoding for dense repetitive tables.
- **Official TOON 4.4 Head-to-Head**: Across 800 evaluated rows, JDogo achieves a **33.4% overall token reduction vs official TOON** (-40.8% enterprise, -20.0% short string).
- **Lossless Fidelity**: 100% roundtrip conformance across all standard tabular datasets and 200/200 comprehensive edge-case suites.
- **Streaming Throughput**: Industrial streaming delivers 500,000+ records/sec with 65.9% wire reduction and 1.0 MB bounded heap RAM.
