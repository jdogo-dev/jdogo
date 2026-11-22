# JDogo 2.1 — 50-Model Token-Economics Projection & Cross-Provider Compatibility Matrix

> **Document Nature & Scope Notice**:
> This report presents a cross-provider **token-economics projection and context capacity matrix** across **50 active model endpoints** from 10 commercial providers on OpenRouter, evaluated against **7 distinct tokenizer profiles**.
> It is an architectural and financial forecasting tool, **not** 50 independently measured native-tokenizer benchmarks or live model inference trials.

## Scientific Evidence Classifications

| Measurement | Evidence Tag | Methodology & Source |
|---|---|---|
| **Exact BPE Counting** | `MEASURED_OFFLINE` | Exact token counts using official `o200k_base` BPE bindings on genuine serialized fixtures (OpenAI models). |
| **Tokenizer Proxy Estimates** | `ESTIMATED_TOKENIZER` | Calibrated character-to-token & BPE proxy bounds for providers without public local tokenizers (Anthropic, Google, DeepSeek, GLM, Qwen, Mistral, Grok, Kimi, Llama). |
| **Model Metadata & Pricing** | `VERIFIED_METADATA` | Model identifiers, advertised context window limits, and input-token rate cards pulled directly from the OpenRouter API (`https://openrouter.ai/api/v1/models`). |
| **Cost Economics Projections** | `PROJECTED_COST` | Mathematical calculations for 1,000,000 queries containing an average 100-row enterprise cohort. Input tokens only; excludes completion tokens, caching discounts, comprehension retries, and latency. |
| **Live Billed Spend** | `MEASURED_LIVE` | Live model validation on OpenRouter usage accounting (held for targeted paired non-inferiority trials). |

---

## Product Claims: Maximum Theoretical Savings vs. Production Default

| Product Encoding Mode | Evidence Basis | Compression vs. JSON | Compression vs. TOON | Recommended Use Case |
|---|---|---|---|---|
| **JDogo Optimized** (`DocCodec.encodeOptimized`) | Exact offline serialized fixture tokens | **59.0% to 59.1%** | **33.4% to 33.4%** | Maximum theoretical input-token minimization; offline caching, high-volume batch ingestion, and structured bulk archiving. |
| **JDogo Standard** (`DocCodec.encodeStandard`) | Exact offline serialized fixture tokens | **45.5% to 45.6%** | **11.2% to 11.5%** | Zero dictionary ambiguity; guaranteed 100% flat tabular layout; optimal for real-time prompt generation. |
| **JDogo AUTO** (`JDogoAI.optimize` / `ACCURACY_FIRST`) | Dynamic runtime heuristic + live validation | **45.5%** (on 100-row cohorts) | **11.2%** (on 100-row cohorts) | Production default. Intentionally defaults to Standard for 100-row cohorts to prevent comprehension failures on small tables. |
| **Usable Context Expansion** | Mathematical linear extrapolation | **2.44x** linear capacity | **1.50x** vs TOON | Estimated upper bound on row ingestion capacity. In production, system prompts, reasoning tokens, and retrieval boundaries must be reserved. |

---

## 1. Provider-by-Provider Breakdown (10 Providers × 5 Models across 7 Tokenizer Profiles)

### OpenAI (`openai`) — *MEASURED_OFFLINE (Exact o200k_base)*

| Model Name & ID | Context | JSON Tokens | TOON Tokens | JDogo Std | JDogo Opt | Opt vs JSON | Opt vs TOON | Context Multiplier | Input Cost / 1M Q (JSON) | Input Cost / 1M Q (JDogo Opt) | Projected Savings / 1M Q |
|---|---|---|---|---|---|---|---|---|---|---|---|
| **GPT-6.2 Astra Pro**<br>`openai/gpt-6.2-astra-pro` | 1,050,000 | 20,672 | 12,680 | 11,256 | **8,449** | **-59.1%** | **-33.4%** | **2.45x** | $20,672.00 | $8,449.00 | **+$12,223.00** |
| **GPT-6.2 Astra**<br>`openai/gpt-6.2-astra` | 1,050,000 | 20,672 | 12,680 | 11,256 | **8,449** | **-59.1%** | **-33.4%** | **2.45x** | $20,672.00 | $8,449.00 | **+$12,223.00** |
| **GPT-6.2 Sol Pro**<br>`openai/gpt-6.2-sol-pro` | 1,050,000 | 20,672 | 12,680 | 11,256 | **8,449** | **-59.1%** | **-33.4%** | **2.45x** | $5,168.00 | $2,112.25 | **+$3,055.75** |
| **GPT-6.2 Sol**<br>`openai/gpt-6.2-sol` | 1,050,000 | 20,672 | 12,680 | 11,256 | **8,449** | **-59.1%** | **-33.4%** | **2.45x** | $5,168.00 | $2,112.25 | **+$3,055.75** |
| **GPT-6.1 Terra Pro**<br>`openai/gpt-6.1-terra-pro` | 1,050,000 | 20,672 | 12,680 | 11,256 | **8,449** | **-59.1%** | **-33.4%** | **2.45x** | $2,584.00 | $1,056.12 | **+$1,527.88** |

### Anthropic (`anthropic`) — *ESTIMATED_TOKENIZER (Calibrated cl100k proxy)*

| Model Name & ID | Context | JSON Tokens | TOON Tokens | JDogo Std | JDogo Opt | Opt vs JSON | Opt vs TOON | Context Multiplier | Input Cost / 1M Q (JSON) | Input Cost / 1M Q (JDogo Opt) | Projected Savings / 1M Q |
|---|---|---|---|---|---|---|---|---|---|---|---|
| **Claude Fable 5.2**<br>`anthropic/claude-fable-5.2` | 1,000,000 | 20,707 | 12,735 | 11,271 | **8,483** | **-59.0%** | **-33.4%** | **2.44x** | $20,707.00 | $8,483.00 | **+$12,224.00** |
| **Claude Haiku 5.5**<br>`anthropic/claude-haiku-5.5` | 1,000,000 | 20,707 | 12,735 | 11,271 | **8,483** | **-59.0%** | **-33.4%** | **2.44x** | $258.84 | $106.04 | **+$152.80** |
| **Claude Sonnet 5.5**<br>`anthropic/claude-sonnet-5.5` | 1,000,000 | 20,707 | 12,735 | 11,271 | **8,483** | **-59.0%** | **-33.4%** | **2.44x** | $5,176.75 | $2,120.75 | **+$3,056.00** |
| **Claude Opus 5.5**<br>`anthropic/claude-opus-5.5` | 1,000,000 | 20,707 | 12,735 | 11,271 | **8,483** | **-59.0%** | **-33.4%** | **2.44x** | $10,353.50 | $4,241.50 | **+$6,112.00** |
| **Claude Fable 5.1**<br>`anthropic/claude-fable-5.1` | 1,000,000 | 20,707 | 12,735 | 11,271 | **8,483** | **-59.0%** | **-33.4%** | **2.44x** | $25,883.75 | $10,603.75 | **+$15,280.00** |

### Google (`google`) — *ESTIMATED_TOKENIZER (Calibrated SentencePiece 256k)*

| Model Name & ID | Context | JSON Tokens | TOON Tokens | JDogo Std | JDogo Opt | Opt vs JSON | Opt vs TOON | Context Multiplier | Input Cost / 1M Q (JSON) | Input Cost / 1M Q (JDogo Opt) | Projected Savings / 1M Q |
|---|---|---|---|---|---|---|---|---|---|---|---|
| **Gemini 4 Neon**<br>`google/gemini-4-neon` | 1,048,576 | 20,460 | 12,549 | 11,139 | **8,358** | **-59.1%** | **-33.4%** | **2.45x** | $7,672.50 | $3,134.25 | **+$4,538.25** |
| **Gemini 4 Hydrogen**<br>`google/gemini-4-hydrogen` | 1,048,576 | 20,460 | 12,549 | 11,139 | **8,358** | **-59.1%** | **-33.4%** | **2.45x** | $3,836.25 | $1,567.12 | **+$2,269.12** |
| **Gemini 4 Carbon**<br>`google/gemini-4-carbon` | 1,048,576 | 20,460 | 12,549 | 11,139 | **8,358** | **-59.1%** | **-33.4%** | **2.45x** | $5,115.00 | $2,089.50 | **+$3,025.50** |
| **Gemini Omni 1.2 Flash**<br>`google/gemini-omni-1.2-flash` | 131,072 | 20,460 | 12,549 | 11,139 | **8,358** | **-59.1%** | **-33.4%** | **2.45x** | $3,836.25 | $1,567.12 | **+$2,269.12** |
| **Gemini Omni 1.1 Flash**<br>`google/gemini-omni-1.1-flash` | 131,072 | 20,460 | 12,549 | 11,139 | **8,358** | **-59.1%** | **-33.4%** | **2.45x** | $3,836.25 | $1,567.12 | **+$2,269.12** |

### DeepSeek (`deepseek`) — *ESTIMATED_TOKENIZER (Calibrated Byte-BPE 128k)*

| Model Name & ID | Context | JSON Tokens | TOON Tokens | JDogo Std | JDogo Opt | Opt vs JSON | Opt vs TOON | Context Multiplier | Input Cost / 1M Q (JSON) | Input Cost / 1M Q (JDogo Opt) | Projected Savings / 1M Q |
|---|---|---|---|---|---|---|---|---|---|---|---|
| **DeepSeek V4.1 Flash 1017**<br>`deepseek/deepseek-v4.1-flash-1017` | 1,048,576 | 20,287 | 12,476 | 11,042 | **8,308** | **-59.0%** | **-33.4%** | **2.44x** | $380.38 | $155.78 | **+$224.61** |
| **DeepSeek V4.1 Flash**<br>`deepseek/deepseek-v4.1-flash` | 1,048,576 | 20,287 | 12,476 | 11,042 | **8,308** | **-59.0%** | **-33.4%** | **2.44x** | $126.79 | $51.92 | **+$74.87** |
| **DeepSeek V4 Flash Vision Exp**<br>`deepseek/deepseek-v4-flash-vision-exp` | 1,048,576 | 20,287 | 12,476 | 11,042 | **8,308** | **-59.0%** | **-33.4%** | **2.44x** | $557.89 | $228.47 | **+$329.42** |
| **DeepSeek V4 Pro 0813**<br>`deepseek/deepseek-v4-pro-0813` | 1,048,576 | 20,287 | 12,476 | 11,042 | **8,308** | **-59.0%** | **-33.4%** | **2.44x** | $3,347.36 | $1,370.82 | **+$1,976.54** |
| **DeepSeek V4 Flash 0731**<br>`deepseek/deepseek-v4-flash-0731` | 1,048,576 | 20,287 | 12,476 | 11,042 | **8,308** | **-59.0%** | **-33.4%** | **2.44x** | $101.44 | $41.54 | **+$59.90** |

### Z.ai (GLM) (`z-ai`) — *ESTIMATED_TOKENIZER (Calibrated GLM BPE 150k)*

| Model Name & ID | Context | JSON Tokens | TOON Tokens | JDogo Std | JDogo Opt | Opt vs JSON | Opt vs TOON | Context Multiplier | Input Cost / 1M Q (JSON) | Input Cost / 1M Q (JDogo Opt) | Projected Savings / 1M Q |
|---|---|---|---|---|---|---|---|---|---|---|---|
| **GLM 5.3 FlashX Legal**<br>`z-ai/glm-5.3-flashx-legal` | 1,048,576 | 20,182 | 12,412 | 10,985 | **8,267** | **-59.0%** | **-33.4%** | **2.44x** | $933.42 | $382.35 | **+$551.07** |
| **GLM 5.3 Prime**<br>`z-ai/glm-5.3-prime` | 1,000,000 | 20,182 | 12,412 | 10,985 | **8,267** | **-59.0%** | **-33.4%** | **2.44x** | $4,238.22 | $1,736.07 | **+$2,502.15** |
| **GLM 5.3 FlashX**<br>`z-ai/glm-5.3-flashx` | 1,048,576 | 20,182 | 12,412 | 10,985 | **8,267** | **-59.0%** | **-33.4%** | **2.44x** | $933.42 | $382.35 | **+$551.07** |
| **GLM 5.3 Flash**<br>`z-ai/glm-5.3-flash` | 1,048,576 | 20,182 | 12,412 | 10,985 | **8,267** | **-59.0%** | **-33.4%** | **2.44x** | $100.91 | $41.34 | **+$59.57** |
| **GLM 5.3**<br>`z-ai/glm-5.3` | 1,048,576 | 20,182 | 12,412 | 10,985 | **8,267** | **-59.0%** | **-33.4%** | **2.44x** | $176.59 | $72.34 | **+$104.26** |

### Qwen (`qwen`) — *ESTIMATED_TOKENIZER (Calibrated Qwen BPE 152k)*

| Model Name & ID | Context | JSON Tokens | TOON Tokens | JDogo Std | JDogo Opt | Opt vs JSON | Opt vs TOON | Context Multiplier | Input Cost / 1M Q (JSON) | Input Cost / 1M Q (JDogo Opt) | Projected Savings / 1M Q |
|---|---|---|---|---|---|---|---|---|---|---|---|
| **Qwen4 Max**<br>`qwen/qwen4-max` | 1,000,000 | 20,182 | 12,412 | 10,985 | **8,267** | **-59.0%** | **-33.4%** | **2.44x** | $3,582.30 | $1,467.39 | **+$2,114.91** |
| **Qwen3.8 Max Prime**<br>`qwen/qwen3.8-max-prime` | 1,000,000 | 20,182 | 12,412 | 10,985 | **8,267** | **-59.0%** | **-33.4%** | **2.44x** | $10,091.00 | $4,133.50 | **+$5,957.50** |
| **Qwen3.8 Omni Flash**<br>`qwen/qwen3.8-omni-flash` | 1,000,000 | 20,182 | 12,412 | 10,985 | **8,267** | **-59.0%** | **-33.4%** | **2.44x** | $378.41 | $155.01 | **+$223.41** |
| **Qwen3.8 Max (0902)**<br>`qwen/qwen3.8-max-0902` | 1,000,000 | 20,182 | 12,412 | 10,985 | **8,267** | **-59.0%** | **-33.4%** | **2.44x** | $5,045.50 | $2,066.75 | **+$2,978.75** |
| **Qwen3.8 Flash**<br>`qwen/qwen3.8-flash` | 1,000,000 | 20,182 | 12,412 | 10,985 | **8,267** | **-59.0%** | **-33.4%** | **2.44x** | $378.41 | $155.01 | **+$223.41** |

### Mistral AI (`mistralai`) — *ESTIMATED_TOKENIZER (Calibrated Tekken BPE 128k)*

| Model Name & ID | Context | JSON Tokens | TOON Tokens | JDogo Std | JDogo Opt | Opt vs JSON | Opt vs TOON | Context Multiplier | Input Cost / 1M Q (JSON) | Input Cost / 1M Q (JDogo Opt) | Projected Savings / 1M Q |
|---|---|---|---|---|---|---|---|---|---|---|---|
| **Pixtral Large 2502**<br>`mistralai/pixtral-large-2502` | 128,000 | 20,494 | 12,603 | 11,154 | **8,392** | **-59.1%** | **-33.4%** | **2.44x** | $5,123.50 | $2,098.00 | **+$3,025.50** |
| **Mistral Large 4**<br>`mistralai/mistral-large-4-0` | 1,048,576 | 20,494 | 12,603 | 11,154 | **8,392** | **-59.1%** | **-33.4%** | **2.44x** | $1,793.22 | $734.30 | **+$1,058.92** |
| **Mistral Medium 3.5**<br>`mistralai/mistral-medium-3-5` | 262,144 | 20,494 | 12,603 | 11,154 | **8,392** | **-59.1%** | **-33.4%** | **2.44x** | $3,842.62 | $1,573.50 | **+$2,269.12** |
| **Mistral Small 4**<br>`mistralai/mistral-small-2603` | 262,144 | 20,494 | 12,603 | 11,154 | **8,392** | **-59.1%** | **-33.4%** | **2.44x** | $384.26 | $157.35 | **+$226.91** |
| **Devstral 2 2512**<br>`mistralai/devstral-2512` | 262,144 | 20,494 | 12,603 | 11,154 | **8,392** | **-59.1%** | **-33.4%** | **2.44x** | $1,024.70 | $419.60 | **+$605.10** |

### xAI (Grok) (`x-ai`) — *ESTIMATED_TOKENIZER (Calibrated Grok BPE 131k)*

| Model Name & ID | Context | JSON Tokens | TOON Tokens | JDogo Std | JDogo Opt | Opt vs JSON | Opt vs TOON | Context Multiplier | Input Cost / 1M Q (JSON) | Input Cost / 1M Q (JDogo Opt) | Projected Savings / 1M Q |
|---|---|---|---|---|---|---|---|---|---|---|---|
| **Grok 4.7**<br>`x-ai/grok-4.7` | 500,000 | 20,391 | 12,540 | 11,098 | **8,352** | **-59.0%** | **-33.4%** | **2.44x** | $5,097.75 | $2,088.00 | **+$3,009.75** |
| **Grok 4.6**<br>`x-ai/grok-4.6` | 500,000 | 20,391 | 12,540 | 11,098 | **8,352** | **-59.0%** | **-33.4%** | **2.44x** | $5,097.75 | $2,088.00 | **+$3,009.75** |
| **Grok 4.5**<br>`x-ai/grok-4.5` | 500,000 | 20,391 | 12,540 | 11,098 | **8,352** | **-59.0%** | **-33.4%** | **2.44x** | $5,097.75 | $2,088.00 | **+$3,009.75** |
| **Grok 4.3**<br>`x-ai/grok-4.3` | 1,000,000 | 20,391 | 12,540 | 11,098 | **8,352** | **-59.0%** | **-33.4%** | **2.44x** | $3,186.09 | $1,305.00 | **+$1,881.09** |
| **Grok 4.20 Multi-Agent**<br>`x-ai/grok-4.20-multi-agent` | 2,000,000 | 20,391 | 12,540 | 11,098 | **8,352** | **-59.0%** | **-33.4%** | **2.44x** | $3,186.09 | $1,305.00 | **+$1,881.09** |

### Moonshot AI (Kimi) (`moonshotai`) — *ESTIMATED_TOKENIZER (Calibrated Kimi BPE 150k)*

| Model Name & ID | Context | JSON Tokens | TOON Tokens | JDogo Std | JDogo Opt | Opt vs JSON | Opt vs TOON | Context Multiplier | Input Cost / 1M Q (JSON) | Input Cost / 1M Q (JDogo Opt) | Projected Savings / 1M Q |
|---|---|---|---|---|---|---|---|---|---|---|---|
| **Kimi K3.1 Pro**<br>`moonshotai/kimi-k3.1-pro` | 1,048,576 | 20,287 | 12,476 | 11,042 | **8,308** | **-59.0%** | **-33.4%** | **2.44x** | $633.97 | $259.62 | **+$374.34** |
| **Kimi K3**<br>`moonshotai/kimi-k3` | 1,048,576 | 20,287 | 12,476 | 11,042 | **8,308** | **-59.0%** | **-33.4%** | **2.44x** | $481.82 | $197.31 | **+$284.50** |
| **Kimi K2.7 Code**<br>`moonshotai/kimi-k2.7-code` | 262,144 | 20,287 | 12,476 | 11,042 | **8,308** | **-59.0%** | **-33.4%** | **2.44x** | $1,521.53 | $623.10 | **+$898.43** |
| **Kimi K2.6**<br>`moonshotai/kimi-k2.6` | 262,144 | 20,287 | 12,476 | 11,042 | **8,308** | **-59.0%** | **-33.4%** | **2.44x** | $1,648.32 | $675.02 | **+$973.29** |
| **Kimi K2.5**<br>`moonshotai/kimi-k2.5` | 262,144 | 20,287 | 12,476 | 11,042 | **8,308** | **-59.0%** | **-33.4%** | **2.44x** | $1,267.94 | $519.25 | **+$748.69** |

### Meta (`meta-llama`) — *ESTIMATED_TOKENIZER (Calibrated Llama BPE 128k)*

| Model Name & ID | Context | JSON Tokens | TOON Tokens | JDogo Std | JDogo Opt | Opt vs JSON | Opt vs TOON | Context Multiplier | Input Cost / 1M Q (JSON) | Input Cost / 1M Q (JDogo Opt) | Projected Savings / 1M Q |
|---|---|---|---|---|---|---|---|---|---|---|---|
| **Llama 4 Maverick**<br>`meta-llama/llama-4-maverick` | 524,288 | 20,391 | 12,540 | 11,098 | **8,352** | **-59.0%** | **-33.4%** | **2.44x** | $892.11 | $365.40 | **+$526.71** |
| **Llama 4 Scout**<br>`meta-llama/llama-4-scout` | 1,310,720 | 20,391 | 12,540 | 11,098 | **8,352** | **-59.0%** | **-33.4%** | **2.44x** | $254.89 | $104.40 | **+$150.49** |
| **Llama Guard 4 12B**<br>`meta-llama/llama-guard-4-12b` | 163,840 | 20,391 | 12,540 | 11,098 | **8,352** | **-59.0%** | **-33.4%** | **2.44x** | $458.80 | $187.92 | **+$270.88** |
| **Llama 3.3 70B Instruct**<br>`meta-llama/llama-3.3-70b-instruct` | 131,072 | 20,391 | 12,540 | 11,098 | **8,352** | **-59.0%** | **-33.4%** | **2.44x** | $1,809.70 | $741.24 | **+$1,068.46** |
| **Llama 3.2 3B Instruct**<br>`meta-llama/llama-3.2-3b-instruct` | 131,072 | 20,391 | 12,540 | 11,098 | **8,352** | **-59.0%** | **-33.4%** | **2.44x** | $127.44 | $52.20 | **+$75.24** |

---

## 2. Global Leaderboard: Projected Input-Token Financial Savings

Ranked by projected input-token savings (USD) per 1,000,000 queries containing an average 100-row enterprise payload (8 cohorts / 800 rows total):

| Rank | Model Identifier | Provider | Evidence Class | Input Rate / 1M | JSON Tokens (800r) | JDogo Opt (800r) | Token Reduction | Cost / 1M (JSON) | Cost / 1M (JDogo) | Projected Savings / 1M Q |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | `anthropic/claude-fable-5.1` | Anthropic | ESTIMATED_TOKENIZER | $10.00 | 20,707 | **8,483** | **-59.0%** | $25,883.75 | $10,603.75 | **+$15,280.00** |
| 2 | `anthropic/claude-fable-5.2` | Anthropic | ESTIMATED_TOKENIZER | $8.00 | 20,707 | **8,483** | **-59.0%** | $20,707.00 | $8,483.00 | **+$12,224.00** |
| 3 | `openai/gpt-6.2-astra-pro` | OpenAI | MEASURED_OFFLINE | $8.00 | 20,672 | **8,449** | **-59.1%** | $20,672.00 | $8,449.00 | **+$12,223.00** |
| 4 | `openai/gpt-6.2-astra` | OpenAI | MEASURED_OFFLINE | $8.00 | 20,672 | **8,449** | **-59.1%** | $20,672.00 | $8,449.00 | **+$12,223.00** |
| 5 | `anthropic/claude-opus-5.5` | Anthropic | ESTIMATED_TOKENIZER | $4.00 | 20,707 | **8,483** | **-59.0%** | $10,353.50 | $4,241.50 | **+$6,112.00** |
| 6 | `qwen/qwen3.8-max-prime` | Qwen | ESTIMATED_TOKENIZER | $4.00 | 20,182 | **8,267** | **-59.0%** | $10,091.00 | $4,133.50 | **+$5,957.50** |
| 7 | `google/gemini-4-neon` | Google | ESTIMATED_TOKENIZER | $3.00 | 20,460 | **8,358** | **-59.1%** | $7,672.50 | $3,134.25 | **+$4,538.25** |
| 8 | `anthropic/claude-sonnet-5.5` | Anthropic | ESTIMATED_TOKENIZER | $2.00 | 20,707 | **8,483** | **-59.0%** | $5,176.75 | $2,120.75 | **+$3,056.00** |
| 9 | `openai/gpt-6.2-sol-pro` | OpenAI | MEASURED_OFFLINE | $2.00 | 20,672 | **8,449** | **-59.1%** | $5,168.00 | $2,112.25 | **+$3,055.75** |
| 10 | `openai/gpt-6.2-sol` | OpenAI | MEASURED_OFFLINE | $2.00 | 20,672 | **8,449** | **-59.1%** | $5,168.00 | $2,112.25 | **+$3,055.75** |
| 11 | `google/gemini-4-carbon` | Google | ESTIMATED_TOKENIZER | $2.00 | 20,460 | **8,358** | **-59.1%** | $5,115.00 | $2,089.50 | **+$3,025.50** |
| 12 | `mistralai/pixtral-large-2502` | Mistral AI | ESTIMATED_TOKENIZER | $2.00 | 20,494 | **8,392** | **-59.1%** | $5,123.50 | $2,098.00 | **+$3,025.50** |
| 13 | `x-ai/grok-4.7` | xAI (Grok) | ESTIMATED_TOKENIZER | $2.00 | 20,391 | **8,352** | **-59.0%** | $5,097.75 | $2,088.00 | **+$3,009.75** |
| 14 | `x-ai/grok-4.6` | xAI (Grok) | ESTIMATED_TOKENIZER | $2.00 | 20,391 | **8,352** | **-59.0%** | $5,097.75 | $2,088.00 | **+$3,009.75** |
| 15 | `x-ai/grok-4.5` | xAI (Grok) | ESTIMATED_TOKENIZER | $2.00 | 20,391 | **8,352** | **-59.0%** | $5,097.75 | $2,088.00 | **+$3,009.75** |
| 16 | `qwen/qwen3.8-max-0902` | Qwen | ESTIMATED_TOKENIZER | $2.00 | 20,182 | **8,267** | **-59.0%** | $5,045.50 | $2,066.75 | **+$2,978.75** |
| 17 | `z-ai/glm-5.3-prime` | Z.ai (GLM) | ESTIMATED_TOKENIZER | $1.68 | 20,182 | **8,267** | **-59.0%** | $4,238.22 | $1,736.07 | **+$2,502.15** |
| 18 | `google/gemini-4-hydrogen` | Google | ESTIMATED_TOKENIZER | $1.50 | 20,460 | **8,358** | **-59.1%** | $3,836.25 | $1,567.12 | **+$2,269.12** |
| 19 | `google/gemini-omni-1.2-flash` | Google | ESTIMATED_TOKENIZER | $1.50 | 20,460 | **8,358** | **-59.1%** | $3,836.25 | $1,567.12 | **+$2,269.12** |
| 20 | `google/gemini-omni-1.1-flash` | Google | ESTIMATED_TOKENIZER | $1.50 | 20,460 | **8,358** | **-59.1%** | $3,836.25 | $1,567.12 | **+$2,269.12** |
| 21 | `mistralai/mistral-medium-3-5` | Mistral AI | ESTIMATED_TOKENIZER | $1.50 | 20,494 | **8,392** | **-59.1%** | $3,842.62 | $1,573.50 | **+$2,269.12** |
| 22 | `qwen/qwen4-max` | Qwen | ESTIMATED_TOKENIZER | $1.42 | 20,182 | **8,267** | **-59.0%** | $3,582.30 | $1,467.39 | **+$2,114.91** |
| 23 | `deepseek/deepseek-v4-pro-0813` | DeepSeek | ESTIMATED_TOKENIZER | $1.32 | 20,287 | **8,308** | **-59.0%** | $3,347.36 | $1,370.82 | **+$1,976.54** |
| 24 | `x-ai/grok-4.3` | xAI (Grok) | ESTIMATED_TOKENIZER | $1.25 | 20,391 | **8,352** | **-59.0%** | $3,186.09 | $1,305.00 | **+$1,881.09** |
| 25 | `x-ai/grok-4.20-multi-agent` | xAI (Grok) | ESTIMATED_TOKENIZER | $1.25 | 20,391 | **8,352** | **-59.0%** | $3,186.09 | $1,305.00 | **+$1,881.09** |
| 26 | `openai/gpt-6.1-terra-pro` | OpenAI | MEASURED_OFFLINE | $1.00 | 20,672 | **8,449** | **-59.1%** | $2,584.00 | $1,056.12 | **+$1,527.88** |
| 27 | `meta-llama/llama-3.3-70b-instruct` | Meta | ESTIMATED_TOKENIZER | $0.71 | 20,391 | **8,352** | **-59.0%** | $1,809.70 | $741.24 | **+$1,068.46** |
| 28 | `mistralai/mistral-large-4-0` | Mistral AI | ESTIMATED_TOKENIZER | $0.70 | 20,494 | **8,392** | **-59.1%** | $1,793.22 | $734.30 | **+$1,058.92** |
| 29 | `moonshotai/kimi-k2.6` | Moonshot AI (Kimi) | ESTIMATED_TOKENIZER | $0.65 | 20,287 | **8,308** | **-59.0%** | $1,648.32 | $675.02 | **+$973.29** |
| 30 | `moonshotai/kimi-k2.7-code` | Moonshot AI (Kimi) | ESTIMATED_TOKENIZER | $0.60 | 20,287 | **8,308** | **-59.0%** | $1,521.53 | $623.10 | **+$898.43** |
| 31 | `moonshotai/kimi-k2.5` | Moonshot AI (Kimi) | ESTIMATED_TOKENIZER | $0.50 | 20,287 | **8,308** | **-59.0%** | $1,267.94 | $519.25 | **+$748.69** |
| 32 | `mistralai/devstral-2512` | Mistral AI | ESTIMATED_TOKENIZER | $0.40 | 20,494 | **8,392** | **-59.1%** | $1,024.70 | $419.60 | **+$605.10** |
| 33 | `z-ai/glm-5.3-flashx-legal` | Z.ai (GLM) | ESTIMATED_TOKENIZER | $0.37 | 20,182 | **8,267** | **-59.0%** | $933.42 | $382.35 | **+$551.07** |
| 34 | `z-ai/glm-5.3-flashx` | Z.ai (GLM) | ESTIMATED_TOKENIZER | $0.37 | 20,182 | **8,267** | **-59.0%** | $933.42 | $382.35 | **+$551.07** |
| 35 | `meta-llama/llama-4-maverick` | Meta | ESTIMATED_TOKENIZER | $0.35 | 20,391 | **8,352** | **-59.0%** | $892.11 | $365.40 | **+$526.71** |
| 36 | `moonshotai/kimi-k3.1-pro` | Moonshot AI (Kimi) | ESTIMATED_TOKENIZER | $0.25 | 20,287 | **8,308** | **-59.0%** | $633.97 | $259.62 | **+$374.34** |
| 37 | `deepseek/deepseek-v4-flash-vision-exp` | DeepSeek | ESTIMATED_TOKENIZER | $0.22 | 20,287 | **8,308** | **-59.0%** | $557.89 | $228.47 | **+$329.42** |
| 38 | `moonshotai/kimi-k3` | Moonshot AI (Kimi) | ESTIMATED_TOKENIZER | $0.19 | 20,287 | **8,308** | **-59.0%** | $481.82 | $197.31 | **+$284.50** |
| 39 | `meta-llama/llama-guard-4-12b` | Meta | ESTIMATED_TOKENIZER | $0.18 | 20,391 | **8,352** | **-59.0%** | $458.80 | $187.92 | **+$270.88** |
| 40 | `mistralai/mistral-small-2603` | Mistral AI | ESTIMATED_TOKENIZER | $0.15 | 20,494 | **8,392** | **-59.1%** | $384.26 | $157.35 | **+$226.91** |
| 41 | `deepseek/deepseek-v4.1-flash-1017` | DeepSeek | ESTIMATED_TOKENIZER | $0.15 | 20,287 | **8,308** | **-59.0%** | $380.38 | $155.78 | **+$224.61** |
| 42 | `qwen/qwen3.8-omni-flash` | Qwen | ESTIMATED_TOKENIZER | $0.15 | 20,182 | **8,267** | **-59.0%** | $378.41 | $155.01 | **+$223.41** |
| 43 | `qwen/qwen3.8-flash` | Qwen | ESTIMATED_TOKENIZER | $0.15 | 20,182 | **8,267** | **-59.0%** | $378.41 | $155.01 | **+$223.41** |
| 44 | `anthropic/claude-haiku-5.5` | Anthropic | ESTIMATED_TOKENIZER | $0.10 | 20,707 | **8,483** | **-59.0%** | $258.84 | $106.04 | **+$152.80** |
| 45 | `meta-llama/llama-4-scout` | Meta | ESTIMATED_TOKENIZER | $0.10 | 20,391 | **8,352** | **-59.0%** | $254.89 | $104.40 | **+$150.49** |
| 46 | `z-ai/glm-5.3` | Z.ai (GLM) | ESTIMATED_TOKENIZER | $0.07 | 20,182 | **8,267** | **-59.0%** | $176.59 | $72.34 | **+$104.26** |
| 47 | `meta-llama/llama-3.2-3b-instruct` | Meta | ESTIMATED_TOKENIZER | $0.05 | 20,391 | **8,352** | **-59.0%** | $127.44 | $52.20 | **+$75.24** |
| 48 | `deepseek/deepseek-v4.1-flash` | DeepSeek | ESTIMATED_TOKENIZER | $0.05 | 20,287 | **8,308** | **-59.0%** | $126.79 | $51.92 | **+$74.87** |
| 49 | `deepseek/deepseek-v4-flash-0731` | DeepSeek | ESTIMATED_TOKENIZER | $0.04 | 20,287 | **8,308** | **-59.0%** | $101.44 | $41.54 | **+$59.90** |
| 50 | `z-ai/glm-5.3-flash` | Z.ai (GLM) | ESTIMATED_TOKENIZER | $0.04 | 20,182 | **8,267** | **-59.0%** | $100.91 | $41.34 | **+$59.57** |

---

## 3. Context Capacity Analysis: Linear Extrapolations & Caveats

> [!NOTE]
> These row capacities are linear mathematical extrapolations based on the 800-row representative dataset tokens. In production deployments, actual ingestion capacity must account for task system prompts, reasoning overhead, model retrieval fidelity limits ('needle-in-a-haystack'), and reserved output tokens.

| Model Identifier | Context Window | Linear Max (JSON) | Linear Max (TOON) | Linear Max (JDogo Std) | Linear Max (JDogo Opt) | Effective Context Multiplier |
|---|---|---|---|---|---|---|
| `x-ai/grok-4.20-multi-agent` | 2,000,000 tokens | 78,465 rows | 127,590 rows | 144,170 rows | **191,570 rows** | **2.44x (+113,105 rows)** |
| `meta-llama/llama-4-scout` | 1,310,720 tokens | 51,423 rows | 83,617 rows | 94,483 rows | **125,547 rows** | **2.44x (+74,124 rows)** |
| `openai/gpt-6.2-astra-pro` | 1,050,000 tokens | 40,634 rows | 66,244 rows | 74,626 rows | **99,420 rows** | **2.45x (+58,786 rows)** |
| `openai/gpt-6.2-astra` | 1,050,000 tokens | 40,634 rows | 66,244 rows | 74,626 rows | **99,420 rows** | **2.45x (+58,786 rows)** |
| `openai/gpt-6.2-sol-pro` | 1,050,000 tokens | 40,634 rows | 66,244 rows | 74,626 rows | **99,420 rows** | **2.45x (+58,786 rows)** |
| `openai/gpt-6.2-sol` | 1,050,000 tokens | 40,634 rows | 66,244 rows | 74,626 rows | **99,420 rows** | **2.45x (+58,786 rows)** |
| `openai/gpt-6.1-terra-pro` | 1,050,000 tokens | 40,634 rows | 66,244 rows | 74,626 rows | **99,420 rows** | **2.45x (+58,786 rows)** |
| `google/gemini-4-neon` | 1,048,576 tokens | 41,000 rows | 66,846 rows | 75,308 rows | **100,366 rows** | **2.45x (+59,366 rows)** |
| `google/gemini-4-hydrogen` | 1,048,576 tokens | 41,000 rows | 66,846 rows | 75,308 rows | **100,366 rows** | **2.45x (+59,366 rows)** |
| `google/gemini-4-carbon` | 1,048,576 tokens | 41,000 rows | 66,846 rows | 75,308 rows | **100,366 rows** | **2.45x (+59,366 rows)** |
| `deepseek/deepseek-v4.1-flash-1017` | 1,048,576 tokens | 41,349 rows | 67,236 rows | 75,970 rows | **100,970 rows** | **2.44x (+59,621 rows)** |
| `deepseek/deepseek-v4.1-flash` | 1,048,576 tokens | 41,349 rows | 67,236 rows | 75,970 rows | **100,970 rows** | **2.44x (+59,621 rows)** |
| `deepseek/deepseek-v4-flash-vision-exp` | 1,048,576 tokens | 41,349 rows | 67,236 rows | 75,970 rows | **100,970 rows** | **2.44x (+59,621 rows)** |
| `deepseek/deepseek-v4-pro-0813` | 1,048,576 tokens | 41,349 rows | 67,236 rows | 75,970 rows | **100,970 rows** | **2.44x (+59,621 rows)** |
| `deepseek/deepseek-v4-flash-0731` | 1,048,576 tokens | 41,349 rows | 67,236 rows | 75,970 rows | **100,970 rows** | **2.44x (+59,621 rows)** |
| `z-ai/glm-5.3-flashx-legal` | 1,048,576 tokens | 41,564 rows | 67,583 rows | 76,364 rows | **101,471 rows** | **2.44x (+59,907 rows)** |
| `z-ai/glm-5.3-flashx` | 1,048,576 tokens | 41,564 rows | 67,583 rows | 76,364 rows | **101,471 rows** | **2.44x (+59,907 rows)** |
| `z-ai/glm-5.3-flash` | 1,048,576 tokens | 41,564 rows | 67,583 rows | 76,364 rows | **101,471 rows** | **2.44x (+59,907 rows)** |
| `z-ai/glm-5.3` | 1,048,576 tokens | 41,564 rows | 67,583 rows | 76,364 rows | **101,471 rows** | **2.44x (+59,907 rows)** |
| `mistralai/mistral-large-4-0` | 1,048,576 tokens | 40,932 rows | 66,560 rows | 75,207 rows | **99,959 rows** | **2.44x (+59,027 rows)** |
| `moonshotai/kimi-k3.1-pro` | 1,048,576 tokens | 41,349 rows | 67,236 rows | 75,970 rows | **100,970 rows** | **2.44x (+59,621 rows)** |
| `moonshotai/kimi-k3` | 1,048,576 tokens | 41,349 rows | 67,236 rows | 75,970 rows | **100,970 rows** | **2.44x (+59,621 rows)** |
| `anthropic/claude-fable-5.2` | 1,000,000 tokens | 38,634 rows | 62,818 rows | 70,978 rows | **94,306 rows** | **2.44x (+55,672 rows)** |
| `anthropic/claude-haiku-5.5` | 1,000,000 tokens | 38,634 rows | 62,818 rows | 70,978 rows | **94,306 rows** | **2.44x (+55,672 rows)** |
| `anthropic/claude-sonnet-5.5` | 1,000,000 tokens | 38,634 rows | 62,818 rows | 70,978 rows | **94,306 rows** | **2.44x (+55,672 rows)** |
| `anthropic/claude-opus-5.5` | 1,000,000 tokens | 38,634 rows | 62,818 rows | 70,978 rows | **94,306 rows** | **2.44x (+55,672 rows)** |
| `anthropic/claude-fable-5.1` | 1,000,000 tokens | 38,634 rows | 62,818 rows | 70,978 rows | **94,306 rows** | **2.44x (+55,672 rows)** |
| `z-ai/glm-5.3-prime` | 1,000,000 tokens | 39,639 rows | 64,453 rows | 72,826 rows | **96,770 rows** | **2.44x (+57,131 rows)** |
| `qwen/qwen4-max` | 1,000,000 tokens | 39,639 rows | 64,453 rows | 72,826 rows | **96,770 rows** | **2.44x (+57,131 rows)** |
| `qwen/qwen3.8-max-prime` | 1,000,000 tokens | 39,639 rows | 64,453 rows | 72,826 rows | **96,770 rows** | **2.44x (+57,131 rows)** |
| `qwen/qwen3.8-omni-flash` | 1,000,000 tokens | 39,639 rows | 64,453 rows | 72,826 rows | **96,770 rows** | **2.44x (+57,131 rows)** |
| `qwen/qwen3.8-max-0902` | 1,000,000 tokens | 39,639 rows | 64,453 rows | 72,826 rows | **96,770 rows** | **2.44x (+57,131 rows)** |
| `qwen/qwen3.8-flash` | 1,000,000 tokens | 39,639 rows | 64,453 rows | 72,826 rows | **96,770 rows** | **2.44x (+57,131 rows)** |
| `x-ai/grok-4.3` | 1,000,000 tokens | 39,232 rows | 63,794 rows | 72,085 rows | **95,785 rows** | **2.44x (+56,553 rows)** |
| `meta-llama/llama-4-maverick` | 524,288 tokens | 20,569 rows | 33,446 rows | 37,793 rows | **50,219 rows** | **2.44x (+29,650 rows)** |
| `x-ai/grok-4.7` | 500,000 tokens | 19,616 rows | 31,897 rows | 36,042 rows | **47,892 rows** | **2.44x (+28,276 rows)** |
| `x-ai/grok-4.6` | 500,000 tokens | 19,616 rows | 31,897 rows | 36,042 rows | **47,892 rows** | **2.44x (+28,276 rows)** |
| `x-ai/grok-4.5` | 500,000 tokens | 19,616 rows | 31,897 rows | 36,042 rows | **47,892 rows** | **2.44x (+28,276 rows)** |
| `mistralai/mistral-medium-3-5` | 262,144 tokens | 10,233 rows | 16,640 rows | 18,801 rows | **24,989 rows** | **2.44x (+14,756 rows)** |
| `mistralai/mistral-small-2603` | 262,144 tokens | 10,233 rows | 16,640 rows | 18,801 rows | **24,989 rows** | **2.44x (+14,756 rows)** |
| `mistralai/devstral-2512` | 262,144 tokens | 10,233 rows | 16,640 rows | 18,801 rows | **24,989 rows** | **2.44x (+14,756 rows)** |
| `moonshotai/kimi-k2.7-code` | 262,144 tokens | 10,337 rows | 16,808 rows | 18,992 rows | **25,242 rows** | **2.44x (+14,905 rows)** |
| `moonshotai/kimi-k2.6` | 262,144 tokens | 10,337 rows | 16,808 rows | 18,992 rows | **25,242 rows** | **2.44x (+14,905 rows)** |
| `moonshotai/kimi-k2.5` | 262,144 tokens | 10,337 rows | 16,808 rows | 18,992 rows | **25,242 rows** | **2.44x (+14,905 rows)** |
| `meta-llama/llama-guard-4-12b` | 163,840 tokens | 6,427 rows | 10,450 rows | 11,810 rows | **15,693 rows** | **2.44x (+9,266 rows)** |
| `google/gemini-omni-1.2-flash` | 131,072 tokens | 5,125 rows | 8,355 rows | 9,413 rows | **12,545 rows** | **2.45x (+7,420 rows)** |
| `google/gemini-omni-1.1-flash` | 131,072 tokens | 5,125 rows | 8,355 rows | 9,413 rows | **12,545 rows** | **2.45x (+7,420 rows)** |
| `meta-llama/llama-3.3-70b-instruct` | 131,072 tokens | 5,142 rows | 8,361 rows | 9,448 rows | **12,554 rows** | **2.44x (+7,412 rows)** |
| `meta-llama/llama-3.2-3b-instruct` | 131,072 tokens | 5,142 rows | 8,361 rows | 9,448 rows | **12,554 rows** | **2.44x (+7,412 rows)** |
| `mistralai/pixtral-large-2502` | 128,000 tokens | 4,996 rows | 8,124 rows | 9,180 rows | **12,202 rows** | **2.44x (+7,206 rows)** |

---

## 4. Methodology, Tokenizer Profiles & Scientific Disclosures

1. **Seven Tokenizer Profiles**: The 50 model scenarios are evaluated across seven underlying tokenizer proxy profiles: (1) OpenAI `o200k_base` exact BPE, (2) Anthropic `cl100k-class` BPE proxy, (3) Google SentencePiece 256k proxy, (4) DeepSeek Byte-BPE 128k proxy, (5) Z.ai & Qwen 150k/152k BPE proxy, (6) Mistral Tekken 128k proxy, and (7) Grok, Kimi, and Llama 128k–131k proxy. Native token counting for non-OpenAI models requires live API execution.
2. **Exact Offline Byte Accounting**: Fixture outputs were exported and verified via `ToonCompetitiveBenchmarkTest.java`. Tokens are counted on exact serialized files without artificial line breaks, yielding bit-for-bit identical totals: JSON 20,672 tokens, TOON 12,680 tokens, JDogo Standard 11,256 tokens, and JDogo Optimized 8,449 tokens on `o200k_base`.
3. **Scientific Evidence Disclosure**: Projected costs reflect input token savings only, based on published OpenRouter rate cards as of November 22, 2026. They do not constitute measured live billed expenditures or cost per correct answer.
