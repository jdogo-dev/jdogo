# JDogo 2.1 — Live OpenRouter Multi-Model Empirical Benchmark Report

> **Scientific Classification**: `MEASURED_LIVE`
> All input tokens, output tokens, and latencies reported below are empirical values returned by OpenRouter API usage headers.

## Empirical Evaluation Results

| Provider | Model Name & ID | Format | Accuracy | Passes | Native In-Tokens | P50 Latency | Billed Cost / 1k Correct |
|---|---|---|---|---|---|---|---|
| Google | **Gemini 2.5 Flash**<br>`google/gemini-2.5-flash` | `JSON` | **100%** | 2/2 | 3,937 tk | 918 ms | $1.184850 |
| Google | **Gemini 2.5 Flash**<br>`google/gemini-2.5-flash` | `TOON` | **100%** | 2/2 | 2,664 tk | 431 ms | $0.803100 |
| Google | **Gemini 2.5 Flash**<br>`google/gemini-2.5-flash` | `JDOGO_STANDARD` | **100%** | 2/2 | 2,572 tk | 428 ms | $0.775500 |
| Google | **Gemini 2.5 Flash**<br>`google/gemini-2.5-flash` | `JDOGO_LEGIBLE` | **100%** | 2/2 | 1,930 tk | 520 ms | $0.582750 |
| Google | **Gemini 2.5 Flash**<br>`google/gemini-2.5-flash` | `JDOGO_AUTO` | **100%** | 2/2 | 1,930 tk | 499 ms | $0.582750 |
| OpenAI | **GPT-4o-mini**<br>`openai/gpt-4o-mini` | `JSON` | **100%** | 2/2 | 3,239 tk | 879 ms | $0.486825 |
| OpenAI | **GPT-4o-mini**<br>`openai/gpt-4o-mini` | `TOON` | **100%** | 2/2 | 2,051 tk | 800 ms | $0.308625 |
| OpenAI | **GPT-4o-mini**<br>`openai/gpt-4o-mini` | `JDOGO_STANDARD` | **100%** | 2/2 | 1,910 tk | 637 ms | $0.287475 |
| OpenAI | **GPT-4o-mini**<br>`openai/gpt-4o-mini` | `JDOGO_LEGIBLE` | **100%** | 2/2 | 1,368 tk | 742 ms | $0.206100 |
| OpenAI | **GPT-4o-mini**<br>`openai/gpt-4o-mini` | `JDOGO_AUTO` | **100%** | 2/2 | 1,368 tk | 697 ms | $0.206100 |
| Anthropic | **Claude Haiku 5.5**<br>`anthropic/claude-haiku-5.5` | `JSON` | **100%** | 2/2 | 4,998 tk | 945 ms | $0.503350 |
| Anthropic | **Claude Haiku 5.5**<br>`anthropic/claude-haiku-5.5` | `TOON` | **100%** | 2/2 | 2,880 tk | 1235 ms | $0.328550 |
| Anthropic | **Claude Haiku 5.5**<br>`anthropic/claude-haiku-5.5` | `JDOGO_STANDARD` | **100%** | 2/2 | 2,797 tk | 1153 ms | $0.306750 |
| Anthropic | **Claude Haiku 5.5**<br>`anthropic/claude-haiku-5.5` | `JDOGO_LEGIBLE` | **100%** | 2/2 | 1,810 tk | 1643 ms | $0.245050 |
| Anthropic | **Claude Haiku 5.5**<br>`anthropic/claude-haiku-5.5` | `JDOGO_AUTO` | **100%** | 2/2 | 1,810 tk | 1426 ms | $0.220800 |
| OpenAI | **GPT-6.2 Sol**<br>`openai/gpt-6.2-sol` | `JSON` | **100%** | 2/2 | 3,238 tk | 1714 ms | $6.532000 |
| OpenAI | **GPT-6.2 Sol**<br>`openai/gpt-6.2-sol` | `TOON` | **100%** | 2/2 | 2,050 tk | 1323 ms | $4.156000 |
| OpenAI | **GPT-6.2 Sol**<br>`openai/gpt-6.2-sol` | `JDOGO_STANDARD` | **100%** | 2/2 | 1,909 tk | 1640 ms | $3.874000 |
| OpenAI | **GPT-6.2 Sol**<br>`openai/gpt-6.2-sol` | `JDOGO_LEGIBLE` | **100%** | 2/2 | 1,367 tk | 3598 ms | $2.789000 |
| OpenAI | **GPT-6.2 Sol**<br>`openai/gpt-6.2-sol` | `JDOGO_AUTO` | **100%** | 2/2 | 1,367 tk | 1556 ms | $2.789000 |
| Google | **Gemini 4 Carbon**<br>`google/gemini-4-carbon` | `JSON` | **100%** | 2/2 | 3,935 tk | 4616 ms | $8.546000 |
| Google | **Gemini 4 Carbon**<br>`google/gemini-4-carbon` | `TOON` | **100%** | 2/2 | 2,664 tk | 14198 ms | $5.874000 |
| Google | **Gemini 4 Carbon**<br>`google/gemini-4-carbon` | `JDOGO_STANDARD` | **100%** | 2/2 | 2,571 tk | 14783 ms | $5.703000 |
| Google | **Gemini 4 Carbon**<br>`google/gemini-4-carbon` | `JDOGO_LEGIBLE` | **100%** | 2/2 | 1,928 tk | 5908 ms | $4.652000 |
| Google | **Gemini 4 Carbon**<br>`google/gemini-4-carbon` | `JDOGO_AUTO` | **100%** | 2/2 | 1,928 tk | 14745 ms | $4.452000 |
| DeepSeek | **DeepSeek V4.1 Flash**<br>`deepseek/deepseek-v4.1-flash` | `JSON` | **100%** | 2/2 | 3,392 tk | 831 ms | $0.177600 |
| DeepSeek | **DeepSeek V4.1 Flash**<br>`deepseek/deepseek-v4.1-flash` | `TOON` | **100%** | 2/2 | 2,195 tk | 947 ms | $0.119475 |
| DeepSeek | **DeepSeek V4.1 Flash**<br>`deepseek/deepseek-v4.1-flash` | `JDOGO_STANDARD` | **100%** | 2/2 | 2,109 tk | 2064 ms | $0.115275 |
| DeepSeek | **DeepSeek V4.1 Flash**<br>`deepseek/deepseek-v4.1-flash` | `JDOGO_LEGIBLE` | **100%** | 2/2 | 1,467 tk | 1331 ms | $0.098250 |
| DeepSeek | **DeepSeek V4.1 Flash**<br>`deepseek/deepseek-v4.1-flash` | `JDOGO_AUTO` | **100%** | 2/2 | 1,467 tk | 2481 ms | $0.134050 |
| Z.ai (GLM) | **GLM 5.3 Flash**<br>`z-ai/glm-5.3-flash` | `JSON` | **100%** | 2/2 | 3,315 tk | 2943 ms | $0.142080 |
| Z.ai (GLM) | **GLM 5.3 Flash**<br>`z-ai/glm-5.3-flash` | `TOON` | **100%** | 2/2 | 2,127 tk | 926 ms | $0.089180 |
| Z.ai (GLM) | **GLM 5.3 Flash**<br>`z-ai/glm-5.3-flash` | `JDOGO_STANDARD` | **100%** | 2/2 | 1,986 tk | 1250 ms | $0.083840 |
| Z.ai (GLM) | **GLM 5.3 Flash**<br>`z-ai/glm-5.3-flash` | `JDOGO_LEGIBLE` | **100%** | 2/2 | 1,443 tk | 2886 ms | $0.075980 |
| Z.ai (GLM) | **GLM 5.3 Flash**<br>`z-ai/glm-5.3-flash` | `JDOGO_AUTO` | **100%** | 2/2 | 1,443 tk | 2998 ms | $0.067980 |
| Qwen | **Qwen3.8 Flash**<br>`qwen/qwen3.8-flash` | `JSON` | **0%** | 0/2 | 0 tk | 0 ms | N/A |
| Qwen | **Qwen3.8 Flash**<br>`qwen/qwen3.8-flash` | `TOON` | **0%** | 0/2 | 0 tk | 0 ms | N/A |
| Qwen | **Qwen3.8 Flash**<br>`qwen/qwen3.8-flash` | `JDOGO_STANDARD` | **50%** | 1/2 | 1,460 tk | 44012 ms | $0.472780 |
| Qwen | **Qwen3.8 Flash**<br>`qwen/qwen3.8-flash` | `JDOGO_LEGIBLE` | **100%** | 2/2 | 1,926 tk | 3140 ms | $0.399350 |
| Qwen | **Qwen3.8 Flash**<br>`qwen/qwen3.8-flash` | `JDOGO_AUTO` | **100%** | 2/2 | 1,926 tk | 6063 ms | $0.404990 |
| Mistral AI | **Mistral Large 4**<br>`mistralai/mistral-large-4-0` | `JSON` | **100%** | 2/2 | 3,227 tk | 2172 ms | $2.582300 |
| Mistral AI | **Mistral Large 4**<br>`mistralai/mistral-large-4-0` | `TOON` | **100%** | 2/2 | 2,040 tk | 1968 ms | $1.707650 |
| Mistral AI | **Mistral Large 4**<br>`mistralai/mistral-large-4-0` | `JDOGO_STANDARD` | **100%** | 2/2 | 1,902 tk | 2069 ms | $1.680350 |
| Mistral AI | **Mistral Large 4**<br>`mistralai/mistral-large-4-0` | `JDOGO_LEGIBLE` | **50%** | 1/2 | 1,409 tk | 3193 ms | $3.663800 |
| Mistral AI | **Mistral Large 4**<br>`mistralai/mistral-large-4-0` | `JDOGO_AUTO` | **0%** | 0/2 | 1,409 tk | 3118 ms | N/A |
| xAI (Grok) | **Grok 4.5**<br>`x-ai/grok-4.5` | `JSON` | **100%** | 2/2 | 4,057 tk | 1691 ms | $8.636000 |
| xAI (Grok) | **Grok 4.5**<br>`x-ai/grok-4.5` | `TOON` | **100%** | 2/2 | 2,334 tk | 1774 ms | $5.020000 |
| xAI (Grok) | **Grok 4.5**<br>`x-ai/grok-4.5` | `JDOGO_STANDARD` | **100%** | 2/2 | 2,194 tk | 2028 ms | $5.019000 |
| xAI (Grok) | **Grok 4.5**<br>`x-ai/grok-4.5` | `JDOGO_LEGIBLE` | **100%** | 2/2 | 1,601 tk | 3098 ms | $5.350000 |
| xAI (Grok) | **Grok 4.5**<br>`x-ai/grok-4.5` | `JDOGO_AUTO` | **100%** | 2/2 | 1,601 tk | 3091 ms | $5.929000 |
| Moonshot AI | **Kimi K3.1 Pro**<br>`moonshotai/kimi-k3.1-pro` | `JSON` | **100%** | 2/2 | 3,328 tk | 1251 ms | $1.346800 |
| Moonshot AI | **Kimi K3.1 Pro**<br>`moonshotai/kimi-k3.1-pro` | `TOON` | **100%** | 2/2 | 2,142 tk | 1970 ms | $1.045900 |
| Moonshot AI | **Kimi K3.1 Pro**<br>`moonshotai/kimi-k3.1-pro` | `JDOGO_STANDARD` | **100%** | 2/2 | 2,001 tk | 1879 ms | $0.966650 |
| Moonshot AI | **Kimi K3.1 Pro**<br>`moonshotai/kimi-k3.1-pro` | `JDOGO_LEGIBLE` | **100%** | 2/2 | 1,456 tk | 1149 ms | $1.107725 |
| Moonshot AI | **Kimi K3.1 Pro**<br>`moonshotai/kimi-k3.1-pro` | `JDOGO_AUTO` | **100%** | 2/2 | 1,458 tk | 2555 ms | $1.301700 |
| Meta | **Llama 4 Maverick**<br>`meta-llama/llama-4-maverick` | `JSON` | **100%** | 2/2 | 3,251 tk | 1046 ms | $1.141025 |
| Meta | **Llama 4 Maverick**<br>`meta-llama/llama-4-maverick` | `TOON` | **100%** | 2/2 | 2,074 tk | 652 ms | $0.729075 |
| Meta | **Llama 4 Maverick**<br>`meta-llama/llama-4-maverick` | `JDOGO_STANDARD` | **100%** | 2/2 | 1,933 tk | 3006 ms | $0.824725 |
| Meta | **Llama 4 Maverick**<br>`meta-llama/llama-4-maverick` | `JDOGO_LEGIBLE` | **100%** | 2/2 | 1,391 tk | 3086 ms | $0.713850 |
| Meta | **Llama 4 Maverick**<br>`meta-llama/llama-4-maverick` | `JDOGO_AUTO` | **100%** | 2/2 | 1,391 tk | 3121 ms | $0.733350 |
