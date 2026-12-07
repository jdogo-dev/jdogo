# Where JDogo saves the most: JSON vs minified JSON vs TOON vs JDogo

Deterministic token counts (o200k_base), no model involved: every dataset of the December benchmark
(`../2026-12/datasets`), written as pretty JSON (what most MCP servers send), minified JSON, TOON 4.4.0 with its note
("The following data is formatted in TOON format."), and JDogo as `@jdogo/mcp-proxy` sends it (instruction line
included, every value written in full). Reproduce with `node sizes.mjs <proxy dist> <toon module> ../2026-12/datasets`.

## Results

| Dataset | Shape | Rows | JSON | Minified | TOON | JDogo | JDogo vs JSON | vs TOON |
|---|---|---|---|---|---|---|---|---|
| nested orders | orders with item lists | 60 | 9,506 | 5,361 | 5,564 | **3,031** | -68% | **-46%** |
| patch feed | update log, each row sets different fields | 150 | 7,796 | 5,400 | 6,553 | **3,867** | -50% | **-41%** |
| orders | optional fields (paid, shipped, coupon) | 150 | 14,196 | 10,341 | 12,064 | **7,635** | -46% | **-37%** |
| profiles | sparse: many empty fields | 150 | 8,582 | 5,445 | 6,702 | **4,416** | -49% | **-34%** |
| inventory | flat table, repeated values | 500 | 27,139 | 16,639 | 9,508 | **7,057** | -74% | -26% |
| sensor | numbers over time, one constant column | 240 | 11,672 | 7,846 | 6,171 | **4,785** | -59% | -22% |
| audit trail | rows with nested history lists | 20 | 10,260 | 6,849 | 5,782 | **5,063** | -51% | -12% |
| event log | flat events | 200 | 11,264 | 7,657 | 5,477 | **4,907** | -56% | -10% |
| users | flat, uniform | 2,000 | 108,458 | 66,458 | 43,005 | **39,029** | -64% | -9% |
| ledger | flat, uniform, numeric | 2,000 | 106,398 | 68,399 | 43,915 | **41,939** | -61% | -4% |

JDogo is the smallest of the four on all 38 dataset files (the table shows one file per dataset; the variants agree
within a point). Measured again on 2026-12-07 after the two instruction changes below: every JDogo count is 10 tokens
higher (the completeness wording), and nested orders 6 more (the column paths). JDogo is still the smallest everywhere.

## Where the difference is big, and why

- **Nested, optional and sparse data: 34-46% smaller than TOON.** TOON writes a table only when every row has the
  same flat fields; otherwise it falls back to one `key: value` line per field. JDogo keeps a table: optional fields
  are listed only where present, nested lists sit inside the row, and a column whose value never changes is written
  once. This is the shape of most real API results (orders, tickets, user records, change logs).
- **Flat, uniform tables: 4-26% smaller than TOON.** Both write a header and one row per line; JDogo also drops
  columns with a single value and needs no quotes around timestamps.
- **Against JSON: 46-74% smaller everywhere.** Against minified JSON: 19-58%.

## Instruction change (2026-12-06)

The instruction line now names the columns of a flattened object by their path, and describes each list before the
lists inside it. Before, a pull request's columns read `ref, sha, ref, sha` (head and base could not be told
apart), a Kubernetes pod's `cpu,memory,cpu,memory` (limits and requests), and nested orders' `name, city`; a list
inside a list was described before its parent. Now they read `head.ref, head.sha, base.ref, base.sha`,
`resources.limits.cpu ... resources.requests.memory` and `customer.name, customer.address.city`, with
`spec.containers` described before `spec.containers.ports`. The rows are unchanged; the cost is a few tokens per
result (nested orders: +6 of 3,021). Same text in TypeScript, Java and Python, checked by the shared fixtures.

## Instruction change (2026-12-07)

The instruction says the table is complete: "Data is a CSV table of all 200 rows (the complete result; nothing was
left out)". Told only "200 rows", Qwen3.8 Flash could not count the lines by eye, took a fetched table for a cut-off
page and fetched again (`FAILURES.md`). With the wording, its JDogo cost on that task fell 57%. The cost is 10 tokens
per result.

## What it means for the bill

An agent resends every tool result with each later step, so a result read at step 1 of a 5-step task is billed about
5 times. For one nested-orders result (60 rows) in a 5-step task:

| | Input tokens for that result | Saved by JDogo |
|---|---|---|
| JSON | 47,530 | 32,375 |
| TOON | 27,820 | 12,665 |
| JDogo | 15,155 | |

At an illustrative $3 per million input tokens, that is $0.097 saved per task against JSON and $0.038 against TOON;
over 100,000 such tasks, about $9,700 and $3,800. Prompt caching lowers the price of resent tokens on providers that
offer it, so the real saving is smaller where caching applies, and larger without it.

## What the paid runs showed (run 6, 1,440 task runs)

On the agent tasks, which mix small and large results, JDogo's tool output was 29% smaller than JSON's and 11%
smaller than TOON's; the billed cost was 8.4% lower than JSON (significant) and the same as TOON within noise. The
biggest differences above come from large nested results, which are a minority of the run-6 tasks.
