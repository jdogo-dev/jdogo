Subgroup: the 16 large-result tasks (PLAN.md criterion 3)
960 task runs, billed $1.3699

| Model | Arm | Solved (strict) | Solved (value) | Tool-output tokens | Prompt tokens | Billed | Cost per solved task |
|---|---|---|---|---|---|---|---|
| anthropic/claude-haiku-5.5 | direct | 80/80 | 80/80 | 526,265 | 1,619,850 | $0.1772 | $0.00222 |
| anthropic/claude-haiku-5.5 | minjson | 80/80 | 80/80 | 428,550 | 1,477,559 | $0.1634 | $0.00204 |
| anthropic/claude-haiku-5.5 | toon | 80/80 | 80/80 | 435,218 | 1,531,125 | $0.1686 | $0.00211 |
| anthropic/claude-haiku-5.5 | proxy | 79/80 | 80/80 | 379,176 | 1,405,309 | $0.1563 | $0.00198 |
| openai/gpt-6-luna | direct | 80/80 | 80/80 | 555,935 | 929,166 | $0.0495 | $0.00062 |
| openai/gpt-6-luna | minjson | 78/80 | 78/80 | 414,987 | 802,644 | $0.0382 | $0.00049 |
| openai/gpt-6-luna | toon | 79/80 | 79/80 | 442,536 | 937,520 | $0.0367 | $0.00046 |
| openai/gpt-6-luna | proxy | 79/80 | 79/80 | 383,194 | 875,723 | $0.0387 | $0.00049 |
| qwen/qwen3.8-flash | direct | 76/80 | 76/80 | 608,240 | 1,487,476 | $0.1420 | $0.00187 |
| qwen/qwen3.8-flash | minjson | 76/80 | 76/80 | 459,538 | 1,364,600 | $0.1261 | $0.00166 |
| qwen/qwen3.8-flash | toon | 74/80 | 74/80 | 465,923 | 1,668,184 | $0.1328 | $0.00179 |
| qwen/qwen3.8-flash | proxy | 70/80 | 70/80 | 422,880 | 1,639,475 | $0.1403 | $0.00200 |
| **all** | direct | 236/240 | 236/240 | 1,690,440 | 4,036,492 | $0.3688 | $0.00156 |
| **all** | minjson | 234/240 | 234/240 | 1,303,075 | 3,644,803 | $0.3277 | $0.00140 |
| **all** | toon | 233/240 | 233/240 | 1,343,677 | 4,136,829 | $0.3381 | $0.00145 |
| **all** | proxy | 228/240 | 229/240 | 1,185,250 | 3,920,507 | $0.3353 | $0.00147 |

JDogo (proxy) against each arm, paired by model, task and repeat:

| Against | Pairs | Solved JDogo / other | Only JDogo / only other | McNemar p | Accuracy difference, points (95% CI) | Prompt tokens | Billed (95% CI) | Cost per solved task, JDogo / other |
|---|---|---|---|---|---|---|---|---|
| direct | 240 | 228 / 236 | 3 / 11 | 0.057 | -3.3 (-6.4 to -0.3) | -2.9% | -9.1% (-16.9 to -0.9) | $0.00147 / $0.00156 |
| minjson | 240 | 228 / 234 | 4 / 10 | 0.180 | -2.5 (-5.5 to +0.5) | +7.6% | +2.3% (-5.4 to +10.6) | $0.00147 / $0.00140 |
| toon | 240 | 228 / 233 | 6 / 11 | 0.332 | -2.1 (-5.4 to +1.3) | -5.2% | -0.8% (-8.4 to +6.9) | $0.00147 / $0.00145 |

Per task: solved per arm, and prompt tokens per arm (all models and repeats):
- sqlite_order_lookup: direct 14/15 71,477 | minjson 14/15 147,238 | toon 14/15 89,537 | proxy 11/15 141,938
- fs_order_customer: direct 14/15 568,682 | minjson 15/15 425,796 | toon 14/15 804,497 | proxy 14/15 454,450
- fs_first_logout: direct 15/15 329,758 | minjson 15/15 264,214 | toon 15/15 226,215 | proxy 15/15 220,446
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
- sqlite_patch_address: direct 14/15 68,786 | minjson 14/15 73,119 | toon 13/15 79,597 | proxy 14/15 97,039
- sqlite_audit_account: direct 15/15 61,389 | minjson 15/15 55,537 | toon 15/15 58,532 | proxy 15/15 51,624
