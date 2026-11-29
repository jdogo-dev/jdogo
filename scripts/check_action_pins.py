#!/usr/bin/env python3
"""Check that every GitHub Action in .github/workflows is pinned to a commit that its tag points to.

Each `uses:` must look like `owner/repo@<40-hex sha> # vX.Y.Z`. With --online (the default in CI),
the tag is resolved with `git ls-remote` and must point to that exact commit, so a mistyped or
invented SHA fails here instead of breaking every job that uses the action.

    python scripts/check_action_pins.py            # format and online check
    python scripts/check_action_pins.py --offline  # format check only
"""
import argparse
import glob
import os
import re
import subprocess
import sys

USES = re.compile(r"^\s*-?\s*uses:\s*(\S+)(?:\s*#\s*(\S+))?")
PINNED = re.compile(r"^([\w.-]+/[\w.-]+)(/[\w./-]+)?@([0-9a-f]{40})$")


def find_pins(paths):
    """Yield (file, line number, action, sha, tag, problem) for every `uses:` line."""
    for path in paths:
        with open(path, encoding="utf-8") as f:
            for n, line in enumerate(f, 1):
                m = USES.match(line)
                if not m or m.group(1).startswith("./"):
                    continue
                ref, tag = m.group(1), m.group(2)
                p = PINNED.match(ref)
                if not p:
                    yield path, n, ref, None, tag, "not pinned to a full commit SHA"
                elif not tag:
                    yield path, n, p.group(1), p.group(3), None, "no '# vX.Y.Z' comment naming the tag"
                else:
                    yield path, n, p.group(1), p.group(3), tag, None


def resolve(repo, tag):
    """The commit a tag points to (peeled for annotated tags), or None."""
    out = subprocess.run(["git", "ls-remote", f"https://github.com/{repo}", f"refs/tags/{tag}", f"refs/tags/{tag}^{{}}"],
                         capture_output=True, text=True, timeout=60).stdout
    shas = {}
    for row in out.splitlines():
        sha, ref = row.split("\t")
        shas[ref] = sha
    return shas.get(f"refs/tags/{tag}^{{}}") or shas.get(f"refs/tags/{tag}")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--offline", action="store_true", help="check the format only")
    ap.add_argument("paths", nargs="*", help="workflow files (default: .github/workflows/*.yml)")
    args = ap.parse_args(argv)
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    paths = args.paths or sorted(glob.glob(os.path.join(root, ".github", "workflows", "*.y*ml")))

    problems, checked, cache = [], 0, {}
    for path, n, action, sha, tag, problem in find_pins(paths):
        where = f"{os.path.relpath(path, root)}:{n} {action}"
        if problem:
            problems.append(f"{where}: {problem}")
            continue
        checked += 1
        if args.offline:
            continue
        key = (action, tag)
        if key not in cache:
            cache[key] = resolve(action, tag)
        if cache[key] is None:
            problems.append(f"{where}: tag {tag} not found")
        elif cache[key] != sha:
            problems.append(f"{where}: pinned {sha} but {tag} is {cache[key]}")

    for p in problems:
        print(p)
    print(f"{checked} pinned actions checked{' (format only)' if args.offline else ''}: "
          f"{'OK' if not problems else f'{len(problems)} problem(s)'}")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
