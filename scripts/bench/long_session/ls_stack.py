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

# A..F of the pre-registration; D0..D2 of the L2c freshness experiment (PREREGISTRATION_L2C.md)
ARMS = {"A": "raw_json", "B": "jdogo_3_0", "C": "jdogo_no_delta", "D": "jdogo_4_0_rc", "E": "json_unified_delta", "F": "jdogo_no_lazy",
        "D0": "jdogo_4_0_rc", "D1": "jdogo_fresh_info", "D2": "jdogo_fresh_refresh"}
# L2c: D1 and D2 run the freshness build; D0 (and D) the build PROXY_BUILD names. Refresh is allowed only for the
# whole-table list tools of the four workloads' data servers, all read-only; nothing else is ever called again.
FRESH_BUILD = os.environ.get("FRESH_BUILD", "v431fix-fresh-5665f11")
REFRESH_TOOLS = "list_pods,list_orders,list_inventory,list_service_stats"
rb.JDOGO_ARMS["jdogo_fresh_info"] = ["--adaptive", "--freshness-info"]
rb.JDOGO_ARMS["jdogo_fresh_refresh"] = ["--adaptive", "--refresh-tools", REFRESH_TOOLS]
ARM_BUILD = {"jdogo_fresh_info": FRESH_BUILD, "jdogo_fresh_refresh": FRESH_BUILD}


def build_of(arm):
    """The pinned proxy build an arm runs, or None for arms without the JDogo proxy."""
    return ARM_BUILD.get(arm, PROXY_BUILD) if arm in rb.JDOGO_ARMS else None


def use_workload(workload, seed, schedule="session"):
    """Point the runner's stacks at ls_data_server.py for this workload, seed and schedule."""
    data = [sys.executable, str(HERE / "ls_data_server.py"), workload, str(seed), schedule]
    orig = rb.stack_cmd.__wrapped__ if hasattr(rb.stack_cmd, "__wrapped__") else rb.stack_cmd

    def stack_cmd(arm, _wl, run_dir):
        cmd = orig(arm, "UNUSED", run_dir)
        i = cmd.index(str(LIVE / "data_server.py"))
        cmd = cmd[:i - 1] + data + cmd[i + 2:]
        if arm in ARM_BUILD:
            default_cli = str(Path(os.environ["PROXY_DIST"]) / "cli.js")
            cli = str(LIVE / "vendor" / f"jdogo-{ARM_BUILD[arm]}" / "mcp-proxy" / "dist" / "cli.js")
            cmd = [cli if x == default_cli else x for x in cmd]
            assert cli in cmd, f"{arm}: proxy path not found in the stack command"
        return cmd
    stack_cmd.__wrapped__ = orig
    rb.stack_cmd = stack_cmd
