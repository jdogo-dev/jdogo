# Round 14 (Claude Code): `lens` vs Claude Code's own file and shell tools (2026-12-23)

Same files, questions and `lens` build as `round14-lens-codex`. Claude Code with `claude-haiku-4-5`, 3 repeats, arm
order rotated, cost as Claude Code reports it. Harness: `lens_check.py --model claude-haiku`.

- **shell**: Claude Code's `Read`, `Grep`, `Glob` and Bash limited to read-and-compute commands (`head`, `tail`, `wc`,
  `cat`, `ls`, `awk`, `grep`, `cut`, `sort`, `uniq`, `jq`, `python3`), a copy of the files as its working folder, no MCP.
- **lens**: only the `lens` MCP server (`lens_list`, `lens_open`, `jdogo_ctx`); Claude Code's built-in tools off.

| Arm | Correct | Cost per correct answer | Tool output per run (median / max) | Calls per run |
|---|---:|---:|---:|---:|
| shell | 23/24 | $0.0836 | 9,734 / 24,941 | 6.4 |
| lens | **24/24** | **$0.0404 (−52%)** | 390 / 7,060 | 3.4 |

| Question | lens | shell |
|---|---|---|
| fin_sum_travel | 3/3, $0.056 | 2/3, $0.094 |
| fin_top_category | 3/3, $0.035 | 3/3, $0.099 |
| fin_disputed_accounts | 3/3, $0.040 | 3/3, $0.104 |
| k8s_billing_failing | 3/3, $0.034 | 3/3, $0.082 |
| k8s_oom_namespace | 3/3, $0.046 | 3/3, $0.055 |
| sec_top_failed_ip | 3/3, $0.038 | 3/3, $0.072 |
| sec_users_from_ip | 3/3, $0.039 | 3/3, $0.051 |
| handoff_sum | 3/3, $0.035 | 3/3, $0.083 |

- `lens` was cheaper on every question. Haiku with a shell read large parts of the files (`Read` returns up to 2,000
  lines) and made about twice as many calls; its one miss summed the wrong rows (107,341.53 for 62,003.94).
- No run lacked a tool call; Claude Code offered the `lens` tools every time (unlike Codex 0.160, which hid them in 7 of
  24 first attempts).

With Codex (−24%, or −13% counting the hidden-tool attempts) this passes the stop rule in `DATA_LENS_4_1.md` on
Claude Code and is a modest gain on Codex. $2.89 in all.
