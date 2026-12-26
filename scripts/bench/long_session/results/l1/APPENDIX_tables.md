# L1 offline replay

No model was called. Proxy: @jdogo/mcp-proxy 4.3.1 (vendor/jdogo-v431-119288f).

## replay_small.jsonl

4200 tool calls replayed. State errors: **0** (not checked: 0, arm E).

Tool-output tokens for a whole session (every whole-table tool called once per turn; summed over workloads). C and D exclude the `jdogo_ctx` questions a model would add.

| schedule | A raw JSON | B encoding only | C handles | D handles + deltas | F deltas only | D / A |
|---|---|---|---|---|---|---|
| session | 908,118 | 519,763 | 53,482 | 20,532 | 184,271 | 2.3% |
| const:0 | 884,112 | 505,056 | 51,960 | 6,286 | 25,161 | 0.7% |
| const:0.01 | 884,139 | 505,390 | 51,937 | 15,699 | 34,705 | 1.8% |
| const:0.1 | 887,119 | 508,759 | 51,948 | 34,633 | 53,552 | 3.9% |
| const:0.25 | 888,953 | 510,766 | 51,715 | 63,456 | 82,285 | 7.1% |
| const:0.5 | 890,455 | 512,435 | 52,142 | 44,121 | 327,865 | 5.0% |
| const:1.0 | 891,503 | 513,562 | 51,970 | 53,105 | 415,946 | 6.0% |

Routes of arm D per schedule (handle = a new handle card, patch, unchanged):

- session: patch 50, unchanged 35, handle 32, full 3
- const:0: unchanged 115, handle 4, full 1
- const:0.01: patch 115, handle 4, full 1
- const:0.1: patch 115, handle 4, full 1
- const:0.25: patch 115, handle 4, full 1
- const:0.5: patch 60, handle 58, full 2
- const:1.0: handle 74, full 24, patch 22

## fix_small.jsonl

3120 tool calls replayed. State errors: **0** (not checked: 0, arm E).

Tool-output tokens for a whole session (every whole-table tool called once per turn; summed over workloads). C and D exclude the `jdogo_ctx` questions a model would add.

| schedule | D handles + deltas | F deltas only | D / A |
|---|---|---|---|
| const:0.01:unset_some@5 | 17,492 | 55,218 | n/a |
| const:0.01:null_some@5 | 15,876 | 34,828 | n/a |
| const:0.01:drop_col@5 | 17,141 | 52,135 | n/a |
| const:0.01:dup_id@5:undup_id@6 | 17,374 | 163,763 | n/a |
| const:0.01:add_col@5 | 17,819 | 58,465 | n/a |
| const:0.01:reorder@5 | 15,775 | 34,675 | n/a |
| session | 20,511 | 184,351 | n/a |
| const:0 | 6,111 | 25,184 | n/a |
| const:0.01 | 15,778 | 34,659 | n/a |
| const:0.1 | 34,558 | 53,529 | n/a |
| const:0.25 | 63,335 | 82,170 | n/a |
| const:0.5 | 44,066 | 327,924 | n/a |
| const:1.0 | 53,375 | 415,924 | n/a |

Routes of arm D per schedule (handle = a new handle card, patch, unchanged):

- const:0.01:unset_some@5: patch 110, handle 8, full 2
- const:0.01:null_some@5: patch 115, handle 4, full 1
- const:0.01:drop_col@5: patch 110, handle 8, full 2
- const:0.01:dup_id@5:undup_id@6: patch 88, handle 30, full 2
- const:0.01:add_col@5: patch 110, handle 8, full 2
- const:0.01:reorder@5: patch 115, handle 4, full 1
- session: patch 50, unchanged 35, handle 32, full 3
- const:0: unchanged 115, handle 4, full 1
- const:0.01: patch 115, handle 4, full 1
- const:0.1: patch 115, handle 4, full 1
- const:0.25: patch 115, handle 4, full 1
- const:0.5: patch 60, handle 58, full 2
- const:1.0: handle 74, full 24, patch 22

## edges_small.jsonl

2880 tool calls replayed. State errors: **200** (not checked: 0, arm E).

- D k8s const:0.01:unset_some@5 turn 5 list_pods (patch): {'missing': 0, 'extra': 0, 'wrong': 3, 'example': {'key': 'billing-api-00022', 'view': {'name': 'billing-api-00022', 'namespace': 'billing', 'deployment': 'billing-api', 'node': 'node-18', 'status': 'Running', 'restarts': 2, 'cpu_m': 1560, 'mem_mi': 1860, 'image_tag': None}, 'truth': {'name': 'billing-api-00022', 'namespace': 'billing', 'deployment': 'billing-api', 'node': 'node-18', 'status': 'Running', 'restarts': 2, 'cpu_m': 1560, 'mem_mi': 1860}}}
- D k8s const:0.01:unset_some@5 turn 6 list_pods (patch): {'missing': 0, 'extra': 0, 'wrong': 3, 'example': {'key': 'billing-api-00022', 'view': {'name': 'billing-api-00022', 'namespace': 'billing', 'deployment': 'billing-api', 'node': 'node-18', 'status': 'Running', 'restarts': 2, 'cpu_m': 1560, 'mem_mi': 1860, 'image_tag': None}, 'truth': {'name': 'billing-api-00022', 'namespace': 'billing', 'deployment': 'billing-api', 'node': 'node-18', 'status': 'Running', 'restarts': 2, 'cpu_m': 1560, 'mem_mi': 1860}}}
- D k8s const:0.01:unset_some@5 turn 7 list_pods (patch): {'missing': 0, 'extra': 0, 'wrong': 3, 'example': {'key': 'billing-api-00022', 'view': {'name': 'billing-api-00022', 'namespace': 'billing', 'deployment': 'billing-api', 'node': 'node-18', 'status': 'Running', 'restarts': 2, 'cpu_m': 1560, 'mem_mi': 1860, 'image_tag': None}, 'truth': {'name': 'billing-api-00022', 'namespace': 'billing', 'deployment': 'billing-api', 'node': 'node-18', 'status': 'Running', 'restarts': 2, 'cpu_m': 1560, 'mem_mi': 1860}}}
- D k8s const:0.01:unset_some@5 turn 8 list_pods (patch): {'missing': 0, 'extra': 0, 'wrong': 3, 'example': {'key': 'billing-api-00022', 'view': {'name': 'billing-api-00022', 'namespace': 'billing', 'deployment': 'billing-api', 'node': 'node-18', 'status': 'Running', 'restarts': 2, 'cpu_m': 1560, 'mem_mi': 1860, 'image_tag': None}, 'truth': {'name': 'billing-api-00022', 'namespace': 'billing', 'deployment': 'billing-api', 'node': 'node-18', 'status': 'Running', 'restarts': 2, 'cpu_m': 1560, 'mem_mi': 1860}}}
- D k8s const:0.01:unset_some@5 turn 9 list_pods (patch): {'missing': 0, 'extra': 0, 'wrong': 3, 'example': {'key': 'billing-api-00022', 'view': {'name': 'billing-api-00022', 'namespace': 'billing', 'deployment': 'billing-api', 'node': 'node-18', 'status': 'Running', 'restarts': 2, 'cpu_m': 1560, 'mem_mi': 1860, 'image_tag': None}, 'truth': {'name': 'billing-api-00022', 'namespace': 'billing', 'deployment': 'billing-api', 'node': 'node-18', 'status': 'Running', 'restarts': 2, 'cpu_m': 1560, 'mem_mi': 1860}}}
- D k8s const:0.01:unset_some@5 turn 10 list_pods (patch): {'missing': 0, 'extra': 0, 'wrong': 3, 'example': {'key': 'billing-api-00022', 'view': {'name': 'billing-api-00022', 'namespace': 'billing', 'deployment': 'billing-api', 'node': 'node-18', 'status': 'Running', 'restarts': 2, 'cpu_m': 1560, 'mem_mi': 1860, 'image_tag': None}, 'truth': {'name': 'billing-api-00022', 'namespace': 'billing', 'deployment': 'billing-api', 'node': 'node-18', 'status': 'Running', 'restarts': 2, 'cpu_m': 1560, 'mem_mi': 1860}}}
- D k8s const:0.01:unset_some@5 turn 11 list_pods (patch): {'missing': 0, 'extra': 0, 'wrong': 3, 'example': {'key': 'billing-api-00022', 'view': {'name': 'billing-api-00022', 'namespace': 'billing', 'deployment': 'billing-api', 'node': 'node-18', 'status': 'Running', 'restarts': 2, 'cpu_m': 1560, 'mem_mi': 1860, 'image_tag': None}, 'truth': {'name': 'billing-api-00022', 'namespace': 'billing', 'deployment': 'billing-api', 'node': 'node-18', 'status': 'Running', 'restarts': 2, 'cpu_m': 1560, 'mem_mi': 1860}}}
- D k8s const:0.01:unset_some@5 turn 12 list_pods (patch): {'missing': 0, 'extra': 0, 'wrong': 3, 'example': {'key': 'billing-api-00022', 'view': {'name': 'billing-api-00022', 'namespace': 'billing', 'deployment': 'billing-api', 'node': 'node-18', 'status': 'Running', 'restarts': 2, 'cpu_m': 1560, 'mem_mi': 1860, 'image_tag': None}, 'truth': {'name': 'billing-api-00022', 'namespace': 'billing', 'deployment': 'billing-api', 'node': 'node-18', 'status': 'Running', 'restarts': 2, 'cpu_m': 1560, 'mem_mi': 1860}}}
- D k8s const:0.01:unset_some@5 turn 13 list_pods (patch): {'missing': 0, 'extra': 0, 'wrong': 3, 'example': {'key': 'billing-api-00022', 'view': {'name': 'billing-api-00022', 'namespace': 'billing', 'deployment': 'billing-api', 'node': 'node-18', 'status': 'Running', 'restarts': 2, 'cpu_m': 1560, 'mem_mi': 1860, 'image_tag': None}, 'truth': {'name': 'billing-api-00022', 'namespace': 'billing', 'deployment': 'billing-api', 'node': 'node-18', 'status': 'Running', 'restarts': 2, 'cpu_m': 1560, 'mem_mi': 1860}}}
- D k8s const:0.01:unset_some@5 turn 14 list_pods (patch): {'missing': 0, 'extra': 0, 'wrong': 3, 'example': {'key': 'billing-api-00022', 'view': {'name': 'billing-api-00022', 'namespace': 'billing', 'deployment': 'billing-api', 'node': 'node-18', 'status': 'Running', 'restarts': 2, 'cpu_m': 1560, 'mem_mi': 1860, 'image_tag': None}, 'truth': {'name': 'billing-api-00022', 'namespace': 'billing', 'deployment': 'billing-api', 'node': 'node-18', 'status': 'Running', 'restarts': 2, 'cpu_m': 1560, 'mem_mi': 1860}}}
- D k8s const:0.01:unset_some@5 turn 15 list_pods (patch): {'missing': 0, 'extra': 0, 'wrong': 3, 'example': {'key': 'billing-api-00022', 'view': {'name': 'billing-api-00022', 'namespace': 'billing', 'deployment': 'billing-api', 'node': 'node-18', 'status': 'Running', 'restarts': 2, 'cpu_m': 1560, 'mem_mi': 1860, 'image_tag': None}, 'truth': {'name': 'billing-api-00022', 'namespace': 'billing', 'deployment': 'billing-api', 'node': 'node-18', 'status': 'Running', 'restarts': 2, 'cpu_m': 1560, 'mem_mi': 1860}}}
- D k8s const:0.01:unset_some@5 turn 16 list_pods (patch): {'missing': 0, 'extra': 0, 'wrong': 3, 'example': {'key': 'billing-api-00022', 'view': {'name': 'billing-api-00022', 'namespace': 'billing', 'deployment': 'billing-api', 'node': 'node-18', 'status': 'Running', 'restarts': 2, 'cpu_m': 1560, 'mem_mi': 1860, 'image_tag': None}, 'truth': {'name': 'billing-api-00022', 'namespace': 'billing', 'deployment': 'billing-api', 'node': 'node-18', 'status': 'Running', 'restarts': 2, 'cpu_m': 1560, 'mem_mi': 1860}}}
- D k8s const:0.01:unset_some@5 turn 17 list_pods (patch): {'missing': 0, 'extra': 0, 'wrong': 3, 'example': {'key': 'billing-api-00022', 'view': {'name': 'billing-api-00022', 'namespace': 'billing', 'deployment': 'billing-api', 'node': 'node-18', 'status': 'Running', 'restarts': 2, 'cpu_m': 1560, 'mem_mi': 1860, 'image_tag': None}, 'truth': {'name': 'billing-api-00022', 'namespace': 'billing', 'deployment': 'billing-api', 'node': 'node-18', 'status': 'Running', 'restarts': 2, 'cpu_m': 1560, 'mem_mi': 1860}}}
- D k8s const:0.01:unset_some@5 turn 18 list_pods (patch): {'missing': 0, 'extra': 0, 'wrong': 3, 'example': {'key': 'billing-api-00022', 'view': {'name': 'billing-api-00022', 'namespace': 'billing', 'deployment': 'billing-api', 'node': 'node-18', 'status': 'Running', 'restarts': 2, 'cpu_m': 1560, 'mem_mi': 1860, 'image_tag': None}, 'truth': {'name': 'billing-api-00022', 'namespace': 'billing', 'deployment': 'billing-api', 'node': 'node-18', 'status': 'Running', 'restarts': 2, 'cpu_m': 1560, 'mem_mi': 1860}}}
- D k8s const:0.01:unset_some@5 turn 19 list_pods (patch): {'missing': 0, 'extra': 0, 'wrong': 3, 'example': {'key': 'billing-api-00022', 'view': {'name': 'billing-api-00022', 'namespace': 'billing', 'deployment': 'billing-api', 'node': 'node-18', 'status': 'Running', 'restarts': 2, 'cpu_m': 1560, 'mem_mi': 1860, 'image_tag': None}, 'truth': {'name': 'billing-api-00022', 'namespace': 'billing', 'deployment': 'billing-api', 'node': 'node-18', 'status': 'Running', 'restarts': 2, 'cpu_m': 1560, 'mem_mi': 1860}}}

Tool-output tokens for a whole session (every whole-table tool called once per turn; summed over workloads). C and D exclude the `jdogo_ctx` questions a model would add.

| schedule | B encoding only | C handles | D handles + deltas | F deltas only | D / A |
|---|---|---|---|---|---|
| const:0.01:unset_some@5 | 505,516 | 52,105 | 16,115 | 34,773 | n/a |
| const:0.01:null_some@5 | 505,009 | 51,833 | 15,922 | 34,736 | n/a |
| const:0.01:drop_col@5 | 456,261 | 51,390 | 17,101 | 52,135 | n/a |
| const:0.01:dup_id@5:undup_id@6 | 505,391 | 51,943 | 17,379 | 163,673 | n/a |
| const:0.01:add_col@5 | 570,242 | 61,260 | 17,805 | 58,641 | n/a |
| const:0.01:reorder@5 | 505,637 | 51,853 | 15,748 | 34,698 | n/a |

Routes of arm D per schedule (handle = a new handle card, patch, unchanged):

- const:0.01:unset_some@5: patch 115, handle 4, full 1
- const:0.01:null_some@5: patch 115, handle 4, full 1
- const:0.01:drop_col@5: patch 110, handle 8, full 2
- const:0.01:dup_id@5:undup_id@6: patch 88, handle 30, full 2
- const:0.01:add_col@5: patch 110, handle 8, full 2
- const:0.01:reorder@5: patch 115, handle 4, full 1

## fix_big.jsonl

1920 tool calls replayed. State errors: **0** (not checked: 0, arm E).

Tool-output tokens for a whole session (every whole-table tool called once per turn; summed over workloads). C and D exclude the `jdogo_ctx` questions a model would add.

| schedule | D handles + deltas | F deltas only | D / A |
|---|---|---|---|
| const:0.01:unset_some@5 | 20,076 | 173,484 | n/a |
| const:0.01:null_some@5 | 20,445 | 97,119 | n/a |
| const:0.01:drop_col@5 | 20,638 | 162,372 | n/a |
| const:0.01:dup_id@5:undup_id@6 | 19,052 | 1,196,681 | n/a |
| const:0.01:add_col@5 | 20,102 | 185,810 | n/a |
| const:0.01:reorder@5 | 20,227 | 96,897 | n/a |
| session | 43,348 | 443,133 | n/a |
| const:0 | 4,745 | 81,521 | n/a |

Routes of arm D per schedule (handle = a new handle card, patch, unchanged):

- const:0.01:unset_some@5: patch 110, handle 10
- const:0.01:null_some@5: patch 115, handle 5
- const:0.01:drop_col@5: patch 110, handle 10
- const:0.01:dup_id@5:undup_id@6: handle 69, patch 51
- const:0.01:add_col@5: patch 110, handle 10
- const:0.01:reorder@5: patch 115, handle 5
- session: patch 62, unchanged 35, handle 23
- const:0: unchanged 115, handle 5

## edges_big.jsonl

1440 tool calls replayed. State errors: **200** (not checked: 0, arm E).

- D k8s const:0.01:unset_some@5 turn 5 list_pods (patch): {'missing': 0, 'extra': 0, 'wrong': 3, 'example': {'key': 'catalog-gateway-00354', 'view': {'name': 'catalog-gateway-00354', 'namespace': 'catalog', 'deployment': 'catalog-gateway', 'node': 'node-26', 'status': 'Running', 'restarts': 0, 'cpu_m': 1542, 'mem_mi': 147, 'image_tag': None}, 'truth': {'name': 'catalog-gateway-00354', 'namespace': 'catalog', 'deployment': 'catalog-gateway', 'node': 'node-26', 'status': 'Running', 'restarts': 0, 'cpu_m': 1542, 'mem_mi': 147}}}
- D k8s const:0.01:unset_some@5 turn 6 list_pods (patch): {'missing': 0, 'extra': 0, 'wrong': 3, 'example': {'key': 'catalog-gateway-00354', 'view': {'name': 'catalog-gateway-00354', 'namespace': 'catalog', 'deployment': 'catalog-gateway', 'node': 'node-26', 'status': 'Running', 'restarts': 0, 'cpu_m': 1542, 'mem_mi': 147, 'image_tag': None}, 'truth': {'name': 'catalog-gateway-00354', 'namespace': 'catalog', 'deployment': 'catalog-gateway', 'node': 'node-26', 'status': 'Running', 'restarts': 0, 'cpu_m': 1542, 'mem_mi': 147}}}
- D k8s const:0.01:unset_some@5 turn 7 list_pods (patch): {'missing': 0, 'extra': 0, 'wrong': 3, 'example': {'key': 'catalog-gateway-00354', 'view': {'name': 'catalog-gateway-00354', 'namespace': 'catalog', 'deployment': 'catalog-gateway', 'node': 'node-26', 'status': 'Running', 'restarts': 0, 'cpu_m': 1542, 'mem_mi': 147, 'image_tag': None}, 'truth': {'name': 'catalog-gateway-00354', 'namespace': 'catalog', 'deployment': 'catalog-gateway', 'node': 'node-26', 'status': 'Running', 'restarts': 0, 'cpu_m': 1542, 'mem_mi': 147}}}
- D k8s const:0.01:unset_some@5 turn 8 list_pods (patch): {'missing': 0, 'extra': 0, 'wrong': 3, 'example': {'key': 'catalog-gateway-00354', 'view': {'name': 'catalog-gateway-00354', 'namespace': 'catalog', 'deployment': 'catalog-gateway', 'node': 'node-26', 'status': 'Running', 'restarts': 0, 'cpu_m': 1542, 'mem_mi': 147, 'image_tag': None}, 'truth': {'name': 'catalog-gateway-00354', 'namespace': 'catalog', 'deployment': 'catalog-gateway', 'node': 'node-26', 'status': 'Running', 'restarts': 0, 'cpu_m': 1542, 'mem_mi': 147}}}
- D k8s const:0.01:unset_some@5 turn 9 list_pods (patch): {'missing': 0, 'extra': 0, 'wrong': 3, 'example': {'key': 'catalog-gateway-00354', 'view': {'name': 'catalog-gateway-00354', 'namespace': 'catalog', 'deployment': 'catalog-gateway', 'node': 'node-26', 'status': 'Running', 'restarts': 0, 'cpu_m': 1542, 'mem_mi': 147, 'image_tag': None}, 'truth': {'name': 'catalog-gateway-00354', 'namespace': 'catalog', 'deployment': 'catalog-gateway', 'node': 'node-26', 'status': 'Running', 'restarts': 0, 'cpu_m': 1542, 'mem_mi': 147}}}
- D k8s const:0.01:unset_some@5 turn 10 list_pods (patch): {'missing': 0, 'extra': 0, 'wrong': 3, 'example': {'key': 'catalog-gateway-00354', 'view': {'name': 'catalog-gateway-00354', 'namespace': 'catalog', 'deployment': 'catalog-gateway', 'node': 'node-26', 'status': 'Running', 'restarts': 0, 'cpu_m': 1542, 'mem_mi': 147, 'image_tag': None}, 'truth': {'name': 'catalog-gateway-00354', 'namespace': 'catalog', 'deployment': 'catalog-gateway', 'node': 'node-26', 'status': 'Running', 'restarts': 0, 'cpu_m': 1542, 'mem_mi': 147}}}
- D k8s const:0.01:unset_some@5 turn 11 list_pods (patch): {'missing': 0, 'extra': 0, 'wrong': 3, 'example': {'key': 'catalog-gateway-00354', 'view': {'name': 'catalog-gateway-00354', 'namespace': 'catalog', 'deployment': 'catalog-gateway', 'node': 'node-26', 'status': 'Running', 'restarts': 0, 'cpu_m': 1542, 'mem_mi': 147, 'image_tag': None}, 'truth': {'name': 'catalog-gateway-00354', 'namespace': 'catalog', 'deployment': 'catalog-gateway', 'node': 'node-26', 'status': 'Running', 'restarts': 0, 'cpu_m': 1542, 'mem_mi': 147}}}
- D k8s const:0.01:unset_some@5 turn 12 list_pods (patch): {'missing': 0, 'extra': 0, 'wrong': 3, 'example': {'key': 'catalog-gateway-00354', 'view': {'name': 'catalog-gateway-00354', 'namespace': 'catalog', 'deployment': 'catalog-gateway', 'node': 'node-26', 'status': 'Running', 'restarts': 0, 'cpu_m': 1542, 'mem_mi': 147, 'image_tag': None}, 'truth': {'name': 'catalog-gateway-00354', 'namespace': 'catalog', 'deployment': 'catalog-gateway', 'node': 'node-26', 'status': 'Running', 'restarts': 0, 'cpu_m': 1542, 'mem_mi': 147}}}
- D k8s const:0.01:unset_some@5 turn 13 list_pods (patch): {'missing': 0, 'extra': 0, 'wrong': 3, 'example': {'key': 'catalog-gateway-00354', 'view': {'name': 'catalog-gateway-00354', 'namespace': 'catalog', 'deployment': 'catalog-gateway', 'node': 'node-26', 'status': 'Running', 'restarts': 0, 'cpu_m': 1542, 'mem_mi': 147, 'image_tag': None}, 'truth': {'name': 'catalog-gateway-00354', 'namespace': 'catalog', 'deployment': 'catalog-gateway', 'node': 'node-26', 'status': 'Running', 'restarts': 0, 'cpu_m': 1542, 'mem_mi': 147}}}
- D k8s const:0.01:unset_some@5 turn 14 list_pods (patch): {'missing': 0, 'extra': 0, 'wrong': 3, 'example': {'key': 'catalog-gateway-00354', 'view': {'name': 'catalog-gateway-00354', 'namespace': 'catalog', 'deployment': 'catalog-gateway', 'node': 'node-26', 'status': 'Running', 'restarts': 0, 'cpu_m': 1542, 'mem_mi': 147, 'image_tag': None}, 'truth': {'name': 'catalog-gateway-00354', 'namespace': 'catalog', 'deployment': 'catalog-gateway', 'node': 'node-26', 'status': 'Running', 'restarts': 0, 'cpu_m': 1542, 'mem_mi': 147}}}
- D k8s const:0.01:unset_some@5 turn 15 list_pods (patch): {'missing': 0, 'extra': 0, 'wrong': 3, 'example': {'key': 'catalog-gateway-00354', 'view': {'name': 'catalog-gateway-00354', 'namespace': 'catalog', 'deployment': 'catalog-gateway', 'node': 'node-26', 'status': 'Running', 'restarts': 0, 'cpu_m': 1542, 'mem_mi': 147, 'image_tag': None}, 'truth': {'name': 'catalog-gateway-00354', 'namespace': 'catalog', 'deployment': 'catalog-gateway', 'node': 'node-26', 'status': 'Running', 'restarts': 0, 'cpu_m': 1542, 'mem_mi': 147}}}
- D k8s const:0.01:unset_some@5 turn 16 list_pods (patch): {'missing': 0, 'extra': 0, 'wrong': 3, 'example': {'key': 'catalog-gateway-00354', 'view': {'name': 'catalog-gateway-00354', 'namespace': 'catalog', 'deployment': 'catalog-gateway', 'node': 'node-26', 'status': 'Running', 'restarts': 0, 'cpu_m': 1542, 'mem_mi': 147, 'image_tag': None}, 'truth': {'name': 'catalog-gateway-00354', 'namespace': 'catalog', 'deployment': 'catalog-gateway', 'node': 'node-26', 'status': 'Running', 'restarts': 0, 'cpu_m': 1542, 'mem_mi': 147}}}
- D k8s const:0.01:unset_some@5 turn 17 list_pods (patch): {'missing': 0, 'extra': 0, 'wrong': 3, 'example': {'key': 'catalog-gateway-00354', 'view': {'name': 'catalog-gateway-00354', 'namespace': 'catalog', 'deployment': 'catalog-gateway', 'node': 'node-26', 'status': 'Running', 'restarts': 0, 'cpu_m': 1542, 'mem_mi': 147, 'image_tag': None}, 'truth': {'name': 'catalog-gateway-00354', 'namespace': 'catalog', 'deployment': 'catalog-gateway', 'node': 'node-26', 'status': 'Running', 'restarts': 0, 'cpu_m': 1542, 'mem_mi': 147}}}
- D k8s const:0.01:unset_some@5 turn 18 list_pods (patch): {'missing': 0, 'extra': 0, 'wrong': 3, 'example': {'key': 'catalog-gateway-00354', 'view': {'name': 'catalog-gateway-00354', 'namespace': 'catalog', 'deployment': 'catalog-gateway', 'node': 'node-26', 'status': 'Running', 'restarts': 0, 'cpu_m': 1542, 'mem_mi': 147, 'image_tag': None}, 'truth': {'name': 'catalog-gateway-00354', 'namespace': 'catalog', 'deployment': 'catalog-gateway', 'node': 'node-26', 'status': 'Running', 'restarts': 0, 'cpu_m': 1542, 'mem_mi': 147}}}
- D k8s const:0.01:unset_some@5 turn 19 list_pods (patch): {'missing': 0, 'extra': 0, 'wrong': 3, 'example': {'key': 'catalog-gateway-00354', 'view': {'name': 'catalog-gateway-00354', 'namespace': 'catalog', 'deployment': 'catalog-gateway', 'node': 'node-26', 'status': 'Running', 'restarts': 0, 'cpu_m': 1542, 'mem_mi': 147, 'image_tag': None}, 'truth': {'name': 'catalog-gateway-00354', 'namespace': 'catalog', 'deployment': 'catalog-gateway', 'node': 'node-26', 'status': 'Running', 'restarts': 0, 'cpu_m': 1542, 'mem_mi': 147}}}

Tool-output tokens for a whole session (every whole-table tool called once per turn; summed over workloads). C and D exclude the `jdogo_ctx` questions a model would add.

| schedule | D handles + deltas | F deltas only | D / A |
|---|---|---|---|
| const:0.01:unset_some@5 | 20,506 | 96,969 | n/a |
| const:0.01:null_some@5 | 20,370 | 97,004 | n/a |
| const:0.01:drop_col@5 | 20,456 | 162,460 | n/a |
| const:0.01:dup_id@5:undup_id@6 | 18,917 | 1,196,804 | n/a |
| const:0.01:add_col@5 | 20,024 | 185,876 | n/a |
| const:0.01:reorder@5 | 20,052 | 96,851 | n/a |

Routes of arm D per schedule (handle = a new handle card, patch, unchanged):

- const:0.01:unset_some@5: patch 115, handle 5
- const:0.01:null_some@5: patch 115, handle 5
- const:0.01:drop_col@5: patch 110, handle 10
- const:0.01:dup_id@5:undup_id@6: handle 69, patch 51
- const:0.01:add_col@5: patch 110, handle 10
- const:0.01:reorder@5: patch 115, handle 5

## replay.jsonl

1056 tool calls replayed. State errors: **0** (not checked: 144, arm E).

Tool-output tokens for a whole session (every whole-table tool called once per turn; summed over workloads). C and D exclude the `jdogo_ctx` questions a model would add.

| schedule | A raw JSON | B encoding only | C handles | D handles + deltas | E JSON handles + deltas | F deltas only | D / A |
|---|---|---|---|---|---|---|---|
| session | 3,367,218 | 1,912,080 | 17,443 | 43,361 | 80,015 | 443,131 | 1.3% |
| const:0 | 1,739,040 | 987,000 | 9,984 | 2,858 | 1,178 | 19,539 | 0.2% |

Routes of arm D per schedule (handle = a new handle card, patch, unchanged):

- session: patch 62, unchanged 35, handle 23
- const:0: unchanged 69, handle 3

## Proxy restart (arm D, --context-dir)

- with_session_id: process 1 turn 1 handle; process 1 turn 9 patch; process 2 turn 10 handle; process 2 turn 11 patch
- without_session_id: process 1 turn 1 handle; process 1 turn 9 patch; process 2 turn 10 handle; process 2 turn 11 patch

