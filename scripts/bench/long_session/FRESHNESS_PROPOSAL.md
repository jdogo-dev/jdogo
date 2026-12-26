# Freshness-aware handles: proposal (not implemented)

Status: a proposal for after the long-session benchmark. During the frozen benchmark nothing here changes the proxy,
the tool descriptions or the runs.

## 1. Evidence

`l2_stale.py` classifies every stale answer (right at an earlier turn, wrong now) from the turn's tool calls and the
handle versions the proxy had sent by then. Output: `results/l2/l2b2/stale.json`.

| Haiku stale answers (seed 102, 72 turns) | Total | Queried its handle, no source call | No tool call | Older handle version | Fetched an update, answered old |
|---|---|---|---|---|---|
| A raw JSON | 17 | — | 17 | — | — |
| D handles + deltas (4.3.1 + delta fix) | 30 | 16 | 12 | 1 | 1 |
| D handles + deltas (query build) | 28 | 18 | 9 | 1 | 0 |
| C handles, no deltas (query build) | 26 | 17 | 8 | 1 | 0 |

- **How each arm goes stale.** With raw JSON, stale answers come from answering out of the conversation. With handles,
  most come from querying the handle the agent already holds, without calling the source tool again. The proxy then
  answers exactly, but over the last data it was given. The handle looks like a live database, and nothing in the
  answer says how old it is.
- **Compaction.** Of the 28 query-build D stale answers, 16 came after the turn-16 compaction (turns 16 to 24 are 9 of
  24 turns). 13 of those 16 are queries on an old handle: the compacted context keeps the handle id but not the sense
  of when it was fetched.
- **Not a proxy error.** Every handle answer was exact for its version: 0 errors in `l2_proxy_check.py`. The defect is
  that the agent cannot tell which version of reality it is asking about.

## 2. Proposal: three steps, smallest first

### Step 1: every answer says how old its data is (no new calls)

`jdogo_ctx` answers and handle cards carry the source call's age and version:

```json
{"handle":"ctx_…","version":2,"as_of":{"tool":"list_pods","fetched_at":"…","age_s":312,"source_calls_since":0}, …}
```

Past a threshold (default 60 s, `--stale-after`), the answer adds one line:

```
data from list_pods 5 min ago (v2); call list_pods again for current values
```

- **Cost:** about 20 tokens on old answers only.
- **Safety:** no automatic tool calls, so nothing new to make safe.
- **Expected effect:** this targets the largest category (18 of 28), where the agent queried its handle and called no
  source tool.

### Step 2: opt-in refresh through read-only tools (`freshness` on `jdogo_ctx`)

| `freshness` | Behaviour |
|---|---|
| `snapshot` (default) | Today's behaviour: the retained version |
| `latest` | The proxy calls the handle's source tool again, with the same arguments, then answers over the new version (a delta is recorded as usual) |
| `max_age` + `max_age_seconds` | Refresh only when the data is older than that |
| `as_of` + `version` | An explicit historical version (today's `version`), named as such in the answer |

**Refresh is allowed only for tools known to be read-only:**
- tools the operator lists with `--refresh-tools list_pods,list_orders`; or
- tools the server marks with MCP's `readOnlyHint: true`, and only when the operator turns on
  `--trust-read-only-hints`.

**Every other tool is never called again by the proxy.** A refresh it may not do returns "freshness unknown: call the
tool yourself". Paged calls stay paged, and the answer says so, as today.

### Step 3 (to test, not assume): an adaptive default

- **Rule:** when a query hits a handle older than `--stale-after`, and its source tool may be refreshed, refresh
  automatically.
- **Test:** this changes what an operator's server receives, so it needs its own benchmark. It would be off by default
  until measured.

## 3. How to evaluate (separate, pre-registered, after the benchmark)

- **Design:** the same harness, sessions and seeds.
- **Arms:** Haiku and Codex D on the query build, against D with Step 1, then against D with Step 1 + 2
  (`--refresh-tools` set for the workload's list tools).
- **Primary metric:** stale-answer rate.
- **Secondary metrics:** accuracy, cost per correct turn, and refresh calls made.
- **Pass rule:** stale rate at or below raw JSON's, and cost per correct turn still below raw JSON's.
- **Size:** k8s, orders and stats at seed 102 cost about $2 a model per arm at L2b costs. This needs its own cap and
  the owner's approval.
- **Why this needs a live test:** Step 1 changes what the agent reads (answers and cards), so it cannot be measured
  offline. Replay can check only that the age fields are right.

## 4. What this does not do

- It does not detect changes on its own: the proxy sees data only when a tool is called.
- It does not make an agent re-fetch. Step 1 informs; Step 2 lets the agent, or a policy, ask for current data.
- It does not change how data is encoded.
