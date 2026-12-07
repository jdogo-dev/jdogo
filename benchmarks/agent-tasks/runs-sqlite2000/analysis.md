288 task runs, billed $0.1688

| Model | Arm | Solved (strict) | Solved (value) | Tool-output tokens | Prompt tokens | Billed | Cost per solved task |
|---|---|---|---|---|---|---|---|
| anthropic/claude-haiku-5.5 | direct | 24/24 | 24/24 | 6,899 | 100,774 | $0.0130 | $0.00054 |
| anthropic/claude-haiku-5.5 | minjson | 24/24 | 24/24 | 7,119 | 103,994 | $0.0135 | $0.00056 |
| anthropic/claude-haiku-5.5 | toon | 24/24 | 24/24 | 7,231 | 105,586 | $0.0136 | $0.00057 |
| anthropic/claude-haiku-5.5 | proxy | 24/24 | 24/24 | 7,606 | 105,977 | $0.0136 | $0.00057 |
| openai/gpt-6-luna | direct | 24/24 | 24/24 | 7,290 | 43,817 | $0.0055 | $0.00023 |
| openai/gpt-6-luna | minjson | 23/24 | 23/24 | 7,012 | 42,500 | $0.0053 | $0.00023 |
| openai/gpt-6-luna | toon | 24/24 | 24/24 | 7,152 | 43,162 | $0.0054 | $0.00022 |
| openai/gpt-6-luna | proxy | 23/24 | 23/24 | 7,291 | 43,833 | $0.0054 | $0.00024 |
| qwen/qwen3.8-flash | direct | 21/24 | 21/24 | 22,238 | 178,267 | $0.0206 | $0.00098 |
| qwen/qwen3.8-flash | minjson | 24/24 | 24/24 | 34,846 | 237,726 | $0.0248 | $0.00103 |
| qwen/qwen3.8-flash | toon | 21/24 | 21/24 | 25,161 | 207,498 | $0.0238 | $0.00114 |
| qwen/qwen3.8-flash | proxy | 22/24 | 22/24 | 27,615 | 224,127 | $0.0242 | $0.00110 |
| **all** | direct | 69/72 | 69/72 | 36,427 | 322,858 | $0.0391 | $0.00057 |
| **all** | minjson | 71/72 | 71/72 | 48,977 | 384,220 | $0.0437 | $0.00061 |
| **all** | toon | 69/72 | 69/72 | 39,544 | 356,246 | $0.0428 | $0.00062 |
| **all** | proxy | 69/72 | 69/72 | 42,512 | 373,937 | $0.0432 | $0.00063 |

JDogo (proxy) against each arm, paired by model, task and repeat:

| Against | Pairs | Solved JDogo / other | Only JDogo / only other | McNemar p | Accuracy difference, points (95% CI) | Prompt tokens | Billed (95% CI) | Cost per solved task, JDogo / other |
|---|---|---|---|---|---|---|---|---|
| direct | 72 | 69 / 69 | 1 / 1 | 1.000 | +0.0 (-3.8 to +3.8) | +15.8% | +10.6% (-2.7 to +27.8) | $0.00063 / $0.00057 |
| minjson | 72 | 69 / 71 | 1 / 3 | 0.625 | -2.8 (-8.2 to +2.6) | -2.7% | -1.0% (-18.6 to +20.6) | $0.00063 / $0.00061 |
| toon | 72 | 69 / 69 | 2 / 2 | 1.000 | +0.0 (-5.4 to +5.4) | +5.0% | +0.9% (-11.3 to +15.5) | $0.00063 / $0.00062 |

Per task: solved per arm, and prompt tokens per arm (all models and repeats):
- sqlite_coupons: direct 9/9 41,776 | minjson 9/9 42,451 | toon 9/9 56,405 | proxy 9/9 39,211
- sqlite_slowest_event: direct 9/9 41,901 | minjson 9/9 41,770 | toon 9/9 60,518 | proxy 9/9 54,152
- sqlite_order_lookup: direct 7/9 48,411 | minjson 9/9 89,817 | toon 8/9 51,901 | proxy 8/9 92,444
- sqlite_customer_spend: direct 9/9 36,413 | minjson 9/9 69,623 | toon 9/9 40,106 | proxy 9/9 41,104
- sqlite_profile_company: direct 9/9 37,428 | minjson 9/9 31,817 | toon 9/9 39,805 | proxy 9/9 41,695
- sqlite_sensor_avg: direct 9/9 21,298 | minjson 9/9 15,412 | toon 9/9 16,077 | proxy 9/9 20,140
- sqlite_patch_address: direct 8/9 64,408 | minjson 9/9 52,159 | toon 8/9 53,102 | proxy 8/9 49,416
- sqlite_audit_account: direct 9/9 31,223 | minjson 8/9 41,171 | toon 8/9 38,332 | proxy 8/9 35,775
