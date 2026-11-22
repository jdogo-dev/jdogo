# JDogo 2.1 — Live OpenRouter Multi-Model Empirical Benchmark Report

> **Scientific Classification**: `MEASURED_LIVE`
> All input tokens, output tokens, and latencies reported below are empirical values returned by OpenRouter API usage headers.

## Empirical Evaluation Results

| Provider | Model Name & ID | Format | Accuracy | Passes | Native In-Tokens | P50 Latency | Billed Cost / 1k Correct |
|---|---|---|---|---|---|---|---|
| Anthropic | **Claude Haiku 5.5**<br>`anthropic/claude-haiku-5.5` | `JSON` | **100%** | 2/2 | 4,998 tk | 933 ms | $0.503350 |
| Anthropic | **Claude Haiku 5.5**<br>`anthropic/claude-haiku-5.5` | `TOON` | **50%** | 1/2 | 2,880 tk | 943 ms | $0.629100 |
| Anthropic | **Claude Haiku 5.5**<br>`anthropic/claude-haiku-5.5` | `JDOGO_STANDARD` | **100%** | 2/2 | 2,785 tk | 741 ms | $0.294800 |
| Anthropic | **Claude Haiku 5.5**<br>`anthropic/claude-haiku-5.5` | `JDOGO_AUTO` | **100%** | 2/2 | 2,785 tk | 860 ms | $0.295050 |
