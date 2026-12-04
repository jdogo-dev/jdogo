# Timestamps and nulls: JDogo vs JSON vs TOON 4.4

Seed 42; SDKs cross-checked: py, ts, java; TOON: @toon-format/toon 4.4.0.

## Tokens (o200k) and gzipped bytes

| Dataset | Rows | JSON | TOON 4.4 | JDogo | JDogo + time columns | JDogo+t vs JSON | JDogo+t vs TOON | Gzip JSON → JDogo+t |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| event_log_ms | 1000 | 38,283 | 27,294 | 14,093 | 9,855 | -74.3% | -63.9% | 11,298 → 7,157 B |
| order_lifecycle | 500 | 35,151 | 40,901 | 20,161 | 16,660 | -52.6% | -59.3% | 11,578 → 8,379 B |
| sensor_stream_10s | 2000 | 65,888 | 51,388 | 24,063 | 14,059 | -78.7% | -72.6% | 10,979 → 4,503 B |
| patch_feed_null_vs_absent | 300 | 10,987 | 13,299 | 5,615 | 3,513 | -68.0% | -73.6% | 4,203 → 2,590 B |
| audit_trail_nested | 40 | 13,570 | 11,474 | 6,748 | 4,033 | -70.3% | -64.9% | 4,088 → 2,513 B |
| sparse_profiles | 400 | 14,610 | 17,938 | 9,263 | 9,263 | -36.6% | -48.4% | 6,041 → 4,780 B |
| **Total** | | **178,489** | **162,294** | **79,943** | **57,383** | **-67.9%** | **-64.6%** | |

## Exact round trips (null kept apart from absent, timestamps as the same strings)

| Dataset | JSON | TOON 4.4 | JDogo | JDogo + time | Same bytes in all SDKs | Every SDK reads every SDK |
| --- | --- | --- | --- | --- | --- | --- |
| event_log_ms | yes | yes | yes | yes | yes | yes |
| order_lifecycle | yes | yes | yes | yes | yes | yes |
| sensor_stream_10s | yes | yes | yes | yes | yes | yes |
| patch_feed_null_vs_absent | yes | yes | yes | yes | yes | yes |
| audit_trail_nested | yes | yes | yes | yes | yes | yes |
| sparse_profiles | yes | yes | yes | yes | yes | yes |

## Model-facing prompt (optimize(), instruction included)

| Dataset | Chosen | Instruction tokens | Saved vs JSON |
| --- | --- | --- | --- |
| event_log_ms | jdogo | 30 | 24,160 (63.1%) |
| order_lifecycle | jdogo | 22 | 14,968 (42.6%) |
| sensor_stream_10s | jdogo | 90 | 41,735 (63.3%) |
| patch_feed_null_vs_absent | jdogo | 22 | 5,350 (48.7%) |
| audit_trail_nested | jdogo | 30 | 6,792 (50.1%) |
| sparse_profiles | jdogo | 22 | 5,325 (36.4%) |

Time columns (`+t`) are a transfer option: they store differences, which a model should not be asked to add up. Prompts use plain JDogo, where timestamps stay readable and shared prefixes are written once.

## Python speed (best of 5, ms)

| Dataset | JSON enc | JDogo enc | JDogo+t enc | JSON dec | JDogo dec | JDogo+t dec |
| --- | --- | --- | --- | --- | --- | --- |
| event_log_ms | 1.03 | 54.07 | 29.59 | 0.84 | 15.46 | 19.49 |
| order_lifecycle | 0.87 | 42.76 | 22.82 | 0.67 | 15.78 | 18.54 |
| sensor_stream_10s | 1.92 | 60.58 | 28.19 | 1.45 | 25.21 | 32.48 |
| patch_feed_null_vs_absent | 0.26 | 16.03 | 5.58 | 0.24 | 4.87 | 5.76 |
| audit_trail_nested | 0.36 | 37.65 | 20.53 | 0.31 | 4.89 | 6.19 |
| sparse_profiles | 0.54 | 9.63 | 8.96 | 0.44 | 10.3 | 11.34 |
