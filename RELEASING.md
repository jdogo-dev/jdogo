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

1. Every SDK carries the new version: `pyproject.toml` (jdogo-python), `package.json` (jdogo-js), every `pom.xml` (jdogo-java), and this repository's `pom.xml`.
2. Every repository pins the same `jdogo-spec` commit, and this repository pins the SDK commits that will be tagged (`sdk/java`, `sdk/python`, `sdk/typescript`). CI checks both.
3. Each SDK's `CHANGELOG.md` has the version with today's date.
4. `main` CI is green in all four repositories.

## 2. Tag the SDKs

Tag each SDK at its `main` commit. The workflow checks that the tag matches the package version, runs the tests and only then publishes.

```bash
gh release create vX.Y.Z -R jdogo-dev/jdogo-python --target main --title vX.Y.Z --generate-notes
gh release create vX.Y.Z -R jdogo-dev/jdogo-js --target main --title vX.Y.Z --generate-notes
gh release create vX.Y.Z -R jdogo-dev/jdogo-java --target main --title vX.Y.Z --generate-notes
```

Watch the runs under each repository's **Actions → Release**. Maven Central takes the longest: the job waits until Central reports the release published (up to an hour).

A release run can be re-run safely: a version that is already on the registry is skipped, not published again.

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

Then update `docs/site/release-notes.html` and the install page if anything about installing changed.

## One-time registry setup

Done once per registry; listed here so it can be checked or redone.

**PyPI.** pypi.org → the `jdogo` project → Settings → Publishing: a GitHub trusted publisher with owner `jdogo-dev`, repository `jdogo-python`, workflow `release.yml`, no environment.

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
