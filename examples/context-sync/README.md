# Context sync demo (experimental)

A Python agent and a TypeScript agent keep one session in sync by exchanging signed snapshots and deltas:

1. Python writes the session's first snapshot and a delta, each in an envelope signed with HMAC-SHA256.
2. TypeScript verifies both, applies the delta, shows that a copy edited in transit is rejected, and sends back its own signed delta.
3. Python verifies and applies everything and checks that both agents hold the same state, version and state hash.

The signing key comes from `JDOGO_SYNC_KEY`, shared out of band. It never travels with the envelopes: a signature only proves something if the key is kept apart from the message. `run.sh` makes a fresh key for each run.

Context sync is experimental in JDogo 2.1: its wire format and APIs may change in 2.2.

## Run

```bash
./examples/context-sync/run.sh
```

Needs Python 3.9+ and Node 18+, with the TypeScript SDK built (`npm run build --prefix sdk/typescript`).
