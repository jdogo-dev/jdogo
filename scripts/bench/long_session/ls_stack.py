"""The arms' MCP stacks for the long-session benchmark, reusing jdogo_4_0_live's runner (daemon, arm proxy, arms)."""
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
LIVE = HERE.parent / "jdogo_4_0_live"
PROXY_BUILD = os.environ.get("PROXY_BUILD", "v431-119288f")  # @jdogo/mcp-proxy 4.3.1, the published release
os.environ.setdefault("RC_BUILD", PROXY_BUILD)
os.environ.setdefault("PROXY_DIST", str(LIVE / "vendor" / f"jdogo-{PROXY_BUILD}" / "mcp-proxy" / "dist"))
sys.path.insert(0, str(LIVE))
import run_live_benchmark as rb  # noqa: E402

# A..F of the pre-registration
ARMS = {"A": "raw_json", "B": "jdogo_3_0", "C": "jdogo_no_delta", "D": "jdogo_4_0_rc", "E": "json_unified_delta", "F": "jdogo_no_lazy"}


def use_workload(workload, seed, schedule="session"):
    """Point the runner's stacks at ls_data_server.py for this workload, seed and schedule."""
    data = [sys.executable, str(HERE / "ls_data_server.py"), workload, str(seed), schedule]
    orig = rb.stack_cmd.__wrapped__ if hasattr(rb.stack_cmd, "__wrapped__") else rb.stack_cmd

    def stack_cmd(arm, _wl, run_dir):
        cmd = orig(arm, "UNUSED", run_dir)
        i = cmd.index(str(LIVE / "data_server.py"))
        return cmd[:i - 1] + data + cmd[i + 2:]
    stack_cmd.__wrapped__ = orig
    rb.stack_cmd = stack_cmd
