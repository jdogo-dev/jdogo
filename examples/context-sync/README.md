# JDogo Context Sync Demo

This demo demonstrates cross-language multi-agent state synchronization between a **Python agent** and a **TypeScript/Node.js agent**:

1. **Snapshots**: The Python agent initializes a code-review session and emits a signed snapshot envelope.
2. **Atomic Deltas**: As subagents perform work (`PlannerAgent`, `LinterAgent`, `TestRunnerAgent`), the Python agent emits minimal mutation deltas (`SET step`, `SET completed`, etc.) wrapped in signed envelopes with HMAC-SHA256 signatures.
3. **Cross-Language Verification**: The TypeScript agent decodes the wire stream, verifies cryptographic HMAC signatures, applies each delta, and asserts that its in-memory state is 100% identical to the Python agent's state.

> [!NOTE]
> Context sync is marked **Experimental** in JDogo 2.1. Wire format and session APIs are subject to stabilization in 2.2.

## Run with One Command

```bash
./run.sh
```
