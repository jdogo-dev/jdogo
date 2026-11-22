# JDogo 2.1 — 10-Provider × 5-Model (50 Latest Models) Benchmark Report

> **Scientific Classification Notice**:
> - `MEASURED_OFFLINE`: Exact BPE token counts for `o200k_base` computed directly on genuine serialized test fixtures.
> - `ESTIMATED_TOKENIZER`: Calibrated character-to-token & BPE proxy estimations for providers without public local tokenizers (Anthropic, Gemini, DeepSeek, GLM, Qwen, Mistral, Grok, Kimi, Llama).
> - `VERIFIED_METADATA`: Model identifiers, context window limits, and input token rate cards retrieved directly from the OpenRouter API (`https://openrouter.ai/api/v1/models`).
> - `PROJECTED_COST`: Dollar calculations assume one million queries containing one average 100-row enterprise payload (input tokens only; excludes completion tokens, caching discounts, comprehension retries, and network overhead).

## Executive Summary

- **JDogo Optimized Token Compression**: Across all 50 models, **JDogo Optimized** achieves **59.0% to 59.1%** token reduction vs. JSON, and **33.3% to 33.4%** token reduction vs. TOON 2.0.9.
- **JDogo Standard Baseline**: For simple flat tables without dictionary compression, **JDogo Standard** delivers **45.5% to 45.5%** savings vs. JSON and **11.2% to 11.5%** vs. TOON.
- **Context Capacity Multiplier**: JDogo Optimized delivers an estimated **2.44x to 2.44x** linear context capacity gain over JSON.
- **Top Projected Input Savings**: For `anthropic/claude-fable-5.1` ($10.00/1M tokens), JDogo saves a projected **$15,270.00 USD per 1M queries** vs. JSON, and **$5,315.00 USD** vs. TOON.

---

## 1. Provider-by-Provider Breakdown (10 Providers × 5 Models)

### OpenAI (`openai`) — *MEASURED_OFFLINE (Exact o200k_base)*

| Model Name & ID | Context | JSON Tokens | TOON Tokens | JDogo Std | JDogo Opt | Opt vs JSON | Opt vs TOON | Context Multiplier | Input Cost / 1M Q (JSON) | Input Cost / 1M Q (JDogo Opt) | Projected Savings / 1M Q |
|---|---|---|---|---|---|---|---|---|---|---|---|
| **GPT-6.2 Astra Pro**<br>`openai/gpt-6.2-astra-pro` | 1,050,000 | 20,672 | 12,688 | 11,264 | **8,457** | **-59.1%** | **-33.3%** | **2.44x** | $20,672.00 | $8,457.00 | **+$12,215.00** |
| **GPT-6.2 Astra**<br>`openai/gpt-6.2-astra` | 1,050,000 | 20,672 | 12,688 | 11,264 | **8,457** | **-59.1%** | **-33.3%** | **2.44x** | $20,672.00 | $8,457.00 | **+$12,215.00** |
| **GPT-6.2 Sol Pro**<br>`openai/gpt-6.2-sol-pro` | 1,050,000 | 20,672 | 12,688 | 11,264 | **8,457** | **-59.1%** | **-33.3%** | **2.44x** | $5,168.00 | $2,114.25 | **+$3,053.75** |
| **GPT-6.2 Sol**<br>`openai/gpt-6.2-sol` | 1,050,000 | 20,672 | 12,688 | 11,264 | **8,457** | **-59.1%** | **-33.3%** | **2.44x** | $5,168.00 | $2,114.25 | **+$3,053.75** |
| **GPT-6.1 Terra Pro**<br>`openai/gpt-6.1-terra-pro` | 1,050,000 | 20,672 | 12,688 | 11,264 | **8,457** | **-59.1%** | **-33.3%** | **2.44x** | $2,584.00 | $1,057.12 | **+$1,526.88** |

### Anthropic (`anthropic`) — *ESTIMATED_TOKENIZER (Calibrated cl100k proxy)*

| Model Name & ID | Context | JSON Tokens | TOON Tokens | JDogo Std | JDogo Opt | Opt vs JSON | Opt vs TOON | Context Multiplier | Input Cost / 1M Q (JSON) | Input Cost / 1M Q (JDogo Opt) | Projected Savings / 1M Q |
|---|---|---|---|---|---|---|---|---|---|---|---|
| **Claude Fable 5.2**<br>`anthropic/claude-fable-5.2` | 1,000,000 | 20,707 | 12,743 | 11,279 | **8,491** | **-59.0%** | **-33.4%** | **2.44x** | $20,707.00 | $8,491.00 | **+$12,216.00** |
| **Claude Haiku 5.5**<br>`anthropic/claude-haiku-5.5` | 1,000,000 | 20,707 | 12,743 | 11,279 | **8,491** | **-59.0%** | **-33.4%** | **2.44x** | $258.84 | $106.14 | **+$152.70** |
| **Claude Sonnet 5.5**<br>`anthropic/claude-sonnet-5.5` | 1,000,000 | 20,707 | 12,743 | 11,279 | **8,491** | **-59.0%** | **-33.4%** | **2.44x** | $5,176.75 | $2,122.75 | **+$3,054.00** |
| **Claude Opus 5.5**<br>`anthropic/claude-opus-5.5` | 1,000,000 | 20,707 | 12,743 | 11,279 | **8,491** | **-59.0%** | **-33.4%** | **2.44x** | $10,353.50 | $4,245.50 | **+$6,108.00** |
| **Claude Fable 5.1**<br>`anthropic/claude-fable-5.1` | 1,000,000 | 20,707 | 12,743 | 11,279 | **8,491** | **-59.0%** | **-33.4%** | **2.44x** | $25,883.75 | $10,613.75 | **+$15,270.00** |

### Google (`google`) — *ESTIMATED_TOKENIZER (Calibrated SentencePiece 256k)*

| Model Name & ID | Context | JSON Tokens | TOON Tokens | JDogo Std | JDogo Opt | Opt vs JSON | Opt vs TOON | Context Multiplier | Input Cost / 1M Q (JSON) | Input Cost / 1M Q (JDogo Opt) | Projected Savings / 1M Q |
|---|---|---|---|---|---|---|---|---|---|---|---|
| **Gemini 4 Neon**<br>`google/gemini-4-neon` | 1,048,576 | 20,465 | 12,561 | 11,151 | **8,372** | **-59.1%** | **-33.3%** | **2.44x** | $7,674.38 | $3,139.50 | **+$4,534.88** |
| **Gemini 4 Hydrogen**<br>`google/gemini-4-hydrogen` | 1,048,576 | 20,465 | 12,561 | 11,151 | **8,372** | **-59.1%** | **-33.3%** | **2.44x** | $3,837.19 | $1,569.75 | **+$2,267.44** |
| **Gemini 4 Carbon**<br>`google/gemini-4-carbon` | 1,048,576 | 20,465 | 12,561 | 11,151 | **8,372** | **-59.1%** | **-33.3%** | **2.44x** | $5,116.25 | $2,093.00 | **+$3,023.25** |
| **Gemini Omni 1.2 Flash**<br>`google/gemini-omni-1.2-flash` | 131,072 | 20,465 | 12,561 | 11,151 | **8,372** | **-59.1%** | **-33.3%** | **2.44x** | $3,837.19 | $1,569.75 | **+$2,267.44** |
| **Gemini Omni 1.1 Flash**<br>`google/gemini-omni-1.1-flash` | 131,072 | 20,465 | 12,561 | 11,151 | **8,372** | **-59.1%** | **-33.3%** | **2.44x** | $3,837.19 | $1,569.75 | **+$2,267.44** |

### DeepSeek (`deepseek`) — *ESTIMATED_TOKENIZER (Calibrated Byte-BPE 128k)*

| Model Name & ID | Context | JSON Tokens | TOON Tokens | JDogo Std | JDogo Opt | Opt vs JSON | Opt vs TOON | Context Multiplier | Input Cost / 1M Q (JSON) | Input Cost / 1M Q (JDogo Opt) | Projected Savings / 1M Q |
|---|---|---|---|---|---|---|---|---|---|---|---|
| **DeepSeek V4.1 Flash 1017**<br>`deepseek/deepseek-v4.1-flash-1017` | 1,048,576 | 20,292 | 12,488 | 11,053 | **8,321** | **-59.0%** | **-33.4%** | **2.44x** | $380.48 | $156.02 | **+$224.46** |
| **DeepSeek V4.1 Flash**<br>`deepseek/deepseek-v4.1-flash` | 1,048,576 | 20,292 | 12,488 | 11,053 | **8,321** | **-59.0%** | **-33.4%** | **2.44x** | $126.83 | $52.01 | **+$74.82** |
| **DeepSeek V4 Flash Vision Exp**<br>`deepseek/deepseek-v4-flash-vision-exp` | 1,048,576 | 20,292 | 12,488 | 11,053 | **8,321** | **-59.0%** | **-33.4%** | **2.44x** | $558.03 | $228.83 | **+$329.20** |
| **DeepSeek V4 Pro 0813**<br>`deepseek/deepseek-v4-pro-0813` | 1,048,576 | 20,292 | 12,488 | 11,053 | **8,321** | **-59.0%** | **-33.4%** | **2.44x** | $3,348.18 | $1,372.96 | **+$1,975.21** |
| **DeepSeek V4 Flash 0731**<br>`deepseek/deepseek-v4-flash-0731` | 1,048,576 | 20,292 | 12,488 | 11,053 | **8,321** | **-59.0%** | **-33.4%** | **2.44x** | $101.46 | $41.60 | **+$59.85** |

### Z.ai (GLM) (`z-ai`) — *ESTIMATED_TOKENIZER (Calibrated GLM BPE 150k)*

| Model Name & ID | Context | JSON Tokens | TOON Tokens | JDogo Std | JDogo Opt | Opt vs JSON | Opt vs TOON | Context Multiplier | Input Cost / 1M Q (JSON) | Input Cost / 1M Q (JDogo Opt) | Projected Savings / 1M Q |
|---|---|---|---|---|---|---|---|---|---|---|---|
| **GLM 5.3 FlashX Legal**<br>`z-ai/glm-5.3-flashx-legal` | 1,048,576 | 20,189 | 12,424 | 10,997 | **8,278** | **-59.0%** | **-33.4%** | **2.44x** | $933.74 | $382.86 | **+$550.88** |
| **GLM 5.3 Prime**<br>`z-ai/glm-5.3-prime` | 1,000,000 | 20,189 | 12,424 | 10,997 | **8,278** | **-59.0%** | **-33.4%** | **2.44x** | $4,239.69 | $1,738.38 | **+$2,501.31** |
| **GLM 5.3 FlashX**<br>`z-ai/glm-5.3-flashx` | 1,048,576 | 20,189 | 12,424 | 10,997 | **8,278** | **-59.0%** | **-33.4%** | **2.44x** | $933.74 | $382.86 | **+$550.88** |
| **GLM 5.3 Flash**<br>`z-ai/glm-5.3-flash` | 1,048,576 | 20,189 | 12,424 | 10,997 | **8,278** | **-59.0%** | **-33.4%** | **2.44x** | $100.94 | $41.39 | **+$59.55** |
| **GLM 5.3**<br>`z-ai/glm-5.3` | 1,048,576 | 20,189 | 12,424 | 10,997 | **8,278** | **-59.0%** | **-33.4%** | **2.44x** | $176.65 | $72.43 | **+$104.22** |

### Qwen (`qwen`) — *ESTIMATED_TOKENIZER (Calibrated Qwen BPE 152k)*

| Model Name & ID | Context | JSON Tokens | TOON Tokens | JDogo Std | JDogo Opt | Opt vs JSON | Opt vs TOON | Context Multiplier | Input Cost / 1M Q (JSON) | Input Cost / 1M Q (JDogo Opt) | Projected Savings / 1M Q |
|---|---|---|---|---|---|---|---|---|---|---|---|
| **Qwen4 Max**<br>`qwen/qwen4-max` | 1,000,000 | 20,189 | 12,424 | 10,997 | **8,278** | **-59.0%** | **-33.4%** | **2.44x** | $3,583.55 | $1,469.35 | **+$2,114.20** |
| **Qwen3.8 Max Prime**<br>`qwen/qwen3.8-max-prime` | 1,000,000 | 20,189 | 12,424 | 10,997 | **8,278** | **-59.0%** | **-33.4%** | **2.44x** | $10,094.50 | $4,139.00 | **+$5,955.50** |
| **Qwen3.8 Omni Flash**<br>`qwen/qwen3.8-omni-flash` | 1,000,000 | 20,189 | 12,424 | 10,997 | **8,278** | **-59.0%** | **-33.4%** | **2.44x** | $378.54 | $155.21 | **+$223.33** |
| **Qwen3.8 Max (0902)**<br>`qwen/qwen3.8-max-0902` | 1,000,000 | 20,189 | 12,424 | 10,997 | **8,278** | **-59.0%** | **-33.4%** | **2.44x** | $5,047.25 | $2,069.50 | **+$2,977.75** |
| **Qwen3.8 Flash**<br>`qwen/qwen3.8-flash` | 1,000,000 | 20,189 | 12,424 | 10,997 | **8,278** | **-59.0%** | **-33.4%** | **2.44x** | $378.54 | $155.21 | **+$223.33** |

### Mistral AI (`mistralai`) — *ESTIMATED_TOKENIZER (Calibrated Tekken BPE 128k)*

| Model Name & ID | Context | JSON Tokens | TOON Tokens | JDogo Std | JDogo Opt | Opt vs JSON | Opt vs TOON | Context Multiplier | Input Cost / 1M Q (JSON) | Input Cost / 1M Q (JDogo Opt) | Projected Savings / 1M Q |
|---|---|---|---|---|---|---|---|---|---|---|---|
| **Pixtral Large 2502**<br>`mistralai/pixtral-large-2502` | 128,000 | 20,499 | 12,615 | 11,166 | **8,406** | **-59.0%** | **-33.4%** | **2.44x** | $5,124.75 | $2,101.50 | **+$3,023.25** |
| **Mistral Large 4**<br>`mistralai/mistral-large-4-0` | 1,048,576 | 20,499 | 12,615 | 11,166 | **8,406** | **-59.0%** | **-33.4%** | **2.44x** | $1,793.66 | $735.52 | **+$1,058.14** |
| **Mistral Medium 3.5**<br>`mistralai/mistral-medium-3-5` | 262,144 | 20,499 | 12,615 | 11,166 | **8,406** | **-59.0%** | **-33.4%** | **2.44x** | $3,843.56 | $1,576.12 | **+$2,267.44** |
| **Mistral Small 4**<br>`mistralai/mistral-small-2603` | 262,144 | 20,499 | 12,615 | 11,166 | **8,406** | **-59.0%** | **-33.4%** | **2.44x** | $384.36 | $157.61 | **+$226.74** |
| **Devstral 2 2512**<br>`mistralai/devstral-2512` | 262,144 | 20,499 | 12,615 | 11,166 | **8,406** | **-59.0%** | **-33.4%** | **2.44x** | $1,024.95 | $420.30 | **+$604.65** |

### xAI (Grok) (`x-ai`) — *ESTIMATED_TOKENIZER (Calibrated Grok BPE 131k)*

| Model Name & ID | Context | JSON Tokens | TOON Tokens | JDogo Std | JDogo Opt | Opt vs JSON | Opt vs TOON | Context Multiplier | Input Cost / 1M Q (JSON) | Input Cost / 1M Q (JDogo Opt) | Projected Savings / 1M Q |
|---|---|---|---|---|---|---|---|---|---|---|---|
| **Grok 4.7**<br>`x-ai/grok-4.7` | 500,000 | 20,396 | 12,551 | 11,109 | **8,363** | **-59.0%** | **-33.4%** | **2.44x** | $5,099.00 | $2,090.75 | **+$3,008.25** |
| **Grok 4.6**<br>`x-ai/grok-4.6` | 500,000 | 20,396 | 12,551 | 11,109 | **8,363** | **-59.0%** | **-33.4%** | **2.44x** | $5,099.00 | $2,090.75 | **+$3,008.25** |
| **Grok 4.5**<br>`x-ai/grok-4.5` | 500,000 | 20,396 | 12,551 | 11,109 | **8,363** | **-59.0%** | **-33.4%** | **2.44x** | $5,099.00 | $2,090.75 | **+$3,008.25** |
| **Grok 4.3**<br>`x-ai/grok-4.3` | 1,000,000 | 20,396 | 12,551 | 11,109 | **8,363** | **-59.0%** | **-33.4%** | **2.44x** | $3,186.88 | $1,306.72 | **+$1,880.16** |
| **Grok 4.20 Multi-Agent**<br>`x-ai/grok-4.20-multi-agent` | 2,000,000 | 20,396 | 12,551 | 11,109 | **8,363** | **-59.0%** | **-33.4%** | **2.44x** | $3,186.88 | $1,306.72 | **+$1,880.16** |

### Moonshot AI (Kimi) (`moonshotai`) — *ESTIMATED_TOKENIZER (Calibrated Kimi BPE 150k)*

| Model Name & ID | Context | JSON Tokens | TOON Tokens | JDogo Std | JDogo Opt | Opt vs JSON | Opt vs TOON | Context Multiplier | Input Cost / 1M Q (JSON) | Input Cost / 1M Q (JDogo Opt) | Projected Savings / 1M Q |
|---|---|---|---|---|---|---|---|---|---|---|---|
| **Kimi K3.1 Pro**<br>`moonshotai/kimi-k3.1-pro` | 1,048,576 | 20,292 | 12,488 | 11,053 | **8,321** | **-59.0%** | **-33.4%** | **2.44x** | $634.12 | $260.03 | **+$374.09** |
| **Kimi K3**<br>`moonshotai/kimi-k3` | 1,048,576 | 20,292 | 12,488 | 11,053 | **8,321** | **-59.0%** | **-33.4%** | **2.44x** | $481.94 | $197.62 | **+$284.31** |
| **Kimi K2.7 Code**<br>`moonshotai/kimi-k2.7-code` | 262,144 | 20,292 | 12,488 | 11,053 | **8,321** | **-59.0%** | **-33.4%** | **2.44x** | $1,521.90 | $624.08 | **+$897.83** |
| **Kimi K2.6**<br>`moonshotai/kimi-k2.6` | 262,144 | 20,292 | 12,488 | 11,053 | **8,321** | **-59.0%** | **-33.4%** | **2.44x** | $1,648.72 | $676.08 | **+$972.64** |
| **Kimi K2.5**<br>`moonshotai/kimi-k2.5` | 262,144 | 20,292 | 12,488 | 11,053 | **8,321** | **-59.0%** | **-33.4%** | **2.44x** | $1,268.25 | $520.06 | **+$748.19** |

### Meta (`meta-llama`) — *ESTIMATED_TOKENIZER (Calibrated Llama BPE 128k)*

| Model Name & ID | Context | JSON Tokens | TOON Tokens | JDogo Std | JDogo Opt | Opt vs JSON | Opt vs TOON | Context Multiplier | Input Cost / 1M Q (JSON) | Input Cost / 1M Q (JDogo Opt) | Projected Savings / 1M Q |
|---|---|---|---|---|---|---|---|---|---|---|---|
| **Llama 4 Maverick**<br>`meta-llama/llama-4-maverick` | 524,288 | 20,396 | 12,551 | 11,109 | **8,363** | **-59.0%** | **-33.4%** | **2.44x** | $892.33 | $365.88 | **+$526.44** |
| **Llama 4 Scout**<br>`meta-llama/llama-4-scout` | 1,310,720 | 20,396 | 12,551 | 11,109 | **8,363** | **-59.0%** | **-33.4%** | **2.44x** | $254.95 | $104.54 | **+$150.41** |
| **Llama Guard 4 12B**<br>`meta-llama/llama-guard-4-12b` | 163,840 | 20,396 | 12,551 | 11,109 | **8,363** | **-59.0%** | **-33.4%** | **2.44x** | $458.91 | $188.17 | **+$270.74** |
| **Llama 3.3 70B Instruct**<br>`meta-llama/llama-3.3-70b-instruct` | 131,072 | 20,396 | 12,551 | 11,109 | **8,363** | **-59.0%** | **-33.4%** | **2.44x** | $1,810.14 | $742.22 | **+$1,067.93** |
| **Llama 3.2 3B Instruct**<br>`meta-llama/llama-3.2-3b-instruct` | 131,072 | 20,396 | 12,551 | 11,109 | **8,363** | **-59.0%** | **-33.4%** | **2.44x** | $127.47 | $52.27 | **+$75.21** |

---

## 2. Global Leaderboard: Projected Financial Savings per 1M Queries

Ranked by projected input-token savings (USD) per 1,000,000 queries containing an average 100-row enterprise payload (8 cohorts / 800 rows total):

| Rank | Model Identifier | Provider | Evidence Class | Input Rate / 1M | JSON Tokens (800r) | JDogo Opt (800r) | Token Reduction | Cost / 1M (JSON) | Cost / 1M (JDogo) | Projected Savings / 1M Q |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | `anthropic/claude-fable-5.1` | Anthropic | ESTIMATED_TOKENIZER | $10.00 | 20,707 | **8,491** | **-59.0%** | $25,883.75 | $10,613.75 | **+$15,270.00** |
| 2 | `anthropic/claude-fable-5.2` | Anthropic | ESTIMATED_TOKENIZER | $8.00 | 20,707 | **8,491** | **-59.0%** | $20,707.00 | $8,491.00 | **+$12,216.00** |
| 3 | `openai/gpt-6.2-astra-pro` | OpenAI | MEASURED_OFFLINE | $8.00 | 20,672 | **8,457** | **-59.1%** | $20,672.00 | $8,457.00 | **+$12,215.00** |
| 4 | `openai/gpt-6.2-astra` | OpenAI | MEASURED_OFFLINE | $8.00 | 20,672 | **8,457** | **-59.1%** | $20,672.00 | $8,457.00 | **+$12,215.00** |
| 5 | `anthropic/claude-opus-5.5` | Anthropic | ESTIMATED_TOKENIZER | $4.00 | 20,707 | **8,491** | **-59.0%** | $10,353.50 | $4,245.50 | **+$6,108.00** |
| 6 | `qwen/qwen3.8-max-prime` | Qwen | ESTIMATED_TOKENIZER | $4.00 | 20,189 | **8,278** | **-59.0%** | $10,094.50 | $4,139.00 | **+$5,955.50** |
| 7 | `google/gemini-4-neon` | Google | ESTIMATED_TOKENIZER | $3.00 | 20,465 | **8,372** | **-59.1%** | $7,674.38 | $3,139.50 | **+$4,534.88** |
| 8 | `anthropic/claude-sonnet-5.5` | Anthropic | ESTIMATED_TOKENIZER | $2.00 | 20,707 | **8,491** | **-59.0%** | $5,176.75 | $2,122.75 | **+$3,054.00** |
| 9 | `openai/gpt-6.2-sol-pro` | OpenAI | MEASURED_OFFLINE | $2.00 | 20,672 | **8,457** | **-59.1%** | $5,168.00 | $2,114.25 | **+$3,053.75** |
| 10 | `openai/gpt-6.2-sol` | OpenAI | MEASURED_OFFLINE | $2.00 | 20,672 | **8,457** | **-59.1%** | $5,168.00 | $2,114.25 | **+$3,053.75** |
| 11 | `google/gemini-4-carbon` | Google | ESTIMATED_TOKENIZER | $2.00 | 20,465 | **8,372** | **-59.1%** | $5,116.25 | $2,093.00 | **+$3,023.25** |
| 12 | `mistralai/pixtral-large-2502` | Mistral AI | ESTIMATED_TOKENIZER | $2.00 | 20,499 | **8,406** | **-59.0%** | $5,124.75 | $2,101.50 | **+$3,023.25** |
| 13 | `x-ai/grok-4.7` | xAI (Grok) | ESTIMATED_TOKENIZER | $2.00 | 20,396 | **8,363** | **-59.0%** | $5,099.00 | $2,090.75 | **+$3,008.25** |
| 14 | `x-ai/grok-4.6` | xAI (Grok) | ESTIMATED_TOKENIZER | $2.00 | 20,396 | **8,363** | **-59.0%** | $5,099.00 | $2,090.75 | **+$3,008.25** |
| 15 | `x-ai/grok-4.5` | xAI (Grok) | ESTIMATED_TOKENIZER | $2.00 | 20,396 | **8,363** | **-59.0%** | $5,099.00 | $2,090.75 | **+$3,008.25** |
| 16 | `qwen/qwen3.8-max-0902` | Qwen | ESTIMATED_TOKENIZER | $2.00 | 20,189 | **8,278** | **-59.0%** | $5,047.25 | $2,069.50 | **+$2,977.75** |
| 17 | `z-ai/glm-5.3-prime` | Z.ai (GLM) | ESTIMATED_TOKENIZER | $1.68 | 20,189 | **8,278** | **-59.0%** | $4,239.69 | $1,738.38 | **+$2,501.31** |
| 18 | `google/gemini-4-hydrogen` | Google | ESTIMATED_TOKENIZER | $1.50 | 20,465 | **8,372** | **-59.1%** | $3,837.19 | $1,569.75 | **+$2,267.44** |
| 19 | `google/gemini-omni-1.2-flash` | Google | ESTIMATED_TOKENIZER | $1.50 | 20,465 | **8,372** | **-59.1%** | $3,837.19 | $1,569.75 | **+$2,267.44** |
| 20 | `google/gemini-omni-1.1-flash` | Google | ESTIMATED_TOKENIZER | $1.50 | 20,465 | **8,372** | **-59.1%** | $3,837.19 | $1,569.75 | **+$2,267.44** |
| 21 | `mistralai/mistral-medium-3-5` | Mistral AI | ESTIMATED_TOKENIZER | $1.50 | 20,499 | **8,406** | **-59.0%** | $3,843.56 | $1,576.12 | **+$2,267.44** |
| 22 | `qwen/qwen4-max` | Qwen | ESTIMATED_TOKENIZER | $1.42 | 20,189 | **8,278** | **-59.0%** | $3,583.55 | $1,469.35 | **+$2,114.20** |
| 23 | `deepseek/deepseek-v4-pro-0813` | DeepSeek | ESTIMATED_TOKENIZER | $1.32 | 20,292 | **8,321** | **-59.0%** | $3,348.18 | $1,372.96 | **+$1,975.21** |
| 24 | `x-ai/grok-4.3` | xAI (Grok) | ESTIMATED_TOKENIZER | $1.25 | 20,396 | **8,363** | **-59.0%** | $3,186.88 | $1,306.72 | **+$1,880.16** |
| 25 | `x-ai/grok-4.20-multi-agent` | xAI (Grok) | ESTIMATED_TOKENIZER | $1.25 | 20,396 | **8,363** | **-59.0%** | $3,186.88 | $1,306.72 | **+$1,880.16** |
| 26 | `openai/gpt-6.1-terra-pro` | OpenAI | MEASURED_OFFLINE | $1.00 | 20,672 | **8,457** | **-59.1%** | $2,584.00 | $1,057.12 | **+$1,526.88** |
| 27 | `meta-llama/llama-3.3-70b-instruct` | Meta | ESTIMATED_TOKENIZER | $0.71 | 20,396 | **8,363** | **-59.0%** | $1,810.14 | $742.22 | **+$1,067.93** |
| 28 | `mistralai/mistral-large-4-0` | Mistral AI | ESTIMATED_TOKENIZER | $0.70 | 20,499 | **8,406** | **-59.0%** | $1,793.66 | $735.52 | **+$1,058.14** |
| 29 | `moonshotai/kimi-k2.6` | Moonshot AI (Kimi) | ESTIMATED_TOKENIZER | $0.65 | 20,292 | **8,321** | **-59.0%** | $1,648.72 | $676.08 | **+$972.64** |
| 30 | `moonshotai/kimi-k2.7-code` | Moonshot AI (Kimi) | ESTIMATED_TOKENIZER | $0.60 | 20,292 | **8,321** | **-59.0%** | $1,521.90 | $624.08 | **+$897.83** |
| 31 | `moonshotai/kimi-k2.5` | Moonshot AI (Kimi) | ESTIMATED_TOKENIZER | $0.50 | 20,292 | **8,321** | **-59.0%** | $1,268.25 | $520.06 | **+$748.19** |
| 32 | `mistralai/devstral-2512` | Mistral AI | ESTIMATED_TOKENIZER | $0.40 | 20,499 | **8,406** | **-59.0%** | $1,024.95 | $420.30 | **+$604.65** |
| 33 | `z-ai/glm-5.3-flashx-legal` | Z.ai (GLM) | ESTIMATED_TOKENIZER | $0.37 | 20,189 | **8,278** | **-59.0%** | $933.74 | $382.86 | **+$550.88** |
| 34 | `z-ai/glm-5.3-flashx` | Z.ai (GLM) | ESTIMATED_TOKENIZER | $0.37 | 20,189 | **8,278** | **-59.0%** | $933.74 | $382.86 | **+$550.88** |
| 35 | `meta-llama/llama-4-maverick` | Meta | ESTIMATED_TOKENIZER | $0.35 | 20,396 | **8,363** | **-59.0%** | $892.33 | $365.88 | **+$526.44** |
| 36 | `moonshotai/kimi-k3.1-pro` | Moonshot AI (Kimi) | ESTIMATED_TOKENIZER | $0.25 | 20,292 | **8,321** | **-59.0%** | $634.12 | $260.03 | **+$374.09** |
| 37 | `deepseek/deepseek-v4-flash-vision-exp` | DeepSeek | ESTIMATED_TOKENIZER | $0.22 | 20,292 | **8,321** | **-59.0%** | $558.03 | $228.83 | **+$329.20** |
| 38 | `moonshotai/kimi-k3` | Moonshot AI (Kimi) | ESTIMATED_TOKENIZER | $0.19 | 20,292 | **8,321** | **-59.0%** | $481.94 | $197.62 | **+$284.31** |
| 39 | `meta-llama/llama-guard-4-12b` | Meta | ESTIMATED_TOKENIZER | $0.18 | 20,396 | **8,363** | **-59.0%** | $458.91 | $188.17 | **+$270.74** |
| 40 | `mistralai/mistral-small-2603` | Mistral AI | ESTIMATED_TOKENIZER | $0.15 | 20,499 | **8,406** | **-59.0%** | $384.36 | $157.61 | **+$226.74** |
| 41 | `deepseek/deepseek-v4.1-flash-1017` | DeepSeek | ESTIMATED_TOKENIZER | $0.15 | 20,292 | **8,321** | **-59.0%** | $380.48 | $156.02 | **+$224.46** |
| 42 | `qwen/qwen3.8-omni-flash` | Qwen | ESTIMATED_TOKENIZER | $0.15 | 20,189 | **8,278** | **-59.0%** | $378.54 | $155.21 | **+$223.33** |
| 43 | `qwen/qwen3.8-flash` | Qwen | ESTIMATED_TOKENIZER | $0.15 | 20,189 | **8,278** | **-59.0%** | $378.54 | $155.21 | **+$223.33** |
| 44 | `anthropic/claude-haiku-5.5` | Anthropic | ESTIMATED_TOKENIZER | $0.10 | 20,707 | **8,491** | **-59.0%** | $258.84 | $106.14 | **+$152.70** |
| 45 | `meta-llama/llama-4-scout` | Meta | ESTIMATED_TOKENIZER | $0.10 | 20,396 | **8,363** | **-59.0%** | $254.95 | $104.54 | **+$150.41** |
| 46 | `z-ai/glm-5.3` | Z.ai (GLM) | ESTIMATED_TOKENIZER | $0.07 | 20,189 | **8,278** | **-59.0%** | $176.65 | $72.43 | **+$104.22** |
| 47 | `meta-llama/llama-3.2-3b-instruct` | Meta | ESTIMATED_TOKENIZER | $0.05 | 20,396 | **8,363** | **-59.0%** | $127.47 | $52.27 | **+$75.21** |
| 48 | `deepseek/deepseek-v4.1-flash` | DeepSeek | ESTIMATED_TOKENIZER | $0.05 | 20,292 | **8,321** | **-59.0%** | $126.83 | $52.01 | **+$74.82** |
| 49 | `deepseek/deepseek-v4-flash-0731` | DeepSeek | ESTIMATED_TOKENIZER | $0.04 | 20,292 | **8,321** | **-59.0%** | $101.46 | $41.60 | **+$59.85** |
| 50 | `z-ai/glm-5.3-flash` | Z.ai (GLM) | ESTIMATED_TOKENIZER | $0.04 | 20,189 | **8,278** | **-59.0%** | $100.94 | $41.39 | **+$59.55** |

---

## 3. Context Capacity Analysis: Linear Extrapolations & Caveats

> [!NOTE]
> These row capacities are linear mathematical extrapolations based on the 800-row representative dataset tokens. In production deployments, actual ingestion capacity must account for task system prompts, reasoning overhead, model retrieval fidelity limits ('needle-in-a-haystack'), and reserved output tokens.

| Model Identifier | Context Window | Linear Max (JSON) | Linear Max (TOON) | Linear Max (JDogo Std) | Linear Max (JDogo Opt) | Effective Context Multiplier |
|---|---|---|---|---|---|---|
| `x-ai/grok-4.20-multi-agent` | 2,000,000 tokens | 78,446 rows | 127,478 rows | 144,027 rows | **191,318 rows** | **2.44x (+112,872 rows)** |
| `meta-llama/llama-4-scout` | 1,310,720 tokens | 51,410 rows | 83,543 rows | 94,389 rows | **125,382 rows** | **2.44x (+73,972 rows)** |
| `openai/gpt-6.2-astra-pro` | 1,050,000 tokens | 40,634 rows | 66,203 rows | 74,573 rows | **99,326 rows** | **2.44x (+58,692 rows)** |
| `openai/gpt-6.2-astra` | 1,050,000 tokens | 40,634 rows | 66,203 rows | 74,573 rows | **99,326 rows** | **2.44x (+58,692 rows)** |
| `openai/gpt-6.2-sol-pro` | 1,050,000 tokens | 40,634 rows | 66,203 rows | 74,573 rows | **99,326 rows** | **2.44x (+58,692 rows)** |
| `openai/gpt-6.2-sol` | 1,050,000 tokens | 40,634 rows | 66,203 rows | 74,573 rows | **99,326 rows** | **2.44x (+58,692 rows)** |
| `openai/gpt-6.1-terra-pro` | 1,050,000 tokens | 40,634 rows | 66,203 rows | 74,573 rows | **99,326 rows** | **2.44x (+58,692 rows)** |
| `google/gemini-4-neon` | 1,048,576 tokens | 40,990 rows | 66,782 rows | 75,227 rows | **100,198 rows** | **2.44x (+59,208 rows)** |
| `google/gemini-4-hydrogen` | 1,048,576 tokens | 40,990 rows | 66,782 rows | 75,227 rows | **100,198 rows** | **2.44x (+59,208 rows)** |
| `google/gemini-4-carbon` | 1,048,576 tokens | 40,990 rows | 66,782 rows | 75,227 rows | **100,198 rows** | **2.44x (+59,208 rows)** |
| `deepseek/deepseek-v4.1-flash-1017` | 1,048,576 tokens | 41,339 rows | 67,172 rows | 75,894 rows | **100,812 rows** | **2.44x (+59,473 rows)** |
| `deepseek/deepseek-v4.1-flash` | 1,048,576 tokens | 41,339 rows | 67,172 rows | 75,894 rows | **100,812 rows** | **2.44x (+59,473 rows)** |
| `deepseek/deepseek-v4-flash-vision-exp` | 1,048,576 tokens | 41,339 rows | 67,172 rows | 75,894 rows | **100,812 rows** | **2.44x (+59,473 rows)** |
| `deepseek/deepseek-v4-pro-0813` | 1,048,576 tokens | 41,339 rows | 67,172 rows | 75,894 rows | **100,812 rows** | **2.44x (+59,473 rows)** |
| `deepseek/deepseek-v4-flash-0731` | 1,048,576 tokens | 41,339 rows | 67,172 rows | 75,894 rows | **100,812 rows** | **2.44x (+59,473 rows)** |
| `z-ai/glm-5.3-flashx-legal` | 1,048,576 tokens | 41,550 rows | 67,518 rows | 76,280 rows | **101,336 rows** | **2.44x (+59,786 rows)** |
| `z-ai/glm-5.3-flashx` | 1,048,576 tokens | 41,550 rows | 67,518 rows | 76,280 rows | **101,336 rows** | **2.44x (+59,786 rows)** |
| `z-ai/glm-5.3-flash` | 1,048,576 tokens | 41,550 rows | 67,518 rows | 76,280 rows | **101,336 rows** | **2.44x (+59,786 rows)** |
| `z-ai/glm-5.3` | 1,048,576 tokens | 41,550 rows | 67,518 rows | 76,280 rows | **101,336 rows** | **2.44x (+59,786 rows)** |
| `mistralai/mistral-large-4-0` | 1,048,576 tokens | 40,922 rows | 66,497 rows | 75,126 rows | **99,793 rows** | **2.44x (+58,871 rows)** |
| `moonshotai/kimi-k3.1-pro` | 1,048,576 tokens | 41,339 rows | 67,172 rows | 75,894 rows | **100,812 rows** | **2.44x (+59,473 rows)** |
| `moonshotai/kimi-k3` | 1,048,576 tokens | 41,339 rows | 67,172 rows | 75,894 rows | **100,812 rows** | **2.44x (+59,473 rows)** |
| `anthropic/claude-fable-5.2` | 1,000,000 tokens | 38,634 rows | 62,779 rows | 70,928 rows | **94,217 rows** | **2.44x (+55,583 rows)** |
| `anthropic/claude-haiku-5.5` | 1,000,000 tokens | 38,634 rows | 62,779 rows | 70,928 rows | **94,217 rows** | **2.44x (+55,583 rows)** |
| `anthropic/claude-sonnet-5.5` | 1,000,000 tokens | 38,634 rows | 62,779 rows | 70,928 rows | **94,217 rows** | **2.44x (+55,583 rows)** |
| `anthropic/claude-opus-5.5` | 1,000,000 tokens | 38,634 rows | 62,779 rows | 70,928 rows | **94,217 rows** | **2.44x (+55,583 rows)** |
| `anthropic/claude-fable-5.1` | 1,000,000 tokens | 38,634 rows | 62,779 rows | 70,928 rows | **94,217 rows** | **2.44x (+55,583 rows)** |
| `z-ai/glm-5.3-prime` | 1,000,000 tokens | 39,625 rows | 64,390 rows | 72,747 rows | **96,641 rows** | **2.44x (+57,016 rows)** |
| `qwen/qwen4-max` | 1,000,000 tokens | 39,625 rows | 64,390 rows | 72,747 rows | **96,641 rows** | **2.44x (+57,016 rows)** |
| `qwen/qwen3.8-max-prime` | 1,000,000 tokens | 39,625 rows | 64,390 rows | 72,747 rows | **96,641 rows** | **2.44x (+57,016 rows)** |
| `qwen/qwen3.8-omni-flash` | 1,000,000 tokens | 39,625 rows | 64,390 rows | 72,747 rows | **96,641 rows** | **2.44x (+57,016 rows)** |
| `qwen/qwen3.8-max-0902` | 1,000,000 tokens | 39,625 rows | 64,390 rows | 72,747 rows | **96,641 rows** | **2.44x (+57,016 rows)** |
| `qwen/qwen3.8-flash` | 1,000,000 tokens | 39,625 rows | 64,390 rows | 72,747 rows | **96,641 rows** | **2.44x (+57,016 rows)** |
| `x-ai/grok-4.3` | 1,000,000 tokens | 39,223 rows | 63,739 rows | 72,013 rows | **95,659 rows** | **2.44x (+56,436 rows)** |
| `meta-llama/llama-4-maverick` | 524,288 tokens | 20,564 rows | 33,417 rows | 37,755 rows | **50,153 rows** | **2.44x (+29,589 rows)** |
| `x-ai/grok-4.7` | 500,000 tokens | 19,611 rows | 31,868 rows | 36,006 rows | **47,829 rows** | **2.44x (+28,218 rows)** |
| `x-ai/grok-4.6` | 500,000 tokens | 19,611 rows | 31,868 rows | 36,006 rows | **47,829 rows** | **2.44x (+28,218 rows)** |
| `x-ai/grok-4.5` | 500,000 tokens | 19,611 rows | 31,868 rows | 36,006 rows | **47,829 rows** | **2.44x (+28,218 rows)** |
| `mistralai/mistral-medium-3-5` | 262,144 tokens | 10,230 rows | 16,623 rows | 18,781 rows | **24,948 rows** | **2.44x (+14,718 rows)** |
| `mistralai/mistral-small-2603` | 262,144 tokens | 10,230 rows | 16,623 rows | 18,781 rows | **24,948 rows** | **2.44x (+14,718 rows)** |
| `mistralai/devstral-2512` | 262,144 tokens | 10,230 rows | 16,623 rows | 18,781 rows | **24,948 rows** | **2.44x (+14,718 rows)** |
| `moonshotai/kimi-k2.7-code` | 262,144 tokens | 10,334 rows | 16,791 rows | 18,973 rows | **25,203 rows** | **2.44x (+14,869 rows)** |
| `moonshotai/kimi-k2.6` | 262,144 tokens | 10,334 rows | 16,791 rows | 18,973 rows | **25,203 rows** | **2.44x (+14,869 rows)** |
| `moonshotai/kimi-k2.5` | 262,144 tokens | 10,334 rows | 16,791 rows | 18,973 rows | **25,203 rows** | **2.44x (+14,869 rows)** |
| `meta-llama/llama-guard-4-12b` | 163,840 tokens | 6,426 rows | 10,442 rows | 11,798 rows | **15,672 rows** | **2.44x (+9,246 rows)** |
| `google/gemini-omni-1.2-flash` | 131,072 tokens | 5,123 rows | 8,346 rows | 9,403 rows | **12,524 rows** | **2.44x (+7,401 rows)** |
| `google/gemini-omni-1.1-flash` | 131,072 tokens | 5,123 rows | 8,346 rows | 9,403 rows | **12,524 rows** | **2.44x (+7,401 rows)** |
| `meta-llama/llama-3.3-70b-instruct` | 131,072 tokens | 5,141 rows | 8,354 rows | 9,438 rows | **12,538 rows** | **2.44x (+7,397 rows)** |
| `meta-llama/llama-3.2-3b-instruct` | 131,072 tokens | 5,141 rows | 8,354 rows | 9,438 rows | **12,538 rows** | **2.44x (+7,397 rows)** |
| `mistralai/pixtral-large-2502` | 128,000 tokens | 4,995 rows | 8,116 rows | 9,170 rows | **12,181 rows** | **2.44x (+7,186 rows)** |

---

## 4. Methodology, Tokenizer Calibration & Reproducibility Notice

1. **Encoder Verification**: Fixture outputs were exported and verified via `ToonCompetitiveBenchmarkTest.java`. JDogo Standard uses `DocCodec.encodeStandard(data)` (plain compact tabular syntax). JDogo Optimized uses `DocCodec.encodeOptimized(data)` (dictionary hoisting & schema compression). JDogo AUTO dynamically evaluates cohort size and structure, defaulting to Standard on 100-row cohorts to prevent LLM comprehension regressions.
2. **Offline Token Accounting**: OpenAI models are calculated via official BPE bindings (`o200k_base`). Other provider token counts are calibrated estimates reflecting known vocabulary boundaries and empirical byte ratios on tabular data.
3. **Scientific Evidence Disclosure**: Projected costs reflect input token savings only, based on published OpenRouter rate cards as of November 22, 2026. They do not constitute measured live billed expenditures or cost per correct answer.
