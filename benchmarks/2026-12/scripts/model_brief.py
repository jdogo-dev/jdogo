"""One-model progress brief: unique cases, cost, accuracy per block and arm, empties per arm."""
import collections
import json
import sys

r_all = [json.loads(l) for l in open(sys.argv[1])]
man = {(x["case"], x["arm"]): x["sha256"] for x in map(json.loads, open("cases/prompts.jsonl"))}
r = [x for x in r_all if man.get((x["case"], x["arm"])) == x["prompt_sha256"]]
latest = {}
for x in r:
    k = (x["case"], x["arm"])
    if x["status"] == "answered" or k not in latest or latest[k]["status"] != "answered":
        latest[k] = x
v = list(latest.values())
print(len(v), "unique; billed $%.4f" % sum(x.get("cost_usd") or 0 for x in r_all),
      "cached share %.0f%%" % (100 * sum(x.get("cached_tokens") or 0 for x in r) / max(1, sum(x.get("prompt_tokens") or 0 for x in r))))
acc = collections.defaultdict(lambda: [0, 0, 0])
for x in v:
    a = acc[(x["block"], x["arm"])]
    a[0] += x["correct"]
    a[1] += 1
    a[2] += x["status"] != "answered"
for k in sorted(acc):
    print(k, "%d/%d (no answer %d)" % tuple(acc[k]))
