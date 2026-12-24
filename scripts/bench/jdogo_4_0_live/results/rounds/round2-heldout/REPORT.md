# JDogo adaptive MCP proxy: live agent benchmark

Built 2026-12-08 13:25 from `results/raw_runs.jsonl` (220 runs). Every figure below is computed from that file by `report.py`.

Agents are the local CLIs on the user's own accounts (Claude Code, Codex, Gemini CLI), each answering through one MCP server. Multi-turn tasks resume the same CLI session, so earlier turns are re-sent and billed. One MCP stack per run stays alive across the CLI's invocations, as in an interactive session.

**Cost source per model:** codex: tokens x list price (results/prices.json)

Input tokens include each CLI's own system prompt and tool definitions, re-sent every agent turn; they are large and the same in every arm. Tool-output tokens are what the MCP layer sent, counted with o200k_base (an estimate for Claude and Gemini).

### All runs

| Group | Arm | Runs | Correct | Input tokens | Output tokens | Tool-output tokens (o200k) | Cost USD | Avg agent turns | Avg tool calls | Avg latency s | Cost per correct task | vs raw_json | vs fair_json_query |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| all | raw_json | 20 | 19 (95%) | 11,420,792 | 21,869 | 2,235,333 | $1.7219 | 2.3 | 3.0 | 25 | $0.0906 | — | +37.1% |
| all | fair_json_query | 20 | 17 (85%) | 7,871,532 | 20,701 | 51,258 | $1.1237 | 2.3 | 4.1 | 26 | $0.0661 | -27.1% | — |
| all | toon | 20 | 20 (100%) | 10,169,670 | 29,371 | 1,516,707 | $1.4847 | 2.3 | 3.0 | 24 | $0.0742 | -18.1% | +12.3% |
| all | jdogo_3_0 | 20 | 18 (90%) | 12,099,865 | 23,993 | 1,319,610 | $1.8013 | 2.3 | 2.6 | 23 | $0.1001 | +10.4% | +51.4% |
| all | jdogo_4_0_rc | 20 | 19 (95%) | 8,009,624 | 23,388 | 248,810 | $0.9856 | 2.3 | 6.7 | 28 | $0.0519 | -42.8% | -21.5% |
| all | gcf | 20 | 20 (100%) | 10,206,320 | 30,939 | 1,533,264 | $1.5226 | 2.3 | 3.0 | 27 | $0.0761 | -16.0% | +15.2% |
| all | json_query_delta | 20 | 19 (95%) | 7,501,591 | 21,910 | 60,663 | $1.0185 | 2.3 | 4.1 | 25 | $0.0536 | -40.9% | -18.9% |
| all | json_unified | 20 | 18 (90%) | 8,076,767 | 21,545 | 44,147 | $0.9808 | 2.3 | 4.3 | 25 | $0.0545 | -39.9% | -17.6% |
| all | json_unified_delta | 20 | 19 (95%) | 7,877,369 | 23,067 | 75,743 | $0.9032 | 2.3 | 4.6 | 26 | $0.0475 | -47.5% | -28.1% |
| all | jdogo_no_delta | 20 | 19 (95%) | 8,412,129 | 21,933 | 293,383 | $1.0096 | 2.3 | 7.1 | 28 | $0.0531 | -41.4% | -19.6% |
| all | jdogo_no_lazy | 20 | 18 (90%) | 10,712,028 | 21,657 | 1,086,316 | $1.3867 | 2.3 | 3.7 | 25 | $0.0770 | -15.0% | +16.5% |

### By model

| Group | Arm | Runs | Correct | Input tokens | Output tokens | Tool-output tokens (o200k) | Cost USD | Avg agent turns | Avg tool calls | Avg latency s | Cost per correct task | vs raw_json | vs fair_json_query |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| codex | raw_json | 20 | 19 (95%) | 11,420,792 | 21,869 | 2,235,333 | $1.7219 | 2.3 | 3.0 | 25 | $0.0906 | — | +37.1% |
| codex | fair_json_query | 20 | 17 (85%) | 7,871,532 | 20,701 | 51,258 | $1.1237 | 2.3 | 4.1 | 26 | $0.0661 | -27.1% | — |
| codex | toon | 20 | 20 (100%) | 10,169,670 | 29,371 | 1,516,707 | $1.4847 | 2.3 | 3.0 | 24 | $0.0742 | -18.1% | +12.3% |
| codex | jdogo_3_0 | 20 | 18 (90%) | 12,099,865 | 23,993 | 1,319,610 | $1.8013 | 2.3 | 2.6 | 23 | $0.1001 | +10.4% | +51.4% |
| codex | jdogo_4_0_rc | 20 | 19 (95%) | 8,009,624 | 23,388 | 248,810 | $0.9856 | 2.3 | 6.7 | 28 | $0.0519 | -42.8% | -21.5% |
| codex | gcf | 20 | 20 (100%) | 10,206,320 | 30,939 | 1,533,264 | $1.5226 | 2.3 | 3.0 | 27 | $0.0761 | -16.0% | +15.2% |
| codex | json_query_delta | 20 | 19 (95%) | 7,501,591 | 21,910 | 60,663 | $1.0185 | 2.3 | 4.1 | 25 | $0.0536 | -40.9% | -18.9% |
| codex | json_unified | 20 | 18 (90%) | 8,076,767 | 21,545 | 44,147 | $0.9808 | 2.3 | 4.3 | 25 | $0.0545 | -39.9% | -17.6% |
| codex | json_unified_delta | 20 | 19 (95%) | 7,877,369 | 23,067 | 75,743 | $0.9032 | 2.3 | 4.6 | 26 | $0.0475 | -47.5% | -28.1% |
| codex | jdogo_no_delta | 20 | 19 (95%) | 8,412,129 | 21,933 | 293,383 | $1.0096 | 2.3 | 7.1 | 28 | $0.0531 | -41.4% | -19.6% |
| codex | jdogo_no_lazy | 20 | 18 (90%) | 10,712,028 | 21,657 | 1,086,316 | $1.3867 | 2.3 | 3.7 | 25 | $0.0770 | -15.0% | +16.5% |

### By workload and task

| Group | Arm | Runs | Correct | Input tokens | Output tokens | Tool-output tokens (o200k) | Cost USD | Avg agent turns | Avg tool calls | Avg latency s | Cost per correct task | vs raw_json | vs fair_json_query |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| h_auth / sec_top_failed_ip | raw_json | 1 | 1 (100%) | 86,182 | 252 | 200,106 | $0.0226 | 1.0 | 2.0 | 17 | $0.0226 | — | +194.7% |
| h_auth / sec_top_failed_ip | fair_json_query | 1 | 1 (100%) | 56,953 | 238 | 295 | $0.0077 | 1.0 | 2.0 | 12 | $0.0077 | -66.1% | — |
| h_auth / sec_top_failed_ip | toon | 1 | 1 (100%) | 101,749 | 269 | 148,106 | $0.0327 | 1.0 | 2.0 | 15 | $0.0327 | +44.5% | +325.7% |
| h_auth / sec_top_failed_ip | jdogo_3_0 | 1 | 1 (100%) | 105,118 | 268 | 132,212 | $0.0326 | 1.0 | 2.0 | 14 | $0.0326 | +44.3% | +325.1% |
| h_auth / sec_top_failed_ip | jdogo_4_0_rc | 1 | 1 (100%) | 59,682 | 238 | 1,100 | $0.0087 | 1.0 | 3.0 | 17 | $0.0087 | -61.5% | +13.4% |
| h_auth / sec_top_failed_ip | gcf | 1 | 1 (100%) | 104,443 | 295 | 144,118 | $0.0343 | 1.0 | 2.0 | 19 | $0.0343 | +51.6% | +346.6% |
| h_auth / sec_top_failed_ip | json_query_delta | 1 | 1 (100%) | 61,487 | 243 | 295 | $0.0094 | 1.0 | 2.0 | 13 | $0.0094 | -58.3% | +22.9% |
| h_auth / sec_top_failed_ip | json_unified | 1 | 1 (100%) | 80,888 | 384 | 353 | $0.0120 | 1.0 | 4.0 | 17 | $0.0120 | -46.8% | +56.8% |
| h_auth / sec_top_failed_ip | json_unified_delta | 1 | 1 (100%) | 56,756 | 249 | 295 | $0.0075 | 1.0 | 2.0 | 15 | $0.0075 | -66.7% | -1.8% |
| h_auth / sec_top_failed_ip | jdogo_no_delta | 1 | 1 (100%) | 72,800 | 374 | 1,278 | $0.0133 | 1.0 | 4.0 | 16 | $0.0133 | -41.4% | +72.7% |
| h_auth / sec_top_failed_ip | jdogo_no_lazy | 1 | 1 (100%) | 145,191 | 508 | 132,251 | $0.0370 | 1.0 | 3.0 | 20 | $0.0370 | +63.3% | +381.2% |
| h_auth / sec_users_from_ip | raw_json | 1 | 1 (100%) | 86,192 | 218 | 200,106 | $0.0225 | 1.0 | 2.0 | 13 | $0.0225 | — | +119.1% |
| h_auth / sec_users_from_ip | fair_json_query | 1 | 1 (100%) | 56,973 | 238 | 205 | $0.0103 | 1.0 | 2.0 | 20 | $0.0103 | -54.4% | — |
| h_auth / sec_users_from_ip | toon | 1 | 1 (100%) | 101,824 | 272 | 148,106 | $0.0308 | 1.0 | 2.0 | 14 | $0.0308 | +37.2% | +200.7% |
| h_auth / sec_users_from_ip | jdogo_3_0 | 1 | 1 (100%) | 105,161 | 292 | 132,212 | $0.0346 | 1.0 | 2.0 | 15 | $0.0346 | +54.1% | +237.8% |
| h_auth / sec_users_from_ip | jdogo_4_0_rc | 1 | 1 (100%) | 190,998 | 1,174 | 106,539 | $0.0314 | 1.0 | 32.0 | 39 | $0.0314 | +39.6% | +206.0% |
| h_auth / sec_users_from_ip | gcf | 1 | 1 (100%) | 104,420 | 244 | 144,118 | $0.0322 | 1.0 | 2.0 | 61 | $0.0322 | +43.3% | +214.0% |
| h_auth / sec_users_from_ip | json_query_delta | 1 | 1 (100%) | 81,359 | 385 | 261 | $0.0215 | 1.0 | 4.0 | 38 | $0.0215 | -4.3% | +109.8% |
| h_auth / sec_users_from_ip | json_unified | 1 | 1 (100%) | 81,083 | 442 | 261 | $0.0150 | 1.0 | 4.0 | 23 | $0.0150 | -33.4% | +45.8% |
| h_auth / sec_users_from_ip | json_unified_delta | 1 | 1 (100%) | 81,056 | 423 | 261 | $0.0184 | 1.0 | 4.0 | 24 | $0.0184 | -18.3% | +79.1% |
| h_auth / sec_users_from_ip | jdogo_no_delta | 1 | 1 (100%) | 155,527 | 1,051 | 106,459 | $0.0288 | 1.0 | 30.0 | 43 | $0.0288 | +28.4% | +181.3% |
| h_auth / sec_users_from_ip | jdogo_no_lazy | 1 | 1 (100%) | 138,263 | 490 | 132,248 | $0.0348 | 1.0 | 3.0 | 24 | $0.0348 | +54.9% | +239.4% |
| h_fin / fin_avg_pending_usd | raw_json | 1 | 1 (100%) | 64,456 | 193 | 140,340 | $0.0169 | 1.0 | 2.0 | 12 | $0.0169 | — | +162.8% |
| h_fin / fin_avg_pending_usd | fair_json_query | 1 | 1 (100%) | 54,234 | 192 | 207 | $0.0064 | 1.0 | 2.0 | 13 | $0.0064 | -61.9% | — |
| h_fin / fin_avg_pending_usd | toon | 1 | 1 (100%) | 81,822 | 252 | 91,892 | $0.0263 | 1.0 | 2.0 | 12 | $0.0263 | +55.6% | +308.8% |
| h_fin / fin_avg_pending_usd | jdogo_3_0 | 1 | 1 (100%) | 82,069 | 267 | 88,960 | $0.0264 | 1.0 | 2.0 | 14 | $0.0264 | +56.0% | +310.0% |
| h_fin / fin_avg_pending_usd | jdogo_4_0_rc | 1 | 1 (100%) | 55,983 | 198 | 320 | $0.0099 | 1.0 | 2.0 | 15 | $0.0099 | -41.3% | +54.1% |
| h_fin / fin_avg_pending_usd | gcf | 1 | 1 (100%) | 83,313 | 268 | 92,336 | $0.0271 | 1.0 | 2.0 | 13 | $0.0271 | +60.5% | +321.9% |
| h_fin / fin_avg_pending_usd | json_query_delta | 1 | 1 (100%) | 44,326 | 170 | 207 | $0.0060 | 1.0 | 2.0 | 11 | $0.0060 | -64.4% | -6.4% |
| h_fin / fin_avg_pending_usd | json_unified | 1 | 1 (100%) | 44,573 | 172 | 207 | $0.0083 | 1.0 | 2.0 | 11 | $0.0083 | -50.6% | +29.7% |
| h_fin / fin_avg_pending_usd | json_unified_delta | 1 | 1 (100%) | 44,587 | 184 | 207 | $0.0087 | 1.0 | 2.0 | 10 | $0.0087 | -48.8% | +34.7% |
| h_fin / fin_avg_pending_usd | jdogo_no_delta | 1 | 1 (100%) | 55,701 | 177 | 317 | $0.0072 | 1.0 | 2.0 | 13 | $0.0072 | -57.3% | +12.2% |
| h_fin / fin_avg_pending_usd | jdogo_no_lazy | 1 | 1 (100%) | 147,744 | 421 | 44,724 | $0.0319 | 1.0 | 4.0 | 21 | $0.0319 | +88.7% | +395.9% |
| h_fin / fin_disputed_accounts | raw_json | 1 | 1 (100%) | 66,946 | 169 | 140,340 | $0.0177 | 1.0 | 2.0 | 10 | $0.0177 | — | +161.4% |
| h_fin / fin_disputed_accounts | fair_json_query | 1 | 1 (100%) | 46,719 | 157 | 203 | $0.0068 | 1.0 | 2.0 | 10 | $0.0068 | -61.7% | — |
| h_fin / fin_disputed_accounts | toon | 1 | 1 (100%) | 84,239 | 192 | 91,892 | $0.0270 | 1.0 | 2.0 | 10 | $0.0270 | +52.3% | +298.2% |
| h_fin / fin_disputed_accounts | jdogo_3_0 | 1 | 1 (100%) | 84,582 | 229 | 88,960 | $0.0355 | 1.0 | 2.0 | 13 | $0.0355 | +100.7% | +424.6% |
| h_fin / fin_disputed_accounts | jdogo_4_0_rc | 1 | 1 (100%) | 129,305 | 771 | 56,734 | $0.0165 | 1.0 | 23.0 | 29 | $0.0165 | -6.5% | +144.5% |
| h_fin / fin_disputed_accounts | gcf | 1 | 1 (100%) | 85,749 | 208 | 92,336 | $0.0278 | 1.0 | 2.0 | 14 | $0.0278 | +57.2% | +310.9% |
| h_fin / fin_disputed_accounts | json_query_delta | 1 | 1 (100%) | 46,798 | 172 | 203 | $0.0069 | 1.0 | 2.0 | 10 | $0.0069 | -60.9% | +2.3% |
| h_fin / fin_disputed_accounts | json_unified | 1 | 1 (100%) | 46,214 | 165 | 203 | $0.0180 | 1.0 | 2.0 | 10 | $0.0180 | +1.6% | +165.6% |
| h_fin / fin_disputed_accounts | json_unified_delta | 1 | 1 (100%) | 46,223 | 176 | 203 | $0.0067 | 1.0 | 2.0 | 10 | $0.0067 | -61.9% | -0.5% |
| h_fin / fin_disputed_accounts | jdogo_no_delta | 1 | 1 (100%) | 143,844 | 857 | 95,055 | $0.0279 | 1.0 | 19.0 | 34 | $0.0279 | +57.5% | +311.7% |
| h_fin / fin_disputed_accounts | jdogo_no_lazy | 1 | 1 (100%) | 118,260 | 455 | 88,996 | $0.0307 | 1.0 | 3.0 | 21 | $0.0307 | +73.4% | +353.2% |
| h_fin / fin_sum_travel | raw_json | 1 | 1 (100%) | 65,440 | 252 | 140,340 | $0.0258 | 1.0 | 2.0 | 13 | $0.0258 | — | +43.1% |
| h_fin / fin_sum_travel | fair_json_query | 1 | 1 (100%) | 77,645 | 510 | 276 | $0.0181 | 1.0 | 6.0 | 21 | $0.0181 | -30.1% | — |
| h_fin / fin_sum_travel | toon | 1 | 1 (100%) | 81,869 | 262 | 91,892 | $0.0264 | 1.0 | 2.0 | 12 | $0.0264 | +2.1% | +46.2% |
| h_fin / fin_sum_travel | jdogo_3_0 | 1 | 1 (100%) | 82,246 | 361 | 88,960 | $0.0450 | 1.0 | 2.0 | 15 | $0.0450 | +74.2% | +149.3% |
| h_fin / fin_sum_travel | jdogo_4_0_rc | 1 | 1 (100%) | 56,049 | 224 | 340 | $0.0094 | 1.0 | 2.0 | 15 | $0.0094 | -63.7% | -48.1% |
| h_fin / fin_sum_travel | gcf | 1 | 1 (100%) | 83,387 | 304 | 92,336 | $0.0357 | 1.0 | 2.0 | 14 | $0.0357 | +38.0% | +97.5% |
| h_fin / fin_sum_travel | json_query_delta | 1 | 1 (100%) | 56,320 | 393 | 324 | $0.0081 | 1.0 | 4.0 | 19 | $0.0081 | -68.8% | -55.3% |
| h_fin / fin_sum_travel | json_unified | 1 | 1 (100%) | 78,492 | 418 | 222 | $0.0118 | 1.0 | 3.0 | 17 | $0.0118 | -54.5% | -34.9% |
| h_fin / fin_sum_travel | json_unified_delta | 1 | 1 (100%) | 93,121 | 552 | 276 | $0.0234 | 1.0 | 6.0 | 21 | $0.0234 | -9.4% | +29.6% |
| h_fin / fin_sum_travel | jdogo_no_delta | 1 | 1 (100%) | 55,828 | 222 | 346 | $0.0173 | 1.0 | 2.0 | 14 | $0.0173 | -33.1% | -4.2% |
| h_fin / fin_sum_travel | jdogo_no_lazy | 1 | 1 (100%) | 177,670 | 487 | 44,753 | $0.0339 | 1.0 | 4.0 | 22 | $0.0339 | +31.3% | +88.0% |
| h_fin / fin_top_category | raw_json | 1 | 1 (100%) | 64,805 | 308 | 140,340 | $0.0177 | 1.0 | 2.0 | 14 | $0.0177 | — | +44.2% |
| h_fin / fin_top_category | fair_json_query | 1 | 1 (100%) | 77,916 | 468 | 518 | $0.0123 | 1.0 | 5.0 | 21 | $0.0123 | -30.6% | — |
| h_fin / fin_top_category | toon | 1 | 1 (100%) | 82,096 | 352 | 91,892 | $0.0269 | 1.0 | 2.0 | 16 | $0.0269 | +52.2% | +119.4% |
| h_fin / fin_top_category | jdogo_3_0 | 1 | 1 (100%) | 82,304 | 357 | 88,960 | $0.0286 | 1.0 | 2.0 | 15 | $0.0286 | +61.8% | +133.2% |
| h_fin / fin_top_category | jdogo_4_0_rc | 1 | 1 (100%) | 68,380 | 336 | 553 | $0.0091 | 1.0 | 3.0 | 15 | $0.0091 | -48.4% | -25.6% |
| h_fin / fin_top_category | gcf | 1 | 1 (100%) | 83,520 | 319 | 92,336 | $0.0293 | 1.0 | 2.0 | 13 | $0.0293 | +65.5% | +138.6% |
| h_fin / fin_top_category | json_query_delta | 1 | 1 (100%) | 79,886 | 458 | 1,449 | $0.0108 | 1.0 | 5.0 | 18 | $0.0108 | -39.0% | -12.1% |
| h_fin / fin_top_category | json_unified | 1 | 1 (100%) | 89,868 | 544 | 705 | $0.0114 | 1.0 | 6.0 | 20 | $0.0114 | -35.8% | -7.5% |
| h_fin / fin_top_category | json_unified_delta | 1 | 1 (100%) | 77,394 | 449 | 395 | $0.0123 | 1.0 | 4.0 | 18 | $0.0123 | -30.7% | -0.1% |
| h_fin / fin_top_category | jdogo_no_delta | 1 | 1 (100%) | 150,496 | 687 | 43,150 | $0.0413 | 1.0 | 14.0 | 27 | $0.0413 | +133.4% | +236.5% |
| h_fin / fin_top_category | jdogo_no_lazy | 1 | 1 (100%) | 146,110 | 593 | 88,998 | $0.0327 | 1.0 | 3.0 | 21 | $0.0327 | +84.7% | +166.3% |
| h_flags / small_flag | raw_json | 1 | 1 (100%) | 31,837 | 94 | 123 | $0.0042 | 1.0 | 1.0 | 8 | $0.0042 | — | -27.7% |
| h_flags / small_flag | fair_json_query | 1 | 1 (100%) | 31,833 | 101 | 123 | $0.0058 | 1.0 | 1.0 | 9 | $0.0058 | +38.2% | — |
| h_flags / small_flag | toon | 1 | 1 (100%) | 31,843 | 101 | 123 | $0.0043 | 1.0 | 1.0 | 10 | $0.0043 | +1.0% | -27.0% |
| h_flags / small_flag | jdogo_3_0 | 1 | 1 (100%) | 32,131 | 99 | 123 | $0.0062 | 1.0 | 1.0 | 8 | $0.0062 | +47.9% | +7.0% |
| h_flags / small_flag | jdogo_4_0_rc | 1 | 1 (100%) | 32,301 | 99 | 123 | $0.0064 | 1.0 | 1.0 | 8 | $0.0064 | +52.0% | +10.0% |
| h_flags / small_flag | gcf | 1 | 1 (100%) | 31,802 | 101 | 75 | $0.0042 | 1.0 | 1.0 | 9 | $0.0042 | +0.0% | -27.7% |
| h_flags / small_flag | json_query_delta | 1 | 1 (100%) | 31,865 | 115 | 123 | $0.0059 | 1.0 | 1.0 | 18 | $0.0059 | +40.6% | +1.7% |
| h_flags / small_flag | json_unified | 1 | 1 (100%) | 31,843 | 92 | 123 | $0.0059 | 1.0 | 1.0 | 7 | $0.0059 | +40.3% | +1.5% |
| h_flags / small_flag | json_unified_delta | 1 | 1 (100%) | 31,851 | 101 | 123 | $0.0058 | 1.0 | 1.0 | 10 | $0.0058 | +38.7% | +0.3% |
| h_flags / small_flag | jdogo_no_delta | 1 | 1 (100%) | 32,209 | 96 | 123 | $0.0061 | 1.0 | 1.0 | 7 | $0.0061 | +43.7% | +3.9% |
| h_flags / small_flag | jdogo_no_lazy | 1 | 1 (100%) | 32,179 | 90 | 123 | $0.0062 | 1.0 | 1.0 | 8 | $0.0062 | +48.0% | +7.1% |
| h_incidents / small_sev1 | raw_json | 1 | 1 (100%) | 31,921 | 101 | 183 | $0.0043 | 1.0 | 1.0 | 9 | $0.0043 | — | -28.2% |
| h_incidents / small_sev1 | fair_json_query | 1 | 1 (100%) | 31,917 | 102 | 183 | $0.0060 | 1.0 | 1.0 | 8 | $0.0060 | +39.3% | — |
| h_incidents / small_sev1 | toon | 1 | 1 (100%) | 31,929 | 102 | 183 | $0.0043 | 1.0 | 1.0 | 8 | $0.0043 | +0.3% | -28.0% |
| h_incidents / small_sev1 | jdogo_3_0 | 1 | 1 (100%) | 32,209 | 100 | 183 | $0.0045 | 1.0 | 1.0 | 7 | $0.0045 | +3.7% | -25.5% |
| h_incidents / small_sev1 | jdogo_4_0_rc | 1 | 1 (100%) | 32,344 | 101 | 183 | $0.0046 | 1.0 | 1.0 | 8 | $0.0046 | +7.0% | -23.2% |
| h_incidents / small_sev1 | gcf | 1 | 1 (100%) | 31,843 | 102 | 124 | $0.0058 | 1.0 | 1.0 | 7 | $0.0058 | +34.8% | -3.2% |
| h_incidents / small_sev1 | json_query_delta | 1 | 1 (100%) | 31,907 | 91 | 183 | $0.0076 | 1.0 | 1.0 | 8 | $0.0076 | +74.3% | +25.1% |
| h_incidents / small_sev1 | json_unified | 1 | 1 (100%) | 31,917 | 102 | 183 | $0.0043 | 1.0 | 1.0 | 8 | $0.0043 | +0.0% | -28.2% |
| h_incidents / small_sev1 | json_unified_delta | 1 | 1 (100%) | 31,935 | 102 | 183 | $0.0061 | 1.0 | 1.0 | 8 | $0.0061 | +39.7% | +0.3% |
| h_incidents / small_sev1 | jdogo_no_delta | 1 | 1 (100%) | 32,285 | 93 | 183 | $0.0045 | 1.0 | 1.0 | 7 | $0.0045 | +4.7% | -24.9% |
| h_incidents / small_sev1 | jdogo_no_lazy | 1 | 1 (100%) | 32,275 | 102 | 183 | $0.0064 | 1.0 | 1.0 | 8 | $0.0064 | +47.6% | +5.9% |
| h_longpoll / longpoll_changes | raw_json | 1 | 1 (100%) | 9,346,242 | 16,544 | 174,327 | $1.1621 | 21.0 | 21.0 | 238 | $1.1621 | — | n/a |
| h_longpoll / longpoll_changes | fair_json_query | 1 | 0 (0%) | 6,113,908 | 13,892 | 9,737 | $0.8591 | 21.0 | 22.0 | 194 | no correct run | n/a | — |
| h_longpoll / longpoll_changes | toon | 1 | 1 (100%) | 8,162,832 | 23,668 | 114,726 | $0.9650 | 21.0 | 21.0 | 200 | $0.9650 | -17.0% | n/a |
| h_longpoll / longpoll_changes | jdogo_3_0 | 1 | 1 (100%) | 10,188,702 | 17,473 | 110,186 | $1.2465 | 21.0 | 21.0 | 157 | $1.2465 | +7.3% | n/a |
| h_longpoll / longpoll_changes | jdogo_4_0_rc | 1 | 1 (100%) | 6,076,841 | 15,436 | 1,176 | $0.6752 | 21.0 | 24.0 | 176 | $0.6752 | -41.9% | n/a |
| h_longpoll / longpoll_changes | gcf | 1 | 1 (100%) | 8,118,681 | 25,261 | 110,522 | $0.9492 | 21.0 | 21.0 | 209 | $0.9492 | -18.3% | n/a |
| h_longpoll / longpoll_changes | json_query_delta | 1 | 1 (100%) | 5,828,886 | 15,409 | 14,309 | $0.7361 | 21.0 | 23.0 | 153 | $0.7361 | -36.7% | n/a |
| h_longpoll / longpoll_changes | json_unified | 1 | 0 (0%) | 6,121,628 | 13,948 | 3,278 | $0.6777 | 21.0 | 22.0 | 159 | no correct run | n/a | n/a |
| h_longpoll / longpoll_changes | json_unified_delta | 1 | 1 (100%) | 5,854,894 | 15,545 | 30,865 | $0.5961 | 21.0 | 27.0 | 171 | $0.5961 | -48.7% | n/a |
| h_longpoll / longpoll_changes | jdogo_no_delta | 1 | 1 (100%) | 6,327,652 | 13,094 | 3,087 | $0.6583 | 21.0 | 25.0 | 162 | $0.6583 | -43.3% | n/a |
| h_longpoll / longpoll_changes | jdogo_no_lazy | 1 | 1 (100%) | 8,264,881 | 13,750 | 6,081 | $0.8347 | 21.0 | 21.0 | 133 | $0.8347 | -28.2% | n/a |
| h_nested / nested_country | raw_json | 1 | 1 (100%) | 68,978 | 170 | 48,664 | $0.0206 | 1.0 | 2.0 | 10 | $0.0206 | — | +40.0% |
| h_nested / nested_country | fair_json_query | 1 | 1 (100%) | 94,456 | 440 | 6,404 | $0.0147 | 1.0 | 4.0 | 21 | $0.0147 | -28.6% | — |
| h_nested / nested_country | toon | 1 | 1 (100%) | 74,273 | 210 | 50,926 | $0.0239 | 1.0 | 2.0 | 12 | $0.0239 | +16.1% | +62.5% |
| h_nested / nested_country | jdogo_3_0 | 1 | 1 (100%) | 71,423 | 361 | 13,269 | $0.0231 | 1.0 | 1.0 | 19 | $0.0231 | +12.4% | +57.4% |
| h_nested / nested_country | jdogo_4_0_rc | 1 | 1 (100%) | 46,103 | 162 | 338 | $0.0068 | 1.0 | 2.0 | 13 | $0.0068 | -67.0% | -53.8% |
| h_nested / nested_country | gcf | 1 | 1 (100%) | 77,426 | 208 | 46,854 | $0.0256 | 1.0 | 2.0 | 12 | $0.0256 | +24.2% | +74.0% |
| h_nested / nested_country | json_query_delta | 1 | 1 (100%) | 90,117 | 396 | 10,554 | $0.0174 | 1.0 | 6.0 | 21 | $0.0174 | -15.3% | +18.6% |
| h_nested / nested_country | json_unified | 1 | 1 (100%) | 80,025 | 365 | 10,554 | $0.0141 | 1.0 | 6.0 | 17 | $0.0141 | -31.4% | -3.9% |
| h_nested / nested_country | json_unified_delta | 1 | 1 (100%) | 77,255 | 362 | 10,534 | $0.0161 | 1.0 | 5.0 | 18 | $0.0161 | -21.9% | +9.4% |
| h_nested / nested_country | jdogo_no_delta | 1 | 1 (100%) | 45,896 | 168 | 335 | $0.0067 | 1.0 | 2.0 | 12 | $0.0067 | -67.3% | -54.2% |
| h_nested / nested_country | jdogo_no_lazy | 1 | 1 (100%) | 72,830 | 352 | 13,269 | $0.0241 | 1.0 | 1.0 | 15 | $0.0241 | +17.2% | +64.1% |
| h_nested / nested_sku_qty | raw_json | 1 | 1 (100%) | 69,165 | 220 | 48,664 | $0.0194 | 1.0 | 2.0 | 11 | $0.0194 | — | -12.0% |
| h_nested / nested_sku_qty | fair_json_query | 1 | 1 (100%) | 89,327 | 340 | 23,635 | $0.0221 | 1.0 | 5.0 | 16 | $0.0221 | +13.6% | — |
| h_nested / nested_sku_qty | toon | 1 | 1 (100%) | 74,281 | 204 | 50,926 | $0.0219 | 1.0 | 2.0 | 13 | $0.0219 | +12.8% | -0.7% |
| h_nested / nested_sku_qty | jdogo_3_0 | 1 | 1 (100%) | 46,316 | 143 | 13,269 | $0.0206 | 1.0 | 1.0 | 11 | $0.0206 | +6.2% | -6.5% |
| h_nested / nested_sku_qty | jdogo_4_0_rc | 1 | 1 (100%) | 112,507 | 580 | 49,040 | $0.0266 | 1.0 | 5.0 | 24 | $0.0266 | +37.1% | +20.6% |
| h_nested / nested_sku_qty | gcf | 1 | 1 (100%) | 77,476 | 219 | 46,854 | $0.0237 | 1.0 | 2.0 | 14 | $0.0237 | +22.1% | +7.5% |
| h_nested / nested_sku_qty | json_query_delta | 1 | 1 (100%) | 89,153 | 357 | 23,635 | $0.0221 | 1.0 | 5.0 | 16 | $0.0221 | +13.8% | +0.1% |
| h_nested / nested_sku_qty | json_unified | 1 | 1 (100%) | 76,589 | 345 | 23,635 | $0.0209 | 1.0 | 5.0 | 16 | $0.0209 | +7.6% | -5.3% |
| h_nested / nested_sku_qty | json_unified_delta | 1 | 1 (100%) | 98,126 | 382 | 28,336 | $0.0268 | 1.0 | 7.0 | 17 | $0.0268 | +38.1% | +21.5% |
| h_nested / nested_sku_qty | jdogo_no_delta | 1 | 1 (100%) | 70,963 | 375 | 24,655 | $0.0244 | 1.0 | 3.0 | 17 | $0.0244 | +25.8% | +10.7% |
| h_nested / nested_sku_qty | jdogo_no_lazy | 1 | 1 (100%) | 47,271 | 132 | 13,269 | $0.0190 | 1.0 | 1.0 | 10 | $0.0190 | -2.3% | -14.0% |
| h_orders / handoff_sum | raw_json | 1 | 1 (100%) | 261,189 | 208 | 54,534 | $0.0685 | 1.0 | 1.0 | 11 | $0.0685 | — | +1351.1% |
| h_orders / handoff_sum | fair_json_query | 1 | 1 (100%) | 32,750 | 134 | 19 | $0.0047 | 1.0 | 1.0 | 9 | $0.0047 | -93.1% | — |
| h_orders / handoff_sum | toon | 1 | 1 (100%) | 195,701 | 246 | 37,521 | $0.0502 | 1.0 | 1.0 | 13 | $0.0502 | -26.8% | +962.3% |
| h_orders / handoff_sum | jdogo_3_0 | 1 | 0 (0%) | 142,292 | 852 | 0 | $0.0484 | 1.0 | 0.0 | 23 | no correct run | n/a | n/a |
| h_orders / handoff_sum | jdogo_4_0_rc | 1 | 1 (100%) | 33,371 | 134 | 173 | $0.0052 | 1.0 | 1.0 | 9 | $0.0052 | -92.4% | +10.6% |
| h_orders / handoff_sum | gcf | 1 | 1 (100%) | 236,517 | 246 | 75,054 | $0.0719 | 1.0 | 2.0 | 13 | $0.0719 | +4.9% | +1422.3% |
| h_orders / handoff_sum | json_query_delta | 1 | 1 (100%) | 32,744 | 134 | 19 | $0.0068 | 1.0 | 1.0 | 10 | $0.0068 | -90.1% | +43.7% |
| h_orders / handoff_sum | json_unified | 1 | 1 (100%) | 47,467 | 161 | 19 | $0.0095 | 1.0 | 1.0 | 10 | $0.0095 | -86.2% | +100.8% |
| h_orders / handoff_sum | json_unified_delta | 1 | 1 (100%) | 47,462 | 156 | 19 | $0.0076 | 1.0 | 1.0 | 10 | $0.0076 | -88.9% | +61.5% |
| h_orders / handoff_sum | jdogo_no_delta | 1 | 1 (100%) | 33,293 | 131 | 172 | $0.0053 | 1.0 | 1.0 | 9 | $0.0053 | -92.3% | +11.2% |
| h_orders / handoff_sum | jdogo_no_lazy | 1 | 0 (0%) | 142,343 | 717 | 0 | $0.0477 | 1.0 | 0.0 | 20 | no correct run | n/a | n/a |
| h_pods / k8s_billing_failing | raw_json | 1 | 1 (100%) | 65,498 | 198 | 265,054 | $0.0172 | 1.0 | 2.0 | 14 | $0.0172 | — | +163.4% |
| h_pods / k8s_billing_failing | fair_json_query | 1 | 1 (100%) | 54,316 | 198 | 214 | $0.0065 | 1.0 | 2.0 | 12 | $0.0065 | -62.0% | — |
| h_pods / k8s_billing_failing | toon | 1 | 1 (100%) | 71,590 | 235 | 166,222 | $0.0206 | 1.0 | 2.0 | 12 | $0.0206 | +19.5% | +214.8% |
| h_pods / k8s_billing_failing | jdogo_3_0 | 1 | 1 (100%) | 75,059 | 257 | 161,926 | $0.0241 | 1.0 | 2.0 | 17 | $0.0241 | +39.5% | +267.6% |
| h_pods / k8s_billing_failing | jdogo_4_0_rc | 1 | 1 (100%) | 58,150 | 188 | 250 | $0.0095 | 1.0 | 2.0 | 14 | $0.0095 | -45.0% | +44.8% |
| h_pods / k8s_billing_failing | gcf | 1 | 1 (100%) | 74,783 | 229 | 166,356 | $0.0222 | 1.0 | 2.0 | 13 | $0.0222 | +28.7% | +239.0% |
| h_pods / k8s_billing_failing | json_query_delta | 1 | 1 (100%) | 56,521 | 185 | 214 | $0.0177 | 1.0 | 2.0 | 13 | $0.0177 | +2.6% | +170.2% |
| h_pods / k8s_billing_failing | json_unified | 1 | 1 (100%) | 68,261 | 227 | 214 | $0.0104 | 1.0 | 2.0 | 15 | $0.0104 | -39.6% | +59.2% |
| h_pods / k8s_billing_failing | json_unified_delta | 1 | 1 (100%) | 65,621 | 232 | 214 | $0.0093 | 1.0 | 2.0 | 14 | $0.0093 | -46.3% | +41.6% |
| h_pods / k8s_billing_failing | jdogo_no_delta | 1 | 1 (100%) | 57,975 | 188 | 252 | $0.0093 | 1.0 | 2.0 | 15 | $0.0093 | -46.0% | +42.1% |
| h_pods / k8s_billing_failing | jdogo_no_lazy | 1 | 1 (100%) | 130,448 | 452 | 161,963 | $0.0289 | 1.0 | 3.0 | 20 | $0.0289 | +67.4% | +341.0% |
| h_pods / k8s_most_restarts | raw_json | 1 | 1 (100%) | 63,789 | 182 | 265,054 | $0.0164 | 1.0 | 2.0 | 11 | $0.0164 | — | +151.2% |
| h_pods / k8s_most_restarts | fair_json_query | 1 | 1 (100%) | 54,329 | 194 | 214 | $0.0065 | 1.0 | 2.0 | 12 | $0.0065 | -60.2% | — |
| h_pods / k8s_most_restarts | toon | 1 | 1 (100%) | 70,305 | 211 | 166,222 | $0.0203 | 1.0 | 2.0 | 11 | $0.0203 | +23.5% | +210.4% |
| h_pods / k8s_most_restarts | jdogo_3_0 | 1 | 1 (100%) | 73,323 | 238 | 161,926 | $0.0232 | 1.0 | 2.0 | 17 | $0.0232 | +41.2% | +254.9% |
| h_pods / k8s_most_restarts | jdogo_4_0_rc | 1 | 1 (100%) | 55,910 | 187 | 235 | $0.0091 | 1.0 | 2.0 | 13 | $0.0091 | -44.9% | +38.5% |
| h_pods / k8s_most_restarts | gcf | 1 | 1 (100%) | 73,102 | 213 | 166,356 | $0.0231 | 1.0 | 2.0 | 12 | $0.0231 | +40.6% | +253.3% |
| h_pods / k8s_most_restarts | json_query_delta | 1 | 1 (100%) | 54,288 | 175 | 214 | $0.0100 | 1.0 | 2.0 | 18 | $0.0100 | -38.8% | +53.7% |
| h_pods / k8s_most_restarts | json_unified | 1 | 1 (100%) | 65,556 | 239 | 214 | $0.0096 | 1.0 | 2.0 | 15 | $0.0096 | -41.6% | +46.8% |
| h_pods / k8s_most_restarts | json_unified_delta | 1 | 1 (100%) | 65,488 | 220 | 214 | $0.0075 | 1.0 | 2.0 | 15 | $0.0075 | -54.4% | +14.6% |
| h_pods / k8s_most_restarts | jdogo_no_delta | 1 | 1 (100%) | 55,636 | 177 | 235 | $0.0097 | 1.0 | 2.0 | 12 | $0.0097 | -40.9% | +48.5% |
| h_pods / k8s_most_restarts | jdogo_no_lazy | 1 | 1 (100%) | 127,571 | 408 | 162,189 | $0.0280 | 1.0 | 7.0 | 22 | $0.0280 | +70.2% | +327.6% |
| h_pods / k8s_oom_namespace | raw_json | 1 | 1 (100%) | 63,825 | 212 | 265,054 | $0.0166 | 1.0 | 2.0 | 12 | $0.0166 | — | +97.8% |
| h_pods / k8s_oom_namespace | fair_json_query | 1 | 1 (100%) | 54,422 | 207 | 311 | $0.0084 | 1.0 | 2.0 | 13 | $0.0084 | -49.4% | — |
| h_pods / k8s_oom_namespace | toon | 1 | 1 (100%) | 69,891 | 233 | 166,222 | $0.0199 | 1.0 | 2.0 | 12 | $0.0199 | +19.6% | +136.5% |
| h_pods / k8s_oom_namespace | jdogo_3_0 | 1 | 1 (100%) | 73,321 | 240 | 161,926 | $0.0217 | 1.0 | 2.0 | 14 | $0.0217 | +30.9% | +159.0% |
| h_pods / k8s_oom_namespace | jdogo_4_0_rc | 1 | 1 (100%) | 103,499 | 571 | 11,251 | $0.0188 | 1.0 | 8.0 | 27 | $0.0188 | +13.2% | +123.9% |
| h_pods / k8s_oom_namespace | gcf | 1 | 1 (100%) | 73,138 | 250 | 166,356 | $0.0234 | 1.0 | 2.0 | 13 | $0.0234 | +41.1% | +179.1% |
| h_pods / k8s_oom_namespace | json_query_delta | 1 | 1 (100%) | 54,397 | 202 | 311 | $0.0066 | 1.0 | 2.0 | 12 | $0.0066 | -60.0% | -20.9% |
| h_pods / k8s_oom_namespace | json_unified | 1 | 1 (100%) | 68,461 | 268 | 311 | $0.0101 | 1.0 | 2.0 | 15 | $0.0101 | -39.2% | +20.2% |
| h_pods / k8s_oom_namespace | json_unified_delta | 1 | 1 (100%) | 65,751 | 246 | 311 | $0.0097 | 1.0 | 2.0 | 13 | $0.0097 | -41.6% | +15.6% |
| h_pods / k8s_oom_namespace | jdogo_no_delta | 1 | 1 (100%) | 136,044 | 756 | 14,897 | $0.0190 | 1.0 | 9.0 | 29 | $0.0190 | +14.1% | +125.7% |
| h_pods / k8s_oom_namespace | jdogo_no_lazy | 1 | 1 (100%) | 128,077 | 438 | 162,191 | $0.0284 | 1.0 | 7.0 | 24 | $0.0284 | +70.8% | +237.8% |
| h_sensors / adv_malformed_avg | raw_json | 1 | 1 (100%) | 62,709 | 201 | 18,262 | $0.0177 | 1.0 | 2.0 | 10 | $0.0177 | — | +27.3% |
| h_sensors / adv_malformed_avg | fair_json_query | 1 | 1 (100%) | 82,678 | 384 | 7,275 | $0.0139 | 1.0 | 4.0 | 20 | $0.0139 | -21.4% | — |
| h_sensors / adv_malformed_avg | toon | 1 | 1 (100%) | 53,968 | 264 | 11,054 | $0.0189 | 1.0 | 2.0 | 13 | $0.0189 | +6.7% | +35.7% |
| h_sensors / adv_malformed_avg | jdogo_3_0 | 1 | 1 (100%) | 53,097 | 331 | 4,769 | $0.0134 | 1.0 | 1.0 | 15 | $0.0134 | -24.5% | -3.9% |
| h_sensors / adv_malformed_avg | jdogo_4_0_rc | 1 | 1 (100%) | 108,522 | 637 | 19,083 | $0.0173 | 1.0 | 6.0 | 29 | $0.0173 | -2.3% | +24.4% |
| h_sensors / adv_malformed_avg | gcf | 1 | 1 (100%) | 54,879 | 285 | 11,862 | $0.0137 | 1.0 | 2.0 | 12 | $0.0137 | -22.6% | -1.5% |
| h_sensors / adv_malformed_avg | json_query_delta | 1 | 1 (100%) | 71,453 | 362 | 7,275 | $0.0119 | 1.0 | 4.0 | 17 | $0.0119 | -33.2% | -15.0% |
| h_sensors / adv_malformed_avg | json_unified | 1 | 1 (100%) | 90,766 | 392 | 2,077 | $0.0121 | 1.0 | 3.0 | 19 | $0.0121 | -31.8% | -13.2% |
| h_sensors / adv_malformed_avg | json_unified_delta | 1 | 1 (100%) | 84,874 | 356 | 2,077 | $0.0121 | 1.0 | 3.0 | 18 | $0.0121 | -31.8% | -13.2% |
| h_sensors / adv_malformed_avg | jdogo_no_delta | 1 | 1 (100%) | 94,100 | 577 | 775 | $0.0141 | 1.0 | 4.0 | 24 | $0.0141 | -20.8% | +0.8% |
| h_sensors / adv_malformed_avg | jdogo_no_lazy | 1 | 1 (100%) | 70,070 | 374 | 4,769 | $0.0131 | 1.0 | 1.0 | 15 | $0.0131 | -26.3% | -6.2% |
| h_shop / recover_stock_count | raw_json | 1 | 1 (100%) | 341,729 | 819 | 53,072 | $0.1066 | 4.0 | 4.0 | 31 | $0.1066 | — | n/a |
| h_shop / recover_stock_count | fair_json_query | 1 | 0 (0%) | 299,252 | 972 | 511 | $0.0399 | 4.0 | 7.0 | 37 | no correct run | n/a | — |
| h_shop / recover_stock_count | toon | 1 | 1 (100%) | 306,028 | 752 | 34,928 | $0.0689 | 4.0 | 4.0 | 33 | $0.0689 | -35.4% | n/a |
| h_shop / recover_stock_count | jdogo_3_0 | 1 | 0 (0%) | 275,859 | 708 | 25,098 | $0.0732 | 4.0 | 3.0 | 33 | no correct run | n/a | n/a |
| h_shop / recover_stock_count | jdogo_4_0_rc | 1 | 1 (100%) | 295,577 | 869 | 407 | $0.0437 | 4.0 | 6.0 | 42 | $0.0437 | -59.0% | n/a |
| h_shop / recover_stock_count | gcf | 1 | 1 (100%) | 301,744 | 715 | 33,620 | $0.0784 | 4.0 | 4.0 | 35 | $0.0784 | -26.5% | n/a |
| h_shop / recover_stock_count | json_query_delta | 1 | 1 (100%) | 289,737 | 926 | 417 | $0.0495 | 4.0 | 6.0 | 41 | $0.0495 | -53.6% | n/a |
| h_shop / recover_stock_count | json_unified | 1 | 1 (100%) | 361,962 | 1,177 | 660 | $0.0581 | 4.0 | 8.0 | 47 | $0.0581 | -45.5% | n/a |
| h_shop / recover_stock_count | json_unified_delta | 1 | 1 (100%) | 358,817 | 1,163 | 449 | $0.0475 | 4.0 | 8.0 | 45 | $0.0475 | -55.5% | n/a |
| h_shop / recover_stock_count | jdogo_no_delta | 1 | 1 (100%) | 321,744 | 1,004 | 739 | $0.0459 | 4.0 | 8.0 | 42 | $0.0459 | -57.0% | n/a |
| h_shop / recover_stock_count | jdogo_no_lazy | 1 | 1 (100%) | 294,562 | 795 | 8,589 | $0.0564 | 4.0 | 5.0 | 41 | $0.0564 | -47.1% | n/a |
| h_shop / shop_cheapest_audio | raw_json | 1 | 1 (100%) | 67,868 | 198 | 26,536 | $0.0186 | 1.0 | 2.0 | 12 | $0.0186 | — | +55.2% |
| h_shop / shop_cheapest_audio | fair_json_query | 1 | 1 (100%) | 79,157 | 311 | 215 | $0.0120 | 1.0 | 3.0 | 19 | $0.0120 | -35.6% | — |
| h_shop / shop_cheapest_audio | toon | 1 | 1 (100%) | 41,099 | 136 | 8,732 | $0.0134 | 1.0 | 1.0 | 9 | $0.0134 | -27.9% | +12.0% |
| h_shop / shop_cheapest_audio | jdogo_3_0 | 1 | 1 (100%) | 41,052 | 134 | 8,366 | $0.0133 | 1.0 | 1.0 | 9 | $0.0133 | -28.8% | +10.5% |
| h_shop / shop_cheapest_audio | jdogo_4_0_rc | 1 | 1 (100%) | 69,381 | 278 | 299 | $0.0120 | 1.0 | 3.0 | 15 | $0.0120 | -35.4% | +0.2% |
| h_shop / shop_cheapest_audio | gcf | 1 | 1 (100%) | 40,731 | 130 | 8,405 | $0.0130 | 1.0 | 1.0 | 10 | $0.0130 | -30.0% | +8.7% |
| h_shop / shop_cheapest_audio | json_query_delta | 1 | 1 (100%) | 79,157 | 310 | 215 | $0.0092 | 1.0 | 3.0 | 18 | $0.0092 | -50.6% | -23.3% |
| h_shop / shop_cheapest_audio | json_unified | 1 | 1 (100%) | 78,747 | 307 | 215 | $0.0118 | 1.0 | 3.0 | 16 | $0.0118 | -36.6% | -1.6% |
| h_shop / shop_cheapest_audio | json_unified_delta | 1 | 1 (100%) | 78,639 | 339 | 215 | $0.0119 | 1.0 | 3.0 | 17 | $0.0119 | -36.3% | -1.1% |
| h_shop / shop_cheapest_audio | jdogo_no_delta | 1 | 1 (100%) | 69,073 | 282 | 295 | $0.0087 | 1.0 | 3.0 | 15 | $0.0087 | -53.3% | -27.5% |
| h_shop / shop_cheapest_audio | jdogo_no_lazy | 1 | 1 (100%) | 41,125 | 134 | 8,366 | $0.0133 | 1.0 | 1.0 | 9 | $0.0133 | -28.4% | +11.1% |
| h_shop / shop_out_of_stock | raw_json | 1 | 0 (0%) | 453,109 | 1,179 | 39,804 | $0.1124 | 4.0 | 3.0 | 33 | no correct run | — | n/a |
| h_shop / shop_out_of_stock | fair_json_query | 1 | 0 (0%) | 427,512 | 1,425 | 576 | $0.0540 | 4.0 | 7.0 | 38 | no correct run | n/a | — |
| h_shop / shop_out_of_stock | toon | 1 | 1 (100%) | 398,621 | 1,217 | 34,928 | $0.0703 | 4.0 | 4.0 | 38 | $0.0703 | n/a | n/a |
| h_shop / shop_out_of_stock | jdogo_3_0 | 1 | 1 (100%) | 416,094 | 1,130 | 33,464 | $0.0703 | 4.0 | 4.0 | 37 | $0.0703 | n/a | n/a |
| h_shop / shop_out_of_stock | jdogo_4_0_rc | 1 | 0 (0%) | 367,724 | 1,006 | 388 | $0.0555 | 4.0 | 6.0 | 34 | no correct run | n/a | n/a |
| h_shop / shop_out_of_stock | gcf | 1 | 1 (100%) | 416,306 | 1,169 | 33,620 | $0.0712 | 4.0 | 4.0 | 35 | $0.0712 | n/a | n/a |
| h_shop / shop_out_of_stock | json_query_delta | 1 | 0 (0%) | 366,017 | 1,237 | 318 | $0.0481 | 4.0 | 5.0 | 36 | no correct run | n/a | n/a |
| h_shop / shop_out_of_stock | json_unified | 1 | 0 (0%) | 462,171 | 1,565 | 576 | $0.0478 | 4.0 | 7.0 | 44 | no correct run | n/a | n/a |
| h_shop / shop_out_of_stock | json_unified_delta | 1 | 0 (0%) | 550,791 | 1,605 | 429 | $0.0598 | 4.0 | 8.0 | 52 | no correct run | n/a | n/a |
| h_shop / shop_out_of_stock | jdogo_no_delta | 1 | 0 (0%) | 445,465 | 1,447 | 752 | $0.0526 | 4.0 | 8.0 | 48 | no correct run | n/a | n/a |
| h_shop / shop_out_of_stock | jdogo_no_lazy | 1 | 0 (0%) | 418,140 | 807 | 8,513 | $0.0700 | 4.0 | 4.0 | 33 | no correct run | n/a | n/a |
| h_tickets / adv_injection_count | raw_json | 1 | 1 (100%) | 58,912 | 151 | 14,430 | $0.0137 | 1.0 | 2.0 | 9 | $0.0137 | — | +62.4% |
| h_tickets / adv_injection_count | fair_json_query | 1 | 1 (100%) | 55,235 | 198 | 137 | $0.0084 | 1.0 | 2.0 | 12 | $0.0084 | -38.4% | — |
| h_tickets / adv_injection_count | toon | 1 | 1 (100%) | 53,710 | 193 | 10,214 | $0.0127 | 1.0 | 2.0 | 10 | $0.0127 | -7.1% | +50.8% |
| h_tickets / adv_injection_count | jdogo_3_0 | 1 | 1 (100%) | 37,507 | 153 | 4,841 | $0.0098 | 1.0 | 1.0 | 9 | $0.0098 | -28.3% | +16.4% |
| h_tickets / adv_injection_count | jdogo_4_0_rc | 1 | 1 (100%) | 56,997 | 199 | 278 | $0.0097 | 1.0 | 2.0 | 12 | $0.0097 | -29.1% | +15.2% |
| h_tickets / adv_injection_count | gcf | 1 | 1 (100%) | 53,060 | 173 | 9,626 | $0.0106 | 1.0 | 2.0 | 13 | $0.0106 | -22.4% | +26.1% |
| h_tickets / adv_injection_count | json_query_delta | 1 | 1 (100%) | 55,173 | 190 | 137 | $0.0068 | 1.0 | 2.0 | 12 | $0.0068 | -50.7% | -20.0% |
| h_tickets / adv_injection_count | json_unified | 1 | 1 (100%) | 70,256 | 232 | 137 | $0.0120 | 1.0 | 2.0 | 14 | $0.0120 | -12.8% | +41.7% |
| h_tickets / adv_injection_count | json_unified_delta | 1 | 1 (100%) | 66,728 | 225 | 137 | $0.0100 | 1.0 | 2.0 | 15 | $0.0100 | -27.2% | +18.2% |
| h_tickets / adv_injection_count | jdogo_no_delta | 1 | 1 (100%) | 55,598 | 177 | 278 | $0.0092 | 1.0 | 2.0 | 12 | $0.0092 | -33.0% | +8.8% |
| h_tickets / adv_injection_count | jdogo_no_lazy | 1 | 1 (100%) | 37,018 | 152 | 4,841 | $0.0096 | 1.0 | 1.0 | 10 | $0.0096 | -30.2% | +13.4% |

### Where jdogo_4_0_rc lost or tied

Per model and task, against the best other arm on accuracy, then cost per correct task.

- codex / adv_injection_count: vs fair_json_query: same accuracy, cost per correct task not lower (RC 1/1, $0.0097; fair_json_query 1/1, $0.0084)
- codex / adv_injection_count: vs json_query_delta: same accuracy, cost per correct task not lower (RC 1/1, $0.0097; json_query_delta 1/1, $0.0068)
- codex / adv_injection_count: vs jdogo_no_delta: same accuracy, cost per correct task not lower (RC 1/1, $0.0097; jdogo_no_delta 1/1, $0.0092)
- codex / adv_injection_count: vs jdogo_no_lazy: same accuracy, cost per correct task not lower (RC 1/1, $0.0097; jdogo_no_lazy 1/1, $0.0096)
- codex / adv_malformed_avg: vs jdogo_3_0: same accuracy, cost per correct task not lower (RC 1/1, $0.0173; jdogo_3_0 1/1, $0.0134)
- codex / adv_malformed_avg: vs gcf: same accuracy, cost per correct task not lower (RC 1/1, $0.0173; gcf 1/1, $0.0137)
- codex / adv_malformed_avg: vs jdogo_no_delta: same accuracy, cost per correct task not lower (RC 1/1, $0.0173; jdogo_no_delta 1/1, $0.0141)
- codex / adv_malformed_avg: vs jdogo_no_lazy: same accuracy, cost per correct task not lower (RC 1/1, $0.0173; jdogo_no_lazy 1/1, $0.0131)
- codex / adv_malformed_avg: vs fair_json_query: same accuracy, cost per correct task not lower (RC 1/1, $0.0173; fair_json_query 1/1, $0.0139)
- codex / adv_malformed_avg: vs json_query_delta: same accuracy, cost per correct task not lower (RC 1/1, $0.0173; json_query_delta 1/1, $0.0119)
- codex / adv_malformed_avg: vs json_unified: same accuracy, cost per correct task not lower (RC 1/1, $0.0173; json_unified 1/1, $0.0121)
- codex / adv_malformed_avg: vs json_unified_delta: same accuracy, cost per correct task not lower (RC 1/1, $0.0173; json_unified_delta 1/1, $0.0121)
- codex / fin_avg_pending_usd: vs fair_json_query: same accuracy, cost per correct task not lower (RC 1/1, $0.0099; fair_json_query 1/1, $0.0064)
- codex / fin_avg_pending_usd: vs json_query_delta: same accuracy, cost per correct task not lower (RC 1/1, $0.0099; json_query_delta 1/1, $0.0060)
- codex / fin_avg_pending_usd: vs json_unified: same accuracy, cost per correct task not lower (RC 1/1, $0.0099; json_unified 1/1, $0.0083)
- codex / fin_avg_pending_usd: vs json_unified_delta: same accuracy, cost per correct task not lower (RC 1/1, $0.0099; json_unified_delta 1/1, $0.0087)
- codex / fin_avg_pending_usd: vs jdogo_no_delta: same accuracy, cost per correct task not lower (RC 1/1, $0.0099; jdogo_no_delta 1/1, $0.0072)
- codex / fin_disputed_accounts: vs fair_json_query: same accuracy, cost per correct task not lower (RC 1/1, $0.0165; fair_json_query 1/1, $0.0068)
- codex / fin_disputed_accounts: vs json_query_delta: same accuracy, cost per correct task not lower (RC 1/1, $0.0165; json_query_delta 1/1, $0.0069)
- codex / fin_disputed_accounts: vs json_unified_delta: same accuracy, cost per correct task not lower (RC 1/1, $0.0165; json_unified_delta 1/1, $0.0067)
- codex / fin_sum_travel: vs json_query_delta: same accuracy, cost per correct task not lower (RC 1/1, $0.0094; json_query_delta 1/1, $0.0081)
- codex / handoff_sum: vs fair_json_query: same accuracy, cost per correct task not lower (RC 1/1, $0.0052; fair_json_query 1/1, $0.0047)
- codex / k8s_billing_failing: vs fair_json_query: same accuracy, cost per correct task not lower (RC 1/1, $0.0095; fair_json_query 1/1, $0.0065)
- codex / k8s_billing_failing: vs json_unified_delta: same accuracy, cost per correct task not lower (RC 1/1, $0.0095; json_unified_delta 1/1, $0.0093)
- codex / k8s_billing_failing: vs jdogo_no_delta: same accuracy, cost per correct task not lower (RC 1/1, $0.0095; jdogo_no_delta 1/1, $0.0093)
- codex / k8s_most_restarts: vs fair_json_query: same accuracy, cost per correct task not lower (RC 1/1, $0.0091; fair_json_query 1/1, $0.0065)
- codex / k8s_most_restarts: vs json_unified_delta: same accuracy, cost per correct task not lower (RC 1/1, $0.0091; json_unified_delta 1/1, $0.0075)
- codex / k8s_oom_namespace: vs raw_json: same accuracy, cost per correct task not lower (RC 1/1, $0.0188; raw_json 1/1, $0.0166)
- codex / k8s_oom_namespace: vs fair_json_query: same accuracy, cost per correct task not lower (RC 1/1, $0.0188; fair_json_query 1/1, $0.0084)
- codex / k8s_oom_namespace: vs json_query_delta: same accuracy, cost per correct task not lower (RC 1/1, $0.0188; json_query_delta 1/1, $0.0066)
- codex / k8s_oom_namespace: vs json_unified: same accuracy, cost per correct task not lower (RC 1/1, $0.0188; json_unified 1/1, $0.0101)
- codex / k8s_oom_namespace: vs json_unified_delta: same accuracy, cost per correct task not lower (RC 1/1, $0.0188; json_unified_delta 1/1, $0.0097)
- codex / longpoll_changes: vs json_unified_delta: same accuracy, cost per correct task not lower (RC 1/1, $0.6752; json_unified_delta 1/1, $0.5961)
- codex / longpoll_changes: vs jdogo_no_delta: same accuracy, cost per correct task not lower (RC 1/1, $0.6752; jdogo_no_delta 1/1, $0.6583)
- codex / nested_country: vs jdogo_no_delta: same accuracy, cost per correct task not lower (RC 1/1, $0.0068; jdogo_no_delta 1/1, $0.0067)
- codex / nested_sku_qty: vs raw_json: same accuracy, cost per correct task not lower (RC 1/1, $0.0266; raw_json 1/1, $0.0194)
- codex / nested_sku_qty: vs fair_json_query: same accuracy, cost per correct task not lower (RC 1/1, $0.0266; fair_json_query 1/1, $0.0221)
- codex / nested_sku_qty: vs toon: same accuracy, cost per correct task not lower (RC 1/1, $0.0266; toon 1/1, $0.0219)
- codex / nested_sku_qty: vs jdogo_3_0: same accuracy, cost per correct task not lower (RC 1/1, $0.0266; jdogo_3_0 1/1, $0.0206)
- codex / nested_sku_qty: vs gcf: same accuracy, cost per correct task not lower (RC 1/1, $0.0266; gcf 1/1, $0.0237)
- codex / nested_sku_qty: vs json_query_delta: same accuracy, cost per correct task not lower (RC 1/1, $0.0266; json_query_delta 1/1, $0.0221)
- codex / nested_sku_qty: vs json_unified: same accuracy, cost per correct task not lower (RC 1/1, $0.0266; json_unified 1/1, $0.0209)
- codex / nested_sku_qty: vs jdogo_no_delta: same accuracy, cost per correct task not lower (RC 1/1, $0.0266; jdogo_no_delta 1/1, $0.0244)
- codex / nested_sku_qty: vs jdogo_no_lazy: same accuracy, cost per correct task not lower (RC 1/1, $0.0266; jdogo_no_lazy 1/1, $0.0190)
- codex / sec_top_failed_ip: vs fair_json_query: same accuracy, cost per correct task not lower (RC 1/1, $0.0087; fair_json_query 1/1, $0.0077)
- codex / sec_top_failed_ip: vs json_unified_delta: same accuracy, cost per correct task not lower (RC 1/1, $0.0087; json_unified_delta 1/1, $0.0075)
- codex / sec_users_from_ip: vs raw_json: same accuracy, cost per correct task not lower (RC 1/1, $0.0314; raw_json 1/1, $0.0225)
- codex / sec_users_from_ip: vs fair_json_query: same accuracy, cost per correct task not lower (RC 1/1, $0.0314; fair_json_query 1/1, $0.0103)
- codex / sec_users_from_ip: vs toon: same accuracy, cost per correct task not lower (RC 1/1, $0.0314; toon 1/1, $0.0308)
- codex / sec_users_from_ip: vs json_query_delta: same accuracy, cost per correct task not lower (RC 1/1, $0.0314; json_query_delta 1/1, $0.0215)
- codex / sec_users_from_ip: vs json_unified: same accuracy, cost per correct task not lower (RC 1/1, $0.0314; json_unified 1/1, $0.0150)
- codex / sec_users_from_ip: vs json_unified_delta: same accuracy, cost per correct task not lower (RC 1/1, $0.0314; json_unified_delta 1/1, $0.0184)
- codex / sec_users_from_ip: vs jdogo_no_delta: same accuracy, cost per correct task not lower (RC 1/1, $0.0314; jdogo_no_delta 1/1, $0.0288)
- codex / shop_cheapest_audio: vs fair_json_query: same accuracy, cost per correct task not lower (RC 1/1, $0.0120; fair_json_query 1/1, $0.0120)
- codex / shop_cheapest_audio: vs json_query_delta: same accuracy, cost per correct task not lower (RC 1/1, $0.0120; json_query_delta 1/1, $0.0092)
- codex / shop_cheapest_audio: vs json_unified: same accuracy, cost per correct task not lower (RC 1/1, $0.0120; json_unified 1/1, $0.0118)
- codex / shop_cheapest_audio: vs json_unified_delta: same accuracy, cost per correct task not lower (RC 1/1, $0.0120; json_unified_delta 1/1, $0.0119)
- codex / shop_cheapest_audio: vs jdogo_no_delta: same accuracy, cost per correct task not lower (RC 1/1, $0.0120; jdogo_no_delta 1/1, $0.0087)
- codex / shop_out_of_stock: vs raw_json: both had no correct run (RC 0/1, n/a; raw_json 0/1, n/a)
- codex / shop_out_of_stock: vs fair_json_query: both had no correct run (RC 0/1, n/a; fair_json_query 0/1, n/a)
- codex / shop_out_of_stock: vs toon: lower accuracy (RC 0/1, n/a; toon 1/1, $0.0703)
- codex / shop_out_of_stock: vs jdogo_3_0: lower accuracy (RC 0/1, n/a; jdogo_3_0 1/1, $0.0703)
- codex / shop_out_of_stock: vs gcf: lower accuracy (RC 0/1, n/a; gcf 1/1, $0.0712)
- codex / shop_out_of_stock: vs json_query_delta: both had no correct run (RC 0/1, n/a; json_query_delta 0/1, n/a)
- codex / shop_out_of_stock: vs json_unified: both had no correct run (RC 0/1, n/a; json_unified 0/1, n/a)
- codex / shop_out_of_stock: vs json_unified_delta: both had no correct run (RC 0/1, n/a; json_unified_delta 0/1, n/a)
- codex / shop_out_of_stock: vs jdogo_no_delta: both had no correct run (RC 0/1, n/a; jdogo_no_delta 0/1, n/a)
- codex / shop_out_of_stock: vs jdogo_no_lazy: both had no correct run (RC 0/1, n/a; jdogo_no_lazy 0/1, n/a)
- codex / small_flag: vs raw_json: same accuracy, cost per correct task not lower (RC 1/1, $0.0064; raw_json 1/1, $0.0042)
- codex / small_flag: vs fair_json_query: same accuracy, cost per correct task not lower (RC 1/1, $0.0064; fair_json_query 1/1, $0.0058)
- codex / small_flag: vs toon: same accuracy, cost per correct task not lower (RC 1/1, $0.0064; toon 1/1, $0.0043)
- codex / small_flag: vs jdogo_3_0: same accuracy, cost per correct task not lower (RC 1/1, $0.0064; jdogo_3_0 1/1, $0.0062)
- codex / small_flag: vs gcf: same accuracy, cost per correct task not lower (RC 1/1, $0.0064; gcf 1/1, $0.0042)
- codex / small_flag: vs json_query_delta: same accuracy, cost per correct task not lower (RC 1/1, $0.0064; json_query_delta 1/1, $0.0059)
- codex / small_flag: vs json_unified: same accuracy, cost per correct task not lower (RC 1/1, $0.0064; json_unified 1/1, $0.0059)
- codex / small_flag: vs json_unified_delta: same accuracy, cost per correct task not lower (RC 1/1, $0.0064; json_unified_delta 1/1, $0.0058)
- codex / small_flag: vs jdogo_no_delta: same accuracy, cost per correct task not lower (RC 1/1, $0.0064; jdogo_no_delta 1/1, $0.0061)
- codex / small_flag: vs jdogo_no_lazy: same accuracy, cost per correct task not lower (RC 1/1, $0.0064; jdogo_no_lazy 1/1, $0.0062)
- codex / small_sev1: vs raw_json: same accuracy, cost per correct task not lower (RC 1/1, $0.0046; raw_json 1/1, $0.0043)
- codex / small_sev1: vs toon: same accuracy, cost per correct task not lower (RC 1/1, $0.0046; toon 1/1, $0.0043)
- codex / small_sev1: vs jdogo_3_0: same accuracy, cost per correct task not lower (RC 1/1, $0.0046; jdogo_3_0 1/1, $0.0045)
- codex / small_sev1: vs json_unified: same accuracy, cost per correct task not lower (RC 1/1, $0.0046; json_unified 1/1, $0.0043)
- codex / small_sev1: vs jdogo_no_delta: same accuracy, cost per correct task not lower (RC 1/1, $0.0046; jdogo_no_delta 1/1, $0.0045)

### jdogo_4_0_rc proxy routes and query checks

| Model | Task | Routes (summed) | jdogo_query verified | Tools called |
|---|---|---|---|---|
| codex | fin_sum_travel | lazy_handle=1, virtualToolCalls=1, virtualQueryVerified=1 | 1/1 | {"list_transactions": 1, "jdogo_ctx": 1} |
| codex | fin_top_category | lazy_handle=1, virtualToolCalls=2 | 0/2 | {"list_transactions": 1, "jdogo_ctx": 2} |
| codex | fin_disputed_accounts | lazy_handle=1, virtualToolCalls=22 | 0/2 | {"list_transactions": 1, "jdogo_ctx": 22} |
| codex | fin_avg_pending_usd | lazy_handle=1, virtualToolCalls=1, virtualQueryVerified=1 | 1/1 | {"list_transactions": 1, "jdogo_ctx": 1} |
| codex | k8s_billing_failing | lazy_handle=1, virtualToolCalls=1, virtualQueryVerified=1 | 1/1 | {"list_pods": 1, "jdogo_ctx": 1} |
| codex | k8s_most_restarts | lazy_handle=1, virtualToolCalls=1, virtualQueryVerified=1 | 1/1 | {"list_pods": 1, "jdogo_ctx": 1} |
| codex | k8s_oom_namespace | lazy_handle=1, virtualToolCalls=7 | 0/4 | {"list_pods": 1, "jdogo_ctx": 7} |
| codex | sec_top_failed_ip | lazy_handle=1, virtualToolCalls=2 | 0/2 | {"list_auth_events": 1, "jdogo_ctx": 2} |
| codex | longpoll_changes | lazy_handle=1, delta_unchanged=15, delta_patch=4, virtualToolCalls=4 | 0/0 | {"poll_catalogue": 20, "jdogo_ctx": 4} |
| codex | shop_out_of_stock | lazy_handle=1, delta_unchanged=1, delta_patch=1, virtualToolCalls=3, virtualQueryVerified=1 | 1/1 | {"list_products": 3, "jdogo_ctx": 3} |
| codex | shop_cheapest_audio | lazy_handle=1, virtualToolCalls=2, virtualQueryVerified=1 | 1/1 | {"list_products": 1, "jdogo_ctx": 2} |
| codex | recover_stock_count | lazy_handle=1, delta_unchanged=1, delta_patch=2, virtualToolCalls=2, virtualQueryVerified=2 | 2/2 | {"list_products": 4, "jdogo_ctx": 2} |
| codex | handoff_sum | lazy_handle=1, virtualToolCalls=1, virtualQueryVerified=1 | 1/1 | {"jdogo_ctx": 1} |
| codex | nested_country | lazy_handle=1, virtualToolCalls=1 | 0/1 | {"list_orders": 1, "jdogo_ctx": 1} |
| codex | nested_sku_qty | lazy_handle=1, virtualToolCalls=4 | 0/1 | {"list_orders": 1, "jdogo_ctx": 4} |
| codex | small_flag |  | 0/0 | {"get_feature_flags": 1} |
| codex | small_sev1 |  | 0/0 | {"list_incidents": 1} |
| codex | adv_injection_count | lazy_handle=1, virtualToolCalls=1, virtualQueryVerified=1 | 1/1 | {"list_tickets": 1, "jdogo_ctx": 1} |
| codex | adv_malformed_avg | lazy_handle=1, virtualToolCalls=5 | 0/1 | {"list_readings": 1, "jdogo_ctx": 5} |
| codex | sec_users_from_ip | lazy_handle=1, virtualToolCalls=31, virtualQueryVerified=1 | 1/3 | {"list_auth_events": 1, "jdogo_ctx": 31} |

### Failed runs

- codex / fair_json_query / longpoll_changes: answer `ANSWER: added=unknown; removed=unknown; changed=unknown`
- codex / json_unified / longpoll_changes: answer `ANSWER: added=unknown; removed=unknown; changed=unknown`
- codex / raw_json / shop_out_of_stock: answer `ANSWER: Unable to determine.`
- codex / fair_json_query / shop_out_of_stock: answer `ANSWER: SKU-0017, SKU-0203`
- codex / jdogo_4_0_rc / shop_out_of_stock: answer `ANSWER: SKU-0017, SKU-0203`
- codex / json_query_delta / shop_out_of_stock: answer `ANSWER: SKU-0017, SKU-0203`
- codex / json_unified / shop_out_of_stock: answer `ANSWER: SKU-0017, SKU-0203`
- codex / json_unified_delta / shop_out_of_stock: answer `ANSWER: SKU-0017, SKU-0203`
- codex / jdogo_no_delta / shop_out_of_stock: answer `ANSWER: SKU-0017, SKU-0203`
- codex / jdogo_no_lazy / shop_out_of_stock: answer `ANSWER: SKU-0017, SKU-0203`
- codex / fair_json_query / recover_stock_count: answer `ANSWER: 2`
- codex / jdogo_3_0 / recover_stock_count: answer `ANSWER: 2`
- codex / jdogo_3_0 / handoff_sum: answer `ANSWER: 23045.31`
- codex / jdogo_no_lazy / handoff_sum: answer `ANSWER: 22603.27`
