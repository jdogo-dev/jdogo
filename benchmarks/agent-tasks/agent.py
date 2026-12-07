#!/usr/bin/env python3
"""Agent tasks: cost per solved task with and without @jdogo/mcp-proxy.

Each task is a question an agent answers by calling tools on a real MCP server (SQLite, filesystem, memory,
fetch). The two arms differ only in the command that starts the server: "direct" runs it as it is, "proxy" runs
it behind the proxy. The expected answers are computed from the data, and a task whose answer is not unique is
refused.

    python3 build_data.py                      # once: ./data
    python3 agent.py tasks                     # the tasks and their expected answers
    python3 agent.py mock                      # free: a scripted model, both arms (plumbing, tool-output tokens)
    python3 agent.py estimate                  # projected cost of the paid run, from OpenRouter's public prices
    OPENROUTER_API_KEY=... python3 agent.py run --budget 5      # paid; stops before the budget is reached
    python3 agent.py report                    # tables from runs/

PROXY_CMD sets the proxy (default: npx -y @jdogo/mcp-proxy). NODE22_IMAGE is a Docker image with Node 22 for
the filesystem server (default node:22). The OpenRouter key is read from the environment only and never logged.
"""
import argparse
import collections
import http.server
import json
import os
import re
import shlex
import shutil
import sqlite3
import subprocess
import sys
import threading
import time
import traceback
import urllib.error
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATA = HERE / "data"
RUNS = Path(os.environ.get("RUNS_DIR", HERE / "runs"))
API = "https://openrouter.ai/api/v1/chat/completions"
PROXY_CMD = shlex.split(os.environ.get("PROXY_CMD", "npx -y @jdogo/mcp-proxy"))
NODE22 = os.environ.get("NODE22_IMAGE", "node:22")
PROXY_DIST = os.environ.get("PROXY_DIST")  # a proxy build's dist folder: the minjson and toon arms reuse its detection
TOON_MODULE = os.environ.get("TOON_MODULE")  # @toon-format/toon 4.4.0, dist/index.mjs
ARMS = ("direct", "minjson", "toon", "proxy")  # JSON as sent, minified JSON, TOON, JDogo (the proxy)
REPEATS = 3
MAX_STEPS = 12  # run 6: 8, and Qwen ran out of steps in every format
MAX_TOKENS = 4000  # run 6: 1,500, and Qwen's reasoning was cut off in every format
MODELS = [
    {"id": "anthropic/claude-haiku-5.5", "provider": {"only": ["Anthropic"], "allow_fallbacks": False}},
    {"id": "openai/gpt-6-luna", "provider": {"only": ["OpenAI"], "allow_fallbacks": False}},
    {"id": "qwen/qwen3.8-flash", "provider": {"only": ["Alibaba"], "allow_fallbacks": False}},
]
SYSTEM = ("You answer questions by using the tools you are given. Call tools until you know the answer, then reply "
          "with a short answer whose last line is: ANSWER: <the answer>.")

# ------------------------------------------------------------------ tasks (answers computed from the data)


def unique_max(pairs):
    """The key with the largest value, or an error when it is not unique."""
    best = max(v for _, v in pairs)
    keys = [k for k, v in pairs if v == best]
    if len(keys) != 1:
        raise ValueError(f"not unique: {keys}")
    return keys[0]


def build_tasks(web_url="http://127.0.0.1:PORT"):
    orders = json.loads((DATA / "orders.json").read_text())
    events = json.loads((DATA / "events.json").read_text())
    by_id = {o["id"]: o for o in orders}
    lat = collections.defaultdict(list)
    for e in events:
        lat[e["event"]].append(e["latency_ms"])
    repo = DATA / "repo"
    tests = sorted(p.name for p in (repo / "tests").iterdir() if p.is_file() and p.name.startswith("test_"))
    mods = [(p.name, p.stat().st_size) for p in (repo / "jdogo").iterdir() if p.is_file() and p.suffix == ".py"]
    first = lambda pred: next(e for e in events if pred(e))  # noqa: E731
    c0375 = round(sum(o["total"] for o in orders if o["customer"] == "C0375"), 2)
    t = [
        ("sqlite_coupons", "sqlite", "How many orders in the shop database used a coupon?",
         [str(sum(1 for o in orders if o.get("coupon")))],
         [("read_query", {"query": "select count(*) as n from orders where coupon is not null"})]),
        ("sqlite_slowest_event", "sqlite", "Which event type has the highest average latency_ms in the shop database?",
         [unique_max([(k, sum(v) / len(v)) for k, v in lat.items()])],
         [("read_query", {"query": "select event, avg(latency_ms) as a from events group by event order by a desc"})]),
        ("sqlite_order_lookup", "sqlite", "What are the currency and the total of order ORD-10077 in the shop database?",
         [by_id["ORD-10077"]["currency"], str(by_id["ORD-10077"]["total"])],
         [("read_query", {"query": "select * from orders"})]),
        ("sqlite_customer_spend", "sqlite", "What is the sum of the totals of all orders by customer C0375 in the shop database?",
         [f"{c0375:.2f}"], [("read_query", {"query": "select * from orders where customer = 'C0375'"})]),
        ("fs_order_customer", "filesystem", f"In the file {DATA}/orders.json, which customer placed order ORD-10042?",
         [by_id["ORD-10042"]["customer"]], [("read_text_file", {"path": str(DATA / "orders.json")})]),
        ("fs_first_logout", "filesystem", f"In the file {DATA}/events.json, which user has the first 'logout' event?",
         [first(lambda e: e["event"] == "logout")["user"]], [("read_text_file", {"path": str(DATA / "events.json")})]),
        ("fs_test_files", "filesystem", f"How many files whose names start with test_ are directly in {repo}/tests?",
         [str(len(tests))], [("directory_tree", {"path": str(repo / "tests")})]),
        ("fs_largest_module", "filesystem", f"Which .py file directly in {repo}/jdogo is the largest?",
         [unique_max(mods)], [("list_directory_with_sizes", {"path": str(repo / "jdogo")})]),
        ("memory_calls", "memory", "In the knowledge graph, which service does svc-payments call?",
         ["svc-search"], [("open_nodes", {"names": ["svc-payments"]}), ("read_graph", {})]),
        ("memory_cluster", "memory", "In the knowledge graph, which cluster does the service maintained by eng-inventory-1 run on?",
         ["eu-0"], [("read_graph", {})]),
        ("fetch_order", "fetch", f"Use the fetch tool to get {web_url}/orders.json. What are the currency and the total of order ORD-10120?",
         [by_id["ORD-10120"]["currency"], str(by_id["ORD-10120"]["total"])],
         [("fetch", {"url": f"{web_url}/orders.json", "raw": True, "max_length": 200000})]),
        ("fetch_first_event", "fetch", f"Use the fetch tool to get {web_url}/events.json. Which event type did user u_015 trigger first?",
         [first(lambda e: e["user"] == "u_015")["event"]],
         [("fetch", {"url": f"{web_url}/events.json", "raw": True, "max_length": 200000})]),
    ]
    # Nested, sparse and numeric data (December datasets d4_audit_trail, d4_profiles, d4_sensor, d4_patch_feed)
    audit = json.loads((DATA / "audit.json").read_text())
    profiles = json.loads((DATA / "profiles.json").read_text())
    sensor = json.loads((DATA / "sensor.json").read_text())
    patches = json.loads((DATA / "patches.json").read_text())
    acc = {x["account"]: x for x in audit}
    closer = [h["by"] for h in acc["ACC-0107"]["history"] if h["action"] == "close"]
    assert len(closer) == 1, closer
    p_city = next(x for x in profiles if x.get("city") and x.get("company") and x["id"] > 1040)
    p_login = next(x for x in profiles if x.get("last_login") and x["id"] > 1070)
    p_company = next(x for x in profiles if x.get("company") and x["id"] > 1010)
    temps = [x for x in sensor if x.get("temp_c") is not None]  # some readings are missing (null)
    top = max(x["temp_c"] for x in temps)
    hot = next(x for x in temps if x["temp_c"] == top)  # the highest value occurs more than once: ask for the first
    at9 = next(x for x in sensor if x["at"] == "2026-11-01T08:20:00Z")
    assert at9.get("humidity") is not None
    by_seq = {x["seq"]: x for x in patches}
    addr = next(x for x in patches if x.get("address") and x["seq"] > 5040)
    avg_t = round(sum(x["temp_c"] for x in temps) / len(temps), 1)  # SQL avg() skips nulls too
    t += [
        ("fs_audit_closer", "filesystem", f"In the file {DATA}/audit.json, which staff member closed account ACC-0107?",
         closer, [("read_text_file", {"path": str(DATA / "audit.json")})]),
        ("fs_audit_notes", "filesystem", f"In the file {DATA}/audit.json, how many history entries of account ACC-0112 have a note?",
         [str(sum(1 for h in acc["ACC-0112"]["history"] if h.get("note")))], [("read_text_file", {"path": str(DATA / "audit.json")})]),
        ("fs_profile_city", "filesystem", f"In the file {DATA}/profiles.json, what is the city of the person with id {p_city['id']}?",
         [p_city["city"]], [("read_text_file", {"path": str(DATA / "profiles.json")})]),
        ("fs_patch_user", "filesystem", f"In the file {DATA}/patches.json, which user_id has seq 5100?",
         [by_seq[5100]["user_id"]], [("read_text_file", {"path": str(DATA / "patches.json")})]),
        ("fetch_sensor_max", "fetch", f"Use the fetch tool to get {web_url}/sensor.json. At what timestamp (date and time) did the sensor first reach its highest temp_c?",
         [hot["at"]], [("fetch", {"url": f"{web_url}/sensor.json", "raw": True, "max_length": 200000})]),
        ("fetch_sensor_at", "fetch", f"Use the fetch tool to get {web_url}/sensor.json. What humidity did the sensor report at 2026-11-01T08:20:00Z?",
         [str(at9["humidity"])], [("fetch", {"url": f"{web_url}/sensor.json", "raw": True, "max_length": 200000})]),
        ("fetch_profile_login", "fetch", f"Use the fetch tool to get {web_url}/profiles.json. When did {p_login['name']} last log in?",
         [p_login["last_login"]], [("fetch", {"url": f"{web_url}/profiles.json", "raw": True, "max_length": 200000})]),
        ("fetch_audit_opened", "fetch", f"Use the fetch tool to get {web_url}/audit.json. According to its opened_at field, when was account ACC-0105 opened?",
         [acc["ACC-0105"]["opened_at"]], [("fetch", {"url": f"{web_url}/audit.json", "raw": True, "max_length": 200000})]),
        ("sqlite_profile_company", "sqlite", f"In the shop database (table profiles), what company does {p_company['name']} work for?",
         [p_company["company"]], [("read_query", {"query": "select * from profiles"})]),
        ("sqlite_sensor_avg", "sqlite", "In the shop database (table sensor), what is the average temp_c, rounded to 1 decimal?",
         [f"{avg_t:.1f}"], [("read_query", {"query": "select round(avg(temp_c), 1) as a from sensor"})]),
        ("sqlite_patch_address", "sqlite", f"In the shop database (table patches), what address was set by seq {addr['seq']}?",
         [addr["address"]], [("read_query", {"query": "select * from patches"})]),
        ("sqlite_audit_account", "sqlite", "In the shop database (table audit), according to its opened_at field, when was account ACC-0103 opened?",
         [acc["ACC-0103"]["opened_at"]], [("read_query", {"query": "select * from audit"})]),
    ]
    out = [{"id": i, "server": s, "prompt": p, "expect": e, "script": sc} for i, s, p, e, sc in t]
    # The use-case scenarios (scenarios.py): large, nested, several results in one task, whole-table questions
    import scenarios
    if scenarios.SCN.exists():
        out += scenarios.tasks()
    return out


# ------------------------------------------------------------------ servers


def memory_seed():
    teams = ["payments", "search", "checkout", "identity", "notifications", "billing", "inventory", "shipping"]
    ents, rels = [], []
    for i, t in enumerate(teams):
        ents.append({"name": f"svc-{t}", "entityType": "service",
                     "observations": [f"owned by team {t}", f"runs on cluster eu-{i % 3}", f"p99 latency {120 + i * 17} ms"]})
        for k in range(4):
            ents.append({"name": f"eng-{t}-{k}", "entityType": "person", "observations": [f"works on svc-{t}"]})
            rels.append({"from": f"eng-{t}-{k}", "to": f"svc-{t}", "relationType": "maintains"})
        rels.append({"from": f"svc-{t}", "to": f"svc-{teams[(i + 1) % len(teams)]}", "relationType": "calls"})
    return [("create_entities", {"entities": ents}), ("create_relations", {"relations": rels})]


def server_command(kind, run_dir):
    if kind == "sqlite":
        db = run_dir / "shop.db"
        shutil.copy(DATA / "shop.db", db)  # the server has write tools: every run gets its own copy
        return ["uvx", "--with", "mcp<2", "mcp-server-sqlite", "--db-path", str(db)], {}
    if kind == "filesystem":
        return ["docker", "run", "-i", "--rm", "-v", f"{DATA}:{DATA}:ro", NODE22, "npx", "-y",
                "@modelcontextprotocol/server-filesystem@2.4.2", str(DATA)], {}
    if kind == "memory":
        return ["npx", "-y", "@modelcontextprotocol/server-memory@2.2.3"], {"MEMORY_FILE_PATH": str(run_dir / "memory.jsonl")}
    if kind == "fetch":
        # the tasks fetch from a local server; fetch refuses loopback addresses unless told otherwise
        return ["uvx", "mcp-server-fetch", "--allow-private-ips"], {}
    raise ValueError(kind)


class Mcp:
    """A minimal MCP client over stdio."""

    def __init__(self, cmd, env):
        self.p = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                                  text=True, env={**os.environ, **env})
        self.n = 0
        self.call("initialize", {"protocolVersion": "2025-06-18", "capabilities": {},
                                 "clientInfo": {"name": "jdogo-agent-tasks", "version": "1"}})
        self.send({"jsonrpc": "2.0", "method": "notifications/initialized"})
        self.tools = self.call("tools/list", {})["tools"]

    def send(self, m):
        self.p.stdin.write(json.dumps(m) + "\n")
        self.p.stdin.flush()

    def call(self, method, params):
        self.n += 1
        my = self.n
        self.send({"jsonrpc": "2.0", "id": my, "method": method, "params": params})
        while True:
            line = self.p.stdout.readline()
            if not line:
                raise RuntimeError(f"server closed during {method}")
            m = json.loads(line)
            if m.get("id") == my and "method" not in m:
                if "error" in m:
                    raise RuntimeError(m["error"].get("message", "error"))
                return m["result"]

    def tool(self, name, args):
        try:
            r = self.call("tools/call", {"name": name, "arguments": args})
        except Exception as e:  # noqa: BLE001
            return f"ERROR: {e}", False
        text = "\n".join(b.get("text", "") for b in r.get("content", []) if b.get("type") == "text")
        rewritten = any((b.get("_meta") or {}).get("jdogo") for b in r.get("content", []))
        return ("ERROR: " + text) if r.get("isError") else text, rewritten

    def close(self):
        try:
            self.p.stdin.close()
            self.p.wait(timeout=20)
        except Exception:  # noqa: BLE001
            self.p.kill()


class Web:
    """The fetch tasks' local HTTP server: data/web on 127.0.0.1, a free port."""

    def __init__(self):
        handler = lambda *a, **k: http.server.SimpleHTTPRequestHandler(*a, directory=str(DATA / "web"), **k)  # noqa: E731
        http.server.SimpleHTTPRequestHandler.log_message = lambda *a: None
        self.httpd = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
        self.url = f"http://127.0.0.1:{self.httpd.server_address[1]}"
        threading.Thread(target=self.httpd.serve_forever, daemon=True).start()


class Tokens:
    """o200k counts through the proxy's own tokenizer (one node process)."""

    def __init__(self):
        vend = os.environ.get("TOKENIZER_DIR")
        if not vend:
            root = subprocess.run(["npm", "root", "-g"], capture_output=True, text=True).stdout.strip()
            vend = os.path.join(root, "@jdogo/mcp-proxy/dist/vendor/js-tiktoken")
        js = ("const {Tiktoken}=require(process.argv[1]+'/lite.cjs');const e=new Tiktoken(require(process.argv[1]+'/o200k_base.cjs'));"
              "require('readline').createInterface({input:process.stdin}).on('line',l=>console.log(e.encode(JSON.parse(l),'all').length));")
        self.p = subprocess.Popen(["node", "-e", js, vend], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True)

    def count(self, s):
        self.p.stdin.write(json.dumps(s) + "\n")
        self.p.stdin.flush()
        return int(self.p.stdout.readline())


class Formatter:
    """The minjson and toon arms: format_helper.mjs applies them to each tool result as the proxy applies JDogo."""

    def __init__(self):
        vend = os.environ.get("TOKENIZER_DIR")
        self.p = subprocess.Popen(["node", str(HERE / "format_helper.mjs"), PROXY_DIST, TOON_MODULE, vend],
                                  stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True)

    def __call__(self, arm, text):
        self.p.stdin.write(json.dumps({"arm": arm, "text": text}) + "\n")
        self.p.stdin.flush()
        r = json.loads(self.p.stdout.readline())
        return r["text"], r["rewritten"]


# ------------------------------------------------------------------ models


class Mock:
    """A scripted model: the task's tool calls, then the expected answer. Free; checks the plumbing."""

    id = "mock"

    def __init__(self, task):
        self.steps = list(task["script"])
        self.answer = " ".join(task["expect"])

    def __call__(self, messages, tools):
        if self.steps:
            name, args = self.steps.pop(0)
            return {"role": "assistant", "content": None, "tool_calls": [
                {"id": f"c{len(messages)}", "type": "function", "function": {"name": name, "arguments": json.dumps(args)}}]}, {}
        return {"role": "assistant", "content": f"ANSWER: {self.answer}"}, {}


class OpenRouter:
    def __init__(self, cfg, key, spend):
        self.cfg, self.key, self.spend, self.id = cfg, key, spend, cfg["id"]

    def __call__(self, messages, tools):
        self.spend.check()
        body = {"model": self.cfg["id"], "messages": messages, "max_tokens": MAX_TOKENS, "temperature": 0,
                "provider": self.cfg["provider"], "usage": {"include": True}}
        if tools:
            body["tools"] = tools
        req = urllib.request.Request(API, data=json.dumps(body).encode(), headers={
            "Authorization": "Bearer " + self.key, "Content-Type": "application/json"})
        for attempt in range(3):
            try:
                with urllib.request.urlopen(req, timeout=180) as r:
                    resp = json.loads(r.read())
                break
            except urllib.error.HTTPError as e:
                if e.code in (401, 402):
                    self.spend.stop = f"HTTP {e.code}"
                    raise
                if attempt == 2:
                    raise
                time.sleep(5 * (attempt + 1))
            except (urllib.error.URLError, TimeoutError, ConnectionError):  # DNS, reset, timeout: transient
                if attempt == 2:
                    raise
                time.sleep(5 * (attempt + 1))
        u = resp.get("usage") or {}
        self.spend.add(u.get("cost") or 0)
        choice = resp["choices"][0]
        msg = choice["message"]
        return {k: v for k, v in msg.items() if k in ("role", "content", "tool_calls")}, {"finish": choice.get("finish_reason"),
            "prompt_tokens": u.get("prompt_tokens", 0), "completion_tokens": u.get("completion_tokens", 0),
            "cached_tokens": (u.get("prompt_tokens_details") or {}).get("cached_tokens", 0), "cost": u.get("cost") or 0,
            # kept for the transcript only (not sent back), to read what a model spends its output on
            "reasoning": msg.get("reasoning") or "",
            "reasoning_tokens": (u.get("completion_tokens_details") or {}).get("reasoning_tokens", 0)}


class Spend:
    """Billed cost so far (all logs plus this run), checked before every call."""

    def __init__(self, budget):
        self.budget, self.total, self.stop = budget, sum(r.get("cost", 0) for r in read_runs()), None
        self.lock = threading.Lock()

    def check(self):
        if self.stop:
            raise RuntimeError(f"stopped: {self.stop}")
        if self.total >= self.budget:
            self.stop = f"budget ${self.budget} reached (${self.total:.2f})"
            raise RuntimeError(self.stop)

    def add(self, cost):
        with self.lock:
            self.total += cost


# ------------------------------------------------------------------ one task


TIMESTAMP = re.compile(r"(\d{4}-\d{2}-\d{2})(?:[ t]|\s+at\s+)(\d{2}:\d{2})(:\d{2})?(?:\s*utc|z)?")


MONTHS = "january february march april may june july august september october november december".split()
WRITTEN_DATE = re.compile(r"\b(" + "|".join(MONTHS) + r") (\d{1,2}) (\d{4})\b")


def canon(text):
    """Lower case, no thousands commas, and one spelling for a UTC timestamp: 2026-11-03 09:15:16 UTC and
    November 3, 2026 at 09:15:16 UTC are both 2026-11-03t09:15:16z (a correct value written out in words is correct)."""
    t = (text or "").lower().replace(",", "")
    t = WRITTEN_DATE.sub(lambda m: f"{m[3]}-{MONTHS.index(m[1]) + 1:02d}-{int(m[2]):02d}", t)
    return TIMESTAMP.sub(lambda m: f"{m[1]}t{m[2]}{m[3] or ':00'}z", t)


def grade(text, expect):
    m = re.findall(r"ANSWER:\s*(.+)", text or "")
    if not m:
        return False
    got = canon(m[-1])
    for want in expect:
        w = canon(want)
        try:
            x = float(w)
            if not any(abs(float(n) - x) < 0.006 for n in re.findall(r"-?\d+(?:\.\d+)?", got)):
                return False
        except ValueError:
            if w not in got:
                return False
    return True


def run_task(task, arm, model, tokens, web, run_dir, fmt=None):
    run_dir.mkdir(parents=True, exist_ok=True)
    thoughts = []
    cmd, env = server_command(task["server"], run_dir)
    if arm == "proxy":
        cmd = PROXY_CMD + ["--"] + cmd
    messages = []
    mcp = Mcp(cmd, env)
    rec = {"task": task["id"], "arm": arm, "model": model.id, "proxy": " ".join(PROXY_CMD) if arm == "proxy" else None,
           "finish": [], "steps": 0, "prompt_tokens": 0, "completion_tokens": 0,
           "cached_tokens": 0, "cost": 0.0, "tool_tokens": 0, "tool_calls": 0, "rewritten": 0, "solved": False}
    try:
        if task["server"] == "memory":
            for name, args in memory_seed():
                mcp.tool(name, args)
        tools = [{"type": "function", "function": {"name": t["name"], "description": t.get("description", ""),
                                                    "parameters": t.get("inputSchema") or {"type": "object"}}} for t in mcp.tools]
        prompt = task["prompt"].replace("http://127.0.0.1:PORT", web.url)
        messages = [{"role": "system", "content": SYSTEM}, {"role": "user", "content": prompt}]
        final = None
        thoughts.clear()
        for _ in range(MAX_STEPS):
            msg, usage = model(messages, tools)
            thoughts.append({"step": rec["steps"], "finish": usage.get("finish"), "completion_tokens": usage.get("completion_tokens", 0),
                             "reasoning_tokens": usage.get("reasoning_tokens", 0), "reasoning": usage.get("reasoning", "")})
            rec["steps"] += 1
            rec["finish"].append(usage.get("finish"))
            for k in ("prompt_tokens", "completion_tokens", "cached_tokens", "cost"):
                rec[k] += usage.get(k, 0)
            messages.append(msg)
            calls = msg.get("tool_calls") or []
            if not calls:
                final = msg.get("content") or ""
                break
            for c in calls:
                try:
                    args = json.loads(c["function"].get("arguments") or "{}")
                except json.JSONDecodeError:
                    args = {}
                text, rw = mcp.tool(c["function"]["name"], args)
                if arm in ("minjson", "toon"):
                    text, rw = fmt(arm, text)
                rec["tool_calls"] += 1
                rec["rewritten"] += int(rw)
                rec["tool_tokens"] += tokens.count(text)
                messages.append({"role": "tool", "tool_call_id": c["id"], "content": text})
        rec["answer"] = (final or "")[-300:]
        rec["solved"] = grade(final, task["expect"])
    except Exception as e:  # noqa: BLE001
        rec["error"] = str(e)[:300]
    finally:
        mcp.close()
        try:  # the whole conversation, for reading a failure instead of guessing at it
            (run_dir / "transcript.json").write_text(json.dumps({"rec": rec, "messages": messages, "thoughts": thoughts},
                                                                 indent=1, default=str))
            rec["transcript"] = str(run_dir / "transcript.json")
        except Exception:  # noqa: BLE001
            pass
    return rec


# ------------------------------------------------------------------ commands


def read_runs():
    out = []
    for f in sorted(RUNS.glob("*.jsonl")) if RUNS.exists() else []:
        out += [json.loads(line) for line in f.read_text().splitlines() if line.strip()]
    return out


def table(recs):
    g = collections.defaultdict(list)
    for r in recs:
        g[(r["model"], r["arm"])].append(r)
    rows = []
    for (m, a), rs in sorted(g.items()):
        solved = sum(r["solved"] for r in rs)
        cost = sum(r["cost"] for r in rs)
        rows.append(f"| {m} | {a} | {solved}/{len(rs)} | {sum(r['tool_tokens'] for r in rs):,} | "
                    f"{sum(r['prompt_tokens'] for r in rs):,} | ${cost:.4f} | "
                    f"{'$%.4f' % (cost / solved) if solved else '—'} | {sum(1 for r in rs if r.get('error'))} |")
    return "\n".join(["| Model | Arm | Solved | Tool-output tokens | Prompt tokens | Cost | Cost per solved task | Errors |",
                      "|---|---|---|---|---|---|---|---|"] + rows)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["tasks", "mock", "estimate", "run", "report"])
    ap.add_argument("--budget", type=float, default=0)
    ap.add_argument("--repeats", type=int, default=REPEATS)
    ap.add_argument("--only", help="comma-separated task ids")
    ap.add_argument("--models", help="comma-separated model ids (default: all)")
    ap.add_argument("--arms", help="comma-separated formats to run (default: all four)")
    a = ap.parse_args()
    web = Web() if a.cmd in ("mock", "run") else None
    tasks = build_tasks(web.url if web else "http://127.0.0.1:PORT")
    if a.only:
        tasks = [t for t in tasks if t["id"] in a.only.split(",")]
    if a.cmd == "tasks":
        for t in tasks:
            print(f"{t['id']:24s} {t['server']:10s} expect {t['expect']}")
        return
    if a.cmd == "report":
        print(table(read_runs()))
        return
    if a.cmd == "estimate":
        estimate(tasks, a.repeats)
        return
    tokens = Tokens()
    work = Path(os.environ.get("WORK_DIR", "/tmp/jdogo-agent-tasks"))
    if a.cmd == "mock":
        recs = []
        fmt = Formatter()
        for t in tasks:
            for arm in ARMS:
                r = run_task(t, arm, Mock(t), tokens, web, work / "mock" / t["id"] / arm, fmt)
                recs.append(r)
                print(f"{t['id']:24s} {arm:6s} solved={r['solved']} tool_tokens={r['tool_tokens']:6d} rewritten={r['rewritten']}"
                      + (f" ERROR {r['error']}" if r.get("error") else ""), flush=True)
        (HERE / "mock.json").write_text(json.dumps(recs, indent=1) + "\n")
        d = sum(r["tool_tokens"] for r in recs if r["arm"] == "direct")
        for arm in ARMS[1:]:
            p = sum(r["tool_tokens"] for r in recs if r["arm"] == arm)
            print(f"tool output the model reads: direct {d:,} tokens, {arm} {p:,} ({100 * (1 - p / d):.1f}% fewer)")
        return
    key = os.environ.get("OPENROUTER_API_KEY")
    if not key or a.budget <= 0:
        sys.exit("run needs OPENROUTER_API_KEY in the environment and --budget > 0")
    spend = Spend(a.budget)
    RUNS.mkdir(parents=True, exist_ok=True)
    out = threading.Lock()

    def one_model(cfg):  # the models run side by side, one thread each; the spend check is shared
        model = OpenRouter(cfg, key, spend)
        toks = Tokens()
        fmt = Formatter()
        log = RUNS / (cfg["id"].replace("/", "__") + ".jsonl")
        try:
            for rep in range(a.repeats):
                for t in tasks:
                    k = (rep + tasks.index(t)) % len(ARMS)  # rotate the order, so caching favours no arm
                    for arm in [x for x in ARMS[k:] + ARMS[:k] if not a.arms or x in a.arms.split(",")]:
                        if spend.stop:
                            return
                        r = run_task(t, arm, model, toks, web, work / "run" / f"{rep}" / cfg["id"].replace("/", "__") / t["id"] / arm, fmt)
                        r["repeat"] = rep
                        with out:
                            with log.open("a") as f:
                                f.write(json.dumps(r) + "\n")
                            print(f"rep {rep} {cfg['id']:28s} {t['id']:24s} {arm:6s} solved={r['solved']} ${r['cost']:.4f} total ${spend.total:.2f}"
                                  + (f" ERROR {r['error'][:80]}" if r.get("error") else ""), flush=True)
        except Exception:  # noqa: BLE001
            with out:
                traceback.print_exc()

    models = [m for m in MODELS if not a.models or m["id"] in a.models.split(",")]
    threads = [threading.Thread(target=one_model, args=(cfg,)) for cfg in models]
    for th in threads:
        th.start()
    for th in threads:
        th.join()
    if spend.stop:
        print("STOPPED:", spend.stop)
    print(table(read_runs()))


def estimate(tasks, repeats):
    """Prompt tokens per task from the mock trace (context resent at every step), priced with OpenRouter's list."""
    mock = {(r["task"], r["arm"]): r for r in json.loads((HERE / "mock.json").read_text())}
    with urllib.request.urlopen("https://openrouter.ai/api/v1/models", timeout=60) as r:
        prices = {m["id"]: m["pricing"] for m in json.loads(r.read())["data"]}
    base = 1500  # system prompt, question and tool schemas, per step
    total = 0.0
    for cfg in MODELS:
        p = prices.get(cfg["id"])
        if not p:
            print(f"{cfg['id']}: no price listed")
            continue
        cost = 0.0
        for t in tasks:
            for arm in ARMS:
                tt = mock[(t["id"], arm)]["tool_tokens"]
                steps = len(t["script"]) + 1
                prompt = steps * base + tt * steps  # tool output is resent at every later step (upper bound)
                cost += prompt * float(p["prompt"]) + steps * 300 * float(p["completion"])
        cost *= repeats * 2  # 2x margin: real agents take more steps than the script
        total += cost
        print(f"{cfg['id']:28s} ~${cost:.2f} for {len(tasks)} tasks x 2 arms x {repeats} repeats (with a 2x margin)")
    print(f"total ~${total:.2f}")


if __name__ == "__main__":
    main()
