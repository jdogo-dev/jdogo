# JDogo AUTO across versions: 05f7ffa → b67c622 → working tree

> Measured 2026-11-22, offline (no API calls). Each version was extracted with `git archive`, built on its own, and run through the same harness (`JDogoAI.optimize`, model `openai/gpt-4o-mini`, o200k tokens via jtokkit 1.1.0) on the same data: the 200 playground cases and the 182 live benchmark items (`scripts/live_test_items.json`, with their questions).
> 05f7ffa has no question-aware option, so it encodes without the question; the later versions use it, as AUTO does in the live runs.

## Tokens and round-trips

| | 05f7ffa | b67c622 | working tree | working tree + `plainCsv(true)` |
|---|---:|---:|---:|---:|
| 182 live prompts, total tokens | **376,883** | 388,933 | 388,933 | 388,093 |
| 182 live prompts, round-trip | 182/182 | 182/182 | 182/182 | 182/182 |
| 200 playground cases, AUTO tokens (payload + instruction) | **728,637** | 729,534 | 729,223 | 728,574 |
| 200 playground cases, round-trip | 200/200 | 200/200 | 200/200 | 200/200 |

Baselines on the same 182 prompts: JSON 673,777, TOON (reference) 531,011.

Per live dataset (26 prompts each):

| Dataset | JSON | TOON | CSV | 05f7ffa | b67c622 | working tree | + plainCsv |
|---|---:|---:|---:|---:|---:|---:|---:|
| users | 79,191 | 48,563 | 42,999 | 36,213 | 36,395 | 36,395 | 36,395 |
| ledger | 88,880 | 57,758 | 54,794 | 55,340 | 55,522 | 55,522 | **54,794** |
| people | 93,465 | 58,183 | 53,139 | 44,819 | 46,365 | 46,365 | 46,253 |
| orders | 117,006 | 83,986 | 79,306 | 80,658 | 80,840 | 80,840 | 80,840 |
| inventory | 70,365 | 39,789 | 37,345 | 30,221 | 30,403 | 30,403 | 30,403 |
| nested_orders | 137,087 | 139,999 | — | 74,089 | 74,245 | 74,245 | 74,245 |
| sparse_events | 87,783 | 102,733 | 55,023 | **55,543** | 65,163 | 65,163 | 65,163 |

## What changed, and why

- **05f7ffa → b67c622: +3.2% input tokens on the live prompts.** Three deliberate changes, each made after a live failure:
  - sparse rows as `@:` hybrid rows instead of a CSV table full of empty cells: +9,620 tokens on sparse_events;
  - the instruction names the row count: about +7 tokens per prompt;
  - columns the question quotes are kept verbatim (people: +59 tokens per prompt).
- **b67c622 → working tree: the 182 live prompts are byte-for-byte the same.** The SDK ports, test vectors and benchmark-script changes do not alter what Java sends. On the playground, AUTO is 311 tokens smaller, because small tables no longer carry the fixed 22-token instruction; 17 cases moved from a JSON fallback to a JDogo table.
- **`plainCsv(true)`, opt-in:** a further 840 tokens off the live prompts (all of ledger, a few people prompts) and 649 off the playground, with every round-trip intact.

## Is the direction right? The live evidence already on file

The extra input tokens were traded for accuracy. Only one model has been compared head to head, so this is a direction, not a verdict:

| Run (Mistral Large 4) | 05f7ffa AUTO | later AUTO | Source |
|---|---|---|---|
| 30 mixed items | 77% (23/30), 7 empty or truncated, 1,062 output tokens per call, $4.95 per 1k correct | **93% (28/30)**, 2 truncated, 568 output tokens, **$3.13 per 1k correct** | `LIVE_COMMIT_VS_NOW_MISTRAL.md` |
| 26 sparse items | 73% (19/26), 7 truncated | **100% (26/26)** with hybrid rows | `LIVE_SPARSE_THREE_WAY_MISTRAL.md` |

On that model, about 10% more input tokens halved the output and reasoning tokens. Those cost more per token, so cost per correct answer fell by about 37%.

## Encode and decode speed (µs per call, median of 41 × 20 calls)

| Dataset | 05f7ffa | b67c622 | working tree |
|---|---|---|---|
| users | 387 / 76 | 201 / 73 | 233 / 92 |
| ledger | 226 / 105 | 144 / 113 | 122 / 106 |
| people | 326 / 63 | 162 / 57 | 159 / 60 |
| orders | 208 / 92 | 103 / 87 | 107 / 92 |
| inventory | 172 / 63 | 77 / 53 | 80 / 56 |
| nested_orders | 314 / 173 | 243 / 104 | 302 / 135 |
| sparse_events | 343 / 74 | 692 / 221 | 445 / 113 |

Encoding flat tables got about 2× faster from 05f7ffa to b67c622. Every other difference is within this machine's run-to-run noise (up to about 40%). The working tree did not change the Java encoder or decoder, apart from a flag check.
