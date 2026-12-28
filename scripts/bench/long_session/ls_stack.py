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
        "D0": "jdogo_4_0_rc", "D1": "jdogo_fresh_info", "D2": "jdogo_fresh_refresh", "D3": "jdogo_fresh_policy",
        "D4": "jdogo_fresh_temporal", "D3RC": "jdogo_rc44_policy"}
# L2c: D1 and D2 run the freshness build; D0 (and D) the build PROXY_BUILD names. Refresh is allowed only for the
# whole-table list tools of the four workloads' data servers, all read-only; nothing else is ever called again.
FRESH_BUILD = os.environ.get("FRESH_BUILD", "v431fix-fresh-5665f11")
REFRESH_TOOLS = "list_pods,list_orders,list_inventory,list_service_stats"
rb.JDOGO_ARMS["jdogo_fresh_info"] = ["--adaptive", "--freshness-info"]
rb.JDOGO_ARMS["jdogo_fresh_refresh"] = ["--adaptive", "--refresh-tools", REFRESH_TOOLS]
# L2d (PREREGISTRATION_L2D.md): D3 = D2 plus the operator refresh policy on the same four tools, max age 30 s on a
# turn clock (the harness writes RUN_DIR/clock = start + turn x 60 s), so a snapshot from an earlier turn is refreshed
# before a jdogo_ctx answer. Explicit historical queries are kept.
POLICY_BUILD = os.environ.get("POLICY_BUILD", "v431fix-policy-3ecbe0d")
POLICY = ",".join(f"{t}=max_age:30" for t in REFRESH_TOOLS.split(","))
CLOCK_MARK = "@RUN_DIR@/clock"
rb.JDOGO_ARMS["jdogo_fresh_policy"] = ["--adaptive", "--refresh-tools", REFRESH_TOOLS, "--refresh-policy", POLICY, "--clock-file", CLOCK_MARK]
# L2e (PREREGISTRATION_L2E.md): D4 = D3 (same flags) plus --temporal, from the build that adds the byte-accounting fix
# and time-addressed snapshots; without --temporal that build answers like POLICY_BUILD (l2d_parity.js ... policy).
TEMPORAL_BUILD = os.environ.get("TEMPORAL_BUILD", "v431fix-temporal-873461e")
rb.JDOGO_ARMS["jdogo_fresh_temporal"] = rb.JDOGO_ARMS["jdogo_fresh_policy"] + ["--temporal"]
# 4.4 release-candidate check (STABILIZATION_PLAN.md section 5, approved 2026-12-27): D3RC = D3's policy on the
# candidate build, which requires the operator's read-only confirmation for every refreshed tool.
RC44_BUILD = os.environ.get("RC44_BUILD", "rc44-b2fa620")
rb.JDOGO_ARMS["jdogo_rc44_policy"] = ["--adaptive", "--refresh-tools", REFRESH_TOOLS, "--refresh-read-only", REFRESH_TOOLS,
                                      "--refresh-policy", POLICY, "--clock-file", CLOCK_MARK]
ARM_BUILD = {"jdogo_rc44_policy": RC44_BUILD, "jdogo_fresh_info": FRESH_BUILD, "jdogo_fresh_refresh": FRESH_BUILD, "jdogo_fresh_policy": POLICY_BUILD,
             "jdogo_fresh_temporal": TEMPORAL_BUILD}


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
        cmd = [x.replace("@RUN_DIR@", str(run_dir)) for x in cmd]
        return cmd
    stack_cmd.__wrapped__ = orig
    rb.stack_cmd = stack_cmd
