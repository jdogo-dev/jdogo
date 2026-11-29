#!/usr/bin/env node
/**
 * TypeScript / Node.js Agent in Context Sync Demo:
 * Receives signed snapshot and delta envelopes from Python Agent,
 * verifies HMAC signatures, applies deltas, and asserts identical state.
 */

const fs = require('fs');
const path = require('path');

// Ensure local TypeScript SDK is loaded
const repoRoot = path.resolve(__dirname, '../..');
const { context } = require(path.join(repoRoot, 'sdk/typescript/dist/index.js'));

function main() {
  const input = fs.readFileSync(0, 'utf-8');
  if (!input.trim()) {
    console.error('No input received from stdin');
    process.exit(1);
  }

  const payload = JSON.parse(input);
  const secret = payload.secret;

  console.log('======================================================================');
  console.log('  JDOGO CONTEXT SYNC SHOWCASE: Python Agent <-> TypeScript Agent');
  console.log('======================================================================\n');

  let currentSnapshot = null;

  for (const envItem of payload.envelopes) {
    const env = context.decodeEnvelope(envItem.wire);

    // 1. Verify HMAC Signature
    const verified = context.verifySignature(env, secret);
    if (!verified) {
      console.error(`Signature verification failed for envelope from ${envItem.sender}!`);
      process.exit(1);
    }

    if (envItem.type === 'snapshot') {
      currentSnapshot = context.snapshotFromWire(env.payload);
      console.log(`[Python -> TS] Received Snapshot v${currentSnapshot.version} from ${env.issuerId}`);
      console.log(`               Tenant: "${env.tenantId}", Session: "${env.contextId}"`);
      console.log(`               State Hash: ${currentSnapshot.stateHash.slice(0, 16)}...`);
      console.log(`               Verified HMAC: VALID\n`);
    } else if (envItem.type === 'delta') {
      const delta = context.deltaFromWire(env.payload);
      console.log(`[Python -> TS] Received Delta v${delta.baseVersion} -> v${delta.targetVersion} from ${env.issuerId}`);
      console.log(`               Mutations count: ${delta.mutations.length}`);
      for (const m of delta.mutations) {
        console.log(`                 • ${m.op.toUpperCase()} ${m.path}`);
      }

      // 2. Apply Delta
      currentSnapshot = context.apply(currentSnapshot, delta);
      console.log(`               Applied state successfully (new version: v${currentSnapshot.version})`);
      console.log(`               Verified HMAC: VALID\n`);
    }
  }

  // 3. Verify final state equality with Python agent
  const finalState = currentSnapshot.state;
  const expected = payload.expected_final_state;

  const equal = JSON.stringify(finalState) === JSON.stringify(expected);
  if (!equal) {
    console.error('Final state mismatch between Python and TypeScript!');
    console.error('Expected:', expected);
    console.error('Actual:', finalState);
    process.exit(1);
  }

  console.log('----------------------------------------------------------------------');
  console.log('Final Synchronized State (TypeScript Agent):');
  console.log(JSON.stringify(finalState, null, 2));
  console.log('----------------------------------------------------------------------');
  console.log('✓ Multi-agent state synchronization: 100% MATCH across Python & TypeScript');
  console.log('======================================================================\n');
}

main();
