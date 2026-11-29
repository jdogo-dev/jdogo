#!/usr/bin/env python3
"""
Python Agent in Context Sync Demo:
Maintains session state, generates initial snapshot, and emits signed delta mutations.
"""

import os
import sys
import json

repo_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(repo_root, "sdk", "python"))

from jdogo import context

SHARED_SECRET = "super-secret-hmac-key-for-agents-2026"
TENANT = "enterprise-corp"
SESSION = "agent-session-42"

def main():
    # 1. Step 1: Initial state snapshot
    state_v1 = {
        "session_id": SESSION,
        "workflow": "code-review",
        "step": 1,
        "agent": "PlannerAgent",
        "tasks": ["lint", "unit_test", "security_scan"],
        "completed": [],
        "summary": "initialized review plan"
    }
    snap_v1 = context.create_snapshot(TENANT, SESSION, state_v1)
    env_v1 = context.encode_envelope(snap_v1, "PlannerAgent", SHARED_SECRET)

    # 2. Step 2: Transition to step 2 (lint finished)
    state_v2 = {
        "session_id": SESSION,
        "workflow": "code-review",
        "step": 2,
        "agent": "LinterAgent",
        "tasks": ["lint", "unit_test", "security_scan"],
        "completed": ["lint"],
        "summary": "all lints passed (0 warnings)"
    }
    delta_1 = context.diff(snap_v1, state_v2)
    env_d1 = context.encode_envelope(delta_1, "LinterAgent", SHARED_SECRET)

    # 3. Step 3: Transition to step 3 (unit tests finished)
    snap_v2 = context.apply(snap_v1, delta_1)
    state_v3 = {
        "session_id": SESSION,
        "workflow": "code-review",
        "step": 3,
        "agent": "TestRunnerAgent",
        "tasks": ["lint", "unit_test", "security_scan"],
        "completed": ["lint", "unit_test"],
        "summary": "113/113 tests green"
    }
    delta_2 = context.diff(snap_v2, state_v3)
    env_d2 = context.encode_envelope(delta_2, "TestRunnerAgent", SHARED_SECRET)

    # Output structured stream for the TypeScript agent
    payload = {
        "tenant": TENANT,
        "session": SESSION,
        "secret": SHARED_SECRET,
        "envelopes": [
            {"type": "snapshot", "version": 1, "sender": "PlannerAgent", "wire": env_v1},
            {"type": "delta", "from_version": 1, "to_version": 2, "sender": "LinterAgent", "wire": env_d1},
            {"type": "delta", "from_version": 2, "to_version": 3, "sender": "TestRunnerAgent", "wire": env_d2}
        ],
        "expected_final_state": state_v3
    }

    print(json.dumps(payload))

if __name__ == "__main__":
    main()
