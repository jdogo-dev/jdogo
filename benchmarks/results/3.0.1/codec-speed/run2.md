206 values, 0.93 MB as minified JSON, 0.33 MB as compact JDogo (35%). MB/s of the equivalent minified JSON, higher is better; median of 3 run(s).

| SDK | Compact encode | Decode | Readable encode | JSON encode (baseline) | JSON decode (baseline) | Same bytes |
|---|---:|---:|---:|---:|---:|---|
| Java | 18.8 | 58.7 | 46.7 | 104.7 (Jackson) | 100.4 | yes |
| Python | 3.1 | 4.1 | 3.7 | 49.3 (json) | 64.2 | yes |
| TypeScript | 16.9 | 37.9 | 15.7 | 124.1 (JSON.*) | 114.1 | yes |
| Go | 17.4 | 55.0 | 20.8 | 40.2 (encoding/json) | 43.5 | yes |
| Dart | 13.2 | 24.3 | 11.6 | 43.9 (dart:convert) | 92.5 | yes |
| Swift | 11.6 | 27.2 | 13.1 | 2.9 (JSONSerialization) | 15.7 | yes |
| C# | 23.7 | 67.9 | 25.8 | 196.9 (System.Text.Json) | 168.6 | yes |
| Rust | 26.2 | 58.3 | 41.4 | 266.4 (serde_json) | 80.8 | yes |
| PHP | 5.3 | 10.1 | 7.1 | 101.3 (json_encode) | 95.4 | yes |
| Ruby | 3.1 | 4.2 | 3.0 | 37.3 (JSON) | 45.8 | yes |

Milliseconds per pass over all values:

| SDK | encode | decode | readable | json_encode | json_decode |
|---|---:|---:|---:|---:|---:|
| Java | 49.35 | 15.81 | 19.89 | 8.86 | 9.25 |
| Python | 295.06 | 228.53 | 247.50 | 18.84 | 14.45 |
| TypeScript | 55.06 | 24.46 | 59.24 | 7.48 | 8.13 |
| Go | 53.49 | 16.87 | 44.64 | 23.08 | 21.31 |
| Dart | 70.50 | 38.17 | 79.67 | 21.12 | 10.03 |
| Swift | 79.71 | 34.08 | 70.83 | 315.94 | 59.27 |
| C# | 39.12 | 13.66 | 35.94 | 4.71 | 5.50 |
| Rust | 35.46 | 15.91 | 22.42 | 3.48 | 11.49 |
| PHP | 176.46 | 91.64 | 130.91 | 9.16 | 9.73 |
| Ruby | 295.01 | 221.90 | 310.75 | 24.88 | 20.28 |
