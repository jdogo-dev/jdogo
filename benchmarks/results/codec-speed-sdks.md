# Codec speed across the JDogo SDKs (2026-12-04)

Produced by `python3 scripts/bench_codecs.py --sdks java,py,ts,go,dart,swift --runs 3` on one Linux laptop (Intel i7-6820HQ): Java 17, Python 3, Node 20, Go 1.22, Dart 3.14 (AOT), Swift 6.0 (release, static, Linux Foundation). SDKs: Java 2.4.1, Python 2.4.0, TypeScript 2.4.0, and the new Go, Dart and Swift codecs. Timings move by 10% or more between runs.

206 values, 0.93 MB as minified JSON, 0.33 MB as compact JDogo (35%). MB/s of the equivalent minified JSON, higher is better; median of 3 run(s).

| SDK | Compact encode | Decode | Readable encode | JSON encode (baseline) | JSON decode (baseline) | Same bytes |
|---|---:|---:|---:|---:|---:|---|
| Java | 8.8 | 30.0 | 26.8 | 88.8 (Jackson) | 81.3 | yes |
| Python | 1.8 | 2.8 | 3.0 | 41.7 (json) | 50.1 | yes |
| TypeScript | 13.3 | 30.8 | 13.2 | 106.6 (JSON.*) | 85.9 | yes |
| Go | 17.9 | 56.4 | 21.6 | 39.2 (encoding/json) | 45.5 | yes |
| Dart | 13.3 | 25.3 | 12.0 | 44.2 (dart:convert) | 95.0 | yes |
| Swift | 6.4 | 20.0 | 7.8 | 6.2 (JSONSerialization) | 16.0 | yes |

Milliseconds per pass over all values:

| SDK | encode | decode | readable | json_encode | json_decode |
|---|---:|---:|---:|---:|---:|
| Java | 105.58 | 30.98 | 34.69 | 10.45 | 11.42 |
| Python | 524.84 | 337.40 | 308.50 | 22.26 | 18.53 |
| TypeScript | 70.00 | 30.09 | 70.41 | 8.70 | 10.80 |
| Go | 51.81 | 16.45 | 43.03 | 23.65 | 20.38 |
| Dart | 69.55 | 36.73 | 77.47 | 21.00 | 9.77 |
| Swift | 145.00 | 46.49 | 118.78 | 150.09 | 58.03 |
