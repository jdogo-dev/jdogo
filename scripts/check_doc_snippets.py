#!/usr/bin/env python3
"""Check that the code samples in the docs call APIs that exist.

Reads every sample in docs/site/*.html (and the fenced blocks in README.md), works out its
language, and checks the names it uses against the real SDKs:

  Python      every ``jdogo.x`` attribute and ``from jdogo[.mod] import a, b`` name, by importing the SDK
  TypeScript  every name imported from "jdogo" (or used as ``jdogo.x``), against the built package
  Java        every ``new Type(...)``, ``Type.method(...)`` and ``variable.method(...)`` call where the
              type is a JDogo class, against the public members declared in the Java sources
  CLI         every ``jdogo <command>`` against the commands the Python CLI accepts

It is a name check, not a compiler: it catches renamed or invented methods and classes, which is
what drifts. Run it after changing an API or a docs page.

    python scripts/check_doc_snippets.py
"""
from __future__ import annotations

import html
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = ROOT / "docs" / "site"

TAB_LANG = {
    "python": "py", "fastapi": "py", "flask": "py", "pandas": "py", "langchain (python)": "py",
    "typescript": "ts", "express": "ts", "next.js": "ts", "vercel ai sdk": "ts", "langchain": "ts",
    "java": "java", "spring ai": "java", "mcp (java)": "java", "mcp": "java", "spring boot": "xml",
    "cli": "sh", "mcp server": "sh",
}


# ---------------------------------------------------------------- samples

def samples() -> list[tuple[str, str, str]]:
    """(where, language, code) for every sample."""
    out = []
    for page in sorted(SITE.glob("*.html")):
        text = page.read_text(encoding="utf-8")
        for m in re.finditer(r'<tab name="([^"]+)"[^>]*>(.*?)</tab>', text, re.S):
            out.append((f"{page.name} [{m.group(1)}]", TAB_LANG.get(m.group(1).lower(), "?"), m.group(2)))
        stripped = re.sub(r"<codetabs>.*?</codetabs>", "", text, flags=re.S)
        for m in re.finditer(r"<codeblock[^>]*>(.*?)</codeblock>", stripped, re.S):
            out.append((page.name, "?", m.group(1)))
        for m in re.finditer(r"<pre[^>]*><code[^>]*>(.*?)</code></pre>", stripped, re.S):
            out.append((page.name, "?", html.unescape(re.sub(r"<[^>]+>", "", m.group(1)))))
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    fence_lang = {"python": "py", "py": "py", "ts": "ts", "typescript": "ts", "js": "ts",
                  "javascript": "ts", "java": "java", "bash": "sh", "sh": "sh", "shell": "sh"}
    for m in re.finditer(r"```(\w*)\n(.*?)```", readme, re.S):
        out.append(("README.md", fence_lang.get(m.group(1).lower(), "?"), m.group(2)))
    return [(w, lang if lang != "?" else guess(code), code) for w, lang, code in out]


def guess(code: str) -> str:
    if re.search(r"^\s*(import jdogo|from jdogo)", code, re.M):
        return "py"
    if re.search(r"""from ["']jdogo""", code) or "require(\"jdogo\")" in code:
        return "ts"
    if re.search(r"^\s*(jdogo|npx jdogo|pip |npm |java -jar|mvn |docker )", code, re.M):
        return "sh"
    if re.search(r"\bnew [A-Z]\w*\(|^\s*(var|String|import com\.jdogo)\b", code, re.M) and ";" in code:
        return "java"
    return "data"


# ---------------------------------------------------------------- Python

def check_python(found: list[tuple[str, str]], problems: list[str]) -> None:
    refs = []
    for where, code in found:
        for m in re.finditer(r"from (jdogo(?:\.\w+)*) import (?:\(([^)]*)\)|([\w, ]+))", code):
            for name in re.split(r"[,\s]+", (m.group(2) or m.group(3)).strip()):
                if name and name != "as":
                    refs.append((where, m.group(1), name.split(" as ")[0]))
        if re.search(r"^\s*import jdogo\b", code, re.M):
            for m in re.finditer(r"(?<![\w.])jdogo\.(\w+)", code):
                refs.append((where, "jdogo", m.group(1)))
    probe = ("import importlib, json, sys\n"
             "refs = json.load(sys.stdin); bad = []\n"
             "for where, mod, name in refs:\n"
             "    try:\n"
             "        m = importlib.import_module(mod)\n"
             "        ok = hasattr(m, name)\n"
             "        if not ok:\n"
             "            try: importlib.import_module(mod + '.' + name); ok = True\n"
             "            except ImportError: pass\n"
             "    except ImportError: ok = False\n"
             "    if not ok: bad.append(f'{where}: Python {mod}.{name} does not exist')\n"
             "print(json.dumps(bad))\n")
    res = subprocess.run([sys.executable, "-c", probe], input=json.dumps(refs), capture_output=True,
                         text=True, cwd=ROOT, env={"PYTHONPATH": str(ROOT / "sdk" / "python"), "PATH": ""})
    if res.returncode:
        problems.append("Python probe failed: " + res.stderr.strip()[-400:])
        return
    problems.extend(json.loads(res.stdout))


# ---------------------------------------------------------------- TypeScript

def check_typescript(found: list[tuple[str, str]], problems: list[str]) -> None:
    dist = ROOT / "sdk" / "typescript" / "dist" / "index.js"
    if not dist.exists():
        problems.append("TypeScript SDK not built (npm run build --prefix sdk/typescript); skipped")
        return
    refs = []
    for where, code in found:
        for m in re.finditer(r"import\s*\{([^}]+)\}\s*from\s*[\"'](jdogo(?:/[\w-]+)?)[\"']", code):
            for name in m.group(1).split(","):
                name = name.strip().split(" as ")[0].strip()
                if name and not name.startswith("type "):
                    refs.append((where, m.group(2), name))
        for m in re.finditer(r"import \* as (\w+) from [\"']jdogo[\"']", code):
            for a in re.finditer(rf"\b{m.group(1)}\.(\w+)", code):
                refs.append((where, "jdogo", a.group(1)))
    probe = ("const refs = JSON.parse(require('fs').readFileSync(0, 'utf8')); const bad = [];\n"
             f"const sdk = require({json.dumps(str(dist))});\n"
             "for (const [where, mod, name] of refs) {\n"
             "  if (mod !== 'jdogo') { bad.push(`${where}: TypeScript import path ${mod} is not exported`); continue; }\n"
             "  if (!(name in sdk)) bad.push(`${where}: TypeScript export ${name} does not exist`);\n"
             "}\n"
             "console.log(JSON.stringify(bad));\n")
    res = subprocess.run(["node", "-e", probe], input=json.dumps(refs), capture_output=True, text=True)
    if res.returncode:
        problems.append("TypeScript probe failed: " + res.stderr.strip()[-400:])
        return
    problems.extend(json.loads(res.stdout))


# ---------------------------------------------------------------- Java

def java_index() -> dict[str, dict]:
    """Simple name -> {methods: set, ctors: bool, nested types} for every JDogo class, record and enum."""
    index: dict[str, dict] = {}
    for f in ROOT.glob("**/src/main/java/**/*.java"):
        if "backup" in str(f) or "/target/" in str(f):
            continue
        src = f.read_text(encoding="utf-8", errors="replace")
        for m in re.finditer(r"\b(?:class|interface|record|enum)\s+(\w+)", src):
            entry = index.setdefault(m.group(1), {"methods": set(), "files": set()})
            entry["files"].add(str(f))
        top = f.stem
        entry = index.setdefault(top, {"methods": set(), "files": set()})
        for m in re.finditer(r"\b(?:class|record|enum)\s+(\w+)", src):
            name = m.group(1)
            for c in re.finditer(rf"public\s+{name}\s*\(([^)]*)\)", src):
                index[name].setdefault("ctors", set()).add(arity(c.group(1)))
            rec = re.search(rf"\brecord\s+{name}\s*\(([^)]*)\)", src)
            if rec:
                index[name].setdefault("ctors", set()).add(arity(rec.group(1)))
            if not re.search(rf"\b{name}\s*\(", src.split(m.group(0), 1)[1]):
                index[name].setdefault("ctors", set()).add(0)  # implicit default constructor
        for m in re.finditer(r"^\s*(?:public|default|static|protected|@Override\s+public)[^;={]*?\b(\w+)\s*\(", src, re.M):
            entry["methods"].add(m.group(1))
        # constants: enum values and static final fields, filed under the type that declares them
        for em in re.finditer(r"\benum\s+(\w+)\s*(?:implements[^{]*)?\{(.*?)(?:;|\})", src, re.S):
            consts = index.setdefault(em.group(1), {"methods": set(), "files": set()}).setdefault("consts", set())
            consts.update(re.findall(r"\b([A-Z][A-Z0-9_]*)\b\s*(?:\([^)]*\))?\s*(?:,|$)", em.group(2) + ","))
        for cm in re.finditer(r"\bstatic\s+final\s+[\w<>\[\], ?]+\s+([A-Z][A-Z0-9_]*)\s*=", src):
            entry.setdefault("consts", set()).add(cm.group(1))
        # interface methods without modifiers, and record components (accessors)
        for m in re.finditer(r"^\s+(?:<[^>]+>\s+)?[\w<>\[\], ?]+\s+(\w+)\s*\([^)]*\)\s*(?:throws [\w, ]+)?;", src, re.M):
            entry["methods"].add(m.group(1))
        for m in re.finditer(r"\brecord\s+(\w+)\s*\(([^)]*)\)", src):
            rec = index.setdefault(m.group(1), {"methods": set(), "files": set()})
            for comp in m.group(2).split(","):
                if comp.strip():
                    rec["methods"].add(comp.strip().split()[-1])
        for m in re.finditer(r"^\s{4,}(?:public\s+)?(?:static\s+)?(?:final\s+)?(?:class|record|enum)\s+(\w+)", src, re.M):
            # nested types: their methods are listed on the outer entry too, which is good enough here
            index[m.group(1)]["methods"] |= entry["methods"]
    return index


def arity(args: str) -> int:
    """Number of top-level, comma-separated items in an argument or parameter list."""
    depth, n, seen = 0, 0, False
    for ch in args:
        if ch in "(<[{":
            depth += 1
        elif ch in ")>]}":
            depth -= 1
        elif ch == "," and depth == 0:
            n += 1
        if not ch.isspace():
            seen = True
    return n + 1 if seen else 0


def call_args(code: str, start: int) -> str:
    """The argument text of the call whose "(" is at code[start]."""
    depth = 0
    for i in range(start, len(code)):
        if code[i] == "(":
            depth += 1
        elif code[i] == ")":
            depth -= 1
            if depth == 0:
                return code[start + 1:i]
    return code[start + 1:]


JAVA_KNOWN = {"String", "List", "Map", "Set", "Object", "System", "Optional", "Files", "Path", "Paths",
              "ObjectMapper", "JsonNode", "Arrays", "Collections", "Integer", "Long", "Double", "Math",
              "DriverManager", "HashMap", "ArrayList", "StringWriter", "StringReader", "Instant", "Duration",
              "UUID", "LocalDate", "Stream", "Collectors", "BigDecimal", "HikariDataSource", "Thread", "Executors",
              "StringBuilder", "SecurityException", "IllegalStateException", "IllegalArgumentException",
              "RuntimeException", "UncheckedIOException", "LinkedHashMap", "TreeMap", "Locale"}

OBJECT_METHODS = {"toString", "equals", "hashCode", "getClass", "close"}


def check_java(found: list[tuple[str, str]], problems: list[str]) -> None:
    index = java_index()
    for where, code in found:
        code = re.sub(r"//.*", "", code)
        types: dict[str, str] = {}
        # Type var = ... ; var x = new Type(...) ; var x = Type.factory(...)
        for m in re.finditer(r"\b([A-Z]\w*)(?:<[^>]*>)?\s+(\w+)\s*=", code):
            types[m.group(2)] = m.group(1)
        for m in re.finditer(r"\bvar\s+(\w+)\s*=\s*new\s+([A-Z]\w*)", code):
            types[m.group(1)] = m.group(2)
        for m in re.finditer(r"\bvar\s+(\w+)\s*=\s*([A-Z]\w*)\.(?:builder\(\)[^;]*\.build|create|of|open|connectOrFallback|defaults)\b", code):
            types[m.group(1)] = m.group(2)
        declared = set(re.findall(r"\b(?:class|record|enum|interface)\s+([A-Z]\w*)", code))
        for m in re.finditer(r"\bnew\s+([A-Z]\w*)\s*(?:<[^>]*>)?\s*\(", code):
            t = m.group(1)
            if t in JAVA_KNOWN or t in declared:
                continue
            if t not in index:
                problems.append(f"{where}: Java class {t} does not exist")
                continue
            n = arity(call_args(code, m.end() - 1))
            ctors = index[t].get("ctors")
            if ctors and n not in ctors:
                problems.append(f"{where}: Java new {t}(...) with {n} argument(s); constructors take {sorted(ctors)}")
        for m in re.finditer(r"(?<![\w.])([A-Z]\w*)\.([a-z]\w*)\s*\(", code):
            t, meth = m.groups()
            if t in JAVA_KNOWN or t in declared:
                continue
            if t not in index:
                problems.append(f"{where}: Java class {t} does not exist")
            elif meth not in index[t]["methods"]:
                problems.append(f"{where}: Java {t}.{meth}() does not exist")
        for m in re.finditer(r"(?<![\w.])((?:[A-Z]\w*\.)?[A-Z]\w*)\.([A-Z][A-Z0-9_]+)\b(?!\s*\()", code):
            t, const = m.group(1).split(".")[-1], m.group(2)
            if t in JAVA_KNOWN or t in declared or t not in index or "consts" not in index[t]:
                continue
            if const not in index[t]["consts"]:
                problems.append(f"{where}: Java {t}.{const} does not exist")
        for m in re.finditer(r"(?<![\w.])([a-z]\w*)\.([a-z]\w*)\s*\(", code):
            var, meth = m.groups()
            t = types.get(var)
            if not t or t in JAVA_KNOWN or t not in index or meth in OBJECT_METHODS:
                continue
            if meth not in index[t]["methods"]:
                problems.append(f"{where}: Java {t}.{meth}() (on {var}) does not exist")


# ---------------------------------------------------------------- CLI

def check_cli(found: list[tuple[str, str]], problems: list[str]) -> None:
    res = subprocess.run([sys.executable, "-m", "jdogo.cli", "--help"], capture_output=True, text=True,
                         cwd=ROOT, env={"PYTHONPATH": str(ROOT / "sdk" / "python"), "PATH": ""})
    m = re.search(r"\{([\w,-]+)\}", res.stdout)
    if not m:
        problems.append("could not read the Python CLI's commands: " + (res.stderr or res.stdout)[-300:])
        return
    commands = set(m.group(1).split(","))
    for where, code in found:
        for line in code.splitlines():
            cm = re.match(r"\s*(?:\$\s*)?(?:npx\s+)?jdogo\s+([a-z][\w-]*)", line)
            if cm and cm.group(1) not in commands:
                problems.append(f"{where}: CLI command 'jdogo {cm.group(1)}' does not exist")


def main() -> int:
    by_lang: dict[str, list[tuple[str, str]]] = {}
    all_samples = samples()
    for where, lang, code in all_samples:
        by_lang.setdefault(lang, []).append((where, html.unescape(code)))
    problems: list[str] = []
    check_python(by_lang.get("py", []), problems)
    check_typescript(by_lang.get("ts", []), problems)
    check_java(by_lang.get("java", []), problems)
    check_cli(by_lang.get("sh", []), problems)
    counts = ", ".join(f"{k} {len(v)}" for k, v in sorted(by_lang.items()))
    print(f"{len(all_samples)} samples ({counts})")
    for p in sorted(set(problems)):
        print("  " + p)
    print("OK" if not problems else f"{len(set(problems))} problem(s)")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
