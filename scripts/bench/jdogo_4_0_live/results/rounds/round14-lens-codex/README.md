# Round 14: `lens` (files as handles) vs Codex's own shell (2026-12-23)

The first check of the 4.1 "Data Lens" prototype (`@jdogo/mcp-proxy lens`, build `vendor/jdogo-lens-1a2852e792ba`,
branch `feat/lens`). Eight held-out questions over four data files written from the held-out datasets
(`lens_data/`): `finance/transactions.csv` (1,500 rows, 44k tokens), `k8s/pods.jsonl` (2,500, 171k),
`security/logins.csv` (2,001, 70k), `sales/orders.json` (1,000, 83k). Codex `gpt-6.1-terra`, 3 repeats, arm order
rotated, list prices. Harness: `lens_check.py`.

Arms:
- **shell**: Codex's own shell (read-only sandbox), the files in its working folder, no MCP tools. This is how a Codex
  user would read a CSV today.
- **lens**: `lens --root lens_data`: `lens_list`, `lens_open` (a handle card: columns, row count, one sample row)
  and `jdogo_ctx`; Codex's shell off.

| Arm | Correct | Cost per correct answer | Tool output per run (median / max) |
|---|---:|---:|---:|
| shell | 24/24 | $0.0124 | 558 / 170,843 |
| lens | 24/24 | **$0.0094 (−24%)** | 359 / 3,131 |

| Question | lens | shell |
|---|---|---|
| fin_sum_travel | 3/3, $0.0087 | 3/3, $0.0085 |
| fin_top_category | 3/3, $0.0082 | 3/3, $0.0165 (printed 15k tokens of the file) |
| fin_disputed_accounts | 3/3, $0.0080 | 3/3, $0.0073 |
| k8s_billing_failing | 3/3, $0.0092 | 3/3, $0.0264 (printed the whole 171k-token file) |
| k8s_oom_namespace | 3/3, $0.0092 | 3/3, $0.0085 |
| sec_top_failed_ip | 3/3, $0.0121 | 3/3, $0.0137 |
| sec_users_from_ip | 3/3, $0.0105 | 3/3, $0.0115 |
| handoff_sum | 3/3, $0.0092 | 3/3, $0.0064 |

- **Where lens wins:** when the shell run prints the file (or much of it) into the context. When Codex writes a good
  `awk`/`python` one-liner, the shell is as cheap or cheaper (4 of 8 questions).
- **Codex hid the lens tools in 7 of the 24 first attempts.** The server started and listed its tools (logged), but
  Codex offered the model only its own resource tools, and the model answered "no tools available". Following the
  harness rule for runs without a tool call, those 7 were run again (all got the tools and answered correctly); the
  first attempts are kept in `no_tool_attempts.jsonl` ($0.033). Counting them, lens is $0.0108 per correct answer
  (−13%). The official filesystem server's tools were never offered by Codex 0.160 (also with one tool, without
  `outputSchema`, without `$schema`), so that arm could not run.

Against the stop rule in `DATA_LENS_4_1.md` ("a clear margin on cost per correct answer"): a 13–24% gain, all of it
from runs where the shell printed data, is a modest margin on Codex. $0.56 in all.
