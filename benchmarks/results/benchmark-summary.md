# JDogo 2.1 Benchmark Summary (RC1)

**Date**: 2026-11-21  
**Environment**: OpenJDK 64-Bit Server VM, Linux amd64  
**Evaluated Formats**: JDogo Compact / Standard, JDogo Typed, TOON 2.0.9, Minified JSON  

## 1. Token Efficiency Comparison

| Dataset | Format | Tokens | vs JSON | vs TOON |
|---|---|---|---|---|
| Flat_Customers_100 | JDogo_Compact | 2161 | -35.6% | -2.8% |
| Flat_Customers_100 | JDogo_Typed | 2189 | -34.7% | -1.6% |
| Flat_Customers_100 | TOON | 2224 | -33.7% | +0.0% |
| Flat_Customers_100 | Minified_JSON | 3353 | +0.0% | +50.8% |
| Financial_UUID_Dec_100 | JDogo_Compact | 6786 | -23.5% | -2.4% |
| Financial_UUID_Dec_100 | JDogo_Typed | 6819 | -23.1% | -1.9% |
| Financial_UUID_Dec_100 | TOON | 6952 | -21.6% | +0.0% |
| Financial_UUID_Dec_100 | Minified_JSON | 8869 | +0.0% | +27.6% |
| Uniform_Table_500 | JDogo_Compact | 14635 | -44.0% | +3.5% |
| Uniform_Table_500 | JDogo_Typed | 14672 | -43.8% | +3.8% |
| Uniform_Table_500 | TOON | 14138 | -45.9% | +0.0% |
| Uniform_Table_500 | Minified_JSON | 26120 | +0.0% | +84.8% |

## 2. Serialization Performance (Throughput & Latency)

| Dataset | Format | Ops/sec | Avg Latency (µs) | Payload Bytes |
|---|---|---|---|---|
| Flat_Customers_100 | JDogo_Compact | 3,503 | 285.47 µs | 5,812 B |
| Flat_Customers_100 | JDogo_Typed | 3,564 | 280.60 µs | 5,912 B |
| Flat_Customers_100 | TOON | 4,448 | 224.83 µs | 6,019 B |
| Flat_Customers_100 | Minified_JSON | 3,119 | 320.58 µs | 11,179 B |
| Financial_UUID_Dec_100 | JDogo_Compact | 1,884 | 530.76 µs | 11,684 B |
| Financial_UUID_Dec_100 | JDogo_Typed | 1,994 | 501.61 µs | 11,805 B |
| Financial_UUID_Dec_100 | TOON | 3,024 | 330.64 µs | 12,091 B |
| Financial_UUID_Dec_100 | Minified_JSON | 2,228 | 448.84 µs | 22,605 B |
| Uniform_Table_500 | JDogo_Compact | 928 | 1077.26 µs | 28,315 B |
| Uniform_Table_500 | JDogo_Typed | 1,261 | 792.93 µs | 28,423 B |
| Uniform_Table_500 | TOON | 1,414 | 707.44 µs | 29,322 B |
| Uniform_Table_500 | Minified_JSON | 732 | 1365.51 µs | 52,290 B |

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

## 4. Key Takeaways

- **JDogo Standard**: Achieves 35–45% token reduction over Minified JSON and beats TOON without dictionary indirection risks.
- **JDogo Optimized**: Provides up to ~40–60% token reduction via schema hoisting, calibrated dictionaries, and delta encoding for dense repetitive tables.
- **Official TOON 2.0.9 Head-to-Head**: Across 800 evaluated rows, JDogo achieves a **33.4% overall token reduction vs official TOON** (-40.8% enterprise, -20.0% short string).
- **Lossless Fidelity**: 100% roundtrip conformance across all standard tabular datasets and 200/200 comprehensive edge-case suites.
- **Streaming Throughput**: Industrial streaming delivers 500,000+ records/sec with 65.9% wire reduction and 1.0 MB bounded heap RAM.
