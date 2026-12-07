864 task runs, billed $1.0479

| Model | Arm | Solved (strict) | Solved (value) | Tool-output tokens | Prompt tokens | Billed | Cost per solved task |
|---|---|---|---|---|---|---|---|
| anthropic/claude-haiku-5.5 | direct | 70/72 | 70/72 | 324,283 | 1,148,052 | $0.1274 | $0.00182 |
| anthropic/claude-haiku-5.5 | minjson | 67/72 | 68/72 | 270,182 | 1,121,428 | $0.1253 | $0.00187 |
| anthropic/claude-haiku-5.5 | toon | 70/72 | 70/72 | 268,073 | 1,075,912 | $0.1207 | $0.00172 |
| anthropic/claude-haiku-5.5 | proxy | 69/72 | 70/72 | 231,774 | 971,861 | $0.1116 | $0.00162 |
| openai/gpt-6-luna | direct | 72/72 | 72/72 | 350,823 | 727,707 | $0.0433 | $0.00060 |
| openai/gpt-6-luna | minjson | 69/72 | 69/72 | 259,405 | 579,249 | $0.0311 | $0.00045 |
| openai/gpt-6-luna | toon | 70/72 | 70/72 | 260,575 | 568,539 | $0.0312 | $0.00045 |
| openai/gpt-6-luna | proxy | 69/72 | 69/72 | 224,603 | 604,373 | $0.0323 | $0.00047 |
| qwen/qwen3.8-flash | direct | 69/72 | 69/72 | 379,962 | 1,010,203 | $0.1093 | $0.00158 |
| qwen/qwen3.8-flash | minjson | 67/72 | 67/72 | 303,231 | 1,052,329 | $0.1035 | $0.00154 |
| qwen/qwen3.8-flash | toon | 70/72 | 70/72 | 278,698 | 1,094,436 | $0.0969 | $0.00138 |
| qwen/qwen3.8-flash | proxy | 65/72 | 65/72 | 320,068 | 1,351,456 | $0.1152 | $0.00177 |
| **all** | direct | 211/216 | 211/216 | 1,055,068 | 2,885,962 | $0.2799 | $0.00133 |
| **all** | minjson | 203/216 | 204/216 | 832,818 | 2,753,006 | $0.2599 | $0.00128 |
| **all** | toon | 210/216 | 210/216 | 807,346 | 2,738,887 | $0.2489 | $0.00119 |
| **all** | proxy | 203/216 | 204/216 | 776,445 | 2,927,690 | $0.2591 | $0.00128 |

JDogo (proxy) against each arm, paired by model, task and repeat:

| Against | Pairs | Solved JDogo / other | Only JDogo / only other | McNemar p | Accuracy difference, points (95% CI) | Prompt tokens | Billed (95% CI) | Cost per solved task, JDogo / other |
|---|---|---|---|---|---|---|---|---|
| direct | 216 | 203 / 211 | 2 / 10 | 0.039 | -3.7 (-6.8 to -0.6) | +1.4% | -7.4% (-14.9 to +1.5) | $0.00128 / $0.00133 |
| minjson | 216 | 203 / 203 | 8 / 8 | 1.000 | +0.0 (-3.6 to +3.6) | +6.3% | -0.3% (-9.5 to +9.9) | $0.00128 / $0.00128 |
| toon | 216 | 203 / 210 | 3 / 10 | 0.092 | -3.2 (-6.5 to +0.0) | +6.9% | +4.1% (-4.9 to +14.4) | $0.00128 / $0.00119 |

Per task: solved per arm, and prompt tokens per arm (all models and repeats):
- sqlite_coupons: direct 9/9 39,430 | minjson 9/9 41,399 | toon 9/9 34,849 | proxy 9/9 113,994
- sqlite_slowest_event: direct 9/9 45,184 | minjson 9/9 46,082 | toon 9/9 37,838 | proxy 8/9 84,194
- sqlite_order_lookup: direct 7/9 44,629 | minjson 8/9 45,192 | toon 7/9 53,018 | proxy 6/9 45,871
- sqlite_customer_spend: direct 9/9 42,027 | minjson 8/9 42,922 | toon 9/9 34,684 | proxy 9/9 114,790
- fs_order_customer: direct 9/9 275,736 | minjson 8/9 333,053 | toon 9/9 435,502 | proxy 9/9 203,339
- fs_first_logout: direct 9/9 205,966 | minjson 9/9 159,068 | toon 9/9 140,053 | proxy 9/9 187,833
- fs_test_files: direct 9/9 73,032 | minjson 8/9 75,201 | toon 9/9 73,032 | proxy 9/9 73,032
- fs_largest_module: direct 9/9 73,431 | minjson 9/9 73,431 | toon 9/9 73,431 | proxy 9/9 73,431
- memory_calls: direct 9/9 46,542 | minjson 9/9 45,160 | toon 9/9 44,818 | proxy 9/9 45,015
- memory_cluster: direct 9/9 71,559 | minjson 9/9 77,588 | toon 9/9 69,918 | proxy 9/9 70,488
- fetch_order: direct 9/9 254,661 | minjson 8/9 269,908 | toon 9/9 213,095 | proxy 8/9 206,698
- fetch_first_event: direct 9/9 106,466 | minjson 9/9 94,106 | toon 9/9 97,712 | proxy 9/9 156,303
- fs_audit_closer: direct 9/9 185,797 | minjson 9/9 143,299 | toon 9/9 139,082 | proxy 9/9 137,029
- fs_audit_notes: direct 9/9 177,758 | minjson 9/9 143,358 | toon 9/9 130,881 | proxy 9/9 134,627
- fs_profile_city: direct 9/9 160,869 | minjson 9/9 134,887 | toon 9/9 140,023 | proxy 8/9 116,317
- fs_patch_user: direct 9/9 194,975 | minjson 9/9 158,116 | toon 9/9 166,610 | proxy 9/9 141,137
- fetch_sensor_max: direct 9/9 375,893 | minjson 9/9 388,825 | toon 9/9 344,988 | proxy 8/9 367,463
- fetch_sensor_at: direct 9/9 158,075 | minjson 9/9 164,525 | toon 9/9 174,127 | proxy 9/9 147,860
- fetch_profile_login: direct 9/9 128,920 | minjson 7/9 98,649 | toon 7/9 114,491 | proxy 8/9 117,910
- fetch_audit_opened: direct 7/9 96,287 | minjson 6/9 71,030 | toon 7/9 73,852 | proxy 7/9 73,461
- sqlite_profile_company: direct 9/9 37,143 | minjson 9/9 38,438 | toon 9/9 41,407 | proxy 8/9 99,512
- sqlite_sensor_avg: direct 9/9 23,188 | minjson 9/9 22,311 | toon 9/9 21,284 | proxy 9/9 22,321
- sqlite_patch_address: direct 8/9 37,087 | minjson 7/9 59,389 | toon 9/9 37,335 | proxy 8/9 160,839
- sqlite_audit_account: direct 9/9 31,307 | minjson 8/9 27,069 | toon 9/9 46,857 | proxy 8/9 34,226

Errors (1):
- openai/gpt-6-luna fs_profile_city proxy: <urlopen error [Errno -3] Temporary failure in name resolution>

Subgroup: the 16 large-result tasks (PLAN.md criterion 3)
576 task runs, billed $0.8771

| Model | Arm | Solved (strict) | Solved (value) | Tool-output tokens | Prompt tokens | Billed | Cost per solved task |
|---|---|---|---|---|---|---|---|
| anthropic/claude-haiku-5.5 | direct | 46/48 | 46/48 | 317,616 | 976,174 | $0.1068 | $0.00232 |
| anthropic/claude-haiku-5.5 | minjson | 44/48 | 45/48 | 263,512 | 950,607 | $0.1048 | $0.00238 |
| anthropic/claude-haiku-5.5 | toon | 46/48 | 46/48 | 263,226 | 909,838 | $0.1006 | $0.00219 |
| anthropic/claude-haiku-5.5 | proxy | 45/48 | 46/48 | 226,429 | 802,493 | $0.0905 | $0.00201 |
| openai/gpt-6-luna | direct | 48/48 | 48/48 | 343,773 | 652,041 | $0.0394 | $0.00082 |
| openai/gpt-6-luna | minjson | 45/48 | 45/48 | 253,860 | 505,765 | $0.0275 | $0.00061 |
| openai/gpt-6-luna | toon | 46/48 | 46/48 | 255,576 | 495,704 | $0.0276 | $0.00060 |
| openai/gpt-6-luna | proxy | 45/48 | 45/48 | 219,600 | 531,675 | $0.0287 | $0.00064 |
| qwen/qwen3.8-flash | direct | 45/48 | 45/48 | 368,801 | 843,354 | $0.0935 | $0.00208 |
| qwen/qwen3.8-flash | minjson | 44/48 | 44/48 | 293,254 | 872,540 | $0.0869 | $0.00198 |
| qwen/qwen3.8-flash | toon | 46/48 | 46/48 | 272,022 | 943,491 | $0.0825 | $0.00179 |
| qwen/qwen3.8-flash | proxy | 42/48 | 42/48 | 274,905 | 996,257 | $0.0883 | $0.00210 |
| **all** | direct | 139/144 | 139/144 | 1,030,190 | 2,471,569 | $0.2397 | $0.00172 |
| **all** | minjson | 133/144 | 134/144 | 810,626 | 2,328,912 | $0.2192 | $0.00165 |
| **all** | toon | 138/144 | 138/144 | 790,824 | 2,349,033 | $0.2107 | $0.00153 |
| **all** | proxy | 132/144 | 133/144 | 720,934 | 2,330,425 | $0.2075 | $0.00157 |

JDogo (proxy) against each arm, paired by model, task and repeat:

| Against | Pairs | Solved JDogo / other | Only JDogo / only other | McNemar p | Accuracy difference, points (95% CI) | Prompt tokens | Billed (95% CI) | Cost per solved task, JDogo / other |
|---|---|---|---|---|---|---|---|---|
| direct | 144 | 132 / 139 | 2 / 9 | 0.065 | -4.9 (-9.3 to -0.4) | -5.7% | -13.4% (-21.0 to -4.4) | $0.00157 / $0.00172 |
| minjson | 144 | 132 / 133 | 6 / 7 | 1.000 | -0.7 (-5.6 to +4.2) | +0.1% | -5.3% (-14.9 to +5.1) | $0.00157 / $0.00165 |
| toon | 144 | 132 / 138 | 3 / 9 | 0.146 | -4.2 (-8.8 to +0.5) | -0.8% | -1.5% (-10.9 to +8.9) | $0.00157 / $0.00153 |

Per task: solved per arm, and prompt tokens per arm (all models and repeats):
- sqlite_order_lookup: direct 7/9 44,629 | minjson 8/9 45,192 | toon 7/9 53,018 | proxy 6/9 45,871
- fs_order_customer: direct 9/9 275,736 | minjson 8/9 333,053 | toon 9/9 435,502 | proxy 9/9 203,339
- fs_first_logout: direct 9/9 205,966 | minjson 9/9 159,068 | toon 9/9 140,053 | proxy 9/9 187,833
- fetch_order: direct 9/9 254,661 | minjson 8/9 269,908 | toon 9/9 213,095 | proxy 8/9 206,698
- fetch_first_event: direct 9/9 106,466 | minjson 9/9 94,106 | toon 9/9 97,712 | proxy 9/9 156,303
- fs_audit_closer: direct 9/9 185,797 | minjson 9/9 143,299 | toon 9/9 139,082 | proxy 9/9 137,029
- fs_audit_notes: direct 9/9 177,758 | minjson 9/9 143,358 | toon 9/9 130,881 | proxy 9/9 134,627
- fs_profile_city: direct 9/9 160,869 | minjson 9/9 134,887 | toon 9/9 140,023 | proxy 8/9 116,317
- fs_patch_user: direct 9/9 194,975 | minjson 9/9 158,116 | toon 9/9 166,610 | proxy 9/9 141,137
- fetch_sensor_max: direct 9/9 375,893 | minjson 9/9 388,825 | toon 9/9 344,988 | proxy 8/9 367,463
- fetch_sensor_at: direct 9/9 158,075 | minjson 9/9 164,525 | toon 9/9 174,127 | proxy 9/9 147,860
- fetch_profile_login: direct 9/9 128,920 | minjson 7/9 98,649 | toon 7/9 114,491 | proxy 8/9 117,910
- fetch_audit_opened: direct 7/9 96,287 | minjson 6/9 71,030 | toon 7/9 73,852 | proxy 7/9 73,461
- sqlite_profile_company: direct 9/9 37,143 | minjson 9/9 38,438 | toon 9/9 41,407 | proxy 8/9 99,512
- sqlite_patch_address: direct 8/9 37,087 | minjson 7/9 59,389 | toon 9/9 37,335 | proxy 8/9 160,839
- sqlite_audit_account: direct 9/9 31,307 | minjson 8/9 27,069 | toon 9/9 46,857 | proxy 8/9 34,226

Errors (1):
- openai/gpt-6-luna fs_profile_city proxy: <urlopen error [Errno -3] Temporary failure in name resolution>
