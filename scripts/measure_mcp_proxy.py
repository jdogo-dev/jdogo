#!/usr/bin/env python3
"""Run JDogo MCP optimization proxy with --dry-run --report against real MCP servers.

Measures token savings across benchmark and receipt cases and prints measured results.
Quote numbers in docs only from this script's output.

    python3 scripts/measure_mcp_proxy.py
"""
import glob
import json
import os
import subprocess
import sys

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CLI_JAR = os.path.join(REPO_ROOT, "sdk", "java", "jdogo-cli", "target", "jdogo-cli-2.4.1.jar")


def get_classpath():
    # Build classpath for test classes including FakeMcpServer
    cp_parts = [
        CLI_JAR,
        os.path.join(REPO_ROOT, "sdk", "java", "jdogo-integrations", "jdogo-mcp", "target", "test-classes"),
        os.path.join(REPO_ROOT, "sdk", "java", "jdogo-integrations", "jdogo-mcp", "target", "classes"),
    ]
    # Add dependency jars if needed
    for f in glob.glob(os.path.join(os.path.expanduser("~"), ".m2", "repository", "**", "*.jar"), recursive=True):
        if "jackson" in f or "junit" in f or "slf4j" in f:
            cp_parts.append(f)
    return ":".join(cp_parts)


def run_proxy_session(target_cmd, tool_calls, min_chars=100):
    if not os.path.exists(CLI_JAR):
        raise FileNotFoundError(f"CLI jar not found at {CLI_JAR}. Run 'mvn -B install -DskipTests' first.")

    proxy_cmd = [
        "java", "-jar", CLI_JAR,
        "mcp", "proxy",
        "--min-chars", str(min_chars),
        "--dry-run",
        "--report",
        "--",
    ] + target_cmd

    proc = subprocess.Popen(
        proxy_cmd,
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        cwd=REPO_ROOT
    )

    reqs = [
        {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {"protocolVersion": "2025-06-18"}},
        {"jsonrpc": "2.0", "id": 2, "method": "tools/list", "params": {}},
    ]
    for idx, (tool_name, args) in enumerate(tool_calls, start=3):
        reqs.append({
            "jsonrpc": "2.0",
            "id": idx,
            "method": "tools/call",
            "params": {"name": tool_name, "arguments": args}
        })

    input_text = "\n".join(json.dumps(r) for r in reqs) + "\n"
    stdout_data, stderr_data = proc.communicate(input=input_text)
    return proc.returncode, stdout_data, stderr_data


def measure_jdogo_mcp_server():
    print("=================================================================")
    print("1. Measuring JDogo MCP Optimization Proxy in front of JDogoMcpServer")
    print("=================================================================")

    # Load vectors from optimizer_receipt_vectors.json
    vectors_file = os.path.join(REPO_ROOT, "spec", "fixtures", "optimizer_receipt_vectors.json")
    with open(vectors_file, "r", encoding="utf-8") as f:
        data = json.load(f)

    sys.path.insert(0, os.path.join(REPO_ROOT, "sdk", "python"))
    import jdogo

    tool_calls = []
    for c in data.get("cases", []):
        case_data = c.get("data")
        if isinstance(case_data, (list, dict)):
            encoded = jdogo.dumps(case_data)
            tool_calls.append(("jdogo_decode", {"jdogo": encoded}))

    target_cmd = ["java", "-jar", CLI_JAR, "mcp", "start"]
    code, out, err = run_proxy_session(target_cmd, tool_calls, min_chars=100)
    print(err)


def measure_fake_mcp_server():
    print("=================================================================")
    print("2. Measuring JDogo MCP Optimization Proxy in front of FakeMcpServer")
    print("=================================================================")

    cp = get_classpath()
    target_cmd = ["java", "-cp", cp, "com.jdogo.mcp.proxy.FakeMcpServer"]

    tool_calls = [
        ("large_array", {}),
        ("large_array", {}),
        ("small_array", {}),
        ("non_json", {}),
        ("is_error", {}),
        ("notify_and_call", {})
    ]

    code, out, err = run_proxy_session(target_cmd, tool_calls, min_chars=100)
    print(err)


if __name__ == "__main__":
    measure_jdogo_mcp_server()
    measure_fake_mcp_server()
