"""20 code-understanding tasks with exact answer keys, and their scorer.

Repos are snapshots (git archive, no .git) made by setup.sh:
  proxy  jdogo-dev/jdogo-mcp-proxy at a278e5f (TypeScript, src/ 15 files, ~6.7k lines)
  java   jdogo-dev/jdogo-java at a933bc0 (Java, 13 Maven modules, ~21.5k lines of main code)
Every answer key was computed from the snapshot (import regexes, grep) and checked by reading the code on
2026-12-25. Tasks avoid the unpublished Java modules (observability, schema-jdbc, context-store-sqlite) so the
results can be published.

Answer types:
  set     comma-separated names; order and case of the separator ignored; a file may be given with or without its
          folder or extension (record.ts, src/record.ts and record all match src/record.ts)
  number  one integer
  string  one name or path, same file rules as set
  chain   names joined by > or ->, in order
"""
import re

TASKS = [
    # ---------------------------------------------------------------- proxy (TypeScript)
    {"id": "ts_record_importers", "repo": "proxy", "kind": "dependencies", "type": "set",
     "q": "Which files in src/ import directly from src/record.ts?",
     "expect": ["src/cli.ts", "src/doctor.ts", "src/init.ts", "src/proxy.ts", "src/report.ts"]},
    {"id": "ts_tokens_impact", "repo": "proxy", "kind": "impact", "type": "set",
     "q": "If src/tokens.ts changes, which other files in src/ depend on it, directly or through other src/ files they import?",
     "expect": ["src/cli.ts", "src/lens.ts", "src/proxy.ts"]},
    {"id": "ts_aggregate_impact", "repo": "proxy", "kind": "impact", "type": "set",
     "q": "If src/aggregate.ts changes, which other files in src/ depend on it, directly or through other src/ files they import?",
     "expect": ["src/cli.ts", "src/context.ts", "src/lens.ts", "src/proxy.ts", "src/stream.ts"]},
    {"id": "ts_most_imported", "repo": "proxy", "kind": "architecture", "type": "string",
     "q": "Which file in src/ is imported directly by the largest number of other files in src/?",
     "expect": "src/record.ts"},
    {"id": "ts_counttokens_callers", "repo": "proxy", "kind": "callers", "type": "set",
     "q": "Which functions or methods in src/ call countTokens (not counting its own definition)? Give their names.",
     "expect": ["rewriteServerLine", "countTokensSafe", "openInMemory"]},
    {"id": "ts_counttokens_sites", "repo": "proxy", "kind": "callers", "type": "number",
     "q": "How many call sites of countTokens are there in src/, not counting its definition?",
     "expect": 7},
    {"id": "ts_def_rewrite", "repo": "proxy", "kind": "symbols", "type": "string",
     "q": "In which file and at which line is the function rewriteServerLine defined? Answer as file:line.",
     "expect": "src/proxy.ts:340"},
    {"id": "ts_stream_aggregate_names", "repo": "proxy", "kind": "dependencies", "type": "set",
     "q": "Which names does src/stream.ts import from src/aggregate.ts?",
     "expect": ["DistinctAccumulator", "ExactTotal", "GroupAccumulator", "GroupSpec", "UngroupableError", "computeRows",
                "groupSpec", "parses", "pickGroups"]},
    {"id": "ts_contextstore_new", "repo": "proxy", "kind": "callers", "type": "set",
     "q": "In which files in src/ is a ContextStore created with `new ContextStore`?",
     "expect": ["src/proxy.ts", "src/lens.ts"]},
    {"id": "ts_table_exports", "repo": "proxy", "kind": "symbols", "type": "number",
     "q": "How many functions does src/table.ts export (top-level `export function` declarations)?",
     "expect": 10},
    {"id": "ts_context_tests", "repo": "proxy", "kind": "tests", "type": "set",
     "q": "Which test files load the compiled context module (dist/context)?",
     "expect": ["tests/adaptive.test.js", "tests/context-dir.test.js", "tests/init.test.js", "tests/lens.test.js"]},
    {"id": "ts_cli_to_aggregate", "repo": "proxy", "kind": "path", "type": "chain",
     "q": "What is the shortest chain of direct imports from src/cli.ts to src/aggregate.ts? List the files in order.",
     "expect": ["src/cli.ts", "src/context.ts", "src/aggregate.ts"]},
    # ---------------------------------------------------------------- java
    {"id": "java_formatcodec_impls", "repo": "java", "kind": "hierarchy", "type": "set",
     "q": "Which classes implement the FormatCodec interface? Give the class names.",
     "expect": ["AdaptiveFormatCodec", "CompactFormatCodec", "JsonFormatCodec", "TypedFormatCodec"]},
    {"id": "java_registry_get_callers", "repo": "java", "kind": "callers", "type": "set",
     "q": "Which classes call FormatCodecRegistry.get? Give the class names.",
     "expect": ["AdaptiveFormatCodec", "JDogoCoreMapper"]},
    {"id": "java_registry_get_sites", "repo": "java", "kind": "callers", "type": "number",
     "q": "How many call sites of FormatCodecRegistry.get are there in the repository?",
     "expect": 3},
    {"id": "java_jsoncodec_mentions", "repo": "java", "kind": "dependencies", "type": "set",
     "q": "Which other classes refer to JsonFormatCodec, by import, by use, or by its class name in a string? Give the class names.",
     "expect": ["JDogoChatCompressor", "FormatCodecRegistry"]},
    {"id": "java_inmemory_store_users", "repo": "java", "kind": "callers", "type": "string",
     "q": "Which non-test class, other than InMemoryContextStore itself, uses InMemoryContextStore?",
     "expect": "JDogoMcpServer"},
    {"id": "java_mcp_module_deps", "repo": "java", "kind": "architecture", "type": "set",
     "q": "Which other jdogo-* Maven modules does the jdogo-mcp module depend on directly?",
     "expect": ["jdogo-core", "jdogo-ai", "jdogo-context"]},
    {"id": "java_formatcodec_methods", "repo": "java", "kind": "symbols", "type": "number",
     "q": "How many methods does the FormatCodec interface declare?",
     "expect": 3},
    {"id": "java_mcpserver_users", "repo": "java", "kind": "callers", "type": "string",
     "q": "Which non-test class uses JDogoMcpServer?",
     "expect": "JDogoCli"},
]

PROMPT = ("You are working in a source repository: {repo_desc}. Answer the question about its code with the tools you "
          "are given.\n\n{q}\n\nDo not guess. End your reply with one line: ANSWER: <the answer>.")
REPO_DESC = {"proxy": "a TypeScript MCP proxy (folders src/, tests/, scripts/)",
             "java": "a multi-module Maven Java library (jdogo-core, jdogo-ai, jdogo-context, jdogo-mcp, jdogo-cli and others)",
             # Phase C: outside repos (setup.sh pins the commits)
             "gson": "Google's Gson, a Java JSON library (Maven modules: gson, extras, metrics, proto and test modules)",
             "javalin": "Javalin, a Kotlin and Java web framework (Maven modules: javalin, javalin-testtools, javalin-ssl and others)",
             "express": "Express, a Node.js web framework in JavaScript (folders lib/, test/, examples/)",
             "zod": "Zod, a TypeScript schema validation library (a pnpm monorepo; main code in packages/zod/src)",
             "flask": "Flask, a Python web framework (folders src/flask/, tests/, examples/)"}

# Phase C held-out questions: frozen in tasks_c.json before any run; split = "dev" (20) or "locked" (60).
import json as _json
from pathlib import Path as _Path
_C = _Path(__file__).with_name("tasks_c.json")
TASKS_C = _json.loads(_C.read_text()) if _C.exists() else []
ALL_TASKS = None  # set after TASKS below


# Graph arms get the one-line nudge their installers write into AGENTS.md / CLAUDE.md (`graphify codex install`,
# `codegraph install`): without it Codex never called the graph tools in the smoke run (it used rg every time).
GRAPH_HINT = ("\n\nThis repository is indexed as a code graph: the `data` MCP tools answer questions about symbols, "
              "references, callers and dependencies. Prefer them over searching files; read files when the graph is not enough.")


# Phase C only: say the expected answer form, so a set question that mentions counting is not answered with a number.
# Added after the first dev-set runs (agents answered "4" to "which classes ... count a call toward its class").
FORMAT = {"set": "Answer with the names or paths, separated by commas.", "number": "Answer with one integer.",
          "string": "Answer with one name, path or path:line.", "chain": "Answer with the names in order, joined by >."}


def prompt(task, graph=False):
    q = task["q"] + (" " + FORMAT[task["type"]] if "split" in task else "")
    return PROMPT.format(repo_desc=REPO_DESC[task["repo"]], q=q) + (GRAPH_HINT if graph else "")


def final_answer(text):
    m = re.findall(r"ANSWER:\s*(.+)", text or "")
    return m[-1].strip() if m else None


def _norm(item):
    s = re.sub(r"[`*\"'()]", "", item).strip().rstrip(".").strip()
    s = re.sub(r"\(\)$", "", s)
    s = re.sub(r"^(type|class|interface|function|def|const|abstract class|enum)\s+(?=[\w$])", "", s)  # `type X` = X
    return s


FILE_EXT = re.compile(r"\.(py|js|mjs|cjs|ts|tsx|java|kt|kts|json|md|xml|ya?ml)$", re.I)


def _is_file(name):
    return "/" in name or bool(FILE_EXT.search(name))


def _forms(name):
    """The spellings accepted for an expected name: path, basename, basename without extension; file:line kept whole.
    A symbol (Class.method, res.send) only matches itself here; see _match for its shorter forms."""
    m = re.fullmatch(r"(.+?):(\d+)", name)
    if m:
        return {f"{f}:{m.group(2)}" for f in _forms(m.group(1))}
    if not _is_file(name):
        return {name.lower()}
    base = name.rsplit("/", 1)[-1]
    out = {name, base}
    if "." in base and not base.startswith("."):
        out.add(base.rsplit(".", 1)[0] if not base.endswith(".test.js") else base[: -len(".js")])
    return {o.lower() for o in out}


def _match(got, exp, peers=()):
    g = _norm(got).lower()
    if g in _forms(exp):
        return True
    if _is_file(exp):
        return False
    e = exp.lower()
    segs = re.split(r"::|\.|#", e)
    gsegs = [x for x in re.split(r"::|\.|#", g) if x]
    # the answer is more qualified than the key (flask.app.Flask.run for Flask.run, Lens.openInMemory for openInMemory)
    if len(gsegs) >= len(segs) and gsegs[-len(segs):] == segs:
        return True
    # the answer is a shorter qualification of the key (Adapter.write for MapTypeAdapterFactory.Adapter.write), or the bare
    # last name when no other expected item ends in that name (run for Flask.run)
    if 1 <= len(gsegs) < len(segs) and segs[-len(gsegs):] == gsegs:
        if len(gsegs) >= 2:
            return True
        last = gsegs[-1]
        return sum(1 for p in peers if not _is_file(p) and re.split(r"::|\.|#", p.lower())[-1] == last) <= 1
    return False


def _split(ans):
    return [x for x in (_norm(p) for p in re.split(r",|;|\band\b|\n", ans)) if x]


ALL_TASKS = TASKS + TASKS_C


def score(task, text):
    ans = final_answer(text)
    if ans is None:
        return False
    exp = task["expect"]
    if task["type"] == "number":
        nums = re.findall(r"-?\d+", ans.replace(",", ""))
        return len(nums) == 1 and int(nums[0]) == exp
    if task["type"] == "string":
        return _match(ans, exp, [exp])
    if task["type"] == "chain":
        parts = [p for p in (_norm(x) for x in re.split(r"->|→|>|,", ans)) if p]
        return len(parts) == len(exp) and all(_match(g, e, [e]) for g, e in zip(parts, exp))  # position disambiguates
    got = _split(ans)  # set
    if len(got) != len(exp):
        return False
    left = list(exp)
    for g in got:
        hit = next((e for e in left if _match(g, e, exp)), None)
        if hit is None:
            return False
        left.remove(hit)
    return not left


if __name__ == "__main__":  # self-check of the scorer on the keys themselves and a few spellings
    for t in TASKS:
        e = t["expect"]
        good = {"set": lambda: ", ".join(x.rsplit("/", 1)[-1] for x in reversed(e)), "chain": lambda: " > ".join(e),
                "number": lambda: str(e), "string": lambda: f"`{e}`"}[t["type"]]()
        assert score(t, f"blah\nANSWER: {good}"), (t["id"], good)
        assert not score(t, "ANSWER: nothing"), t["id"]
    t = TASKS[0]
    assert not score(t, "ANSWER: cli.ts, doctor.ts, init.ts, proxy.ts")  # one missing
    assert score(t, "ANSWER: src/cli.ts, src/doctor.ts, src/init.ts, src/proxy.ts and src/report.ts")
    assert score(TASKS[4], "ANSWER: rewriteServerLine(), countTokensSafe(), Lens.openInMemory")  # qualified name
    print(f"{len(TASKS)} tasks, scorer self-check ok")
