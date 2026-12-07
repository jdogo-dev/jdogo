206 values, 0.93 MB as minified JSON, 0.33 MB as compact JDogo (35%). MB/s of the equivalent minified JSON, higher is better; median of 3 run(s).

| SDK | Compact encode | Decode | Readable encode | JSON encode (baseline) | JSON decode (baseline) | Same bytes |
|---|---:|---:|---:|---:|---:|---|
| Java | 17.5 | 42.9 | 46.0 | 97.5 (Jackson) | 96.4 | yes |
| Python | 3.2 | 4.3 | 4.0 | 48.8 (json) | 60.1 | yes |
| TypeScript | 17.5 | 37.1 | 15.4 | 124.0 (JSON.*) | 108.0 | yes |
| Go | 19.2 | 62.6 | 23.1 | 42.1 (encoding/json) | 49.6 | yes |
| Dart | 14.1 | 26.8 | 12.3 | 46.3 (dart:convert) | 96.0 | yes |
| Swift | 12.3 | 29.3 | 14.5 | 3.2 (JSONSerialization) | 16.9 | yes |
| C# | 25.8 | 74.0 | 28.7 | 216.5 (System.Text.Json) | 180.1 | yes |
| Rust | 27.7 | 62.0 | 42.2 | 324.3 (serde_json) | 89.3 | yes |
| PHP | 5.7 | 10.9 | 7.8 | 107.2 (json_encode) | 102.9 | yes |
| Ruby | 3.4 | 4.5 | 3.3 | 39.2 (JSON) | 49.0 | yes |

Milliseconds per pass over all values:

| SDK | encode | decode | readable | json_encode | json_decode |
|---|---:|---:|---:|---:|---:|
| Java | 53.13 | 21.61 | 20.19 | 9.52 | 9.63 |
| Python | 290.12 | 213.48 | 231.79 | 19.03 | 15.45 |
| TypeScript | 52.98 | 25.04 | 60.40 | 7.48 | 8.59 |
| Go | 48.31 | 14.83 | 40.23 | 22.05 | 18.69 |
| Dart | 65.64 | 34.64 | 75.14 | 20.03 | 9.66 |
| Swift | 75.43 | 31.72 | 64.10 | 287.66 | 55.05 |
| C# | 36.01 | 12.55 | 32.36 | 4.29 | 5.15 |
| Rust | 33.50 | 14.98 | 21.97 | 2.86 | 10.40 |
| PHP | 162.34 | 85.04 | 118.44 | 8.66 | 9.02 |
| Ruby | 272.50 | 205.11 | 280.29 | 23.64 | 18.92 |
