#!/usr/bin/env python3
"""Asks each model to read real tool results in JDogo and in TOON, answer a question from them, and say what about
the format was unclear. The blocks are the ones the free mock run produced (WORK_DIR/mock/<task>/<arm>).

    OPENROUTER_API_KEY=... WORK_DIR=... RUNS_DIR=runs-probe python3 probe.py --budget 0.10
"""
import argparse
import json
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import agent  # noqa: E402

TASKS = ["fs_order_customer", "fs_audit_closer", "fetch_sensor_max", "fs_profile_city"]
ARMS = ["proxy", "toon"]
ASK = ("Below is the result of a tool call, then a question about it.\n\n--- tool result ---\n{block}\n--- end ---\n\n"
       "Question: {question}\n\nReply in exactly this form:\nANSWER: <the answer>\n"
       "FEEDBACK: <was anything about how this data is written unclear, confusing or slow to read? Name the exact "
       "part, and say what would make it clearer. Say 'nothing' if it was clear.>")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--budget", type=float, required=True)
    a = ap.parse_args()
    work = Path(os.environ["WORK_DIR"]) / "mock"
    tasks = {t["id"]: t for t in agent.build_tasks("http://127.0.0.1:PORT")}
    spend = agent.Spend(a.budget)
    out = agent.RUNS / "probe.jsonl"
    agent.RUNS.mkdir(parents=True, exist_ok=True)
    for cfg in agent.MODELS:
        model = agent.OpenRouter(cfg, os.environ["OPENROUTER_API_KEY"], spend)
        for tid in TASKS:
            question = tasks[tid]["prompt"]
            if question.startswith("Use the fetch tool"):
                question = question.split(". ", 1)[1]
            for arm in ARMS:
                msgs = json.loads((work / tid / arm / "transcript.json").read_text())["messages"]
                block = next(m["content"] for m in msgs if m["role"] == "tool")
                reply, use = model([{"role": "user", "content": ASK.format(block=block, question=question)}], None)
                text = reply.get("content") or ""
                rec = {"model": cfg["id"], "task": tid, "arm": arm, "solved": agent.grade(text, tasks[tid]["expect"]),
                       "reply": text[-1500:], **use}
                with out.open("a") as f:
                    f.write(json.dumps(rec) + "\n")
                print(f"{cfg['id']:28s} {tid:20s} {arm:5s} solved={rec['solved']} ${use['cost']:.4f} total ${spend.total:.3f}", flush=True)
    print("Done.")


if __name__ == "__main__":
    main()
