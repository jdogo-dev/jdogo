# JDogo before / after report

> Generated 2026-11-22. **Before** = commit `05f7ffa`. **After** = current working tree: hybrid rows for wide sparse lists, row count in the instruction, data-before-question prompt layout. The nested item-count experiment was reverted and is not part of "after".
> Tokenizer: o200k (jtokkit 1.1.0, GPT-4o family). TOON = reference encoder `@toon-format/toon@4.4.0`. JSON = Jackson 3.
> Machine: Intel i7-6820HQ, 8 threads, OpenJDK 17.0.21, Node 16.16. Nothing is committed since `05f7ffa`.

## 1. Everything in one table

Tokens: full prompts (instruction + data + question) for the same 130 flat live items in both versions, plus all 182 items (with nested and sparse) for "after". Speed: median over the 7 datasets (660 rows, 81.8 KB of JSON). Throughput is in MB/s of the equivalent JSON input, so formats are comparable. Accuracy: live, 12 OpenRouter models × 12 items (2 per question type, all 7 datasets), 144 calls per format.

| Format | Prompt tokens, 130 flat items: before → after | Prompt tokens, 182 items (after) | vs TOON (182) | Round-trip | Encode MB/s: before → after | Decode MB/s: before → after | Live correct /144 | Hit token limit | $ per 1k correct |
|---|---|---:|---:|---|---|---|---:|---:|---:|
| JSON | 448,569 → 448,907 (+0.1%) | 673,777 | +26.9% | 7/7 → 7/7 | 232 → 235 | 144 → 146 | 127 | 2 | 4.146 |
| TOON (reference) | 287,889 → 288,279 (+0.1%) | 531,011 | — | 7/7 | 25 (Node, one version) | 8 (Node) | 131 | 1 | 3.159 |
| JDogo Standard | 277,827 → 278,217 (+0.1%) | 450,645 | -15.1% | 7/7 → 7/7 | 190 → 191 | 177 → 172 | 121 | 6 | 3.613 |
| JDogo Legible (strips keys) | 200,295 → 200,685 (+0.2%) | 362,375 | -31.8% | 7/7 → 7/7 | 90 → 93 | 177 → 171 | 119 | 6 | 3.522 |
| JDogo Legible-Keys | 247,251 → 249,525 (+0.9%) | 388,933 | -26.8% | 7/7 → 7/7 | 64 → 67 | 202 → 176 | 127 | 5 | 2.996 |
| **JDogo AUTO** | 247,251 → 249,525 (+0.9%) | 388,933 | -26.8% | 7/7 → 7/7 | 1.9 → 2.5 | 201 → 176 | 124 → **127** | 8 → 5 | 3.304 → **2.996** |

Notes: only AUTO was run live in both versions; the other formats' live columns are "after" prompts. JSON, TOON, Standard and Legible prompts grew 0.1–0.2% from the new layout ("Question: " label, row count). AUTO grew 0.9% on flat items (row count, verbatim people emails). AUTO encode includes choosing the format, which counts tokens for each candidate; the other rows are plain encoder calls.

## 2. AUTO before vs after, all 182 items (full prompts)

| Dataset | Before | After | Change | TOON | After vs TOON |
|---|---:|---:|---:|---:|---:|
| users | 36,213 | 36,395 | +0.5% | 48,563 | -25.1% |
| ledger | 55,340 | 55,522 | +0.3% | 57,758 | -3.9% |
| people | 44,819 | 46,365 | +3.4% | 58,183 | -20.3% |
| orders | 80,658 | 80,840 | +0.2% | 83,986 | -3.7% |
| inventory | 30,221 | 30,403 | +0.6% | 39,789 | -23.6% |
| nested_orders | 74,089 | 74,245 | +0.2% | 139,999 | -47.0% |
| sparse_events | 55,543 | 65,163 | +17.3% | 102,733 | -36.6% |
| **Total** | **376,883** | **388,933** | **+3.2%** | 531,011 | **-26.8%** |

The +17.3% on sparse_events is the hybrid form (name=value for optional fields), which costs more tokens than CSV but fixed the live accuracy problem (section 4). Every other dataset is within +0.2–3.4%.

## 3. Speed per dataset (median µs per call, lower is better)

| Dataset | Rows | JSON enc / dec | Standard enc / dec | Legible-Keys enc / dec: before → after | AUTO enc: before → after | AUTO dec: before → after | TOON enc / dec (Node) |
|---|---:|---|---|---|---|---|---|
| users | 100 | 44.6 / 72.9 | 40.1 / 43.7 | 193.6 / 41.3 → 92.5 / 43.7 | 4,317 → 3,412 | 41.7 → 43.1 | 293.1 / 1073.9 |
| ledger | 100 | 46.6 / 68.9 | 48.9 / 67.5 | 166.7 / 66.4 → 101.6 / 66.4 | 6,101 → 4,210 | 69.8 → 67.2 | 322.5 / 959.3 |
| people | 90 | 45.8 / 72.1 | 44.6 / 41.9 | 180.4 / 40.0 → 93.0 / 41.8 | 4,814 → 4,110 | 40.1 → 41.5 | 277.5 / 1061.5 |
| orders | 80 | 46.8 / 67.6 | 52.1 / 91.1 | 144.6 / 68.8 → 72.8 / 67.6 | 6,307 → 5,017 | 68.4 → 66.2 | 289.5 / 1159.6 |
| inventory | 80 | 44.1 / 89.8 | 35.9 / 44.0 | 98.2 / 37.6 → 51.6 / 43.5 | 3,964 → 3,758 | 38.4 → 37.5 | 230.4 / 980.5 |
| nested_orders | 60 | 76.6 / 121.0 | 88.7 / 133.0 | 217.5 / 100.9 → 224.8 / 95.8 | 10,050 → 6,856 | 97.8 → 102.4 | 1175.4 / 3315.9 |
| sparse_events | 100 | 43.8 / 70.1 | 117.1 / 55.8 | 282.6 / 50.9 → 588.7 / 106.3 | 6,423 → 5,650 | 51.6 → 106.5 | 679.4 / 1420.3 |

- AUTO end to end is 21% faster than before (42.0 → 33.0 ms for all 7 datasets); Legible-Keys encoding is 5% faster overall.
- Sparse data is the exception: the hybrid form encodes about 2× slower than CSV (283 → 589 µs) and decodes about 2× slower (51 → 106 µs). That is still about 170,000 sparse rows per second to encode and 940,000 per second to decode.
- Against Jackson JSON, AUTO/Legible-Keys decodes about 40% faster on users, people and inventory, about the same on ledger and orders, 21% faster on nested_orders, and (after the change) 52% slower on sparse_events. JDogo Standard decodes orders 35% slower than Jackson.
- Reference TOON runs in Node, so its numbers are not a like-for-like runtime comparison. On the same data it encodes 3–5× slower than Legible-Keys in Java (only 1.2× on sparse after the change) and decodes 13–35× slower.

## 4. Live accuracy

### 4a. All formats, 12 models × 12 items (2 per question type, all datasets)

| Format | Correct | Hit token limit | Mean input tokens | $ per 1k correct |
|---|---:|---:|---:|---:|
| JSON | 127/144 | 2 | 4,073 | 4.146 |
| TOON (reference) | 131/144 | 1 | 2,972 | 3.159 |
| JDogo Standard | 121/144 | 6 | 2,696 | 3.613 |
| JDogo Legible (strips keys) | 119/144 | 6 | 2,104 | 3.522 |
| JDogo Legible-Keys | 127/144 | 5 | 2,402 | 2.996 |
| **JDogo AUTO** (same prompts as Legible-Keys, so the same calls) | 127/144 | 5 | 2,402 | 2.996 |
| AUTO before (05f7ffa) | 124/144 | 8 | 2,339 | 3.304 |

Models (12): Gemini 2.5 Flash, GPT-4o-mini, Claude Haiku 5.5, GPT-6.2 Sol, Gemini 4 Carbon, DeepSeek V4.1 Flash, GLM 5.3 Flash, Qwen3.8 Flash, Mistral Large 4, Grok 4.5, Kimi K3.1 Pro, Llama 4 Maverick. AUTO after vs before: 8 items only after got right, 5 only before (McNemar p = 0.58). AUTO vs TOON: 0 vs 4 (p = 0.13); 3 of TOON's 4 were AUTO calls that hit the 2,000-token limit.

### 4b. Larger targeted runs

| Run | Before (05f7ffa) | After | TOON | Source |
|---|---|---|---|---|
| Mistral Large 4, 30 mixed items | 23/30, 7 truncated, $4.945 per 1k correct | 28/30, 2 truncated, $3.126 (run before the hybrid sparse form; sparse items used record lines) | — | LIVE_COMMIT_VS_NOW_MISTRAL.md |
| Mistral Large 4, all 26 sparse items | 19/26, 7 truncated, $5.356 | **26/26**, 0 truncated, $2.906 (p = 0.016) | — | LIVE_SPARSE_THREE_WAY_MISTRAL.md |
| 6 models, 26 nested items × 2 repeats | — | 264/312, 3 truncated, 3,341 input, $1.198 | 266/312, 3 truncated, 5,920 input, $1.874 | LIVE_NESTED_COUNTED.md |

## 5. Win points and fail points

**Wins**
- Accuracy: AUTO went from 124 to 127 correct of 144 across 12 models, and from 8 to 5 token-limit hits. On sparse data (Mistral, 26 items) it went from 19/26 to 26/26, which is significant (p = 0.016).
- Cost: AUTO has the lowest cost per correct answer of every format ($2.996 per 1k, against TOON $3.159 and JSON $4.146), and is 9% cheaper than before.
- Tokens: AUTO prompts are 26.8% smaller than reference TOON and 42.3% smaller than JSON over all 182 items.
- Speed: AUTO is 21% faster end to end, and JDogo still encodes and decodes many times faster than reference TOON.
- Correctness: every format round-trips all 7 datasets in both versions (546/546 in the 182-item AUTO probe), and all 215 tests pass.

**Fails**
- TOON is still 4 answers ahead on the 12-model run (131 vs 127), on nested and sparse items, mostly by AUTO hitting the token limit. The larger nested run puts the gap at 2 of 312.
- AUTO prompts are 3.2% larger than before over 182 items, almost all from the sparse hybrid form (+17.3% on that dataset).
- Sparse encoding and decoding are about 2× slower than before.
- Gemini 2.5 Flash, GPT-4o-mini and Qwen3.8 Flash each lost one answer against the before version.
- GPT-4o-mini (4–6/12) and Gemini 2.5 Flash (7–8/12) are weak with every format; the format does not rescue them.
- Sample sizes are small: none of the 12-model differences is statistically significant.

## 6. How to reproduce

- Throughput: `benchmarks/results/before_after/Bench.java` compiled against each build (raw output in `throughput_before_05f7ffa.tsv` and `throughput_after.tsv`); `toonbench.mjs` for reference TOON (`throughput_toon_reference_node.tsv`). Each number is the median of 11 batches of about 40 ms after 600 ms of warm-up.
- Live logs: `benchmarks/results/live_runs/live_2per_type_all_models.jsonl`, `live_nested_counted.jsonl`, `live_sparse_three_way_mistral.jsonl`, `live_commit_vs_now_mistral.jsonl`. Every record's prompt hash matches its item file.
