#!/usr/bin/env python3
"""
Python agent in the context sync demo.

  agent_python.py start <dir>   write the session's first snapshot and one delta, both signed
  agent_python.py finish <dir>  verify and apply everything in <dir>, including the TypeScript
                                agent's delta, and check both agents hold the same state

Envelopes are signed with HMAC-SHA256 using the key in JDOGO_SYNC_KEY. The key is shared out of
band (here: run.sh sets it for both agents); it never travels with the messages.
"""

import json
import os
import sys

try:
    from jdogo.experimental import context
    pkg_source = "installed package"
except ImportError:
    repo_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    sys.path.insert(0, os.path.join(repo_root, "sdk", "python"))
    from jdogo.experimental import context  # noqa: E402
    pkg_source = "repository"

import jdogo as _jdogo  # noqa: E402

# Say exactly which SDK ran, so an old installed version is never mistaken for this checkout.
pkg_source += f" jdogo {_jdogo.__version__} ({os.path.dirname(_jdogo.__file__)})"

TENANT = "demo-tenant"
SESSION = "review-42"


def key() -> str:
    k = os.environ.get("JDOGO_SYNC_KEY")
    if not k:
        sys.exit("set JDOGO_SYNC_KEY to the key both agents share (run.sh does this)")
    return k


def write(path: str, text: str) -> None:
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)


def read_verified(path: str) -> context.ContextEnvelope:
    with open(path, encoding="utf-8") as f:
        env = context.decode_envelope(f.read())
    if not context.verify_signature(env, key()):
        sys.exit(f"{os.path.basename(path)}: signature check failed, refusing it")
    return env


def start(d: str) -> None:
    print(f"[python] source: {pkg_source}")
    state = {"workflow": "code-review", "step": 1, "agent": "planner",
             "tasks": ["lint", "unit_test", "security_scan"], "completed": [], "summary": "plan ready"}
    snap = context.create_snapshot(TENANT, SESSION, state)
    write(os.path.join(d, "1_snapshot.env"), context.encode_envelope(snap, "python-agent", key()))
    print(f"[python] wrote snapshot v{snap.version}, signed")

    state2 = dict(state, step=2, agent="linter", completed=["lint"], summary="lint passed")
    delta = context.diff(snap, state2)
    write(os.path.join(d, "2_delta.env"), context.encode_envelope(delta, "python-agent", key()))
    print(f"[python] wrote delta v{delta.base_version} -> v{delta.target_version}: "
          + ", ".join(f"{m.op} {m.path}" for m in delta.mutations))


def finish(d: str) -> None:
    snap = context.ContextSnapshot.from_wire(read_verified(os.path.join(d, "1_snapshot.env")).payload)
    for name in ("2_delta.env", "3_delta.env"):
        env = read_verified(os.path.join(d, name))
        delta = context.ContextDelta.from_wire(env.payload)
        snap = context.apply(snap, delta)
        print(f"[python] verified and applied {name} from {env.issuer_id}: now v{snap.version}")

    with open(os.path.join(d, "ts_state.json"), encoding="utf-8") as f:
        ts = json.load(f)
    if snap.state != ts["state"] or snap.state_hash != ts["stateHash"] or snap.version != ts["version"]:
        sys.exit("[python] state differs from the TypeScript agent's")
    print(f"[python] same state as the TypeScript agent: v{snap.version}, hash {snap.state_hash[:16]}...")
    print(json.dumps(snap.state, indent=2))


if __name__ == "__main__":
    if len(sys.argv) != 3 or sys.argv[1] not in ("start", "finish"):
        sys.exit("usage: agent_python.py start|finish <dir>")
    (start if sys.argv[1] == "start" else finish)(sys.argv[2])
