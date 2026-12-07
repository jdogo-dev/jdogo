# Offline benchmarks re-run on 3.0.1 (2026-12-07)

Every benchmark that needs no model call was run again on the released 3.0.1 SDKs, on one Linux laptop. The earlier results stay where they were; nothing in them was changed.

| Folder | Benchmark | Earlier result | How it was run |
| --- | --- | --- | --- |
| `time-nulls/` | Timestamps and nulls: JDogo vs JSON vs TOON 4.4 | `../../2026-12/offline/results.*` | `TOON_MODULE=…/@toon-format/toon/dist/index.mjs python3 scripts/bench_time_nulls.py --out <dir>` (TOON 4.4.0, seed 42) |
| `java-suite/` | Java suite: tokens, bytes, latency, lossless round trips | `../token-results.csv`, `../serialization-results.csv`, `../accuracy-results.csv`, `../benchmark-summary.md` (2.1 RC1, 2026-11-30) | `com.jdogo.benchmark.BenchmarkSuiteRunner` from `jdogo-benchmarks`, on jdogo-core, -ai and -context 3.0.1 |
| `codec-speed/` | Encode and decode speed of all 10 SDKs on the 206 shared values | `../codec-speed-sdks.*` (4 SDKs) | `python3 scripts/bench_codecs.py`, twice (`run1`, `run2`); C#, PHP and Swift in their official Docker images |
| `evidence/` | Transfer sizes and playground speed behind the website's Studio figures | `../../evidence/{evidence,summary}.json` (2.1) | `python3 scripts/build_studio_evidence.py` against a 3.0.1 playground started with `-Djdogo.dev=true` |
| `mcp-proxy/` | Java MCP proxy in front of `JDogoMcpServer` and `FakeMcpServer` | none saved before | `python3 scripts/measure_mcp_proxy.py` |
| `test-suite/` | The `jdogo-benchmarks` tests that need no model: `BenchmarkSuiteTest`, `ToonCompetitiveBenchmarkTest`, `ToonFullReplicationBenchmarkTest`, `LargeScaleStressTest` | the same tests run on 2.4.1 jars | `env -u OPENROUTER_API_KEY … mvn -o -pl jdogo-benchmarks test` (29 tests pass; the 7 live tests skip without a key), then the four classes again with JUnit on 2.4.1 and 3.0.1 jars |
| `toon-upstream/` | TOON's own token benchmark on TOON's data (top 100 GitHub repositories) | `TOON_UPSTREAM_VALIDATION-2.4.1.md`, run here on 2.4.1 | `scripts/toon_upstream_benchmark.py` against a 3.0.1 and a 2.4.1 playground |
| `nested-sparse/` | Nested and sparse token benchmark | `../NESTED_SPARSE_TOKENS.md` (2026-11-22), and `NESTED_SPARSE_TOKENS-2.4.1.md` | `NestedSparseTokenBenchmark` on 3.0.1 jars, then 2.4.1 jars |

The MCP dogfood run (`../../mcp-dogfood/`) was not repeated: it already ran on `jdogo` 3.0.1 on 2026-12-06, and its fetch server reads live web pages.

The first line of `java-suite/benchmark-summary.md` was changed from "JDogo 2.1 Benchmark Summary (RC1)", which the runner writes for every version.

## What changed

**Tokens and round trips.**
- Timestamps and nulls: the tokens, gzipped bytes, round-trip and prompt tables are identical to the earlier run.
- Java suite: one token figure moved. Uniform_Table_500 in compact JDogo went from 13,109 to 12,643 tokens (-3.6%), and from 28,302 to 26,872 bytes. Every other token and byte count is the same, and every lossless check still passes.
- Website evidence: benchmark-set token totals are identical (JDogo 113,654 cl100k and 111,674 o200k; JSON 241,937; TOON 163,049). The correctness-set JDogo total went from 495,808 to 495,705 cl100k. YAML round trips went from 138 to 140.

- Benchmark tests: tokens, bytes, round trips, the TOON replication report and every fixture file are identical on 2.4.1 and 3.0.1.
- TOON's benchmark: identical on 2.4.1 and 3.0.1. JSON and TOON match TOON's published counts exactly, and JDogo is 8,233 tokens against TOON's 8,937 (-7.9%).
- Nested and sparse: identical on 2.4.1 and 3.0.1. Against the 2026-11-22 report, readable JDogo for `optional_users` grew from 1,350 to 1,608 tokens and the prompt instructions are 8 to 30 tokens longer, so the total saving against TOON went from -46.8% to -44.0%. That change came before 2.4.1; the 2.2 and 2.3 jars can't run this benchmark.

**Speed.**
- On the timestamps-and-nulls datasets, Python JDogo encoding takes 29 to 48% less time than before, and decoding 8 to 28% less (best of 5).
- All 10 SDKs wrote exactly the shared bytes in both codec-speed runs. Between the two runs most SDKs moved by 10% or less; Java decode moved 37%.
- Java suite latencies changed by -34% to +57%. That suite times one 100-iteration run, so its timings are indicative only.
- In the playground, encoding the 2,000-row table in JDogo took 2.87 ms on 3.0.1, against 1.41 ms before. Decoding took 2.13 ms, against 1.83 ms. This was not caused by 3.0. Timing the same table on each released jdogo-core: 2.1.0 and 2.2.0 encode in about 1.7 ms, and 2.3.0 through 3.0.1 in about 3.6 ms; decoding is the same in every version. Commit `76ba08b` (spec 2.3) removed a schema cache from `DocCodec.encode` because it made the output depend on earlier calls. A speed loop encodes the same table again and again, so before 2.3 it mostly timed cache hits. Encoding with a compiled schema still takes about 0.9 ms.
- The 100,000-row stress test: encode 508 → 488 ms, decode 518 → 626 ms (2.4.1 → 3.0.1, one run each).
