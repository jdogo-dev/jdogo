#!/usr/bin/env python3
"""Release JDogo SDKs with one command.

    python3 scripts/release.py 2.1.1 python js          # check only: nothing is tagged
    python3 scripts/release.py 2.1.1 python js --go     # check, tag, watch the release runs, verify the registries

Targets: python (PyPI), js (npm), java (Maven Central). For each target it checks that
  - main carries the version (jdogo/__init__.py, package.json, pom.xml),
  - the latest CI run on main passed,
  - the tag vX.Y.Z does not exist yet and the version is not on the registry yet.
With --go it then creates the GitHub release vX.Y.Z on main (which starts that repository's
release.yml), waits for the run, and checks that the registry serves the new version.
Needs the GitHub CLI (gh), signed in with access to the jdogo-dev repositories.
"""
import argparse
import base64
import json
import re
import subprocess
import sys
import time
import urllib.error
import urllib.request

ORG = "jdogo-dev"
TARGETS = {
    "python": {
        "repo": "jdogo-python",
        "file": "jdogo/__init__.py",
        "version": lambda t: re.search(r'__version__\s*=\s*"([^"]+)"', t).group(1),
        "registry": lambda v: f"https://pypi.org/pypi/jdogo/{v}/json",
        "page": lambda v: f"https://pypi.org/project/jdogo/{v}/",
    },
    "js": {
        "repo": "jdogo-js",
        "file": "package.json",
        "version": lambda t: json.loads(t)["version"],
        "registry": lambda v: f"https://registry.npmjs.org/jdogo/{v}",
        "page": lambda v: f"https://www.npmjs.com/package/jdogo/v/{v}",
    },
    "java": {
        "repo": "jdogo-java",
        "file": "pom.xml",
        "version": lambda t: re.search(r"<artifactId>jdogo-parent</artifactId>\s*<version>([^<]+)</version>", t).group(1),
        "registry": lambda v: f"https://repo1.maven.org/maven2/dev/jdogo/jdogo-core/{v}/jdogo-core-{v}.pom",
        "page": lambda v: f"https://central.sonatype.com/artifact/dev.jdogo/jdogo-core/{v}",
        "secrets": ["CENTRAL_USERNAME", "CENTRAL_PASSWORD", "GPG_PRIVATE_KEY", "GPG_PASSPHRASE"],
    },
}


def gh(*args, check=True):
    r = subprocess.run(["gh", *args], capture_output=True, text=True)
    if check and r.returncode != 0:
        raise RuntimeError(f"gh {' '.join(args)}: {r.stderr.strip()}")
    return r.stdout.strip()


def on_registry(url):
    try:
        with urllib.request.urlopen(urllib.request.Request(url, method="GET"), timeout=20) as r:
            return r.status == 200
    except urllib.error.HTTPError as e:
        if e.code == 404:
            return False
        raise


def preflight(name, version):
    t = TARGETS[name]
    repo = f"{ORG}/{t['repo']}"
    problems = []
    content = base64.b64decode(gh("api", f"repos/{repo}/contents/{t['file']}?ref=main", "--jq", ".content")).decode()
    on_main = t["version"](content)
    if on_main != version:
        problems.append(f"main carries {on_main} in {t['file']}, not {version}")
    run = json.loads(gh("run", "list", "-R", repo, "--branch", "main", "--workflow", "ci.yml", "--limit", "1",
                        "--json", "conclusion,status,headSha"))
    if not run:
        problems.append("no CI run on main")
    elif run[0]["status"] != "completed":
        problems.append(f"CI on main is still {run[0]['status']}")
    elif run[0]["conclusion"] != "success":
        problems.append(f"CI on main ended {run[0]['conclusion']}")
    tag = subprocess.run(["gh", "api", f"repos/{repo}/git/ref/tags/v{version}"], capture_output=True, text=True)
    if tag.returncode == 0:
        problems.append(f"tag v{version} already exists")
    if on_registry(t["registry"](version)):
        problems.append(f"{version} is already on the registry")
    if t.get("secrets"):
        have = set(gh("secret", "list", "-R", repo, "--json", "name", "--jq", ".[].name").split())
        missing = [n for n in t["secrets"] if n not in have]
        if missing:
            problems.append("missing repository secrets: " + ", ".join(missing))
    return problems


def wait_for_release_run(repo, tag, timeout_s=3600):
    deadline = time.time() + timeout_s
    run_id = None
    while time.time() < deadline and not run_id:
        runs = json.loads(gh("run", "list", "-R", repo, "--workflow", "release.yml", "--limit", "5",
                             "--json", "databaseId,headBranch"))
        run_id = next((r["databaseId"] for r in runs if r["headBranch"] == tag), None)
        if not run_id:
            time.sleep(5)
    if not run_id:
        return None, "the release run did not start"
    subprocess.run(["gh", "run", "watch", str(run_id), "-R", repo, "--interval", "15"], capture_output=True)
    conclusion = gh("run", "view", str(run_id), "-R", repo, "--json", "conclusion", "--jq", ".conclusion")
    return run_id, conclusion


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("version", help="for example 2.1.1 (no leading v)")
    p.add_argument("targets", nargs="+", choices=sorted(TARGETS))
    p.add_argument("--go", action="store_true", help="tag and publish; without it, only check")
    a = p.parse_args()
    version = a.version.lstrip("v")

    print(f"Release {version}: {', '.join(a.targets)}")
    failed = False
    for name in a.targets:
        problems = preflight(name, version)
        print(f"  {name:6} {'ready' if not problems else 'NOT READY: ' + '; '.join(problems)}")
        failed |= bool(problems)
    if failed:
        sys.exit("Fix the problems above, then run again.")
    if not a.go:
        print("All checks passed. Run again with --go to tag and publish.")
        return

    for name in a.targets:
        t = TARGETS[name]
        repo = f"{ORG}/{t['repo']}"
        tag = f"v{version}"
        print(f"\n{name}: creating release {tag} on {repo} main")
        print("  " + gh("release", "create", tag, "-R", repo, "--target", "main", "--title", tag, "--generate-notes"))
        run_id, conclusion = wait_for_release_run(repo, tag)
        print(f"  release run {run_id}: {conclusion}")
        if conclusion != "success":
            sys.exit(f"  The {name} release did not succeed: https://github.com/{repo}/actions/runs/{run_id}")
        for _ in range(60):
            if on_registry(t["registry"](version)):
                break
            time.sleep(10)
        else:
            sys.exit(f"  {version} is not on the registry yet; check {t['page'](version)}")
        print(f"  published: {t['page'](version)}")
    print("\nDone.")


if __name__ == "__main__":
    main()
