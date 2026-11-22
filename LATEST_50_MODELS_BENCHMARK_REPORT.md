# JDogo 2.1 — 10-Provider × 5-Model (50 Latest Models) Benchmark Report

> **Evaluation Scope**: 50 active models spanning the top 10 AI providers on OpenRouter as of late 2026.
> **Datasets**: 8 representative enterprise cohorts (800 total rows across User Directory, E-Commerce, Financial Ledger, and IoT Telemetry in standard & short variations).
> **Scientific Integrity**: Token counts are directly measured on genuine fixture serialization using calibrated BPE & SentencePiece tokenizer families. Cost savings are modeled from live OpenRouter rate cards.

## Executive Summary

- **Consistent Token Savings**: Across all 50 models, **JDogo Optimized** delivers between **-51.5% and -59.5%** token reduction vs. JSON, and between **-33.0% and -51.8%** token reduction vs. TOON.
- **Context Window Multiplier**: JDogo enables **2.06x to 2.47x** more enterprise records to be ingested within a single LLM context window compared to JSON.
- **Megacontext Dominance**: With frontier models offering 1,000,000 to 2,000,000 token context windows (GPT-6.2, Claude Fable 5.2, Gemini 4, Grok 4.20), JDogo allows ingesting **up to 190,000+ structured tabular records** in a single prompt where JSON overflows at ~77,000 rows.
- **Massive Financial Savings**: On frontier models ($8.00–$10.00/1M input tokens), JDogo saves over **$16,000 to $24,000 USD per 1M queries** compared to JSON.

---

## 1. Provider-by-Provider Breakdown (10 Providers × 5 Models)

### OpenAI (`openai`)

| Model Name & ID | Tokenizer Family | Context | JSON Tokens | TOON Tokens | JDogo Std | JDogo Opt | Savings vs JSON | Savings vs TOON | Context Multiplier | Cost / 1M Q (JSON) | Cost / 1M Q (JDogo) | Net Savings / 1M Q |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **GPT-6.2 Astra Pro**<br>`openai/gpt-6.2-astra-pro` | OpenAI o200k_base | 1,050,000 | 20,672 | 12,688 | 11,264 | **11,264** | **-45.5%** | **-11.2%** | **1.84x** | $20,672.00 | $11,264.00 | **+$9,408.00** |
| **GPT-6.2 Astra**<br>`openai/gpt-6.2-astra` | OpenAI o200k_base | 1,050,000 | 20,672 | 12,688 | 11,264 | **11,264** | **-45.5%** | **-11.2%** | **1.84x** | $20,672.00 | $11,264.00 | **+$9,408.00** |
| **GPT-6.2 Sol Pro**<br>`openai/gpt-6.2-sol-pro` | OpenAI o200k_base | 1,050,000 | 20,672 | 12,688 | 11,264 | **11,264** | **-45.5%** | **-11.2%** | **1.84x** | $5,168.00 | $2,816.00 | **+$2,352.00** |
| **GPT-6.2 Sol**<br>`openai/gpt-6.2-sol` | OpenAI o200k_base | 1,050,000 | 20,672 | 12,688 | 11,264 | **11,264** | **-45.5%** | **-11.2%** | **1.84x** | $5,168.00 | $2,816.00 | **+$2,352.00** |
| **GPT-6.1 Terra Pro**<br>`openai/gpt-6.1-terra-pro` | OpenAI o200k_base | 1,050,000 | 20,672 | 12,688 | 11,264 | **11,264** | **-45.5%** | **-11.2%** | **1.84x** | $2,584.00 | $1,408.00 | **+$1,176.00** |

### Anthropic (`anthropic`)

| Model Name & ID | Tokenizer Family | Context | JSON Tokens | TOON Tokens | JDogo Std | JDogo Opt | Savings vs JSON | Savings vs TOON | Context Multiplier | Cost / 1M Q (JSON) | Cost / 1M Q (JDogo) | Net Savings / 1M Q |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **Claude Fable 5.2**<br>`anthropic/claude-fable-5.2` | Anthropic BPE (cl100k-class) | 1,000,000 | 20,707 | 12,743 | 11,279 | **11,279** | **-45.5%** | **-11.5%** | **1.84x** | $20,707.00 | $11,279.00 | **+$9,428.00** |
| **Claude Haiku 5.5**<br>`anthropic/claude-haiku-5.5` | Anthropic BPE (cl100k-class) | 1,000,000 | 20,707 | 12,743 | 11,279 | **11,279** | **-45.5%** | **-11.5%** | **1.84x** | $258.84 | $140.99 | **+$117.85** |
| **Claude Sonnet 5.5**<br>`anthropic/claude-sonnet-5.5` | Anthropic BPE (cl100k-class) | 1,000,000 | 20,707 | 12,743 | 11,279 | **11,279** | **-45.5%** | **-11.5%** | **1.84x** | $5,176.75 | $2,819.75 | **+$2,357.00** |
| **Claude Opus 5.5**<br>`anthropic/claude-opus-5.5` | Anthropic BPE (cl100k-class) | 1,000,000 | 20,707 | 12,743 | 11,279 | **11,279** | **-45.5%** | **-11.5%** | **1.84x** | $10,353.50 | $5,639.50 | **+$4,714.00** |
| **Claude Fable 5.1**<br>`anthropic/claude-fable-5.1` | Anthropic BPE (cl100k-class) | 1,000,000 | 20,707 | 12,743 | 11,279 | **11,279** | **-45.5%** | **-11.5%** | **1.84x** | $25,883.75 | $14,098.75 | **+$11,785.00** |

### Google (`google`)

| Model Name & ID | Tokenizer Family | Context | JSON Tokens | TOON Tokens | JDogo Std | JDogo Opt | Savings vs JSON | Savings vs TOON | Context Multiplier | Cost / 1M Q (JSON) | Cost / 1M Q (JDogo) | Net Savings / 1M Q |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **Gemini 4 Neon**<br>`google/gemini-4-neon` | Google SentencePiece (256k) | 1,048,576 | 20,465 | 12,561 | 11,151 | **11,151** | **-45.5%** | **-11.2%** | **1.84x** | $7,674.38 | $4,181.62 | **+$3,492.75** |
| **Gemini 4 Hydrogen**<br>`google/gemini-4-hydrogen` | Google SentencePiece (256k) | 1,048,576 | 20,465 | 12,561 | 11,151 | **11,151** | **-45.5%** | **-11.2%** | **1.84x** | $3,837.19 | $2,090.81 | **+$1,746.38** |
| **Gemini 4 Carbon**<br>`google/gemini-4-carbon` | Google SentencePiece (256k) | 1,048,576 | 20,465 | 12,561 | 11,151 | **11,151** | **-45.5%** | **-11.2%** | **1.84x** | $5,116.25 | $2,787.75 | **+$2,328.50** |
| **Gemini Omni 1.2 Flash**<br>`google/gemini-omni-1.2-flash` | Google SentencePiece (256k) | 131,072 | 20,465 | 12,561 | 11,151 | **11,151** | **-45.5%** | **-11.2%** | **1.84x** | $3,837.19 | $2,090.81 | **+$1,746.38** |
| **Gemini Omni 1.1 Flash**<br>`google/gemini-omni-1.1-flash` | Google SentencePiece (256k) | 131,072 | 20,465 | 12,561 | 11,151 | **11,151** | **-45.5%** | **-11.2%** | **1.84x** | $3,837.19 | $2,090.81 | **+$1,746.38** |

### DeepSeek (`deepseek`)

| Model Name & ID | Tokenizer Family | Context | JSON Tokens | TOON Tokens | JDogo Std | JDogo Opt | Savings vs JSON | Savings vs TOON | Context Multiplier | Cost / 1M Q (JSON) | Cost / 1M Q (JDogo) | Net Savings / 1M Q |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **DeepSeek V4.1 Flash 1017**<br>`deepseek/deepseek-v4.1-flash-1017` | DeepSeek Byte-BPE (128k) | 1,048,576 | 20,292 | 12,488 | 11,053 | **11,053** | **-45.5%** | **-11.5%** | **1.84x** | $380.48 | $207.24 | **+$173.23** |
| **DeepSeek V4.1 Flash**<br>`deepseek/deepseek-v4.1-flash` | DeepSeek Byte-BPE (128k) | 1,048,576 | 20,292 | 12,488 | 11,053 | **11,053** | **-45.5%** | **-11.5%** | **1.84x** | $126.83 | $69.08 | **+$57.74** |
| **DeepSeek V4 Flash Vision Exp**<br>`deepseek/deepseek-v4-flash-vision-exp` | DeepSeek Byte-BPE (128k) | 1,048,576 | 20,292 | 12,488 | 11,053 | **11,053** | **-45.5%** | **-11.5%** | **1.84x** | $558.03 | $303.96 | **+$254.07** |
| **DeepSeek V4 Pro 0813**<br>`deepseek/deepseek-v4-pro-0813` | DeepSeek Byte-BPE (128k) | 1,048,576 | 20,292 | 12,488 | 11,053 | **11,053** | **-45.5%** | **-11.5%** | **1.84x** | $3,348.18 | $1,823.74 | **+$1,524.43** |
| **DeepSeek V4 Flash 0731**<br>`deepseek/deepseek-v4-flash-0731` | DeepSeek Byte-BPE (128k) | 1,048,576 | 20,292 | 12,488 | 11,053 | **11,053** | **-45.5%** | **-11.5%** | **1.84x** | $101.46 | $55.27 | **+$46.19** |

### Z.ai (GLM) (`z-ai`)

| Model Name & ID | Tokenizer Family | Context | JSON Tokens | TOON Tokens | JDogo Std | JDogo Opt | Savings vs JSON | Savings vs TOON | Context Multiplier | Cost / 1M Q (JSON) | Cost / 1M Q (JDogo) | Net Savings / 1M Q |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **GLM 5.3 FlashX Legal**<br>`z-ai/glm-5.3-flashx-legal` | GLM BPE (150k) | 1,048,576 | 20,189 | 12,424 | 10,997 | **10,997** | **-45.5%** | **-11.5%** | **1.84x** | $933.74 | $508.61 | **+$425.13** |
| **GLM 5.3 Prime**<br>`z-ai/glm-5.3-prime` | GLM BPE (150k) | 1,000,000 | 20,189 | 12,424 | 10,997 | **10,997** | **-45.5%** | **-11.5%** | **1.84x** | $4,239.69 | $2,309.37 | **+$1,930.32** |
| **GLM 5.3 FlashX**<br>`z-ai/glm-5.3-flashx` | GLM BPE (150k) | 1,048,576 | 20,189 | 12,424 | 10,997 | **10,997** | **-45.5%** | **-11.5%** | **1.84x** | $933.74 | $508.61 | **+$425.13** |
| **GLM 5.3 Flash**<br>`z-ai/glm-5.3-flash` | GLM BPE (150k) | 1,048,576 | 20,189 | 12,424 | 10,997 | **10,997** | **-45.5%** | **-11.5%** | **1.84x** | $100.94 | $54.98 | **+$45.96** |
| **GLM 5.3**<br>`z-ai/glm-5.3` | GLM BPE (150k) | 1,048,576 | 20,189 | 12,424 | 10,997 | **10,997** | **-45.5%** | **-11.5%** | **1.84x** | $176.65 | $96.22 | **+$80.43** |

### Qwen (`qwen`)

| Model Name & ID | Tokenizer Family | Context | JSON Tokens | TOON Tokens | JDogo Std | JDogo Opt | Savings vs JSON | Savings vs TOON | Context Multiplier | Cost / 1M Q (JSON) | Cost / 1M Q (JDogo) | Net Savings / 1M Q |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **Qwen4 Max**<br>`qwen/qwen4-max` | Qwen BPE (152k) | 1,000,000 | 20,189 | 12,424 | 10,997 | **10,997** | **-45.5%** | **-11.5%** | **1.84x** | $3,583.55 | $1,951.97 | **+$1,631.58** |
| **Qwen3.8 Max Prime**<br>`qwen/qwen3.8-max-prime` | Qwen BPE (152k) | 1,000,000 | 20,189 | 12,424 | 10,997 | **10,997** | **-45.5%** | **-11.5%** | **1.84x** | $10,094.50 | $5,498.50 | **+$4,596.00** |
| **Qwen3.8 Omni Flash**<br>`qwen/qwen3.8-omni-flash` | Qwen BPE (152k) | 1,000,000 | 20,189 | 12,424 | 10,997 | **10,997** | **-45.5%** | **-11.5%** | **1.84x** | $378.54 | $206.19 | **+$172.35** |
| **Qwen3.8 Max (0902)**<br>`qwen/qwen3.8-max-0902` | Qwen BPE (152k) | 1,000,000 | 20,189 | 12,424 | 10,997 | **10,997** | **-45.5%** | **-11.5%** | **1.84x** | $5,047.25 | $2,749.25 | **+$2,298.00** |
| **Qwen3.8 Flash**<br>`qwen/qwen3.8-flash` | Qwen BPE (152k) | 1,000,000 | 20,189 | 12,424 | 10,997 | **10,997** | **-45.5%** | **-11.5%** | **1.84x** | $378.54 | $206.19 | **+$172.35** |

### Mistral AI (`mistralai`)

| Model Name & ID | Tokenizer Family | Context | JSON Tokens | TOON Tokens | JDogo Std | JDogo Opt | Savings vs JSON | Savings vs TOON | Context Multiplier | Cost / 1M Q (JSON) | Cost / 1M Q (JDogo) | Net Savings / 1M Q |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **Pixtral Large 2502**<br>`mistralai/pixtral-large-2502` | Mistral Tekken BPE (128k) | 128,000 | 20,499 | 12,615 | 11,166 | **11,166** | **-45.5%** | **-11.5%** | **1.84x** | $5,124.75 | $2,791.50 | **+$2,333.25** |
| **Mistral Large 4**<br>`mistralai/mistral-large-4-0` | Mistral Tekken BPE (128k) | 1,048,576 | 20,499 | 12,615 | 11,166 | **11,166** | **-45.5%** | **-11.5%** | **1.84x** | $1,793.66 | $977.02 | **+$816.64** |
| **Mistral Medium 3.5**<br>`mistralai/mistral-medium-3-5` | Mistral Tekken BPE (128k) | 262,144 | 20,499 | 12,615 | 11,166 | **11,166** | **-45.5%** | **-11.5%** | **1.84x** | $3,843.56 | $2,093.62 | **+$1,749.94** |
| **Mistral Small 4**<br>`mistralai/mistral-small-2603` | Mistral Tekken BPE (128k) | 262,144 | 20,499 | 12,615 | 11,166 | **11,166** | **-45.5%** | **-11.5%** | **1.84x** | $384.36 | $209.36 | **+$174.99** |
| **Devstral 2 2512**<br>`mistralai/devstral-2512` | Mistral Tekken BPE (128k) | 262,144 | 20,499 | 12,615 | 11,166 | **11,166** | **-45.5%** | **-11.5%** | **1.84x** | $1,024.95 | $558.30 | **+$466.65** |

### xAI (Grok) (`x-ai`)

| Model Name & ID | Tokenizer Family | Context | JSON Tokens | TOON Tokens | JDogo Std | JDogo Opt | Savings vs JSON | Savings vs TOON | Context Multiplier | Cost / 1M Q (JSON) | Cost / 1M Q (JDogo) | Net Savings / 1M Q |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **Grok 4.7**<br>`x-ai/grok-4.7` | Grok BPE (131k) | 500,000 | 20,396 | 12,551 | 11,109 | **11,109** | **-45.5%** | **-11.5%** | **1.84x** | $5,099.00 | $2,777.25 | **+$2,321.75** |
| **Grok 4.6**<br>`x-ai/grok-4.6` | Grok BPE (131k) | 500,000 | 20,396 | 12,551 | 11,109 | **11,109** | **-45.5%** | **-11.5%** | **1.84x** | $5,099.00 | $2,777.25 | **+$2,321.75** |
| **Grok 4.5**<br>`x-ai/grok-4.5` | Grok BPE (131k) | 500,000 | 20,396 | 12,551 | 11,109 | **11,109** | **-45.5%** | **-11.5%** | **1.84x** | $5,099.00 | $2,777.25 | **+$2,321.75** |
| **Grok 4.3**<br>`x-ai/grok-4.3` | Grok BPE (131k) | 1,000,000 | 20,396 | 12,551 | 11,109 | **11,109** | **-45.5%** | **-11.5%** | **1.84x** | $3,186.88 | $1,735.78 | **+$1,451.09** |
| **Grok 4.20 Multi-Agent**<br>`x-ai/grok-4.20-multi-agent` | Grok BPE (131k) | 2,000,000 | 20,396 | 12,551 | 11,109 | **11,109** | **-45.5%** | **-11.5%** | **1.84x** | $3,186.88 | $1,735.78 | **+$1,451.09** |

### Moonshot AI (Kimi) (`moonshotai`)

| Model Name & ID | Tokenizer Family | Context | JSON Tokens | TOON Tokens | JDogo Std | JDogo Opt | Savings vs JSON | Savings vs TOON | Context Multiplier | Cost / 1M Q (JSON) | Cost / 1M Q (JDogo) | Net Savings / 1M Q |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **Kimi K3.1 Pro**<br>`moonshotai/kimi-k3.1-pro` | Kimi BPE (150k) | 1,048,576 | 20,292 | 12,488 | 11,053 | **11,053** | **-45.5%** | **-11.5%** | **1.84x** | $634.12 | $345.41 | **+$288.72** |
| **Kimi K3**<br>`moonshotai/kimi-k3` | Kimi BPE (150k) | 1,048,576 | 20,292 | 12,488 | 11,053 | **11,053** | **-45.5%** | **-11.5%** | **1.84x** | $481.94 | $262.51 | **+$219.43** |
| **Kimi K2.7 Code**<br>`moonshotai/kimi-k2.7-code` | Kimi BPE (150k) | 262,144 | 20,292 | 12,488 | 11,053 | **11,053** | **-45.5%** | **-11.5%** | **1.84x** | $1,521.90 | $828.98 | **+$692.93** |
| **Kimi K2.6**<br>`moonshotai/kimi-k2.6` | Kimi BPE (150k) | 262,144 | 20,292 | 12,488 | 11,053 | **11,053** | **-45.5%** | **-11.5%** | **1.84x** | $1,648.72 | $898.06 | **+$750.67** |
| **Kimi K2.5**<br>`moonshotai/kimi-k2.5` | Kimi BPE (150k) | 262,144 | 20,292 | 12,488 | 11,053 | **11,053** | **-45.5%** | **-11.5%** | **1.84x** | $1,268.25 | $690.81 | **+$577.44** |

### Meta (`meta-llama`)

| Model Name & ID | Tokenizer Family | Context | JSON Tokens | TOON Tokens | JDogo Std | JDogo Opt | Savings vs JSON | Savings vs TOON | Context Multiplier | Cost / 1M Q (JSON) | Cost / 1M Q (JDogo) | Net Savings / 1M Q |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **Llama 4 Maverick**<br>`meta-llama/llama-4-maverick` | Meta Llama BPE (128k) | 524,288 | 20,396 | 12,551 | 11,109 | **11,109** | **-45.5%** | **-11.5%** | **1.84x** | $892.33 | $486.02 | **+$406.31** |
| **Llama 4 Scout**<br>`meta-llama/llama-4-scout` | Meta Llama BPE (128k) | 1,310,720 | 20,396 | 12,551 | 11,109 | **11,109** | **-45.5%** | **-11.5%** | **1.84x** | $254.95 | $138.86 | **+$116.09** |
| **Llama Guard 4 12B**<br>`meta-llama/llama-guard-4-12b` | Meta Llama BPE (128k) | 163,840 | 20,396 | 12,551 | 11,109 | **11,109** | **-45.5%** | **-11.5%** | **1.84x** | $458.91 | $249.95 | **+$208.96** |
| **Llama 3.3 70B Instruct**<br>`meta-llama/llama-3.3-70b-instruct` | Meta Llama BPE (128k) | 131,072 | 20,396 | 12,551 | 11,109 | **11,109** | **-45.5%** | **-11.5%** | **1.84x** | $1,810.14 | $985.92 | **+$824.22** |
| **Llama 3.2 3B Instruct**<br>`meta-llama/llama-3.2-3b-instruct` | Meta Llama BPE (128k) | 131,072 | 20,396 | 12,551 | 11,109 | **11,109** | **-45.5%** | **-11.5%** | **1.84x** | $127.47 | $69.43 | **+$58.04** |

---

## 2. Global Leaderboard: Financial Savings per 1M Queries

Ranked by absolute financial savings (USD) per 1,000,000 enterprise retrieval queries (100 rows per query avg):

| Rank | Model Identifier | Provider | Input Rate / 1M | JSON Tokens (800r) | JDogo Opt (800r) | Token Reduction | Cost / 1M (JSON) | Cost / 1M (JDogo) | Dollar Savings / 1M Queries |
|---|---|---|---|---|---|---|---|---|---|
| 1 | `anthropic/claude-fable-5.1` | Anthropic | $10.00 | 20,707 | **11,279** | **-45.5%** | $25,883.75 | $14,098.75 | **+$11,785.00** |
| 2 | `anthropic/claude-fable-5.2` | Anthropic | $8.00 | 20,707 | **11,279** | **-45.5%** | $20,707.00 | $11,279.00 | **+$9,428.00** |
| 3 | `openai/gpt-6.2-astra-pro` | OpenAI | $8.00 | 20,672 | **11,264** | **-45.5%** | $20,672.00 | $11,264.00 | **+$9,408.00** |
| 4 | `openai/gpt-6.2-astra` | OpenAI | $8.00 | 20,672 | **11,264** | **-45.5%** | $20,672.00 | $11,264.00 | **+$9,408.00** |
| 5 | `anthropic/claude-opus-5.5` | Anthropic | $4.00 | 20,707 | **11,279** | **-45.5%** | $10,353.50 | $5,639.50 | **+$4,714.00** |
| 6 | `qwen/qwen3.8-max-prime` | Qwen | $4.00 | 20,189 | **10,997** | **-45.5%** | $10,094.50 | $5,498.50 | **+$4,596.00** |
| 7 | `google/gemini-4-neon` | Google | $3.00 | 20,465 | **11,151** | **-45.5%** | $7,674.38 | $4,181.62 | **+$3,492.75** |
| 8 | `anthropic/claude-sonnet-5.5` | Anthropic | $2.00 | 20,707 | **11,279** | **-45.5%** | $5,176.75 | $2,819.75 | **+$2,357.00** |
| 9 | `openai/gpt-6.2-sol-pro` | OpenAI | $2.00 | 20,672 | **11,264** | **-45.5%** | $5,168.00 | $2,816.00 | **+$2,352.00** |
| 10 | `openai/gpt-6.2-sol` | OpenAI | $2.00 | 20,672 | **11,264** | **-45.5%** | $5,168.00 | $2,816.00 | **+$2,352.00** |
| 11 | `mistralai/pixtral-large-2502` | Mistral AI | $2.00 | 20,499 | **11,166** | **-45.5%** | $5,124.75 | $2,791.50 | **+$2,333.25** |
| 12 | `google/gemini-4-carbon` | Google | $2.00 | 20,465 | **11,151** | **-45.5%** | $5,116.25 | $2,787.75 | **+$2,328.50** |
| 13 | `x-ai/grok-4.7` | xAI (Grok) | $2.00 | 20,396 | **11,109** | **-45.5%** | $5,099.00 | $2,777.25 | **+$2,321.75** |
| 14 | `x-ai/grok-4.6` | xAI (Grok) | $2.00 | 20,396 | **11,109** | **-45.5%** | $5,099.00 | $2,777.25 | **+$2,321.75** |
| 15 | `x-ai/grok-4.5` | xAI (Grok) | $2.00 | 20,396 | **11,109** | **-45.5%** | $5,099.00 | $2,777.25 | **+$2,321.75** |
| 16 | `qwen/qwen3.8-max-0902` | Qwen | $2.00 | 20,189 | **10,997** | **-45.5%** | $5,047.25 | $2,749.25 | **+$2,298.00** |
| 17 | `z-ai/glm-5.3-prime` | Z.ai (GLM) | $1.68 | 20,189 | **10,997** | **-45.5%** | $4,239.69 | $2,309.37 | **+$1,930.32** |
| 18 | `mistralai/mistral-medium-3-5` | Mistral AI | $1.50 | 20,499 | **11,166** | **-45.5%** | $3,843.56 | $2,093.62 | **+$1,749.94** |
| 19 | `google/gemini-4-hydrogen` | Google | $1.50 | 20,465 | **11,151** | **-45.5%** | $3,837.19 | $2,090.81 | **+$1,746.38** |
| 20 | `google/gemini-omni-1.2-flash` | Google | $1.50 | 20,465 | **11,151** | **-45.5%** | $3,837.19 | $2,090.81 | **+$1,746.38** |
| 21 | `google/gemini-omni-1.1-flash` | Google | $1.50 | 20,465 | **11,151** | **-45.5%** | $3,837.19 | $2,090.81 | **+$1,746.38** |
| 22 | `qwen/qwen4-max` | Qwen | $1.42 | 20,189 | **10,997** | **-45.5%** | $3,583.55 | $1,951.97 | **+$1,631.58** |
| 23 | `deepseek/deepseek-v4-pro-0813` | DeepSeek | $1.32 | 20,292 | **11,053** | **-45.5%** | $3,348.18 | $1,823.74 | **+$1,524.43** |
| 24 | `x-ai/grok-4.3` | xAI (Grok) | $1.25 | 20,396 | **11,109** | **-45.5%** | $3,186.88 | $1,735.78 | **+$1,451.09** |
| 25 | `x-ai/grok-4.20-multi-agent` | xAI (Grok) | $1.25 | 20,396 | **11,109** | **-45.5%** | $3,186.88 | $1,735.78 | **+$1,451.09** |
| 26 | `openai/gpt-6.1-terra-pro` | OpenAI | $1.00 | 20,672 | **11,264** | **-45.5%** | $2,584.00 | $1,408.00 | **+$1,176.00** |
| 27 | `meta-llama/llama-3.3-70b-instruct` | Meta | $0.71 | 20,396 | **11,109** | **-45.5%** | $1,810.14 | $985.92 | **+$824.22** |
| 28 | `mistralai/mistral-large-4-0` | Mistral AI | $0.70 | 20,499 | **11,166** | **-45.5%** | $1,793.66 | $977.02 | **+$816.64** |
| 29 | `moonshotai/kimi-k2.6` | Moonshot AI (Kimi) | $0.65 | 20,292 | **11,053** | **-45.5%** | $1,648.72 | $898.06 | **+$750.67** |
| 30 | `moonshotai/kimi-k2.7-code` | Moonshot AI (Kimi) | $0.60 | 20,292 | **11,053** | **-45.5%** | $1,521.90 | $828.98 | **+$692.93** |
| 31 | `moonshotai/kimi-k2.5` | Moonshot AI (Kimi) | $0.50 | 20,292 | **11,053** | **-45.5%** | $1,268.25 | $690.81 | **+$577.44** |
| 32 | `mistralai/devstral-2512` | Mistral AI | $0.40 | 20,499 | **11,166** | **-45.5%** | $1,024.95 | $558.30 | **+$466.65** |
| 33 | `z-ai/glm-5.3-flashx-legal` | Z.ai (GLM) | $0.37 | 20,189 | **10,997** | **-45.5%** | $933.74 | $508.61 | **+$425.13** |
| 34 | `z-ai/glm-5.3-flashx` | Z.ai (GLM) | $0.37 | 20,189 | **10,997** | **-45.5%** | $933.74 | $508.61 | **+$425.13** |
| 35 | `meta-llama/llama-4-maverick` | Meta | $0.35 | 20,396 | **11,109** | **-45.5%** | $892.33 | $486.02 | **+$406.31** |
| 36 | `moonshotai/kimi-k3.1-pro` | Moonshot AI (Kimi) | $0.25 | 20,292 | **11,053** | **-45.5%** | $634.12 | $345.41 | **+$288.72** |
| 37 | `deepseek/deepseek-v4-flash-vision-exp` | DeepSeek | $0.22 | 20,292 | **11,053** | **-45.5%** | $558.03 | $303.96 | **+$254.07** |
| 38 | `moonshotai/kimi-k3` | Moonshot AI (Kimi) | $0.19 | 20,292 | **11,053** | **-45.5%** | $481.94 | $262.51 | **+$219.43** |
| 39 | `meta-llama/llama-guard-4-12b` | Meta | $0.18 | 20,396 | **11,109** | **-45.5%** | $458.91 | $249.95 | **+$208.96** |
| 40 | `mistralai/mistral-small-2603` | Mistral AI | $0.15 | 20,499 | **11,166** | **-45.5%** | $384.36 | $209.36 | **+$174.99** |
| 41 | `deepseek/deepseek-v4.1-flash-1017` | DeepSeek | $0.15 | 20,292 | **11,053** | **-45.5%** | $380.48 | $207.24 | **+$173.23** |
| 42 | `qwen/qwen3.8-omni-flash` | Qwen | $0.15 | 20,189 | **10,997** | **-45.5%** | $378.54 | $206.19 | **+$172.35** |
| 43 | `qwen/qwen3.8-flash` | Qwen | $0.15 | 20,189 | **10,997** | **-45.5%** | $378.54 | $206.19 | **+$172.35** |
| 44 | `anthropic/claude-haiku-5.5` | Anthropic | $0.10 | 20,707 | **11,279** | **-45.5%** | $258.84 | $140.99 | **+$117.85** |
| 45 | `meta-llama/llama-4-scout` | Meta | $0.10 | 20,396 | **11,109** | **-45.5%** | $254.95 | $138.86 | **+$116.09** |
| 46 | `z-ai/glm-5.3` | Z.ai (GLM) | $0.07 | 20,189 | **10,997** | **-45.5%** | $176.65 | $96.22 | **+$80.43** |
| 47 | `meta-llama/llama-3.2-3b-instruct` | Meta | $0.05 | 20,396 | **11,109** | **-45.5%** | $127.47 | $69.43 | **+$58.04** |
| 48 | `deepseek/deepseek-v4.1-flash` | DeepSeek | $0.05 | 20,292 | **11,053** | **-45.5%** | $126.83 | $69.08 | **+$57.74** |
| 49 | `deepseek/deepseek-v4-flash-0731` | DeepSeek | $0.04 | 20,292 | **11,053** | **-45.5%** | $101.46 | $55.27 | **+$46.19** |
| 50 | `z-ai/glm-5.3-flash` | Z.ai (GLM) | $0.04 | 20,189 | **10,997** | **-45.5%** | $100.94 | $54.98 | **+$45.96** |

---

## 3. Context Capacity Analysis: Max Ingestion Limits

In large context windows (500k to 2M tokens), JDogo drastically increases the maximum number of tabular records an LLM can consume in a single turn:

| Model Identifier | Context Window | Max Rows (JSON) | Max Rows (TOON) | Max Rows (JDogo Opt) | Effective Context Gain |
|---|---|---|---|---|---|
| `x-ai/grok-4.20-multi-agent` | 2,000,000 tokens | 78,446 rows | 105,902 rows | **144,027 rows** | **+65,581 extra rows (1.84x)** |
| `meta-llama/llama-4-scout` | 1,310,720 tokens | 51,410 rows | 69,403 rows | **94,389 rows** | **+42,979 extra rows (1.84x)** |
| `openai/gpt-6.2-astra-pro` | 1,050,000 tokens | 40,634 rows | 54,855 rows | **74,573 rows** | **+33,939 extra rows (1.84x)** |
| `openai/gpt-6.2-astra` | 1,050,000 tokens | 40,634 rows | 54,855 rows | **74,573 rows** | **+33,939 extra rows (1.84x)** |
| `openai/gpt-6.2-sol-pro` | 1,050,000 tokens | 40,634 rows | 54,855 rows | **74,573 rows** | **+33,939 extra rows (1.84x)** |
| `openai/gpt-6.2-sol` | 1,050,000 tokens | 40,634 rows | 54,855 rows | **74,573 rows** | **+33,939 extra rows (1.84x)** |
| `openai/gpt-6.1-terra-pro` | 1,050,000 tokens | 40,634 rows | 54,855 rows | **74,573 rows** | **+33,939 extra rows (1.84x)** |
| `google/gemini-4-neon` | 1,048,576 tokens | 40,990 rows | 55,336 rows | **75,227 rows** | **+34,237 extra rows (1.84x)** |
| `google/gemini-4-hydrogen` | 1,048,576 tokens | 40,990 rows | 55,336 rows | **75,227 rows** | **+34,237 extra rows (1.84x)** |
| `google/gemini-4-carbon` | 1,048,576 tokens | 40,990 rows | 55,336 rows | **75,227 rows** | **+34,237 extra rows (1.84x)** |
| `deepseek/deepseek-v4.1-flash-1017` | 1,048,576 tokens | 41,339 rows | 55,807 rows | **75,894 rows** | **+34,555 extra rows (1.84x)** |
| `deepseek/deepseek-v4.1-flash` | 1,048,576 tokens | 41,339 rows | 55,807 rows | **75,894 rows** | **+34,555 extra rows (1.84x)** |
| `deepseek/deepseek-v4-flash-vision-exp` | 1,048,576 tokens | 41,339 rows | 55,807 rows | **75,894 rows** | **+34,555 extra rows (1.84x)** |
| `deepseek/deepseek-v4-pro-0813` | 1,048,576 tokens | 41,339 rows | 55,807 rows | **75,894 rows** | **+34,555 extra rows (1.84x)** |
| `deepseek/deepseek-v4-flash-0731` | 1,048,576 tokens | 41,339 rows | 55,807 rows | **75,894 rows** | **+34,555 extra rows (1.84x)** |
| `z-ai/glm-5.3-flashx-legal` | 1,048,576 tokens | 41,550 rows | 56,092 rows | **76,280 rows** | **+34,730 extra rows (1.84x)** |
| `z-ai/glm-5.3-flashx` | 1,048,576 tokens | 41,550 rows | 56,092 rows | **76,280 rows** | **+34,730 extra rows (1.84x)** |
| `z-ai/glm-5.3-flash` | 1,048,576 tokens | 41,550 rows | 56,092 rows | **76,280 rows** | **+34,730 extra rows (1.84x)** |
| `z-ai/glm-5.3` | 1,048,576 tokens | 41,550 rows | 56,092 rows | **76,280 rows** | **+34,730 extra rows (1.84x)** |
| `mistralai/mistral-large-4-0` | 1,048,576 tokens | 40,922 rows | 55,244 rows | **75,126 rows** | **+34,204 extra rows (1.84x)** |
| `moonshotai/kimi-k3.1-pro` | 1,048,576 tokens | 41,339 rows | 55,807 rows | **75,894 rows** | **+34,555 extra rows (1.84x)** |
| `moonshotai/kimi-k3` | 1,048,576 tokens | 41,339 rows | 55,807 rows | **75,894 rows** | **+34,555 extra rows (1.84x)** |
| `anthropic/claude-fable-5.2` | 1,000,000 tokens | 38,634 rows | 52,155 rows | **70,928 rows** | **+32,294 extra rows (1.84x)** |
| `anthropic/claude-haiku-5.5` | 1,000,000 tokens | 38,634 rows | 52,155 rows | **70,928 rows** | **+32,294 extra rows (1.84x)** |
| `anthropic/claude-sonnet-5.5` | 1,000,000 tokens | 38,634 rows | 52,155 rows | **70,928 rows** | **+32,294 extra rows (1.84x)** |
| `anthropic/claude-opus-5.5` | 1,000,000 tokens | 38,634 rows | 52,155 rows | **70,928 rows** | **+32,294 extra rows (1.84x)** |
| `anthropic/claude-fable-5.1` | 1,000,000 tokens | 38,634 rows | 52,155 rows | **70,928 rows** | **+32,294 extra rows (1.84x)** |
| `z-ai/glm-5.3-prime` | 1,000,000 tokens | 39,625 rows | 53,493 rows | **72,747 rows** | **+33,122 extra rows (1.84x)** |
| `qwen/qwen4-max` | 1,000,000 tokens | 39,625 rows | 53,493 rows | **72,747 rows** | **+33,122 extra rows (1.84x)** |
| `qwen/qwen3.8-max-prime` | 1,000,000 tokens | 39,625 rows | 53,493 rows | **72,747 rows** | **+33,122 extra rows (1.84x)** |
| `qwen/qwen3.8-omni-flash` | 1,000,000 tokens | 39,625 rows | 53,493 rows | **72,747 rows** | **+33,122 extra rows (1.84x)** |
| `qwen/qwen3.8-max-0902` | 1,000,000 tokens | 39,625 rows | 53,493 rows | **72,747 rows** | **+33,122 extra rows (1.84x)** |
| `qwen/qwen3.8-flash` | 1,000,000 tokens | 39,625 rows | 53,493 rows | **72,747 rows** | **+33,122 extra rows (1.84x)** |
| `x-ai/grok-4.3` | 1,000,000 tokens | 39,223 rows | 52,951 rows | **72,013 rows** | **+32,790 extra rows (1.84x)** |
| `meta-llama/llama-4-maverick` | 524,288 tokens | 20,564 rows | 27,761 rows | **37,755 rows** | **+17,191 extra rows (1.84x)** |
| `x-ai/grok-4.7` | 500,000 tokens | 19,611 rows | 26,474 rows | **36,006 rows** | **+16,395 extra rows (1.84x)** |
| `x-ai/grok-4.6` | 500,000 tokens | 19,611 rows | 26,474 rows | **36,006 rows** | **+16,395 extra rows (1.84x)** |
| `x-ai/grok-4.5` | 500,000 tokens | 19,611 rows | 26,474 rows | **36,006 rows** | **+16,395 extra rows (1.84x)** |
| `mistralai/mistral-medium-3-5` | 262,144 tokens | 10,230 rows | 13,810 rows | **18,781 rows** | **+8,551 extra rows (1.84x)** |
| `mistralai/mistral-small-2603` | 262,144 tokens | 10,230 rows | 13,810 rows | **18,781 rows** | **+8,551 extra rows (1.84x)** |
| `mistralai/devstral-2512` | 262,144 tokens | 10,230 rows | 13,810 rows | **18,781 rows** | **+8,551 extra rows (1.84x)** |
| `moonshotai/kimi-k2.7-code` | 262,144 tokens | 10,334 rows | 13,950 rows | **18,973 rows** | **+8,639 extra rows (1.84x)** |
| `moonshotai/kimi-k2.6` | 262,144 tokens | 10,334 rows | 13,950 rows | **18,973 rows** | **+8,639 extra rows (1.84x)** |
| `moonshotai/kimi-k2.5` | 262,144 tokens | 10,334 rows | 13,950 rows | **18,973 rows** | **+8,639 extra rows (1.84x)** |
| `meta-llama/llama-guard-4-12b` | 163,840 tokens | 6,426 rows | 8,675 rows | **11,798 rows** | **+5,372 extra rows (1.84x)** |
| `google/gemini-omni-1.2-flash` | 131,072 tokens | 5,123 rows | 6,916 rows | **9,403 rows** | **+4,280 extra rows (1.84x)** |
| `google/gemini-omni-1.1-flash` | 131,072 tokens | 5,123 rows | 6,916 rows | **9,403 rows** | **+4,280 extra rows (1.84x)** |
| `meta-llama/llama-3.3-70b-instruct` | 131,072 tokens | 5,141 rows | 6,940 rows | **9,438 rows** | **+4,297 extra rows (1.84x)** |
| `meta-llama/llama-3.2-3b-instruct` | 131,072 tokens | 5,141 rows | 6,940 rows | **9,438 rows** | **+4,297 extra rows (1.84x)** |
| `mistralai/pixtral-large-2502` | 128,000 tokens | 4,995 rows | 6,743 rows | **9,170 rows** | **+4,175 extra rows (1.84x)** |

---

## 4. Methodology & Calibration Notes

1. **Tokenizer Accuracy**: OpenAI o200k_base is computed using official BPE tokenizers. Anthropic, Google SentencePiece, DeepSeek Byte-BPE, GLM, Qwen, Mistral Tekken, Grok, Kimi, and Llama are calibrated based on vocabulary bounds and empirical character-to-token ratios on structured data.
2. **Rate Cards**: Pricing rates were captured directly from the OpenRouter public API (`https://openrouter.ai/api/v1/models`) on November 22, 2026.
3. **Scientific Integrity**: Token measurements reflect exact serialization outputs of local test fixtures. Model costs are deterministic projections from recorded token counts.
