# Round 5: shop_out_of_stock_v2, the reworded twin task (2026-12-08)

Same data and expected answer as shop_out_of_stock (SKU-0017, SKU-0203, SKU-0311), but the last turn says
"call list_products once more". In v1 the last change only appears if the model re-checks unasked, so every
handle and delta arm missed it on Codex (round 2) and Gemini (round 4). v1 is kept for comparison.

All 11 arms, RC pin rc-faa8981acc1c (67e0344), one run each: **22/22 correct**, $6.78.

| Arm | Codex | Gemini Hydrogen |
|---|---:|---:|
| jdogo_4_0_rc | $0.052 | **$0.252** |
| json_query_delta | **$0.045** | $0.311 |
| jdogo_no_delta | $0.048 | $0.309 |
| json_unified_delta | $0.049 | $0.306 |
| json_unified | $0.075 | $0.290 |
| fair_json_query | $0.079 | $0.282 |
| jdogo_no_lazy | $0.068 | $0.483 |
| jdogo_3_0 | $0.102 | $0.841 |
| gcf | $0.101 | $1.034 |
| toon | $0.153 | $0.889 |
| raw_json | $0.161 | $0.853 |

With the instruction in the question, every arm gets it right: v1 measured whether a model re-checks on its own.
Handle arms cost 1.3–3× less than full-table arms on Codex and about 3× less on Gemini. Haiku runs v2 as part of
round 3.
