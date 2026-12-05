# Releasing JDogo

A release is one version number (`X.Y.Z`) across the spec, the three SDKs and this repository. Each SDK repository publishes itself from a `vX.Y.Z` tag through its own `.github/workflows/release.yml`. Jenkins only builds and tests.

| Repository | Registry | Package | How the workflow signs in |
|---|---|---|---|
| `jdogo-python` | PyPI | `jdogo` | Trusted Publishing (OIDC): no token |
| `jdogo-js` | npm | `jdogo` | Trusted publishing (OIDC): no token |
| `jdogo-java` | Maven Central | `dev.jdogo:*` (9 artifacts, `jdogo-bom`, parent POM) | Repository secrets: Central Portal user token and GPG key |
| `jdogo` (this repository) | GitHub release, ghcr.io | `jdogo-studio` image, CLI and playground jars, SBOMs | `GITHUB_TOKEN` |

**A version can be published only once.** PyPI, npm and Maven Central never accept the same version number twice, even after a delete. Anything wrong after publishing ships as the next patch version.

## 1. Prepare

1. Every SDK being released carries the new version in its one place: `jdogo/__init__.py` (jdogo-python; `pyproject.toml` and the CLI read it from there), `package.json` and `package-lock.json` (jdogo-js; the CLI reads it), every `pom.xml` (jdogo-java: `mvn versions:set -DnewVersion=X.Y.Z -DgenerateBackupPoms=false`). The SDKs share the major and minor version; a patch release can cover only the SDKs it fixes.
2. Every repository pins the same `jdogo-spec` commit, and this repository pins the SDK commits that will be tagged (`sdk/java`, `sdk/python`, `sdk/typescript`). CI checks both.
3. Each SDK's `CHANGELOG.md` has the version with today's date.
4. `main` CI is green in all four repositories.

## 2. Publish the SDKs

One command checks everything, tags, waits for each release run and confirms the registry serves the new version:

```bash
python3 scripts/release.py X.Y.Z python js java          # check only: nothing is tagged
python3 scripts/release.py X.Y.Z python js java --go     # tag and publish
```

Name only the SDKs you are releasing (`python js` for a fix in those two). Before tagging, the script checks for each one that `main` carries the version (`jdogo/__init__.py`, `package.json`, `pom.xml`), that the latest CI run on `main` passed, that the tag and the registry version do not exist yet and, for Java, that the four publishing secrets are set. It stops at the first release that fails and prints the link to its run.

Each tag starts that repository's `release.yml`, which checks the tag against the package version, runs the tests and only then publishes. Maven Central takes the longest: the job waits until Central reports the release published (up to an hour). A release run can be re-run safely from the Actions page: a version already on the registry is skipped, not published again.

To tag by hand instead: `gh release create vX.Y.Z -R jdogo-dev/<repository> --target main --title vX.Y.Z --generate-notes`.

## 3. Check what was published

```bash
python -m venv /tmp/v && /tmp/v/bin/pip install jdogo==X.Y.Z && /tmp/v/bin/jdogo --version
mkdir /tmp/n && cd /tmp/n && npm init -y >/dev/null && npm install jdogo@X.Y.Z && npx jdogo --version
curl -sI https://repo1.maven.org/maven2/dev/jdogo/jdogo-core/X.Y.Z/jdogo-core-X.Y.Z.pom | head -1
```

Maven Central's search page can take a few hours to show a new release; `repo1.maven.org` has it first.

## 4. Tag this repository

Tag `jdogo` last, after the SDK packages are live: its `release.yml` builds and checks the container image, pushes it to `ghcr.io/jdogo-dev/jdogo-studio:X.Y.Z`, and creates the GitHub release with the jars, SBOMs, `SHA256SUMS` and build-provenance attestations.

```bash
gh release create vX.Y.Z -R jdogo-dev/jdogo --target main --title vX.Y.Z --generate-notes
```

Then, in [jdogo-website](https://github.com/jdogo-dev/jdogo-website), bump the version in `src/data/site.ts`, sync the evidence (`npm run sync:evidence -- vX.Y.Z`), and update the release notes and the install page if anything about installing changed.

## One-time registry setup

Done once per registry; listed here so it can be checked or redone.

**PyPI.** pypi.org → the `jdogo` project → Settings → Publishing: a GitHub trusted publisher with owner `jdogo-dev`, repository `jdogo-python`, workflow `release.yml`, no environment. Once `release.yml` runs its publish job in the `release` environment (it does from 3.0), set the publisher's environment to `release` too, so no other job can publish.

**npm.** npmjs.com → `jdogo` → Settings:
- **Trusted Publisher:** GitHub Actions, organization `jdogo-dev`, repository `jdogo-js`, workflow `release.yml`, no environment, with **`npm publish`** among the allowed actions. Every field is case-sensitive, and npm does not check the entry when it is saved: a mistake shows up as `404 Not Found - PUT https://registry.npmjs.org/jdogo` when the workflow publishes. An entry cannot be edited; delete it and add it again.
- **Publishing access:** once a tag has published through the workflow, choose "Require two-factor authentication and disallow tokens".
- The workflow needs npm 11.5.1 or later (it runs Node 24). npm creates provenance only for public repositories; add `--provenance` to the publish command when `jdogo-js` is public.

**Maven Central.** central.sonatype.com:
- **Namespace** `dev.jdogo`, verified by a DNS TXT record on `jdogo.dev` (keep the record).
- **User token:** Account → Generate User Token. Its username and password are the `CENTRAL_USERNAME` and `CENTRAL_PASSWORD` secrets of `jdogo-java`.
- **GPG key:** the ASCII-armoured private key is the `GPG_PRIVATE_KEY` secret and its passphrase `GPG_PASSPHRASE`. The public key must be on `keyserver.ubuntu.com`, where Central checks the signatures.

```bash
gh secret set CENTRAL_USERNAME -R jdogo-dev/jdogo-java
gh secret set CENTRAL_PASSWORD -R jdogo-dev/jdogo-java
gpg --armor --export-secret-keys KEY_ID | gh secret set GPG_PRIVATE_KEY -R jdogo-dev/jdogo-java
gh secret set GPG_PASSPHRASE -R jdogo-dev/jdogo-java
```

**Private repositories.** The SDK workflows fetch the private `jdogo-spec` submodule with the `SUBMODULES_TOKEN` secret (a fine-grained token with Contents: read on the `jdogo-dev` repositories).

## The release environment

Every publishing job (PyPI, npm, Maven Central, and this repository's GitHub release and container image) runs in a GitHub environment named `release`. GitHub creates it on the first run. To finish the setup in each repository's Settings → Environments → `release`:

1. **Required reviewers:** add yourself, so every tag waits for your approval before anything is published. Private repositories need GitHub Pro (or the repository public) for this.
2. **Secrets:** move `CENTRAL_USERNAME`, `CENTRAL_PASSWORD`, `GPG_PRIVATE_KEY` and `GPG_PASSPHRASE` (jdogo-java) from the repository secrets to the environment's secrets, so only the publishing job can read them. Make the Central token publish-only, and rotate it with the 3.0.0 release.
3. **Trusted publishers:** set the environment to `release` on the PyPI and npm trusted publishers.

The hub's release also scans the container image with Trivy (HIGH and CRITICAL vulnerabilities that have a fix stop it), the same gate as Jenkins.

