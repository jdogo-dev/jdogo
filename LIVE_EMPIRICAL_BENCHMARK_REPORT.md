# JDogo 2.1 — Live OpenRouter Multi-Model Empirical Benchmark Report

> **Scientific Classification**: `MEASURED_LIVE`
> All input tokens, output tokens, and latencies reported below are empirical values returned by OpenRouter API usage headers.

## Empirical Evaluation Results

| Provider | Model Name & ID | Format | Accuracy | Passes | Native In-Tokens | P50 Latency | Billed Cost / 1k Correct |
|---|---|---|---|---|---|---|---|
| Google | **Gemini 2.5 Flash**<br>`google/gemini-2.5-flash` | `JSON` | **100%** | 2/2 | 3,937 tk | 498 ms | $1.184850 |
| Google | **Gemini 2.5 Flash**<br>`google/gemini-2.5-flash` | `TOON` | **100%** | 2/2 | 2,664 tk | 432 ms | $0.803100 |
| Google | **Gemini 2.5 Flash**<br>`google/gemini-2.5-flash` | `JDOGO_STANDARD` | **100%** | 2/2 | 2,565 tk | 432 ms | $0.773400 |
| Google | **Gemini 2.5 Flash**<br>`google/gemini-2.5-flash` | `JDOGO_AUTO` | **100%** | 2/2 | 2,565 tk | 915 ms | $0.773400 |
| OpenAI | **GPT-4o-mini**<br>`openai/gpt-4o-mini` | `JSON` | **100%** | 2/2 | 3,239 tk | 855 ms | $0.486825 |
| OpenAI | **GPT-4o-mini**<br>`openai/gpt-4o-mini` | `TOON` | **100%** | 2/2 | 2,051 tk | 760 ms | $0.308625 |
| OpenAI | **GPT-4o-mini**<br>`openai/gpt-4o-mini` | `JDOGO_STANDARD` | **100%** | 2/2 | 1,903 tk | 742 ms | $0.286425 |
| OpenAI | **GPT-4o-mini**<br>`openai/gpt-4o-mini` | `JDOGO_AUTO` | **100%** | 2/2 | 1,903 tk | 761 ms | $0.286425 |
| Anthropic | **Claude Haiku 5.5**<br>`anthropic/claude-haiku-5.5` | `JSON` | **100%** | 2/2 | 4,998 tk | 787 ms | $0.503350 |
| Anthropic | **Claude Haiku 5.5**<br>`anthropic/claude-haiku-5.5` | `TOON` | **50%** | 1/2 | 2,880 tk | 944 ms | $0.629100 |
| Anthropic | **Claude Haiku 5.5**<br>`anthropic/claude-haiku-5.5` | `JDOGO_STANDARD` | **50%** | 1/2 | 2,785 tk | 1047 ms | $0.610100 |
| Anthropic | **Claude Haiku 5.5**<br>`anthropic/claude-haiku-5.5` | `JDOGO_AUTO` | **100%** | 2/2 | 2,785 tk | 945 ms | $0.308800 |
