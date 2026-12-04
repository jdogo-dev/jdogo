# JDogo benchmark: results

Models that answered every case: **5** (gpt-6-luna, claude-haiku-5.5, qwen3.8-flash, gemini-3.8-flash, claude-sonnet-5.5). Billed so far: **$23.45**. Pooled numbers use the complete models only.

## Scorecard

| Feature | Compared | JDogo side | Other side | Verdict | Input tokens | Cost per correct answer |
|---|---|---|---|---|---|---|
| Reading tables | JDogo vs JSON | 98.4% | 99.7% | no significant difference (-1.4 pts, 95% CI -2.7 to 0.0) | -41% | $0.998 per 1,000 vs $1.268 per 1,000 |
| Reading tables | JDogo vs TOON 4.4 | 98.4% | 98.6% | no significant difference (-0.3 pts, 95% CI -2.0 to 1.5) | -27% | $0.998 per 1,000 vs $1.250 per 1,000 |
| ask() on reading questions | ask(), auto route vs JSON | 99.7% | 99.7% | no significant difference (+0.0 pts, 95% CI -0.7 to 0.7) | -57% | $0.738 per 1,000 vs $1.268 per 1,000 |
| Exact counts and totals | ask(), schema card vs JDogo | 100.0% | 88.8% | **better** by 11.2 pts (p=0.0) | -94% | $0.301 per 1,000 vs $5.515 per 1,000 |
| Counting by reading rows | JDogo vs TOON 4.4 | 88.8% | 88.8% | no significant difference (+0.0 pts, 95% CI -2.7 to 2.7) | -12% | $5.515 per 1,000 vs $6.187 per 1,000 |
| Timestamps and nulls | JDogo vs JSON | 84.9% | 85.3% | no significant difference (-0.4 pts, 95% CI -3.9 to 3.0) | -24% | $3.551 per 1,000 vs $4.059 per 1,000 |
| Timestamps and nulls | JDogo vs TOON 4.4 | 84.9% | 86.7% | no significant difference (-1.8 pts, 95% CI -5.1 to 1.5) | -19% | $3.551 per 1,000 vs $3.925 per 1,000 |
| ask() on time and null data | ask(), auto route vs JSON | 93.3% | 85.3% | **better** by 8.0 pts (p=0.0) | -59% | $1.397 per 1,000 vs $4.059 per 1,000 |
| Agent context sync | JDogo context vs JSON + JSON Patch | 100.0% | 100.0% | no significant difference (+0.0 pts, 95% CI 0.0 to 0.0) | -17% | $0.344 per 1,000 vs $0.220 per 1,000 |
| Model writes a table | writes JDogo vs writes JSON | 100.0% | 97.0% | no significant difference (+3.0 pts, 95% CI -0.3 to 6.3) | +13% | $1.674 per 1,000 vs $2.710 per 1,000 |

Accuracy counts an answer that never came (the model spent its whole output budget) as wrong; the block tables show those separately. Cost per correct answer is the billed cost of an arm divided by its correct answers; ask() auto includes the fallback call when the model asked for the rows. Input tokens compare the billed prompt tokens of the two arms.

## Reading tables (74 questions)

| Arm | Correct | No answer | Accurate when answered | Avg prompt tokens | Avg output tokens | Cached input | Cost per correct |
|---|---|---|---|---|---|---|---|
| TOON 4.4 | 365/370 (98.6%) | 3 | 99.5% | 3,414 | 243 | 58.0% | $1.250 per 1,000 |
| ask(), auto route (routes: {'rows': 177, 'compute': 193}) | 369/370 (99.7%) | 0 | 99.7% | 1,806 | 59 | 14.2% | $0.738 per 1,000 |
| JSON | 369/370 (99.7%) | 0 | 99.7% | 4,194 | 195 | 61.8% | $1.268 per 1,000 |
| JDogo | 364/370 (98.4%) | 0 | 98.4% | 2,493 | 172 | 55.0% | $0.998 per 1,000 |

| Paired comparison | Difference | 95% CI | McNemar p |
|---|---|---|---|
| JDOGO vs JSON | -1.4 pts | -2.7 to 0.0 | 0.125 |
| JDOGO vs TOON | -0.3 pts | -2.0 to 1.5 | 1.0 |
| ASK_AUTO vs JDOGO | +1.4 pts | 0.2 to 2.5 | 0.0625 |
| ASK_AUTO vs JSON | +0.0 pts | -0.7 to 0.7 | 1.0 |

## Counting and totals (50 questions)

| Arm | Correct | No answer | Accurate when answered | Avg prompt tokens | Avg output tokens | Cached input | Cost per correct |
|---|---|---|---|---|---|---|---|
| ask(), schema card | 250/250 (100.0%) | 0 | 100.0% | 513 | 40 | 21.6% | $0.301 per 1,000 |
| TOON 4.4 | 222/250 (88.8%) | 14 | 94.1% | 9,758 | 516 | 29.0% | $6.187 per 1,000 |
| JDogo | 222/250 (88.8%) | 12 | 93.3% | 8,546 | 423 | 31.2% | $5.515 per 1,000 |
| ask(), with rows | 244/250 (97.6%) | 0 | 97.6% | 8,767 | 64 | 31.7% | $4.376 per 1,000 |

| Paired comparison | Difference | 95% CI | McNemar p |
|---|---|---|---|
| JDOGO vs TOON | +0.0 pts | -2.7 to 2.7 | 1.0 |
| ASK_SCHEMA vs JDOGO | +11.2 pts | 7.3 to 15.1 | 0.0 |

## Timestamps and nulls (90 questions)

| Arm | Correct | No answer | Accurate when answered | Avg prompt tokens | Avg output tokens | Cached input | Cost per correct |
|---|---|---|---|---|---|---|---|
| TOON 4.4 | 390/450 (86.7%) | 29 | 92.6% | 8,613 | 554 | 55.4% | $3.925 per 1,000 |
| JSON | 384/450 (85.3%) | 31 | 91.6% | 9,263 | 553 | 58.2% | $4.059 per 1,000 |
| ask(), auto route (routes: {'compute': 260, 'rows': 190}) | 420/450 (93.3%) | 3 | 94.0% | 3,790 | 111 | 9.6% | $1.397 per 1,000 |
| ask(), schema card | 198/205 (96.6%) | 1 | 97.1% | 775 | 81 | 30.3% | $0.461 per 1,000 |
| JDogo | 382/450 (84.9%) | 35 | 92.0% | 7,019 | 559 | 54.8% | $3.551 per 1,000 |

| Paired comparison | Difference | 95% CI | McNemar p |
|---|---|---|---|
| JDOGO vs JSON | -0.4 pts | -3.9 to 3.0 | 0.8991 |
| JDOGO vs TOON | -1.8 pts | -5.1 to 1.5 | 0.3581 |
| ASK_SCHEMA vs JDOGO | +18.0 pts | 12.4 to 23.7 | 0.0 |
| ASK_AUTO vs JDOGO | +8.4 pts | 5.2 to 11.7 | 0.0 |
| ASK_AUTO vs JSON | +8.0 pts | 4.3 to 11.7 | 0.0 |

## Agent context sync (36 questions)

| Arm | Correct | No answer | Accurate when answered | Avg prompt tokens | Avg output tokens | Cached input | Cost per correct |
|---|---|---|---|---|---|---|---|
| JSON + JSON Patch | 180/180 (100.0%) | 0 | 100.0% | 479 | 49 | 40.5% | $0.220 per 1,000 |
| JDogo context | 180/180 (100.0%) | 0 | 100.0% | 399 | 44 | 0.0% | $0.344 per 1,000 |

| Paired comparison | Difference | 95% CI | McNemar p |
|---|---|---|---|
| JDOGO_CTX vs JSON_PATCH | +0.0 pts | 0.0 to 0.0 | 1.0 |

## Writing a table (20 tasks)

| Arm | Correct | No answer | Accurate when answered | Avg prompt tokens | Avg output tokens | Cached input | Cost per correct |
|---|---|---|---|---|---|---|---|
| writes JDogo | 100/100 (100.0%) | 0 | 100.0% | 665 | 501 | 1.7% | $1.674 per 1,000 |
| writes JSON | 97/100 (97.0%) | 0 | 97.0% | 588 | 831 | 0.0% | $2.710 per 1,000 |

| Paired comparison | Difference | 95% CI | McNemar p |
|---|---|---|---|
| JDOGO_OUT vs JSON_OUT | +3.0 pts | -0.3 to 6.3 | 0.25 |

## Timestamps and nulls by question type

Correct/total; answers that never came in brackets.

| Question type | JSON | TOON | JDogo | ask() auto | ask() schema |
|---|---|---|---|---|---|
| absent_count | 2/5 (1) | 2/5 (1) | 2/5 (1) | 5/5 | 5/5 |
| aggregate_lookup | 9/10 | 9/10 | 8/10 (1) | 8/10 |  |
| avg | 2/5 (2) | 2/5 (2) | 1/5 (3) | 4/5 | 4/5 (1) |
| constant | 5/5 | 5/5 | 5/5 | 5/5 |  |
| distinct_count | 5/10 (2) | 6/10 (2) | 7/10 (3) | 10/10 | 10/10 |
| filter_count | 16/20 (3) | 16/20 (3) | 16/20 (2) | 20/20 | 20/20 |
| lookup | 65/65 | 65/65 | 63/65 | 63/65 |  |
| max | 10/10 | 9/10 (1) | 10/10 | 10/10 | 10/10 |
| min | 4/5 (1) | 5/5 | 4/5 (1) | 5/5 | 5/5 |
| nested_count | 20/20 | 20/20 | 18/20 (1) | 16/20 (2) | 5/5 |
| nested_lookup | 14/15 | 15/15 | 15/15 | 15/15 |  |
| nested_null_count | 1/5 (1) | 3/5 (1) | 4/5 | 3/5 |  |
| nested_time_lookup | 5/5 | 5/5 | 5/5 | 3/5 |  |
| null_absent_count | 2/5 (1) | 3/5 (1) | 4/5 (1) | 5/5 | 5/5 |
| null_count | 42/50 (5) | 43/50 (4) | 46/50 (2) | 50/50 | 50/50 |
| null_vs_absent | 12/15 | 11/15 | 10/15 (1) | 10/15 (1) |  |
| null_vs_absent_count | 47/65 (9) | 48/65 (10) | 39/65 (14) | 55/65 | 34/40 |
| reverse_lookup | 5/5 | 4/5 | 4/5 | 4/5 |  |
| sum | 4/5 (1) | 3/5 (1) | 3/5 (1) | 5/5 | 5/5 |
| time_difference | 15/15 | 14/15 | 15/15 | 15/15 |  |
| time_extreme | 23/25 (2) | 24/25 (1) | 24/25 (1) | 25/25 |  |
| time_lookup | 25/25 | 24/25 | 25/25 | 25/25 |  |
| time_reverse_lookup | 15/15 | 15/15 | 14/15 (1) | 14/15 |  |
| time_window_count | 36/45 (3) | 39/45 (2) | 40/45 (2) | 45/45 | 45/45 |

## Why answers failed (ask() and table-writing arms)

- ASK_AUTO: wrong value: 17
- ASK_AUTO: NEED_ROWS: 14
- ASK_SCHEMA: wrong value: 5
- ASK_ROWS: Unknown column 'city': 5
- JSON_OUT: parse error: JSONDecodeError: 3
- ASK_SCHEMA: no expression: 1
- ASK_SCHEMA: no answer: 1
- ASK_ROWS: Unknown column 'zip': 1

## Per model

| Model | Complete | Billed | Reading tables | Counting and totals | Timestamps and nulls | Agent context sync | Writing a table |
|---|---|---|---|---|---|---|---|
| openai/gpt-6-luna | yes | $1.00 | TOON 4.4 73/74, ask(), auto route 74/74, JSON 74/74, JDogo 72/74 | ask(), schema card 50/50, TOON 4.4 45/50, JDogo 45/50, ask(), with rows 50/50 | TOON 4.4 80/90, JSON 76/90, ask(), auto route 83/90, ask(), schema card 39/41, JDogo 77/90 | JSON + JSON Patch 36/36, JDogo context 36/36 | writes JDogo 20/20, writes JSON 20/20 |
| anthropic/claude-haiku-5.5 | yes | $0.66 | TOON 4.4 74/74, JSON 74/74, ask(), auto route 74/74, JDogo 74/74 | ask(), schema card 50/50, TOON 4.4 46/50, ask(), with rows 47/50, JDogo 47/50 | TOON 4.4 82/90, ask(), auto route 84/90, ask(), schema card 37/41, JSON 83/90, JDogo 77/90 | JSON + JSON Patch 36/36, JDogo context 36/36 | writes JDogo 20/20, writes JSON 20/20 |
| qwen/qwen3.8-flash | yes | $1.20 | TOON 4.4 71/74, JSON 74/74, ask(), auto route 73/74, JDogo 73/74 | ask(), schema card 50/50, TOON 4.4 39/50, ask(), with rows 47/50, JDogo 40/50 | ask(), auto route 81/90, ask(), schema card 40/41, JSON 60/90, TOON 4.4 63/90, JDogo 62/90 | JSON + JSON Patch 36/36, JDogo context 36/36 | writes JSON 17/20, writes JDogo 20/20 |
| google/gemini-3.8-flash | yes | $8.52 | ask(), auto route 74/74, JSON 73/74, TOON 4.4 74/74, JDogo 72/74 | ask(), schema card 50/50, TOON 4.4 46/50, ask(), with rows 50/50, JDogo 45/50 | ask(), auto route 88/90, ask(), schema card 41/41, JSON 81/90, TOON 4.4 84/90, JDogo 86/90 | JDogo context 36/36, JSON + JSON Patch 36/36 | writes JDogo 20/20, writes JSON 20/20 |
| anthropic/claude-sonnet-5.5 | yes | $7.38 | ask(), auto route 74/74, TOON 4.4 73/74, JSON 74/74, JDogo 73/74 | ask(), schema card 50/50, TOON 4.4 46/50, ask(), with rows 50/50, JDogo 45/50 | ask(), auto route 84/90, ask(), schema card 41/41, TOON 4.4 81/90, JSON 84/90, JDogo 80/90 | JSON + JSON Patch 36/36, JDogo context 36/36 | writes JSON 20/20, writes JDogo 20/20 |
| openai/gpt-6.2-sol-pro | no | $4.69 | TOON 4.4 8/8, JSON 8/8, ask(), auto route 0/8 | ask(), schema card 18/18, TOON 4.4 16/17 | TOON 4.4 6/6, ask(), auto route 5/6, ask(), schema card 6/6, JSON 6/6 | JSON + JSON Patch 4/4, JDogo context 4/4 | writes JDogo 4/4, writes JSON 5/5 |
