1440 task runs, billed $1.6344

| Model | Arm | Solved (strict) | Solved (value) | Tool-output tokens | Prompt tokens | Billed | Cost per solved task |
|---|---|---|---|---|---|---|---|
| anthropic/claude-haiku-5.5 | direct | 120/120 | 120/120 | 537,569 | 1,910,803 | $0.2122 | $0.00177 |
| anthropic/claude-haiku-5.5 | minjson | 120/120 | 120/120 | 439,714 | 1,763,463 | $0.1976 | $0.00165 |
| anthropic/claude-haiku-5.5 | toon | 120/120 | 120/120 | 446,373 | 1,817,237 | $0.2028 | $0.00169 |
| anthropic/claude-haiku-5.5 | proxy | 119/120 | 120/120 | 390,212 | 1,689,563 | $0.1903 | $0.00160 |
| openai/gpt-6-luna | direct | 120/120 | 120/120 | 567,930 | 1,056,416 | $0.0561 | $0.00047 |
| openai/gpt-6-luna | minjson | 118/120 | 118/120 | 426,836 | 929,209 | $0.0445 | $0.00038 |
| openai/gpt-6-luna | toon | 119/120 | 119/120 | 454,239 | 1,063,428 | $0.0430 | $0.00036 |
| openai/gpt-6-luna | proxy | 119/120 | 119/120 | 395,043 | 1,002,301 | $0.0450 | $0.00038 |
| qwen/qwen3.8-flash | direct | 116/120 | 116/120 | 633,672 | 1,795,326 | $0.1682 | $0.00145 |
| qwen/qwen3.8-flash | minjson | 115/120 | 115/120 | 490,793 | 1,693,413 | $0.1535 | $0.00133 |
| qwen/qwen3.8-flash | toon | 114/120 | 114/120 | 486,847 | 1,946,365 | $0.1567 | $0.00137 |
| qwen/qwen3.8-flash | proxy | 110/120 | 110/120 | 444,068 | 1,917,451 | $0.1646 | $0.00150 |
| **all** | direct | 356/360 | 356/360 | 1,739,171 | 4,762,545 | $0.4365 | $0.00123 |
| **all** | minjson | 353/360 | 353/360 | 1,357,343 | 4,386,085 | $0.3956 | $0.00112 |
| **all** | toon | 353/360 | 353/360 | 1,387,459 | 4,827,030 | $0.4025 | $0.00114 |
| **all** | proxy | 348/360 | 349/360 | 1,229,323 | 4,609,315 | $0.3999 | $0.00115 |

JDogo (proxy) against each arm, paired by model, task and repeat:

| Against | Pairs | Solved JDogo / other | Only JDogo / only other | McNemar p | Accuracy difference, points (95% CI) | Prompt tokens | Billed (95% CI) | Cost per solved task, JDogo / other |
|---|---|---|---|---|---|---|---|---|
| direct | 360 | 348 / 356 | 3 / 11 | 0.057 | -2.2 (-4.2 to -0.2) | -3.2% | -8.4% (-15.3 to -1.3) | $0.00115 / $0.00123 |
| minjson | 360 | 348 / 353 | 5 / 10 | 0.302 | -1.4 (-3.5 to +0.7) | +5.1% | +1.1% (-5.9 to +8.2) | $0.00115 / $0.00112 |
| toon | 360 | 348 / 353 | 6 / 11 | 0.332 | -1.4 (-3.6 to +0.9) | -4.5% | -0.6% (-7.1 to +5.8) | $0.00115 / $0.00114 |

Per task: solved per arm, and prompt tokens per arm (all models and repeats):
- sqlite_coupons: direct 15/15 67,033 | minjson 15/15 66,352 | toon 15/15 69,854 | proxy 15/15 66,703
- sqlite_slowest_event: direct 15/15 99,084 | minjson 15/15 87,104 | toon 15/15 70,690 | proxy 15/15 76,012
- sqlite_order_lookup: direct 14/15 71,477 | minjson 14/15 147,238 | toon 14/15 89,537 | proxy 11/15 141,938
- sqlite_customer_spend: direct 15/15 83,884 | minjson 14/15 119,362 | toon 15/15 66,814 | proxy 15/15 73,374
- fs_order_customer: direct 14/15 568,682 | minjson 15/15 425,796 | toon 14/15 804,497 | proxy 14/15 454,450
- fs_first_logout: direct 15/15 329,758 | minjson 15/15 264,214 | toon 15/15 226,215 | proxy 15/15 220,446
- fs_test_files: direct 15/15 125,799 | minjson 15/15 121,720 | toon 15/15 121,720 | proxy 15/15 121,720
- fs_largest_module: direct 15/15 122,385 | minjson 15/15 122,385 | toon 15/15 122,385 | proxy 15/15 122,385
- memory_calls: direct 15/15 77,934 | minjson 15/15 77,934 | toon 15/15 77,397 | proxy 15/15 77,388
- memory_cluster: direct 15/15 122,263 | minjson 15/15 119,414 | toon 15/15 130,596 | proxy 15/15 119,163
- fetch_order: direct 15/15 362,855 | minjson 14/15 321,468 | toon 15/15 439,063 | proxy 15/15 527,414
- fetch_first_event: direct 15/15 175,873 | minjson 15/15 130,726 | toon 15/15 168,417 | proxy 14/15 225,926
- fs_audit_closer: direct 15/15 306,951 | minjson 15/15 249,636 | toon 15/15 227,694 | proxy 14/15 284,714
- fs_audit_notes: direct 15/15 296,245 | minjson 15/15 238,930 | toon 15/15 218,135 | proxy 15/15 205,925
- fs_profile_city: direct 15/15 273,727 | minjson 15/15 215,780 | toon 15/15 228,820 | proxy 15/15 265,994
- fs_patch_user: direct 15/15 302,074 | minjson 15/15 279,026 | toon 15/15 276,231 | proxy 15/15 233,869
- fetch_sensor_max: direct 14/15 527,439 | minjson 14/15 626,461 | toon 13/15 687,425 | proxy 14/15 522,028
- fetch_sensor_at: direct 15/15 256,476 | minjson 15/15 236,604 | toon 15/15 236,041 | proxy 15/15 275,557
- fetch_profile_login: direct 15/15 222,364 | minjson 14/15 165,865 | toon 14/15 188,552 | proxy 13/15 204,164
- fetch_audit_opened: direct 15/15 146,072 | minjson 15/15 134,990 | toon 15/15 146,786 | proxy 15/15 130,819
- sqlite_profile_company: direct 15/15 66,324 | minjson 14/15 79,413 | toon 15/15 61,287 | proxy 14/15 78,600
- sqlite_sensor_avg: direct 15/15 27,671 | minjson 15/15 27,011 | toon 15/15 30,745 | proxy 15/15 32,063
- sqlite_patch_address: direct 14/15 68,786 | minjson 14/15 73,119 | toon 13/15 79,597 | proxy 14/15 97,039
- sqlite_audit_account: direct 15/15 61,389 | minjson 15/15 55,537 | toon 15/15 58,532 | proxy 15/15 51,624
