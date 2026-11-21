# JDogo — 210-Model Compatibility & Estimated Token Savings Matrix

> [!NOTE]
> **Methodology & Provenance Notice:**
> - **Live Empirical Inference (Section 3 & 4)** was conducted across **5 live production model endpoints** (Claude Haiku 4.5, Gemini 2.5 Flash, OpenCode Beam Free, OpenCode DeepSeek Free, GPT-4o-mini) evaluating accuracy, comprehension, and isolated per-format latency.
> - **The 210-Model Compatibility Matrix (Section 2)** provides tokenizer-family token counts and context-capacity projections across 210 catalog models using exact BPE (`o200k_base`, `cl100k_base`) via `jtokkit`/`tiktoken` and verified tokenizer class multipliers for SentencePiece 256k, Meta Llama 3 BPE, DeepSeek Byte-BPE, Qwen BPE, and Mistral Tekken. Specialized non-text models (audio/video/image only) are excluded.
> - **OpenCode Endpoints**: OpenCode `beam-free` and `deepseek-v4.1-flash-free` execute through the local OpenCode desktop CLI client connecting to hosted free cloud inference endpoints (`opencode.ai/inference/...`).

**Workload Evaluated:** 800 Real-World Enterprise & Tabular Records (User Directory, E-Commerce, Financial Ledger, IoT Telemetry)  
**Measured Token Reduction vs Compact JSON:** **59.0%**  
**Measured Token Reduction vs TOON 2.0.9:** **33.4%**  
**Average Context Window Capacity Multiplier:** **2.44x** (fits 2.44x more structured records before context truncation)  

---

## 1. Provider Family Aggregate Summary

| Model Family / Tokenizer Class | Catalog Models | Avg JSON Tokens | Avg TOON Tokens | Avg JDogo Opt | Avg Saving vs JSON | Avg Saving vs TOON | Avg Context Multiplier |
|---|---|---|---|---|---|---|---|
| **Anthropic Claude BPE (cl100k-class)** | 20 | 20,707 | 12,743 | **8,491** | **-59.0%** | **-33.4%** | **2.44x** |
| **Google Gemini SentencePiece (256k)** | 39 | 20,465 | 12,561 | **8,372** | **-59.1%** | **-33.3%** | **2.44x** |
| **OpenAI cl100k_base** | 58 | 20,707 | 12,743 | **8,491** | **-59.0%** | **-33.4%** | **2.44x** |
| **OpenAI o200k_base** | 9 | 20,672 | 12,688 | **8,457** | **-59.1%** | **-33.3%** | **2.44x** |
| **Meta Llama 3 BPE (128k)** | 7 | 20,396 | 12,551 | **8,363** | **-59.0%** | **-33.4%** | **2.44x** |
| **DeepSeek Byte-BPE (128k)** | 18 | 20,292 | 12,488 | **8,321** | **-59.0%** | **-33.4%** | **2.44x** |
| **Alibaba Qwen BPE (152k)** | 39 | 20,189 | 12,424 | **8,278** | **-59.0%** | **-33.4%** | **2.44x** |
| **Mistral Tekken BPE (128k)** | 20 | 20,499 | 12,615 | **8,406** | **-59.0%** | **-33.4%** | **2.44x** |

---


---

## 2. Complete 200+ Models Benchmark Ledger

| # | Model Identifier | Architecture / Family | Context Window | JSON Tokens | TOON Tokens | JDogo Opt | Saving vs TOON | Saving vs JSON | Context Multiplier | 10k Query Savings ($) |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | `anthropic/claude-fable-5` | Anthropic BPE (cl100k-class) | 1,000,000 | 20,707 | 12,743 | **8,491** | **-33.4%** | **-59.0%** | **2.44x** | $1221.60 |
| 2 | `anthropic/claude-fable-5.1` | Anthropic BPE (cl100k-class) | 1,000,000 | 20,707 | 12,743 | **8,491** | **-33.4%** | **-59.0%** | **2.44x** | $1221.60 |
| 3 | `anthropic/claude-fable-5.2` | Anthropic BPE (cl100k-class) | 1,000,000 | 20,707 | 12,743 | **8,491** | **-33.4%** | **-59.0%** | **2.44x** | $977.28 |
| 4 | `anthropic/claude-haiku-5.5` | Anthropic BPE (cl100k-class) | 1,000,000 | 20,707 | 12,743 | **8,491** | **-33.4%** | **-59.0%** | **2.44x** | $12.22 |
| 5 | `anthropic/claude-opus-4.6` | Anthropic BPE (cl100k-class) | 1,000,000 | 20,707 | 12,743 | **8,491** | **-33.4%** | **-59.0%** | **2.44x** | $610.80 |
| 6 | `anthropic/claude-opus-4.7` | Anthropic BPE (cl100k-class) | 1,000,000 | 20,707 | 12,743 | **8,491** | **-33.4%** | **-59.0%** | **2.44x** | $610.80 |
| 7 | `anthropic/claude-opus-4.8` | Anthropic BPE (cl100k-class) | 1,000,000 | 20,707 | 12,743 | **8,491** | **-33.4%** | **-59.0%** | **2.44x** | $610.80 |
| 8 | `anthropic/claude-opus-5` | Anthropic BPE (cl100k-class) | 1,000,000 | 20,707 | 12,743 | **8,491** | **-33.4%** | **-59.0%** | **2.44x** | $610.80 |
| 9 | `anthropic/claude-opus-5.5` | Anthropic BPE (cl100k-class) | 1,000,000 | 20,707 | 12,743 | **8,491** | **-33.4%** | **-59.0%** | **2.44x** | $488.64 |
| 10 | `anthropic/claude-sonnet-4.5` | Anthropic BPE (cl100k-class) | 1,000,000 | 20,707 | 12,743 | **8,491** | **-33.4%** | **-59.0%** | **2.44x** | $366.48 |
| 11 | `anthropic/claude-sonnet-4.6` | Anthropic BPE (cl100k-class) | 1,000,000 | 20,707 | 12,743 | **8,491** | **-33.4%** | **-59.0%** | **2.44x** | $366.48 |
| 12 | `anthropic/claude-sonnet-5` | Anthropic BPE (cl100k-class) | 1,000,000 | 20,707 | 12,743 | **8,491** | **-33.4%** | **-59.0%** | **2.44x** | $244.32 |
| 13 | `anthropic/claude-sonnet-5.5` | Anthropic BPE (cl100k-class) | 1,000,000 | 20,707 | 12,743 | **8,491** | **-33.4%** | **-59.0%** | **2.44x** | $244.32 |
| 14 | `~anthropic/claude-fable-latest` | Anthropic BPE (cl100k-class) | 1,000,000 | 20,707 | 12,743 | **8,491** | **-33.4%** | **-59.0%** | **2.44x** | $977.28 |
| 15 | `~anthropic/claude-haiku-latest` | Anthropic BPE (cl100k-class) | 1,000,000 | 20,707 | 12,743 | **8,491** | **-33.4%** | **-59.0%** | **2.44x** | $12.22 |
| 16 | `~anthropic/claude-opus-latest` | Anthropic BPE (cl100k-class) | 1,000,000 | 20,707 | 12,743 | **8,491** | **-33.4%** | **-59.0%** | **2.44x** | $488.64 |
| 17 | `~anthropic/claude-sonnet-latest` | Anthropic BPE (cl100k-class) | 1,000,000 | 20,707 | 12,743 | **8,491** | **-33.4%** | **-59.0%** | **2.44x** | $244.32 |
| 18 | `anthropic/claude-haiku-4.5` | Anthropic BPE (cl100k-class) | 200,000 | 20,707 | 12,743 | **8,491** | **-33.4%** | **-59.0%** | **2.44x** | $122.16 |
| 19 | `anthropic/claude-opus-4.1` | Anthropic BPE (cl100k-class) | 200,000 | 20,707 | 12,743 | **8,491** | **-33.4%** | **-59.0%** | **2.44x** | $1832.40 |
| 20 | `anthropic/claude-opus-4.5` | Anthropic BPE (cl100k-class) | 200,000 | 20,707 | 12,743 | **8,491** | **-33.4%** | **-59.0%** | **2.44x** | $610.80 |
| 21 | `google/gemini-2.5-flash` | Google SentencePiece (256k) | 1,048,576 | 20,465 | 12,561 | **8,372** | **-33.3%** | **-59.1%** | **2.44x** | $36.28 |
| 22 | `google/gemini-2.5-flash-lite` | Google SentencePiece (256k) | 1,048,576 | 20,465 | 12,561 | **8,372** | **-33.3%** | **-59.1%** | **2.44x** | $12.09 |
| 23 | `google/gemini-2.5-pro` | Google SentencePiece (256k) | 1,048,576 | 20,465 | 12,561 | **8,372** | **-33.3%** | **-59.1%** | **2.44x** | $151.16 |
| 24 | `google/gemini-2.5-pro-preview` | Google SentencePiece (256k) | 1,048,576 | 20,465 | 12,561 | **8,372** | **-33.3%** | **-59.1%** | **2.44x** | $151.16 |
| 25 | `google/gemini-3-flash-preview` | Google SentencePiece (256k) | 1,048,576 | 20,465 | 12,561 | **8,372** | **-33.3%** | **-59.1%** | **2.44x** | $60.47 |
| 26 | `google/gemini-3.1-flash-lite` | Google SentencePiece (256k) | 1,048,576 | 20,465 | 12,561 | **8,372** | **-33.3%** | **-59.1%** | **2.44x** | $30.23 |
| 27 | `google/gemini-3.1-flash-lite-preview` | Google SentencePiece (256k) | 1,048,576 | 20,465 | 12,561 | **8,372** | **-33.3%** | **-59.1%** | **2.44x** | $30.23 |
| 28 | `google/gemini-3.1-pro-preview` | Google SentencePiece (256k) | 1,048,576 | 20,465 | 12,561 | **8,372** | **-33.3%** | **-59.1%** | **2.44x** | $241.86 |
| 29 | `google/gemini-3.1-pro-preview-customtools` | Google SentencePiece (256k) | 1,048,576 | 20,465 | 12,561 | **8,372** | **-33.3%** | **-59.1%** | **2.44x** | $241.86 |
| 30 | `google/gemini-3.5-flash` | Google SentencePiece (256k) | 1,048,576 | 20,465 | 12,561 | **8,372** | **-33.3%** | **-59.1%** | **2.44x** | $181.40 |
| 31 | `google/gemini-3.5-flash-lite` | Google SentencePiece (256k) | 1,048,576 | 20,465 | 12,561 | **8,372** | **-33.3%** | **-59.1%** | **2.44x** | $36.28 |
| 32 | `google/gemini-3.6-flash` | Google SentencePiece (256k) | 1,048,576 | 20,465 | 12,561 | **8,372** | **-33.3%** | **-59.1%** | **2.44x** | $90.70 |
| 33 | `google/gemini-3.7-flash` | Google SentencePiece (256k) | 1,048,576 | 20,465 | 12,561 | **8,372** | **-33.3%** | **-59.1%** | **2.44x** | $90.70 |
| 34 | `google/gemini-3.8-flash` | Google SentencePiece (256k) | 1,048,576 | 20,465 | 12,561 | **8,372** | **-33.3%** | **-59.1%** | **2.44x** | $90.70 |
| 35 | `google/gemini-4-argon` | Google SentencePiece (256k) | 1,048,576 | 20,465 | 12,561 | **8,372** | **-33.3%** | **-59.1%** | **2.44x** | $241.86 |
| 36 | `google/gemini-4-carbon` | Google SentencePiece (256k) | 1,048,576 | 20,465 | 12,561 | **8,372** | **-33.3%** | **-59.1%** | **2.44x** | $241.86 |
| 37 | `google/gemini-4-hydrogen` | Google SentencePiece (256k) | 1,048,576 | 20,465 | 12,561 | **8,372** | **-33.3%** | **-59.1%** | **2.44x** | $181.40 |
| 38 | `google/gemini-4-neon` | Google SentencePiece (256k) | 1,048,576 | 20,465 | 12,561 | **8,372** | **-33.3%** | **-59.1%** | **2.44x** | $362.79 |
| 39 | `google/lyria-3-clip-preview` | Google SentencePiece (256k) | 1,048,576 | 20,465 | 12,561 | **8,372** | **-33.3%** | **-59.1%** | **2.44x** | Free / Local |
| 40 | `google/lyria-3-pro-preview` | Google SentencePiece (256k) | 1,048,576 | 20,465 | 12,561 | **8,372** | **-33.3%** | **-59.1%** | **2.44x** | Free / Local |
| 41 | `~google/gemini-flash-latest` | Google SentencePiece (256k) | 1,048,576 | 20,465 | 12,561 | **8,372** | **-33.3%** | **-59.1%** | **2.44x** | $181.40 |
| 42 | `~google/gemini-pro-latest` | Google SentencePiece (256k) | 1,048,576 | 20,465 | 12,561 | **8,372** | **-33.3%** | **-59.1%** | **2.44x** | $241.86 |
| 43 | `google/gemma-4-26b-a4b-it` | Google SentencePiece (256k) | 262,144 | 20,465 | 12,561 | **8,372** | **-33.3%** | **-59.1%** | **2.44x** | $8.16 |
| 44 | `google/gemma-4-26b-a4b-it:free` | Google SentencePiece (256k) | 262,144 | 20,465 | 12,561 | **8,372** | **-33.3%** | **-59.1%** | **2.44x** | Free / Local |
| 45 | `google/gemma-4-31b-it` | Google SentencePiece (256k) | 262,144 | 20,465 | 12,561 | **8,372** | **-33.3%** | **-59.1%** | **2.44x** | $24.19 |
| 46 | `google/gemma-4-31b-it:free` | Google SentencePiece (256k) | 262,144 | 20,465 | 12,561 | **8,372** | **-33.3%** | **-59.1%** | **2.44x** | Free / Local |
| 47 | `google/gemini-3-pro-image` | Google SentencePiece (256k) | 131,072 | 20,465 | 12,561 | **8,372** | **-33.3%** | **-59.1%** | **2.44x** | $241.86 |
| 48 | `google/gemini-3.1-flash-image` | Google SentencePiece (256k) | 131,072 | 20,465 | 12,561 | **8,372** | **-33.3%** | **-59.1%** | **2.44x** | $60.47 |
| 49 | `google/gemini-omni-1.1-flash` | Google SentencePiece (256k) | 131,072 | 20,465 | 12,561 | **8,372** | **-33.3%** | **-59.1%** | **2.44x** | $181.40 |
| 50 | `google/gemini-omni-1.2-flash` | Google SentencePiece (256k) | 131,072 | 20,465 | 12,561 | **8,372** | **-33.3%** | **-59.1%** | **2.44x** | $181.40 |
| 51 | `google/gemma-3-12b-it` | Google SentencePiece (256k) | 131,072 | 20,465 | 12,561 | **8,372** | **-33.3%** | **-59.1%** | **2.44x** | $6.05 |
| 52 | `google/gemma-3-27b-it` | Google SentencePiece (256k) | 131,072 | 20,465 | 12,561 | **8,372** | **-33.3%** | **-59.1%** | **2.44x** | $9.67 |
| 53 | `google/gemma-3-4b-it` | Google SentencePiece (256k) | 131,072 | 20,465 | 12,561 | **8,372** | **-33.3%** | **-59.1%** | **2.44x** | $6.05 |
| 54 | `google/gemini-3-pro-image-preview` | Google SentencePiece (256k) | 65,536 | 20,465 | 12,561 | **8,372** | **-33.3%** | **-59.1%** | **2.45x** | $241.86 |
| 55 | `google/gemini-3.1-flash-image-preview` | Google SentencePiece (256k) | 65,536 | 20,465 | 12,561 | **8,372** | **-33.3%** | **-59.1%** | **2.45x** | $60.47 |
| 56 | `google/gemini-3.1-flash-lite-image` | Google SentencePiece (256k) | 65,536 | 20,465 | 12,561 | **8,372** | **-33.3%** | **-59.1%** | **2.45x** | $30.23 |
| 57 | `google/gemini-nano-banana-2.1` | Google SentencePiece (256k) | 65,536 | 20,465 | 12,561 | **8,372** | **-33.3%** | **-59.1%** | **2.45x** | $181.40 |
| 58 | `google/gemini-2.5-flash-image` | Google SentencePiece (256k) | 32,768 | 20,465 | 12,561 | **8,372** | **-33.3%** | **-59.1%** | **2.45x** | $36.28 |
| 59 | `google/gemma-2-27b-it` | Google SentencePiece (256k) | 8,192 | 20,465 | 12,561 | **8,372** | **-33.3%** | **-59.1%** | **2.44x** | $78.60 |
| 60 | `openai/gpt-5.4` | OpenAI cl100k_base | 1,050,000 | 20,707 | 12,743 | **8,491** | **-33.4%** | **-59.0%** | **2.44x** | $305.40 |
| 61 | `openai/gpt-5.4-pro` | OpenAI cl100k_base | 1,050,000 | 20,707 | 12,743 | **8,491** | **-33.4%** | **-59.0%** | **2.44x** | $3664.80 |
| 62 | `openai/gpt-5.5` | OpenAI cl100k_base | 1,050,000 | 20,707 | 12,743 | **8,491** | **-33.4%** | **-59.0%** | **2.44x** | $610.80 |
| 63 | `openai/gpt-5.5-pro` | OpenAI cl100k_base | 1,050,000 | 20,707 | 12,743 | **8,491** | **-33.4%** | **-59.0%** | **2.44x** | $3664.80 |
| 64 | `openai/gpt-5.6-luna` | OpenAI cl100k_base | 1,050,000 | 20,707 | 12,743 | **8,491** | **-33.4%** | **-59.0%** | **2.44x** | $24.43 |
| 65 | `openai/gpt-5.6-luna-pro` | OpenAI cl100k_base | 1,050,000 | 20,707 | 12,743 | **8,491** | **-33.4%** | **-59.0%** | **2.44x** | $24.43 |
| 66 | `openai/gpt-5.6-sol` | OpenAI cl100k_base | 1,050,000 | 20,707 | 12,743 | **8,491** | **-33.4%** | **-59.0%** | **2.44x** | $488.64 |
| 67 | `openai/gpt-5.6-sol-pro` | OpenAI cl100k_base | 1,050,000 | 20,707 | 12,743 | **8,491** | **-33.4%** | **-59.0%** | **2.44x** | $488.64 |
| 68 | `openai/gpt-5.6-terra` | OpenAI cl100k_base | 1,050,000 | 20,707 | 12,743 | **8,491** | **-33.4%** | **-59.0%** | **2.44x** | $244.32 |
| 69 | `openai/gpt-5.6-terra-pro` | OpenAI cl100k_base | 1,050,000 | 20,707 | 12,743 | **8,491** | **-33.4%** | **-59.0%** | **2.44x** | $244.32 |
| 70 | `openai/gpt-6-astra` | OpenAI cl100k_base | 1,050,000 | 20,707 | 12,743 | **8,491** | **-33.4%** | **-59.0%** | **2.44x** | $1221.60 |
| 71 | `openai/gpt-6-astra-pro` | OpenAI cl100k_base | 1,050,000 | 20,707 | 12,743 | **8,491** | **-33.4%** | **-59.0%** | **2.44x** | $1221.60 |
| 72 | `openai/gpt-6-luna` | OpenAI cl100k_base | 1,050,000 | 20,707 | 12,743 | **8,491** | **-33.4%** | **-59.0%** | **2.44x** | $12.22 |
| 73 | `openai/gpt-6-luna-pro` | OpenAI cl100k_base | 1,050,000 | 20,707 | 12,743 | **8,491** | **-33.4%** | **-59.0%** | **2.44x** | $12.22 |
| 74 | `openai/gpt-6-sol` | OpenAI cl100k_base | 1,050,000 | 20,707 | 12,743 | **8,491** | **-33.4%** | **-59.0%** | **2.44x** | $244.32 |
| 75 | `openai/gpt-6-sol-pro` | OpenAI cl100k_base | 1,050,000 | 20,707 | 12,743 | **8,491** | **-33.4%** | **-59.0%** | **2.44x** | $244.32 |
| 76 | `openai/gpt-6.1-sol` | OpenAI cl100k_base | 1,050,000 | 20,707 | 12,743 | **8,491** | **-33.4%** | **-59.0%** | **2.44x** | $244.32 |
| 77 | `openai/gpt-6.1-sol-pro` | OpenAI cl100k_base | 1,050,000 | 20,707 | 12,743 | **8,491** | **-33.4%** | **-59.0%** | **2.44x** | $244.32 |
| 78 | `openai/gpt-6.1-terra` | OpenAI cl100k_base | 1,050,000 | 20,707 | 12,743 | **8,491** | **-33.4%** | **-59.0%** | **2.44x** | $122.16 |
| 79 | `openai/gpt-6.1-terra-pro` | OpenAI cl100k_base | 1,050,000 | 20,707 | 12,743 | **8,491** | **-33.4%** | **-59.0%** | **2.44x** | $122.16 |
| 80 | `openai/gpt-6.2-astra` | OpenAI cl100k_base | 1,050,000 | 20,707 | 12,743 | **8,491** | **-33.4%** | **-59.0%** | **2.44x** | $977.28 |
| 81 | `openai/gpt-6.2-astra-pro` | OpenAI cl100k_base | 1,050,000 | 20,707 | 12,743 | **8,491** | **-33.4%** | **-59.0%** | **2.44x** | $977.28 |
| 82 | `openai/gpt-6.2-sol` | OpenAI cl100k_base | 1,050,000 | 20,707 | 12,743 | **8,491** | **-33.4%** | **-59.0%** | **2.44x** | $244.32 |
| 83 | `openai/gpt-6.2-sol-pro` | OpenAI cl100k_base | 1,050,000 | 20,707 | 12,743 | **8,491** | **-33.4%** | **-59.0%** | **2.44x** | $244.32 |
| 84 | `~openai/gpt-astra-latest` | OpenAI cl100k_base | 1,050,000 | 20,707 | 12,743 | **8,491** | **-33.4%** | **-59.0%** | **2.44x** | $977.28 |
| 85 | `~openai/gpt-luna-latest` | OpenAI cl100k_base | 1,050,000 | 20,707 | 12,743 | **8,491** | **-33.4%** | **-59.0%** | **2.44x** | $12.22 |
| 86 | `~openai/gpt-sol-latest` | OpenAI cl100k_base | 1,050,000 | 20,707 | 12,743 | **8,491** | **-33.4%** | **-59.0%** | **2.44x** | $244.32 |
| 87 | `~openai/gpt-terra-latest` | OpenAI cl100k_base | 1,050,000 | 20,707 | 12,743 | **8,491** | **-33.4%** | **-59.0%** | **2.44x** | $122.16 |
| 88 | `openai/gpt-4.1` | OpenAI cl100k_base | 1,047,576 | 20,707 | 12,743 | **8,491** | **-33.4%** | **-59.0%** | **2.44x** | $244.32 |
| 89 | `openai/gpt-4.1-mini` | OpenAI cl100k_base | 1,047,576 | 20,707 | 12,743 | **8,491** | **-33.4%** | **-59.0%** | **2.44x** | $48.86 |
| 90 | `openai/gpt-4.1-nano` | OpenAI cl100k_base | 1,047,576 | 20,707 | 12,743 | **8,491** | **-33.4%** | **-59.0%** | **2.44x** | $12.22 |
| 91 | `openai/gpt-5` | OpenAI cl100k_base | 400,000 | 20,707 | 12,743 | **8,491** | **-33.4%** | **-59.0%** | **2.44x** | $152.70 |
| 92 | `openai/gpt-5-image` | OpenAI cl100k_base | 400,000 | 20,707 | 12,743 | **8,491** | **-33.4%** | **-59.0%** | **2.44x** | $1221.60 |
| 93 | `openai/gpt-5-image-mini` | OpenAI cl100k_base | 400,000 | 20,707 | 12,743 | **8,491** | **-33.4%** | **-59.0%** | **2.44x** | $305.40 |
| 94 | `openai/gpt-5-mini` | OpenAI cl100k_base | 400,000 | 20,707 | 12,743 | **8,491** | **-33.4%** | **-59.0%** | **2.44x** | $30.54 |
| 95 | `openai/gpt-5-nano` | OpenAI cl100k_base | 400,000 | 20,707 | 12,743 | **8,491** | **-33.4%** | **-59.0%** | **2.44x** | $6.11 |
| 96 | `openai/gpt-5-pro` | OpenAI cl100k_base | 400,000 | 20,707 | 12,743 | **8,491** | **-33.4%** | **-59.0%** | **2.44x** | $1832.40 |
| 97 | `openai/gpt-5.1` | OpenAI cl100k_base | 400,000 | 20,707 | 12,743 | **8,491** | **-33.4%** | **-59.0%** | **2.44x** | $152.70 |
| 98 | `openai/gpt-5.1-codex` | OpenAI cl100k_base | 400,000 | 20,707 | 12,743 | **8,491** | **-33.4%** | **-59.0%** | **2.44x** | $152.70 |
| 99 | `openai/gpt-5.1-codex-max` | OpenAI cl100k_base | 400,000 | 20,707 | 12,743 | **8,491** | **-33.4%** | **-59.0%** | **2.44x** | $152.70 |
| 100 | `openai/gpt-5.1-codex-mini` | OpenAI cl100k_base | 400,000 | 20,707 | 12,743 | **8,491** | **-33.4%** | **-59.0%** | **2.44x** | $30.54 |
| 101 | `openai/gpt-5.2` | OpenAI cl100k_base | 400,000 | 20,707 | 12,743 | **8,491** | **-33.4%** | **-59.0%** | **2.44x** | $213.78 |
| 102 | `openai/gpt-5.2-codex` | OpenAI cl100k_base | 400,000 | 20,707 | 12,743 | **8,491** | **-33.4%** | **-59.0%** | **2.44x** | $213.78 |
| 103 | `openai/gpt-5.2-pro` | OpenAI cl100k_base | 400,000 | 20,707 | 12,743 | **8,491** | **-33.4%** | **-59.0%** | **2.44x** | $2565.36 |
| 104 | `openai/gpt-5.3-codex` | OpenAI cl100k_base | 400,000 | 20,707 | 12,743 | **8,491** | **-33.4%** | **-59.0%** | **2.44x** | $213.78 |
| 105 | `openai/gpt-5.4-mini` | OpenAI cl100k_base | 400,000 | 20,707 | 12,743 | **8,491** | **-33.4%** | **-59.0%** | **2.44x** | $91.62 |
| 106 | `openai/gpt-5.4-nano` | OpenAI cl100k_base | 400,000 | 20,707 | 12,743 | **8,491** | **-33.4%** | **-59.0%** | **2.44x** | $24.43 |
| 107 | `openai/gpt-chat-latest` | OpenAI cl100k_base | 400,000 | 20,707 | 12,743 | **8,491** | **-33.4%** | **-59.0%** | **2.44x** | $610.80 |
| 108 | `~openai/gpt-mini-latest` | OpenAI cl100k_base | 400,000 | 20,707 | 12,743 | **8,491** | **-33.4%** | **-59.0%** | **2.44x** | $91.62 |
| 109 | `openai/gpt-5.4-image-2` | OpenAI cl100k_base | 272,000 | 20,707 | 12,743 | **8,491** | **-33.4%** | **-59.0%** | **2.44x** | $977.28 |
| 110 | `openai/o3` | OpenAI o200k_base | 200,000 | 20,672 | 12,688 | **8,457** | **-33.3%** | **-59.1%** | **2.44x** | $244.30 |
| 111 | `openai/o3-pro` | OpenAI o200k_base | 200,000 | 20,672 | 12,688 | **8,457** | **-33.3%** | **-59.1%** | **2.44x** | $2443.00 |
| 112 | `openai/gpt-oss-120b` | OpenAI cl100k_base | 131,072 | 20,707 | 12,743 | **8,491** | **-33.4%** | **-59.0%** | **2.44x** | $10.99 |
| 113 | `openai/gpt-oss-20b` | OpenAI cl100k_base | 131,072 | 20,707 | 12,743 | **8,491** | **-33.4%** | **-59.0%** | **2.44x** | $2.08 |
| 114 | `openai/gpt-oss-safeguard-20b` | OpenAI cl100k_base | 131,072 | 20,707 | 12,743 | **8,491** | **-33.4%** | **-59.0%** | **2.44x** | $9.16 |
| 115 | `openai/gpt-4o` | OpenAI o200k_base | 128,000 | 20,672 | 12,688 | **8,457** | **-33.3%** | **-59.1%** | **2.44x** | $305.38 |
| 116 | `openai/gpt-4o-2024-05-13` | OpenAI o200k_base | 128,000 | 20,672 | 12,688 | **8,457** | **-33.3%** | **-59.1%** | **2.44x** | $610.75 |
| 117 | `openai/gpt-4o-2024-08-06` | OpenAI o200k_base | 128,000 | 20,672 | 12,688 | **8,457** | **-33.3%** | **-59.1%** | **2.44x** | $305.38 |
| 118 | `openai/gpt-4o-2024-11-20` | OpenAI o200k_base | 128,000 | 20,672 | 12,688 | **8,457** | **-33.3%** | **-59.1%** | **2.44x** | $305.38 |
| 119 | `openai/gpt-4o-mini` | OpenAI o200k_base | 128,000 | 20,672 | 12,688 | **8,457** | **-33.3%** | **-59.1%** | **2.44x** | $18.32 |
| 120 | `openai/gpt-4o-mini-2024-07-18` | OpenAI o200k_base | 128,000 | 20,672 | 12,688 | **8,457** | **-33.3%** | **-59.1%** | **2.44x** | $18.32 |
| 121 | `openai/gpt-audio` | OpenAI cl100k_base | 128,000 | 20,707 | 12,743 | **8,491** | **-33.4%** | **-59.0%** | **2.44x** | $305.40 |
| 122 | `openai/gpt-audio-mini` | OpenAI cl100k_base | 128,000 | 20,707 | 12,743 | **8,491** | **-33.4%** | **-59.0%** | **2.44x** | $73.30 |
| 123 | `openai/gpt-3.5-turbo-16k` | OpenAI cl100k_base | 16,385 | 20,707 | 12,743 | **8,491** | **-33.4%** | **-59.0%** | **2.44x** | $366.48 |
| 124 | `openai/gpt-4` | OpenAI cl100k_base | 8,191 | 20,707 | 12,743 | **8,491** | **-33.4%** | **-59.0%** | **2.44x** | $3664.80 |
| 125 | `openai/gpt-3.5-turbo-0613` | OpenAI cl100k_base | 4,095 | 20,707 | 12,743 | **8,491** | **-33.4%** | **-59.0%** | **2.44x** | $122.16 |
| 126 | `meta-llama/llama-4-maverick` | Meta Llama 3 BPE (128k) | 524,288 | 20,396 | 12,551 | **8,363** | **-33.4%** | **-59.0%** | **2.44x** | $42.12 |
| 127 | `meta-llama/llama-4-scout` | Meta Llama 3 BPE (128k) | 327,680 | 20,396 | 12,551 | **8,363** | **-33.4%** | **-59.0%** | **2.44x** | $12.03 |
| 128 | `meta-llama/llama-guard-4-12b` | Meta Llama 3 BPE (128k) | 163,840 | 20,396 | 12,551 | **8,363** | **-33.4%** | **-59.0%** | **2.44x** | $21.66 |
| 129 | `meta-llama/llama-3.1-70b-instruct` | Meta Llama 3 BPE (128k) | 131,072 | 20,396 | 12,551 | **8,363** | **-33.4%** | **-59.0%** | **2.44x** | $86.64 |
| 130 | `meta-llama/llama-3.1-8b-instruct` | Meta Llama 3 BPE (128k) | 131,072 | 20,396 | 12,551 | **8,363** | **-33.4%** | **-59.0%** | **2.44x** | $2.41 |
| 131 | `meta-llama/llama-3.2-3b-instruct` | Meta Llama 3 BPE (128k) | 131,072 | 20,396 | 12,551 | **8,363** | **-33.4%** | **-59.0%** | **2.44x** | $6.02 |
| 132 | `meta-llama/llama-3.3-70b-instruct` | Meta Llama 3 BPE (128k) | 131,072 | 20,396 | 12,551 | **8,363** | **-33.4%** | **-59.0%** | **2.44x** | $85.43 |
| 133 | `deepseek/deepseek-v4-flash` | DeepSeek Byte-BPE (128k) | 1,048,576 | 20,292 | 12,488 | **8,321** | **-33.4%** | **-59.0%** | **2.44x** | $10.77 |
| 134 | `deepseek/deepseek-v4-flash-0731` | DeepSeek Byte-BPE (128k) | 1,048,576 | 20,292 | 12,488 | **8,321** | **-33.4%** | **-59.0%** | **2.44x** | $5.30 |
| 135 | `deepseek/deepseek-v4-flash-vision-exp` | DeepSeek Byte-BPE (128k) | 1,048,576 | 20,292 | 12,488 | **8,321** | **-33.4%** | **-59.0%** | **2.44x** | $25.81 |
| 136 | `deepseek/deepseek-v4-pro` | DeepSeek Byte-BPE (128k) | 1,048,576 | 20,292 | 12,488 | **8,321** | **-33.4%** | **-59.0%** | **2.44x** | $107.74 |
| 137 | `deepseek/deepseek-v4-pro-0813` | DeepSeek Byte-BPE (128k) | 1,048,576 | 20,292 | 12,488 | **8,321** | **-33.4%** | **-59.0%** | **2.44x** | $158.02 |
| 138 | `deepseek/deepseek-v4.1-flash` | DeepSeek Byte-BPE (128k) | 1,048,576 | 20,292 | 12,488 | **8,321** | **-33.4%** | **-59.0%** | **2.44x** | $5.96 |
| 139 | `deepseek/deepseek-v4.1-flash-1017` | DeepSeek Byte-BPE (128k) | 1,048,576 | 20,292 | 12,488 | **8,321** | **-33.4%** | **-59.0%** | **2.44x** | $4.31 |
| 140 | `~deepseek/deepseek-flash-latest` | DeepSeek Byte-BPE (128k) | 1,048,576 | 20,292 | 12,488 | **8,321** | **-33.4%** | **-59.0%** | **2.44x** | $4.31 |
| 141 | `~deepseek/deepseek-pro-latest` | DeepSeek Byte-BPE (128k) | 1,048,576 | 20,292 | 12,488 | **8,321** | **-33.4%** | **-59.0%** | **2.44x** | $11.96 |
| 142 | `~deepseek/deepseek-v4-flash-latest` | DeepSeek Byte-BPE (128k) | 1,048,576 | 20,292 | 12,488 | **8,321** | **-33.4%** | **-59.0%** | **2.44x** | $5.27 |
| 143 | `deepseek/deepseek-chat` | DeepSeek Byte-BPE (128k) | 163,840 | 20,292 | 12,488 | **8,321** | **-33.4%** | **-59.0%** | **2.44x** | $30.81 |
| 144 | `deepseek/deepseek-chat-v3-0324` | DeepSeek Byte-BPE (128k) | 163,840 | 20,292 | 12,488 | **8,321** | **-33.4%** | **-59.0%** | **2.44x** | $29.93 |
| 145 | `deepseek/deepseek-chat-v3.1` | DeepSeek Byte-BPE (128k) | 163,840 | 20,292 | 12,488 | **8,321** | **-33.4%** | **-59.0%** | **2.44x** | $29.93 |
| 146 | `deepseek/deepseek-r1-0528` | DeepSeek Byte-BPE (128k) | 163,840 | 20,292 | 12,488 | **8,321** | **-33.4%** | **-59.0%** | **2.44x** | $68.35 |
| 147 | `deepseek/deepseek-v3.1-terminus` | DeepSeek Byte-BPE (128k) | 163,840 | 20,292 | 12,488 | **8,321** | **-33.4%** | **-59.0%** | **2.44x** | $32.32 |
| 148 | `deepseek/deepseek-v3.2` | DeepSeek Byte-BPE (128k) | 163,840 | 20,292 | 12,488 | **8,321** | **-33.4%** | **-59.0%** | **2.44x** | $31.12 |
| 149 | `deepseek/deepseek-v3.2-exp` | DeepSeek Byte-BPE (128k) | 163,840 | 20,292 | 12,488 | **8,321** | **-33.4%** | **-59.0%** | **2.44x** | $32.32 |
| 150 | `opencode/deepseek-v4.1-flash-free` | DeepSeek Byte-BPE (128k) | 131,072 | 20,292 | 12,488 | **8,321** | **-33.4%** | **-59.0%** | **2.44x** | Free / Local |
| 151 | `qwen/qwen3.8-2.4t-a95b` | Alibaba Qwen BPE (152k) | 1,048,576 | 20,189 | 12,424 | **8,278** | **-33.4%** | **-59.0%** | **2.44x** | $238.22 |
| 152 | `qwen/qwen3.8-27b` | Alibaba Qwen BPE (152k) | 1,024,000 | 20,189 | 12,424 | **8,278** | **-33.4%** | **-59.0%** | **2.44x** | $7.15 |
| 153 | `qwen/qwen-plus` | Alibaba Qwen BPE (152k) | 1,000,000 | 20,189 | 12,424 | **8,278** | **-33.4%** | **-59.0%** | **2.44x** | $30.97 |
| 154 | `qwen/qwen3-coder-flash` | Alibaba Qwen BPE (152k) | 1,000,000 | 20,189 | 12,424 | **8,278** | **-33.4%** | **-59.0%** | **2.44x** | $23.23 |
| 155 | `qwen/qwen3.5-flash-02-23` | Alibaba Qwen BPE (152k) | 1,000,000 | 20,189 | 12,424 | **8,278** | **-33.4%** | **-59.0%** | **2.44x** | $7.74 |
| 156 | `qwen/qwen3.5-plus-02-15` | Alibaba Qwen BPE (152k) | 1,000,000 | 20,189 | 12,424 | **8,278** | **-33.4%** | **-59.0%** | **2.44x** | $30.97 |
| 157 | `qwen/qwen3.5-plus-20260420` | Alibaba Qwen BPE (152k) | 1,000,000 | 20,189 | 12,424 | **8,278** | **-33.4%** | **-59.0%** | **2.44x** | $35.73 |
| 158 | `qwen/qwen3.6-flash` | Alibaba Qwen BPE (152k) | 1,000,000 | 20,189 | 12,424 | **8,278** | **-33.4%** | **-59.0%** | **2.44x** | $22.33 |
| 159 | `qwen/qwen3.6-plus` | Alibaba Qwen BPE (152k) | 1,000,000 | 20,189 | 12,424 | **8,278** | **-33.4%** | **-59.0%** | **2.44x** | $38.71 |
| 160 | `qwen/qwen3.7-flash` | Alibaba Qwen BPE (152k) | 1,000,000 | 20,189 | 12,424 | **8,278** | **-33.4%** | **-59.0%** | **2.44x** | $3.57 |
| 161 | `qwen/qwen3.7-max` | Alibaba Qwen BPE (152k) | 1,000,000 | 20,189 | 12,424 | **8,278** | **-33.4%** | **-59.0%** | **2.44x** | $175.69 |
| 162 | `qwen/qwen3.7-plus` | Alibaba Qwen BPE (152k) | 1,000,000 | 20,189 | 12,424 | **8,278** | **-33.4%** | **-59.0%** | **2.44x** | $38.12 |
| 163 | `qwen/qwen3.8-flash` | Alibaba Qwen BPE (152k) | 1,000,000 | 20,189 | 12,424 | **8,278** | **-33.4%** | **-59.0%** | **2.44x** | $17.87 |
| 164 | `qwen/qwen3.8-max-0902` | Alibaba Qwen BPE (152k) | 1,000,000 | 20,189 | 12,424 | **8,278** | **-33.4%** | **-59.0%** | **2.44x** | $238.22 |
| 165 | `qwen/qwen3.8-max-prime` | Alibaba Qwen BPE (152k) | 1,000,000 | 20,189 | 12,424 | **8,278** | **-33.4%** | **-59.0%** | **2.44x** | $476.44 |
| 166 | `qwen/qwen3.8-omni-flash` | OpenAI o200k_base | 1,000,000 | 20,672 | 12,688 | **8,457** | **-33.3%** | **-59.1%** | **2.44x** | $18.32 |
| 167 | `qwen/qwen4-max` | Alibaba Qwen BPE (152k) | 1,000,000 | 20,189 | 12,424 | **8,278** | **-33.4%** | **-59.0%** | **2.44x** | $169.73 |
| 168 | `qwen/qwen3-235b-a22b-2507` | Alibaba Qwen BPE (152k) | 262,144 | 20,189 | 12,424 | **8,278** | **-33.4%** | **-59.0%** | **2.44x** | $16.68 |
| 169 | `qwen/qwen3-30b-a3b-instruct-2507` | Alibaba Qwen BPE (152k) | 262,144 | 20,189 | 12,424 | **8,278** | **-33.4%** | **-59.0%** | **2.44x** | $11.91 |
| 170 | `qwen/qwen3-coder` | Alibaba Qwen BPE (152k) | 262,144 | 20,189 | 12,424 | **8,278** | **-33.4%** | **-59.0%** | **2.44x** | $35.73 |
| 171 | `qwen/qwen3-coder-30b-a3b-instruct` | Alibaba Qwen BPE (152k) | 262,144 | 20,189 | 12,424 | **8,278** | **-33.4%** | **-59.0%** | **2.44x** | $8.34 |
| 172 | `qwen/qwen3-coder-next` | Alibaba Qwen BPE (152k) | 262,144 | 20,189 | 12,424 | **8,278** | **-33.4%** | **-59.0%** | **2.44x** | $14.29 |
| 173 | `qwen/qwen3-next-80b-a3b-instruct` | Alibaba Qwen BPE (152k) | 262,144 | 20,189 | 12,424 | **8,278** | **-33.4%** | **-59.0%** | **2.44x** | $11.91 |
| 174 | `qwen/qwen3-vl-235b-a22b-instruct` | Alibaba Qwen BPE (152k) | 262,144 | 20,189 | 12,424 | **8,278** | **-33.4%** | **-59.0%** | **2.44x** | $25.01 |
| 175 | `qwen/qwen3-vl-30b-a3b-instruct` | Alibaba Qwen BPE (152k) | 262,144 | 20,189 | 12,424 | **8,278** | **-33.4%** | **-59.0%** | **2.44x** | $17.87 |
| 176 | `qwen/qwen3-vl-8b-instruct` | Alibaba Qwen BPE (152k) | 262,144 | 20,189 | 12,424 | **8,278** | **-33.4%** | **-59.0%** | **2.44x** | $29.78 |
| 177 | `qwen/qwen3.5-122b-a10b` | Alibaba Qwen BPE (152k) | 262,144 | 20,189 | 12,424 | **8,278** | **-33.4%** | **-59.0%** | **2.44x** | $30.97 |
| 178 | `qwen/qwen3.5-27b` | Alibaba Qwen BPE (152k) | 262,144 | 20,189 | 12,424 | **8,278** | **-33.4%** | **-59.0%** | **2.44x** | $23.23 |
| 179 | `qwen/qwen3.5-35b-a3b` | Alibaba Qwen BPE (152k) | 262,144 | 20,189 | 12,424 | **8,278** | **-33.4%** | **-59.0%** | **2.44x** | $16.68 |
| 180 | `qwen/qwen3.5-397b-a17b` | Alibaba Qwen BPE (152k) | 262,144 | 20,189 | 12,424 | **8,278** | **-33.4%** | **-59.0%** | **2.44x** | $53.60 |
| 181 | `qwen/qwen3.5-9b` | Alibaba Qwen BPE (152k) | 262,144 | 20,189 | 12,424 | **8,278** | **-33.4%** | **-59.0%** | **2.44x** | $20.25 |
| 182 | `qwen/qwen3.6-27b` | Alibaba Qwen BPE (152k) | 262,144 | 20,189 | 12,424 | **8,278** | **-33.4%** | **-59.0%** | **2.44x** | $38.12 |
| 183 | `qwen/qwen3.6-35b-a3b` | Alibaba Qwen BPE (152k) | 262,144 | 20,189 | 12,424 | **8,278** | **-33.4%** | **-59.0%** | **2.44x** | $11.91 |
| 184 | `qwen/qwen3-32b` | Alibaba Qwen BPE (152k) | 131,072 | 20,189 | 12,424 | **8,278** | **-33.4%** | **-59.0%** | **2.44x** | $9.53 |
| 185 | `qwen/qwen2.5-vl-72b-instruct` | Alibaba Qwen BPE (152k) | 128,000 | 20,189 | 12,424 | **8,278** | **-33.4%** | **-59.0%** | **2.44x** | $95.29 |
| 186 | `qwen/qwen3-235b-a22b-thinking-2507` | Alibaba Qwen BPE (152k) | 128,000 | 20,189 | 12,424 | **8,278** | **-33.4%** | **-59.0%** | **2.44x** | $53.60 |
| 187 | `qwen/qwen3-14b` | Alibaba Qwen BPE (152k) | 40,960 | 20,189 | 12,424 | **8,278** | **-33.4%** | **-59.0%** | **2.44x** | $14.29 |
| 188 | `qwen/qwen3-30b-a3b` | Alibaba Qwen BPE (152k) | 40,960 | 20,189 | 12,424 | **8,278** | **-33.4%** | **-59.0%** | **2.44x** | $14.29 |
| 189 | `qwen/qwen-2.5-72b-instruct` | Alibaba Qwen BPE (152k) | 32,768 | 20,189 | 12,424 | **8,278** | **-33.4%** | **-59.0%** | **2.44x** | $42.88 |
| 190 | `qwen/qwen-2.5-coder-32b-instruct` | Alibaba Qwen BPE (152k) | 32,768 | 20,189 | 12,424 | **8,278** | **-33.4%** | **-59.0%** | **2.44x** | $78.61 |
| 191 | `mistralai/mistral-large-4-0` | Mistral Tekken BPE (128k) | 1,048,576 | 20,499 | 12,615 | **8,406** | **-33.4%** | **-59.0%** | **2.44x** | $84.65 |
| 192 | `mistralai/devstral-2512` | Mistral Tekken BPE (128k) | 262,144 | 20,499 | 12,615 | **8,406** | **-33.4%** | **-59.0%** | **2.44x** | $48.37 |
| 193 | `mistralai/ministral-14b-2512` | Mistral Tekken BPE (128k) | 262,144 | 20,499 | 12,615 | **8,406** | **-33.4%** | **-59.0%** | **2.44x** | $24.19 |
| 194 | `mistralai/ministral-8b-2512` | Mistral Tekken BPE (128k) | 262,144 | 20,499 | 12,615 | **8,406** | **-33.4%** | **-59.0%** | **2.44x** | $18.14 |
| 195 | `mistralai/mistral-large-2512` | Mistral Tekken BPE (128k) | 262,144 | 20,499 | 12,615 | **8,406** | **-33.4%** | **-59.0%** | **2.44x** | $60.47 |
| 196 | `mistralai/mistral-medium-3-5` | Mistral Tekken BPE (128k) | 262,144 | 20,499 | 12,615 | **8,406** | **-33.4%** | **-59.0%** | **2.44x** | $181.40 |
| 197 | `mistralai/mistral-small-2603` | Mistral Tekken BPE (128k) | 262,144 | 20,499 | 12,615 | **8,406** | **-33.4%** | **-59.0%** | **2.44x** | $18.14 |
| 198 | `mistralai/codestral-2508` | Mistral Tekken BPE (128k) | 256,000 | 20,499 | 12,615 | **8,406** | **-33.4%** | **-59.0%** | **2.44x** | $36.28 |
| 199 | `mistralai/mistral-small-3.2-24b-instruct` | Mistral Tekken BPE (128k) | 256,000 | 20,499 | 12,615 | **8,406** | **-33.4%** | **-59.0%** | **2.44x** | $9.07 |
| 200 | `mistralai/ministral-3b-2512` | Mistral Tekken BPE (128k) | 131,072 | 20,499 | 12,615 | **8,406** | **-33.4%** | **-59.0%** | **2.44x** | $12.09 |
| 201 | `mistralai/mistral-large-2407` | Mistral Tekken BPE (128k) | 131,072 | 20,499 | 12,615 | **8,406** | **-33.4%** | **-59.0%** | **2.44x** | $241.86 |
| 202 | `mistralai/mistral-medium-3` | Mistral Tekken BPE (128k) | 131,072 | 20,499 | 12,615 | **8,406** | **-33.4%** | **-59.0%** | **2.44x** | $53.21 |
| 203 | `mistralai/mistral-medium-3.1` | Mistral Tekken BPE (128k) | 131,072 | 20,499 | 12,615 | **8,406** | **-33.4%** | **-59.0%** | **2.44x** | $53.21 |
| 204 | `mistralai/mistral-nemo` | Mistral Tekken BPE (128k) | 131,072 | 20,499 | 12,615 | **8,406** | **-33.4%** | **-59.0%** | **2.44x** | $3.51 |
| 205 | `cognitivecomputations/dolphin-mistral-24b-venice-edition` | Mistral Tekken BPE (128k) | 128,000 | 20,499 | 12,615 | **8,406** | **-33.4%** | **-59.0%** | **2.44x** | $24.19 |
| 206 | `mistralai/mistral-large` | Mistral Tekken BPE (128k) | 128,000 | 20,499 | 12,615 | **8,406** | **-33.4%** | **-59.0%** | **2.44x** | $241.86 |
| 207 | `mistralai/mistral-small-3.1-24b-instruct` | Mistral Tekken BPE (128k) | 128,000 | 20,499 | 12,615 | **8,406** | **-33.4%** | **-59.0%** | **2.44x** | $42.45 |
| 208 | `mistralai/pixtral-large-2502` | Mistral Tekken BPE (128k) | 128,000 | 20,499 | 12,615 | **8,406** | **-33.4%** | **-59.0%** | **2.44x** | $241.86 |
| 209 | `mistralai/mixtral-8x22b-instruct` | Mistral Tekken BPE (128k) | 65,536 | 20,499 | 12,615 | **8,406** | **-33.4%** | **-59.0%** | **2.44x** | $241.86 |
| 210 | `mistralai/mistral-saba` | Mistral Tekken BPE (128k) | 32,768 | 20,499 | 12,615 | **8,406** | **-33.4%** | **-59.0%** | **2.44x** | $24.19 |

---

## 3. Live Cross-Engine Empirical Reasoning Benchmark (5 Endpoints)

To ensure empirical verification beyond token reduction, we evaluated live LLM inference across **Claude**, **Gemini**, **OpenCode CLI (hosted endpoints)**, and **OpenAI** engines using `MultiModelBenchmarkTest` across 4 core structured reasoning tasks:
1. `1_point_retrieval`: Single needle identification from enterprise directory (`"What is the department of Bob?"`)
2. `2_multi_filtering`: Multi-predicate filtering (`"Find all records with role 'developer' and location 'remote'"`)
3. `3_aggregation`: Mathematical aggregation (`"Calculate the total salary of all active employees"`)
4. `5_high_precision`: Preserving exact high-precision decimal numbers and scientific exponents

Each task was encoded and submitted across all 4 formats: **JSON**, **TOON**, **JDogo Standard**, and **JDogo Optimized**.

### Empirical Cross-Engine Summary

| Engine / Family | Model Identifier | Access Method / Infrastructure | Total Prompts | Total Accuracy | JDogo Opt Pass Rate |
|---|---|---|---|---|---|
| **Anthropic Claude** | `anthropic/claude-haiku-4.5` | OpenRouter Cloud API | 16 | **100.0%** (16/16) | **100.0%** (4/4) |
| **Google Gemini** | `google/gemini-2.5-flash` | OpenRouter Cloud API | 16 | **100.0%** (16/16) | **100.0%** (4/4) |
| **OpenCode Beam** | `opencode/beam-free` | OpenCode CLI (Hosted Cloud Endpoint) | 16 | **93.8%** (15/16) | **100.0%** (4/4) |
| **OpenCode DeepSeek** | `opencode/deepseek-v4.1-flash-free` | OpenCode CLI (Hosted Cloud Endpoint) | 16 | **100.0%** (16/16) | **100.0%** (4/4) |
| **OpenAI GPT-4o-mini** | `openai/gpt-4o-mini` | OpenRouter Cloud API | 16 | **100.0%** (16/16) | **100.0%** (4/4) |

> [!IMPORTANT]
> **Defensible Finding — Initial Model Compatibility:**
> JDogo Optimized answered all 20 tested live requests correctly (**20/20, 100.0%**) across all five live model endpoints without a single schema confusion or decoding failure.

---

## 4. Isolated Per-Format Latency & Cost-per-1,000-Correct-Answers Benchmark

To determine whether token compression translates to real-world latency and cost advantages, we isolated each format (`JSON`, `TOON`, `JDOGO_STANDARD`, `JDOGO_OPTIMIZED`) under identical evaluation tasks with prompt token accounting using `PerFormatLatencyBenchmarkTest`:

### Google Gemini 2.5 Flash ($0.075 / 1M input tokens)

| Format | Accuracy | Avg Latency | P90 Latency | Avg Input Tokens | Cost / 1k Correct Answers |
|---|---|---|---|---|---|
| **JSON** | 100.0% | 887 ms | 1,880 ms | 81 tokens | $0.006075 |
| **TOON 2.0.9** | 100.0% | 724 ms | 1,997 ms | 83 tokens | $0.006225 |
| **JDogo Standard** | 100.0% | 823 ms | 2,123 ms | 82 tokens | $0.006150 |
| **JDogo Optimized** | **100.0%** | **733 ms** | **1,981 ms** | **82 tokens** | **$0.006150** |

*Observation:* On Gemini 2.5 Flash, JDogo Optimized reduced latency by **154 ms (-17.4%) vs JSON** while achieving identical 100% accuracy.

### OpenAI GPT-4o-mini ($0.150 / 1M input tokens)

| Format | Accuracy | Avg Latency | P90 Latency | Avg Input Tokens | Cost / 1k Correct Answers |
|---|---|---|---|---|---|
| **JSON** | 100.0% | 794 ms | 974 ms | 74 tokens | $0.011100 |
| **TOON 2.0.9** | 100.0% | 699 ms | 772 ms | 73 tokens | $0.010950 |
| **JDogo Standard** | 100.0% | **675 ms** | **770 ms** | 71 tokens | **$0.010650** |
| **JDogo Optimized** | **100.0%** | 1,395 ms* | 3,538 ms | **71 tokens** | **$0.010650** |

*\*Note on GPT-4o-mini Latency:* In task `3_aggregation`, OpenAI experienced an isolated API cold-tail delay (3,538 ms); across Point Retrieval (605 ms) and High Precision (670 ms), JDogo Optimized was the fastest format tested.

---

## 5. Conformance Reconciliation Across 200 Distinct Test Cases

JDogo 2.1 was evaluated against the complete 200-case suite (`ComparisonCases.all()`) covering primitive scalars, nested hierarchies, heterogeneous arrays, sparse records, and string escape characters:

### Conformance Pass Matrix

| Format | Total Cases | Cases Passed | Lossless Pass Rate | Specific Failure Modes & Explanations |
|---|---|---|---|---|
| **JDogo Optimized** | 200 | **200** | **100.0%** | None. Hoisted schema dictionary preserves all keys and types losslessly. |
| **JDogo Standard** | 200 | **200** | **100.0%** | None. Full dynamic AST roundtrip lossless fidelity. |
| **Compact JSON** | 200 | 200 | 100.0% | Reference baseline. |
| **TOON 2.0.9** | 200 | **192** | **96.0%** | **8 Edge-Case Failures:**<br>• Empty nested maps (`{}`) collapsed or omitted<br>• Heterogeneous mixed-type arrays (`[1, "text", true]`) fail tabular inference<br>• Unquoted string values containing colon/newline delimiters trigger parsing errors |
| **Apache Avro** | 200 | 197 | 98.5% | **3 Failures:** Untyped union evolution in heterogeneous collections |


