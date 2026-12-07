# JDogo 2.1 Benchmark Summary (RC1)

**Date**: 2026-12-07  
**Environment**: OpenJDK 64-Bit Server VM, Linux amd64  
**Evaluated Formats**: JDogo Compact, JDogo Typed, TOON 4.4 (JToon 2.0.9), Minified JSON  
**Tokenizer**: o200k (jtokkit). Latency is one 100-iteration run with a short warm-up, so treat it as indicative.  

## 1. Token Efficiency Comparison

| Dataset | Format | Tokens | vs JSON | vs TOON |
|---|---|---|---|---|
| Flat_Customers_100 | JDogo_Compact | 1723 | -48.6% | -22.5% |
| Flat_Customers_100 | JDogo_Typed | 2189 | -34.7% | -1.6% |
| Flat_Customers_100 | TOON | 2224 | -33.7% | +0.0% |
| Flat_Customers_100 | Minified_JSON | 3353 | +0.0% | +50.8% |
| Financial_UUID_Dec_100 | JDogo_Compact | 4724 | -46.7% | -31.1% |
| Financial_UUID_Dec_100 | JDogo_Typed | 6819 | -23.1% | -0.5% |
| Financial_UUID_Dec_100 | TOON | 6852 | -22.7% | +0.0% |
| Financial_UUID_Dec_100 | Minified_JSON | 8869 | +0.0% | +29.4% |
| Uniform_Table_500 | JDogo_Compact | 12643 | -51.6% | -8.6% |
| Uniform_Table_500 | JDogo_Typed | 14672 | -43.8% | +6.0% |
| Uniform_Table_500 | TOON | 13838 | -47.0% | +0.0% |
| Uniform_Table_500 | Minified_JSON | 26120 | +0.0% | +88.8% |

## 2. Serialization Performance (Throughput & Latency)

| Dataset | Format | Ops/sec | Avg Latency (µs) | Payload Bytes |
|---|---|---|---|---|
| Flat_Customers_100 | JDogo_Compact | 860 | 1162.82 µs | 4,198 B |
| Flat_Customers_100 | JDogo_Typed | 1,956 | 511.32 µs | 5,912 B |
| Flat_Customers_100 | TOON | 191 | 5223.26 µs | 5,919 B |
| Flat_Customers_100 | Minified_JSON | 3,225 | 310.07 µs | 11,179 B |
| Financial_UUID_Dec_100 | JDogo_Compact | 292 | 3426.30 µs | 7,640 B |
| Financial_UUID_Dec_100 | JDogo_Typed | 574 | 1743.39 µs | 11,805 B |
| Financial_UUID_Dec_100 | TOON | 528 | 1895.22 µs | 11,891 B |
| Financial_UUID_Dec_100 | Minified_JSON | 1,135 | 880.98 µs | 22,605 B |
| Uniform_Table_500 | JDogo_Compact | 199 | 5037.75 µs | 26,872 B |
| Uniform_Table_500 | JDogo_Typed | 407 | 2455.35 µs | 28,423 B |
| Uniform_Table_500 | TOON | 186 | 5371.73 µs | 29,022 B |
| Uniform_Table_500 | Minified_JSON | 491 | 2036.46 µs | 52,290 B |

## 3. Correctness & Round-Trip Losslessness

Each payload is decoded back into the record type and every record is compared field by field with the input (decimals by value).

| Dataset | Format | Lossless | Records equal |
|---|---|---|---|
| Flat_Customers_100 | JDogo_Compact | YES | 100/100 |
| Flat_Customers_100 | JDogo_Typed | YES | 100/100 |
| Flat_Customers_100 | TOON | YES | 100/100 |
| Flat_Customers_100 | Minified_JSON | YES | 100/100 |
| Financial_UUID_Dec_100 | JDogo_Compact | YES | 100/100 |
| Financial_UUID_Dec_100 | JDogo_Typed | YES | 100/100 |
| Financial_UUID_Dec_100 | TOON | YES | 100/100 |
| Financial_UUID_Dec_100 | Minified_JSON | YES | 100/100 |
| Uniform_Table_500 | JDogo_Compact | YES | 500/500 |
| Uniform_Table_500 | JDogo_Typed | YES | 500/500 |
| Uniform_Table_500 | TOON | YES | 500/500 |
| Uniform_Table_500 | Minified_JSON | YES | 500/500 |

## 4. Summary

- **JDogo_Compact**: -51.6% to -46.7% tokens vs minified JSON, -31.1% to -8.6% vs TOON on these datasets.
- **JDogo_Typed**: -43.8% to -23.1% tokens vs minified JSON, -1.6% to +6.0% vs TOON on these datasets.
- **Round trip**: 12 of 12 format and dataset pairs decode back to the input exactly.
- For TOON on more shapes, with the reference `@toon-format/toon@4.4.0` encoder, see `TOON_REFERENCE_COMPARISON.md`.
