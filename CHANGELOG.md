# Changelog

All notable changes to the JDogo ecosystem are documented in this file.
This project adheres to [Semantic Versioning](https://semver.org/).

## [3.1.1] - 2026-12-25

- **The 3.1.1 SDKs:** all eleven `sdk/*` submodules point to their 3.1.1 releases, still on spec commit `471a217`. The only code change is in jdogo-js: compute accepts whole numbers past 2^53 as `BigInt`, the values its `decode` returns (3.1.0 rejected them with "Non-numeric value").
- The playground, its OpenAPI description, the Docker image (`ghcr.io/jdogo-dev/jdogo-studio:3.1.1`), the Kubernetes manifests and the README badges are 3.1.1.

## [3.1.0] - 2026-12-24

- **The 3.1.0 SDKs:** all eleven `sdk/*` submodules point to their 3.1.0 releases, and every repository pins spec commit `471a217` (218 shared compute cases; the format is still spec 2.3.2, with the same bytes). Every SDK now has compute (Go, Rust, C#, Dart, Swift, PHP and Ruby are new) with exact sums, group-by by exact totals and an exact independent check. Every SDK can also put the data itself in the compute prompt (the full-data view), not only the schema card. `@jdogo/mcp-proxy` 4.3.0 adds `report`, `doctor` and `--record`, and `lens` streams large files with a one-pass group-by and reads CSV like JSON.
- The playground, its OpenAPI description, the Docker image (`ghcr.io/jdogo-dev/jdogo-studio:3.1.0`) and the Kubernetes manifests are 3.1.0.
- **README:** version badges at 3.1.0, and the `@jdogo/mcp-proxy` badge at 4.3.0 (it still said 3.2.0).

## [3.0.2] - 2026-12-08

- **The 3.0.2 SDKs:** all eleven `sdk/*` submodules point to their v3.0.2 releases, and every repository pins spec commit `89e5317` (spec 2.4 proxy rules 3.7 to 3.12 and the session note 5.1; the format is still spec 2.3.2, with the same bytes). Java: Redis over TLS and the proxy rules; Python, TypeScript and Java: the new readable instruction wording; Go: 1.26 or later; Rust: serde_json 1.0.157. `@jdogo/mcp-proxy` 3.2.0 has the same proxy rules as Java.
- The playground, its OpenAPI description, the Docker image (`ghcr.io/jdogo-dev/jdogo-studio:3.0.2`) and the Kubernetes manifests are 3.0.2.
- **Kubernetes:** the Redis container runs without privilege escalation, with a read-only root file system, no capabilities, the RuntimeDefault seccomp profile and no service account token; the studio pod uses RuntimeDefault seccomp too.
- **README:** the MCP proxy demo shows measured figures (the filesystem server's orders files, 22,137 to 8,984 tokens, and proxy 3.1.0 on five official servers, 33.2% of all tool output) instead of an example; version badges at 3.0.2 and `@jdogo/mcp-proxy` 3.2.0.
- Dependabot waits 7 days before proposing a new version.

## [3.0.1] - 2026-12-06

- **Spec 2.3.2 and the 3.0.1 SDKs (local, unreleased):** every SDK and the spec are pinned to their `fix/3.0.1` commits: the expansion limit (spec 2.3.2 section 8) in all ten SDKs, public decode limits in Python, TypeScript and Java, the PHP fix for objects inside arrays, and the rest listed in each SDK's changelog.
- `scripts/fuzz_malformed.py` accepts Java's `DocLimitException` (an `IllegalArgumentException`) as the reader's normal limit error.

## [3.0.0] - 2026-12-05

- **3.0 SDKs:** `sdk/python`, `sdk/typescript` and `sdk/java` point to their v3.0.0 releases (PyPI `jdogo` 3.0.0, npm `jdogo` 3.0.0, Maven Central `dev.jdogo:*` 3.0.0): the five-call core (`encode`, `decode`, `optimize`, `ask`, `on_receipt` / `onReceipt`) and modules with a stability level. Go, Dart and Swift stay on 2.4.0. The fuzzers, scripts, examples, the install smoke test and the README use the 3.0 names; the fuzzers reach the codec internals (`jdogo._doc`, `dist/doc.js`) on purpose, to test bytes. The playground and benchmarks call `JDogoAI.analyze` (the 2.x `JDogoAI.optimize`) and `AskOptions`. The hub, the playground, its OpenAPI description, the Docker image (`ghcr.io/jdogo-dev/jdogo-studio:3.0.0`) and the Kubernetes manifests are 3.0.0. The December benchmark scripts (`benchmarks/2026-12/`) are left as run, on SDK 2.4.
- **Eleven SDKs:** `sdk/go`, `sdk/dart` and `sdk/swift` at 3.0.0, and new submodules `sdk/csharp`, `sdk/rust`, `sdk/php` and `sdk/ruby`. CI fuzzes all eleven against each other (1,500 values, 800 with time columns, 3,000 malformed inputs).
- **Release hardening:** the release job runs in the `release` environment (add required reviewers and move the secrets there: see RELEASING.md). The container image is scanned with Trivy before it is pushed, as Jenkins does. The Dockerfile takes the version as `ARG JDOGO_VERSION` (CI checks it equals the pom's version, and the release passes the tag's version) and no longer gives the runtime user ownership of `/app`: the jars are owned by root, so the server cannot replace them.
- **New logo**: the forward bolt, a closing brace whose point is a lightning bolt. Where the name is the logo, the mark stands in for its J ("[mark]Dogo"), as in the README hero; the website's `scripts/brand.py` draws every other logo file, the favicons and the social cards.

## [2.4.1] - 2026-12-04

- **Java 2.4.1** (Java only): the MCP proxy no longer drops text after a JSON value in a tool result (affected 2.1.0 to 2.4.0). `sdk/java` points to v2.4.1; the playground API, its OpenAPI description, the Docker image (with `jdogo-cli-2.4.1.jar`) and the Kubernetes manifests use 2.4.1. Python, TypeScript and the spec are unchanged.

## [2.4.0] - 2026-12-03

### Release
- **2.4.0 of all three SDKs** on PyPI, npm and Maven Central, implementing **spec 2.3.0**: identical compact bytes in Java, Python and TypeScript; prompt layout fixes (whole timestamps, hybrid rows for sparse columns, descriptive prefix notes, rows of long tables numbered by default); `ask()` additions (`is missing` / `is present`, text min/max, nested leaf names, null vs missing in the schema card); a context view for models. `spec` and the SDKs' own `spec/` pins point to spec 2.3.0 (2cf4729).
- **Evidence:** the December 2026 model benchmark (5 current models x 1,009 questions, a held-out set on 6 models): JDogo prompts match JSON and TOON with 12-40% fewer tokens; `ask()` 250/250 on counting against 222 when models count the rows.

### Tests
- The codec fuzzer byte-compares tables across the three SDKs and checks decode-then-re-encode by value; `scripts/bench_time_nulls.py` generates the timestamp and null datasets. CI checks the citations of `SPEC_2.3.md`.

## [2.3.0] - 2026-12-03

### Release
- **2.3.0 of all three SDKs** on PyPI, npm and Maven Central, published from GitHub Actions. New: opt-in time columns (spec 2.2, `+t` / `+t3`), UTC timestamps stored as differences, with the exact strings back on decode. 34% fewer tokens than 2.1 on the five measured datasets with timestamps; off by default. Python's `tokens`, `pandas` and `all` extras reach PyPI with this release.
- **Spec 2.2.0** (time columns) is released; `spec` and the SDKs' own `spec/` pins point to it, and `time_vectors.json` runs in all three SDKs.
- **This repository** pins `sdk/java`, `sdk/python` and `sdk/typescript` to the 2.3.0 release commits; the playground API, its OpenAPI description, the Docker image and the Kubernetes manifests use the 2.3.0 jars and coordinates.

### Playground API and website
- **Playground API hardening:**
  - The client address is the last `X-Forwarded-For` entry from a trusted proxy. `X-Real-IP` counts only with `JDOGO_TRUST_X_REAL_IP=true`.
  - Request bodies are capped at 1 MB (`JDOGO_MAX_BODY_BYTES`).
  - A bounded worker queue sheds overload with an immediate `503`.
  - Request and response timeouts default to 30 s and 120 s.
  - Rate-limit buckets are evicted oldest-first instead of all at once, and IPv6 clients share one bucket per `/64`.
  - `POST /api/csp-report` logs the website's CSP violation reports.
  - `notify-website.yml` asks jdogo-website to sync when evidence changes.
- **Website and playground split:** the website, docs and playground UI moved to the [jdogo-website](https://github.com/jdogo-dev/jdogo-website) repository (Astro Starlight, its own Jenkins pipeline). The Java playground is now API only at `https://api.jdogo.dev`, with CORS for `https://jdogo.dev`, a `default-src 'none'` policy and JSON 404s; its Jenkins job is `jdogo-playground`. Benchmark evidence lives in `benchmarks/evidence/`, README images in `docs/images/readme/`, and `scripts/api_smoke_test.py` replaces the site smoke tests.
- **Install page:** what to do about `error: externally-managed-environment` on Ubuntu and Debian (a virtual environment, or pipx).

## [2.2.0] - 2026-12-02

### Release
- **2.2.0 of all three SDKs** on PyPI, npm and Maven Central, published from GitHub Actions. New: `on_receipt` / `onReceipt` for logging and metrics; the Java starter built against Spring Boot 3.5.16 / Spring 6.2.19.
- **This repository** pins `sdk/java`, `sdk/python` and `sdk/typescript` to the 2.2.0 release commits; the site, docs, Docker image and Kubernetes manifests use the 2.2.0 jars and coordinates; the docs badge says v2.2.
- **Security:** the Docker image applies Alpine updates at build time (the Trivy gate failed on busybox and OpenSSL fixes newer than the base image); `jdogo-examples` uses Tomcat 10.1.62 and Log4j 2.25.6; every repository scans its full git history for secrets with gitleaks.

### Java on Maven Central (2026-12-01)
- **`dev.jdogo:*:2.1.0` is on Maven Central:** the nine modules, `jdogo-bom` and `jdogo-parent`, signed, from tag v2.1.0 of jdogo-java. The install page, release notes, the home page's install box and the READMEs say so.
- **jdogo-java release workflow:** setup-java v6 pointed maven-gpg-plugin at `GPG_PASSPHRASE` while the sign step set `MAVEN_GPG_PASSPHRASE`, so the first v2.1.0 run failed at signing with nothing uploaded. The workflow now sets `gpg-passphrase-env-var: MAVEN_GPG_PASSPHRASE`.

### Docs, site and monitoring (2026-12-01)
- **New docs pages:**
  - [Benchmarks and methodology](https://jdogo.dev/docs/benchmarks): cases, formats, tokenizers, models, statistics, run dates and how to check any number through the public API. It is generated from `evidence.json` by `scripts/build_benchmarks_docs.py`, and CI fails when it drifts.
  - [Logging and monitoring](https://jdogo.dev/docs/monitoring): what to watch in receipts and `ask()` results; Prometheus, OpenTelemetry and Micrometer examples; the server health check.
  - [Transforming data](https://jdogo.dev/docs/transform): JSON files, shell pipelines, typed Java objects, DataFrames, streams, HTTP.
  - [Production checklist](https://jdogo.dev/docs/production).
- **`on_receipt` / `onReceipt` in all three SDKs** (pinned here; ships in 2.2.0): a listener receives every `optimize()` receipt, for logging and metrics.
- **`/llms.txt` and `/llms-full.txt`**, built from the docs, so coding assistants can read them.
- **Phones:**
  - the playground's top bar and the format guide's stepper overflowed a 375 px screen;
  - the home page's SDK matrix was 1 px too wide;
  - `qa_site.py mobile` now checks every page at 375 px in CI.
- **Install page:** tabs for pip, uv and Poetry, and for npm, pnpm, Yarn and Bun.
- **Navigation:** a version badge in the docs and on the home page links to the release notes; the home page links the monitoring, methodology and production pages; the sidebar no longer says "Schemas and Arrow".

### Releases publish from GitHub Actions (2026-12-01)
- **A `vX.Y.Z` tag publishes each SDK.** `release.yml` in jdogo-python (PyPI Trusted Publishing), jdogo-js (npm trusted publishing) and jdogo-java (Maven Central with a Central Portal token and GPG key in repository secrets) checks the tag against the package version, runs the tests and publishes. No PyPI or npm token is stored anywhere.
- **One-command releases:** `python3 scripts/release.py X.Y.Z python js java` checks that `main` carries the version, CI passed, the tag and registry version are new and the Java secrets are set; with `--go` it tags, waits for each release run and confirms the registry serves the version. `RELEASING.md` gives the steps and the one-time PyPI, npm and Maven Central setup. Re-running a release skips a version already on the registry.
- **README images from the evidence:** `scripts/build_readme_images.py` draws the hero and the token, round-trip and `ask()` charts from `evidence.json` into `/assets/readme/`, served by jdogo.dev so the PyPI and npm pages can show them; CI fails when they are out of date.
- **READMEs:** why JDogo with the measured results, benchmarks against JSON, YAML, XML and TOON, install from PyPI and npm, and no mention of the removed Spring AI module or of CLI jars on jdogo-java releases (the jar is on Maven Central and on this repository's releases).
- **Install docs match the registries:** Python 2.1.0 is on PyPI and the TypeScript package on npm; the install page, the landing page's install box (which copied `pip install ./sdk/python`) and the release notes say so, and say that the Java modules are not on Maven Central yet. The release notes no longer mention the removed Arrow bridge.
- **Jenkins no longer publishes.** The `PUBLISH` parameter and the publish stages are removed from the SDK Jenkinsfiles; the Jenkins credentials `maven-central-token`, `gpg-signing-key`, `gpg-passphrase`, `pypi-api-token` and `npm-publish-token` are no longer used.

### Benchmark results measured again (2026-11-30)
- **Token counts are measured again.** `jdogo-ai` declares jtokkit optional, so `jdogo-benchmarks` and `jdogo-examples` had fallen back to estimates; both now depend on jtokkit 1.1.0.
- **The round-trip check compares values.** It used to count rows only. TOON had been reported as failing on the financial dataset because the adapter's JSON reader could not bind `Instant`; it now registers `JavaTimeModule`, and all 12 pairs decode back to the input.
- **No fixed claims in `benchmark-summary.md`.** The summary is computed from the run. `context-results.csv`, which was written from constants rather than measured, is removed. Tests write results only under `target/`.

### Java SDK consolidation and Maven Central readiness (2026-11-30)
- **Consolidated 22 fragmented modules into 9 clean Maven artifacts and a BOM (`dev.jdogo:jdogo-bom`)**:
  - `dev.jdogo:jdogo-core`: single core artifact containing the API, schema engine, 2.x document codec, JSON and typed codecs, and object mapper.
  - `dev.jdogo:jdogo-ai`: merges the token optimizer, tokenizer, and prompt/tool compactors.
  - `dev.jdogo:jdogo-context`: merges context-core and in-memory context store.
  - `dev.jdogo:jdogo-context-redis`, `dev.jdogo:jdogo-mcp`, `dev.jdogo:jdogo-spring-boot-starter`, `dev.jdogo:jdogo-jackson`, `dev.jdogo:jdogo-kotlin`, `dev.jdogo:jdogo-cli`.
- **Removed dead and misleading modules**: eliminated `jdogo-toon-adapter` (comparison benchmark now uses official `dev.toonformat:jtoon:2.0.9`), `jdogo-legacy` (pre-JDogo classes), and `jdogo-arrow`. Internal modules (`jdogo-schema-jdbc`, `jdogo-context-store-sqlite`, `jdogo-observability`) marked with `<maven.deploy.skip>true</maven.deploy.skip>`.
- **Standardized groupId and Kotlin compatibility**: standard `dev.jdogo` groupId across all artifacts; `jdogo-kotlin` configured with Kotlin 2.0 language/API compatibility, Java 17 release target, and strict explicit API mode.

### Demos from installed packages (2026-11-29)
- **Examples load installed packages first (`import jdogo`, `require("jdogo")`)**, falling back to the repository SDK only when the package is not installed, and print the package source used.
- **CI job `demos-from-packages`** downloads `release-artifacts`, installs the built wheel into a fresh venv and the npm tarball into a fresh `node_modules`, runs `ai-context` and `context-sync`, and requires every agent (Python and TypeScript separately) to report the installed package. The first version passed when either agent did. Each demo prints the version and path of the SDK it loaded, so an old installed version is never mistaken for the checkout.

### Production readiness (2026-11-29)
- **Container image in the release.** The release workflow builds `ghcr.io/<owner>/jdogo-studio:<version>`, checks that it serves the site and `/api/health`, and on tag pushes publishes it with a build-provenance attestation; its digest is listed in the release assets and `SHA256SUMS`. The Kubernetes deployment uses that image (it referred to `jdogo/studio:2.1.0`, which nothing built).
- **Pinned base images.** The Dockerfile, compose file and Redis StatefulSet pin `eclipse-temurin`, `nginx` and `redis` by digest; `.github/dependabot.yml` proposes updates to those digests, the pinned GitHub Actions, Maven and npm weekly.
- **HTTPS.** `docker-compose.tls.yml` and `docker/nginx/nginx-tls.conf` serve the site on 443 with HTTP/2 and HSTS, redirect HTTP to HTTPS and keep `/api/health` on port 80; checked with `nginx -t` and end to end with a test certificate. Documented on the deployment page, with Let's Encrypt and Kubernetes notes.
- **Release notes** cover the RC1 work (MCP proxy, receipts, grounded compute, spec 2.1, verifiable releases, demos). The internal 2.1.0-RC1 changelog entry no longer claims "competitive dominance" and points to the current measurements.

### MCP optimisation proxy (2026-11-29)
- **Transparent MCP tool result proxy (`jdogo mcp proxy -- <cmd...>`)**. Intercepts stdio JSON-RPC messages between an MCP client and any third-party MCP server.
  - Relays requests and server notifications untouched byte for byte.
  - Rewrites model-facing text blocks in `tools/call` results into JDogo only when JDogo tokens plus instruction tokens (`instructionFor`) cost fewer tokens than the original JSON, verified lossless by decode before sending.
  - Leaves `structuredContent`, error responses, `isError: true` results, excluded tools (`--exclude`), and small texts (`--min-chars`, default 400) untouched byte for byte.
  - Adds per-block token accounting under `_meta.jdogo` (`jsonTokens`, `jdogoTokens`, `instructionTokens`, `savedTokens`, `tokenizer`).
  - Measures savings with `--dry-run` and prints summary tables with `--report`: on test runs (`scripts/measure_mcp_proxy.py`), the rewritten blocks took 46.5% fewer tokens on decoding tables (2,098 JSON tokens down to 1,123 JDogo+instruction tokens) and 38.5% fewer across generic tool call arrays (3,381 down to 2,079).
  - **Reviewed and corrected:** the first version changed long decimals (`1.2345678901234567891` reached the model as `1.2345678901234567`) because JSON was read as doubles before the lossless check; decimals are now read exactly and the decoded JDogo is compared value by value with the original. The relay used `readLine()`, so a bare `\r` (legal JSON whitespace) split one message into two, CRLF became LF and invalid UTF-8 was replaced; it now splits on `\n` bytes only and forwards untouched messages as the original bytes. A server request reusing a pending id no longer makes the proxy skip the real response, and a block that already has `_meta.jdogo` is left alone. Eight new tests cover these, including a byte-for-byte process test.

### Optimisation receipts, supply chain and demos (2026-11-29)
- **Optimisation receipts (`optimize()` in all three SDKs, the playground's "Why this format").** The first version could return text with columns missing: it compared against a hand-written TOON encoder that kept only the first row's keys, and Java's `strictLossless` was never checked. It also chose JDogo when the 41-token instruction cost more than JDogo saved, and sent small payloads to JSON by a rule it never measured. Now:
  - JDogo is charged its text plus the instruction for the features it uses (`instructionFor`), and is chosen only when that total is smaller than JSON. `savedTokens` is the saving after the instruction.
  - A format is offered only if it decodes back to the data. TOON is no longer a default candidate (Java can still compare it on request, and drops it when it loses data).
  - Reasons and receipt fields are identical in Java, Python and TypeScript; 13 shared vectors (`scripts/build_optimizer_vectors.py`) check them, with exact o200k counts in Java and Python.
  - TypeScript's `estimateTokens` now stays within about 15% of o200k on JSON and JDogo (it was off by up to 3x on JDogo text), and `optimize()` accepts a real tokenizer. Python picks o200k for GPT-4.1 and later.
  - The playground panel describes the text it shows, with the tokenizer you picked, in the site's colours; the extra optimizer run that made Encode about 60% slower is gone.
- **Supply chain.** Three pinned action SHAs did not exist (setup-node, attest-build-provenance, action-gh-release) and would have stopped CI and the release; `scripts/check_action_pins.py` now checks every pin against its tag in CI. The install test builds the wheel, npm tarball and CLI jar once and installs only those files in clean `python`, `node` and `temurin` containers (it failed in both Node and Java containers before). `npm ci` works again (the lockfile was out of date and CI hid it with `|| npm install`). The Python SBOM lists what the wheel installs, not the build runner. A manual release run takes the version as input and keeps the files as an artifact instead of failing.
- **Demos.** `data-exchange` is now a real Spring Boot `@RestController` with the starter doing content negotiation both ways (it was a plain JDK HTTP server). `ai-context` prints measured numbers only and no longer compares against the lossy TOON. `context-sync` is two-way, rejects a tampered delta, and takes the HMAC key from the environment instead of sending it with the messages.

### Reader audit (2026-11-28)
- **Malformed input could come back as data.** When text was not a valid document, the default readers (Python `loads`, TypeScript `parse`, the Java mapper, both middlewares and the Spring converter) fell back to the 1.x reader, which turned `@a,b\n1` into `{a: 1, b: null}` and `{"a":1,}` into garbage. They now fall back only when the text carries a 1.x marker, and raise the normal parse error otherwise.
- A leading byte-order mark is ignored everywhere (it gave silent garbage); whitespace-only text reads as null; keyed-map keys ignore spaces before them; the Java mapper reads `@empty[]` as an empty list, as Python does; Python exports `verify_result` at the top level.
- New shared `read_vectors.json` (12 cases) and spec section 10 (Reading), run in all three languages. README, API reference and the languages page now cover context sync, grounded compute and the provider helpers.

### Spec 2.1 and two cross-language fixes (2026-11-28)
- **Formatted JSON was misread by every decoder.** `{"a": "x"}` decoded to `' "x"'`, `[ 1, 2 ]` to strings, and indented JSON failed, breaking "any JSON is valid JDogo". Whitespace between values, around cells and header names, and line breaks inside brackets are now ignored in all three SDKs; strings, keys and affixes with leading or trailing spaces are always quoted, so nothing is lost. Six of the 203 encode vectors changed (only strings with edge spaces). The codec fuzzer now also decodes every value as indented and spaced JSON.
- **Numbers**: Java wrote NaN and Infinity as `NaN`/`Infinity` (read back as strings elsewhere) or as the string `"null"`; all three SDKs and prompt layouts now write `null`, as `JSON.stringify` and pandas do. Java rejects out-of-range numbers (`1e999`) like Python and TypeScript.
- **spec/SPEC_2.1.md rewritten** to match the code (several rules described behaviour no implementation had, such as sorted snapshot entries). Every rule cites a shared vector tagged with its number or a named test, and `scripts/check_spec_refs.py` verifies both. New shared vectors: `value_vectors.json` (standalone values, whitespace) and `number_vectors.json`, run in all three languages.

### Grounded compute (2026-11-28)
- `ask()` returns the expression, `matched_rows`, up to 1,000 `row_refs` (the ID column, or else row positions) and a `check`.
- **The check is independent**: a second, simpler evaluator that shares only the parser recomputes the answer with plain loops. It reports `passed`, `mismatch`, or `not checked` for queries it does not handle (nested fields, lists, group-by, mixed types), and compares with a relative tolerance. The first version reused the main filter, called group-by results "passed" without checking them, and misreported ratios of sums.
- **Row references are opt-in for direct calls** (`with_refs=True`, `{ withRefs: true }`, `runCompute(expr, data, true)`), so plain compute keeps its speed; the first version made a plain `count` over 1M rows 9 to 15 times slower.
- `percent(sum(x) where …)` without a denominator is now an error that shows the two-argument form; before, it silently divided a sum by the row count.
- Shared vectors for the reference cap, duplicate IDs, references off by default, and the check's statuses in all three languages.

### Pre-release review (2026-11-27, fourth round)
- **Java speaks the same documents as Python and TypeScript.** `JDogoMapper` wrote records and beans in the 1.x pipe form and could not bind 2.x text into them; other SDKs read `"007"` back as `7`, and some 2.x input bound to rows of zeros and nulls without an error. New `DocBinder` converts objects to and from the document tree; the mapper writes 2.x and still reads 1.x.
- **Spring Boot starter is real**: a Boot 3 auto-configuration with `jdogo.*` properties and a converter placed after Jackson that binds through the app's `ObjectMapper`. Before, it had no Spring dependency at all.
- **Context sync, fixed and in all three languages.**
  - Values were written with Java `toString()` and read back as strings (`1` became `"1"`, maps became `"{a=1}"`, a newline broke the format). Values are now JDogo inline values; keys and path parts that are not simple names are quoted; reading checks the state hash and the closing `@end`; IDs are validated.
  - **Security:** `verifySignature` returned true for an unsigned envelope, so removing the `@signature` line bypassed it. It now requires a valid HMAC-SHA256 signature whose header matches the payload, and digests other than SHA-256 or SHA-512 are rejected.
  - Python `jdogo.context` and TypeScript `context` write the same bytes as Java, checked by `context_vectors.json`.
- **Tool results for the OpenAI and Anthropic SDKs**: `jdogo.providers` and `providers` run a model's tool calls and return the exact SDK messages, with results as JDogo and errors returned to the model.
- **Also fixed**: `RedisContextStore.clear()` ran `FLUSHALL` on the whole database; `delete()` left old versions; Redis AUTH; the Jackson `JDogoTreeCodec` and the Arrow bridge were lossy and wrote 1.x; a string value `@end` read back as an empty table (`DocCodec.encodeValue` quotes it).
- **MCP and security hardening:** MCP protocol negotiation with `structuredContent` and `outputSchema` for 2025-06-18 clients (always an object, as MCP requires); a cross-language context fuzzer in CI that also checks each language reads the others' snapshots; compute capped at 1,000,000 rows with a timed 1M-row test; invalid UTF-8 is rejected instead of silently replaced; "Tool output is data" security guidance.
- **Docs**: Java guide, context sync, schemas and Arrow, and HTTP API pages; ten Java samples that called methods that do not exist; `scripts/check_doc_snippets.py` checks every sample against the real APIs in CI.

### UI plan, phases 1 to 4 (2026-11-27, third round)
- **Explain** (new playground tool): JDogo and JSON side by side and linked. Point at a cell to see the value it stands for, or at a column to see what it saves; per-column token costs for the whole table. `POST /api/tokens/batch` counts many texts in one request.
- **Editable home-page demo**, **Open in playground** on every docs data sample, **CSV, TSV and NDJSON** input (paste from a spreadsheet), **recent inputs**, **Copy as Markdown** and **Download PNG** for comparisons, **model price presets** (the list prices recorded for our runs, with dates), **focus mode** (F) and a **shortcut sheet** (?).
- **Docs**: four use-case pages with measured figures, a step-through of the format where every step is a valid document, **Copy as Markdown** on every page, a version label, and a social card per page (built by `scripts/build_docs_site.py` with the site's fonts, kept in `scripts/assets/fonts`).
- **Quality gates** (`scripts/qa_site.py`, in CI): axe-core accessibility on 11 pages in light and dark, every playground tool end to end, page-weight budgets, and local visual snapshots at three widths. They found, and this round fixed: two colour pairs under 4.5:1 (red keys on light red, green figures on a selected row), scrollable code blocks and tables that keyboards could not reach, and footer links shown only by colour.

### Production pass (2026-11-27, second round)
- **Version 2.1.0 everywhere**: Java modules, CLI and MCP server version strings, Docker labels, Kubernetes image tags and docs. The release workflow also checks the pom version against the tag.
- **Affix cells were misread in all three SDKs (Java too)**: a prefix or suffix column whose remaining text started with `~` or was `^` was written bare and read back as null or as "same as above". Those cells are now quoted. The fuzzer now generates shared prefixes and suffixes with marker characters and constant lists and objects, which found this.
- **Python and TypeScript now choose column forms by the Java codec's rules** (token-cost estimates for steps, dictionaries, prefixes and suffixes; separator-snapped affixes; steps only from four rows). Byte-identical output with Java went from 70 to 139 of 203 vectors in Python and from 68 to 137 of 151 in TypeScript; no payload is more than 5% larger than Java's.
- **Prompt and tool helpers send 2.x**: `wrap_tool_output`, `compress_context`, the LangChain compressor and output parser, `wrap_tool_function` and their TypeScript versions default to the prompt layout measured in live runs; `compact` is the 2.x document and `v1` keeps the old pipe format. The TypeScript `doc` mode no longer prefixes 2.x data with the pipe-format instruction.
- **YAML is measured**: the comparison writes and reads YAML with jackson-dataformat-yaml 2.16.1 (YAML round-trips 198 of 200 cases; `"1e5"` and `"0x1A4F"` come back as numbers).
- **MCP server**: four new tools (`jdogo_compute`, `jdogo_schema_card`, `jdogo_prompt`, `jdogo_decode`); `jdogo_compress` described correctly.
- **Deployment tested**: `docker compose` builds and serves the site through nginx (headers sent once, gzip on, spoofed client addresses ignored). Redis is no longer published on the host, the HTTP port is configurable (`JDOGO_HTTP_PORT`), a `.dockerignore` keeps the build context to the two jars. Kubernetes: health probes pointed at a path that did not exist (`/api/schema`), JVM options were ignored (`JAVA_OPTS` instead of `JVM_OPTS`), and a read-only root had no writable `/tmp`; all fixed.
- **Docs and analysis**: MCP server page, languages and compatibility page, TOON's own benchmark reproduced (`scripts/toon_upstream_benchmark.py`), large-table accuracy analysis, the `top 1` grammar decision and a UI enhancement plan (`docs/plans/UI_ENHANCEMENT_PLAN.md`).
- **Repository root cleaned**: 34 historical reports moved to `docs/archive/reports/`, with a note that their numbers are superseded by the benchmarks page.

### Added: website, documentation and a new playground
- **The playground server now hosts the whole website**: home page (`/`), documentation (`/docs/`, 14 pages), benchmarks (`/benchmarks`) and the playground (`/playground`). Paths without an extension serve the matching page, unknown pages get the 404 page; static files are sent with `Cache-Control: no-cache` and are not rate limited (only `/api/` is).
- **Playground** rebuilt as a workbench: one input (JSON or JDogo, paste, open or drop a file, 65 samples) and eleven tools: Compare (ten formats, either tokenizer), Encode (compact, readable, typed, token view, copy, download), Decode, Ask (try a model reply against `ask()` routing, or replay recorded model runs), Query, Prompt, Diff, Cost, Grammar, Columns and Tests. Ctrl+Enter runs the current tool.
- `POST /api/encode`: the exact text the SDKs write for a mode, with token counts and sizes next to minified JSON's.
- **Playground controls and feedback**: syntax highlighting and line numbers in the editor, a resizable divider, JSON next to the chosen format in Compare, share links (`#tool&s=sample` or the data itself as JDogo), a first-visit guide, and loading states: a progress bar, the previous result dimmed, an elapsed-time counter on the run button, cancellation of superseded requests, and an automatic retry after 429 or 503.
- **Docs search** (Ctrl+K or `/`) over every section, highlighted JDogo and JSON samples, a 404 page, social preview images, and two new pages: JDogo vs TOON, and release notes.
- **No third-party requests**: the two fonts are served from the site (SIL Open Font License), and the content-security policy allows only the site itself. The home page reads a 3 KB `studio/summary.json` instead of the 555 KB evidence file.
- Light-mode muted text now meets 4.5:1 contrast everywhere; the playground's tabs name their panels, and the editor can be left with Esc then Tab.
- **Docs** are written in `docs/site/*.html` and built into the server by `scripts/build_docs_site.py` (`--check` fails when a page is out of date).
- `scripts/studio_smoke_test.py` now checks every page, the figures against `evidence.json`, the playground's first comparison and 375px rendering (39 checks).
- Java's `DocCodec` encoders refuse values nested deeper than 64 levels, like Python and TypeScript.
- Playground deployment: nginx reverse proxy in `docker-compose.yml` (rate limit, gzip, security headers), request logging and a per-client API rate limit in the server, and a Content-Security-Policy on pages.

### Fixed
- **Python and TypeScript wrote a prefix containing `$` without quotes**, so `$US-PAY-alpha` decoded as `alphaUS-PAY-` with no error. Prefixes and suffixes with `+ $ ^` are now quoted, as Java and the spec do. Regression tests in both SDKs.
- **Python and TypeScript encoders closed most of the size gap with Java**: they now hoist shared suffixes (`email$@company.internal`) and constant lists and objects (`actions=[s3:Get,s3:Put]`). On the 203 shared vectors their output was up to 2.9 times Java's on six payloads; now none is more than 5% larger, and in total Python writes 10.1% and TypeScript 7.6% fewer bytes than Java. Decoders give each row its own copy of a constant list or object.
- **The playground's per-client rate limit could be bypassed**: it trusted `X-Forwarded-For` from anyone, and kept every address it ever saw. Forwarding headers now count only from trusted proxies (`JDOGO_TRUSTED_PROXIES`), idle clients are dropped, and 429 responses carry `Retry-After`. `docker-compose.yml` trusts the nginx container; nginx no longer sends duplicate security headers or overrides the app's caching.
- **Java's depth check ran two or three times per encode.** It now runs once per call, which took about 15% off encoding a 20,000-row table; the engine's own `maxDepth` now applies when it is above 64.
- `scripts/load_test_compare.py` counts 429 as rate limited, not as an error.
- **The `jdogo compact` command (Python and Node) wrote the 1.x format** after `dumps` / `stringify` moved to 2.x. It now writes the 2.x document by default, with `-m readable|typed|v1` and `-r`; `decode` and `stats` read and measure 2.x.
- **The HTTP middleware (FastAPI, Flask, Express, Next.js helpers) sent and expected 1.x bodies.** `format_jdogo_body` / `formatJDogoBody` now write the 2.x document (`mode="v1"` keeps 1.x for old clients), and request bodies are read as 2.x with a 1.x fallback.
- **Grammars were wrong for anything but flat tables.** The playground split the header on commas, so nested columns, constants and dictionaries gave the wrong number of cells; it now builds from the plain table form and returns the generic grammar (`kind: "generic"`) when a column-exact one is impossible. The Python and Node `jdogo gbnf` commands wrote `|`-separated (1.x) rows, and the Node one a literal `" | "`; both now describe 2.x rows.

### Changed (wire format of the convenience API)
- **Python `dumps` / `loads` and TypeScript `stringify` / `parse` now use the document format**, the same text as `doc_encode` / `docEncode` and Java's `DocCodec.encode`. Before, they wrote the older 1.x pipe-delimited format, a different format from Java's compact mode that round-tripped only 155 of the 203 conformance vectors. Now all 203 round-trip in Python, and every JS-exact vector in TypeScript. Python and TypeScript SDK versions are now 2.1.0.
- **Reading old text still works.** `loads` / `parse` read typed text, then document text, and fall back to the 1.x reader when the text is not a valid document. Of the 203 vectors written in the 1.x format, 202 load exactly as before; the one exception (`pg_e_backslash_hell`, control characters) was already lossy in 1.x.
- **Writing 1.x text** is still possible with `dumps(obj, mode="v1")` / `stringify(obj, "v1")`, and reading it explicitly with `loads(s, format="v1")` / `parse(s, "v1")`. `format="doc"` refuses anything but the document format. Unknown modes now raise instead of silently using compact.
- **Migration:** a consumer that parses the text itself (splitting rows on `|`) must switch to an SDK decoder or ask for `mode="v1"`. Whole floats such as `88.0` now come back as `88`, as in JSON; this matches Java and the spec (section 1).
- `dumps` / `stringify` refuse values nested deeper than 64 levels. The document encoder used to write such values, and every decoder then rejected them.
- The prompt helpers (`optimize_prompt`, `calculate_savings` and their TypeScript versions) are unchanged: they still send the 1.x table text the live accuracy runs measured.

### Added
- `CostEstimator` (jdogo-optimizer) and the `jdogo cost` CLI command: monthly bill for a dataset as JSON vs JDogo AUTO, with prompt-cache pricing and the model's tokenizer.
- Hybrid row decoding (`@:`) in the Python and TypeScript SDKs.
- `conformance_wire_vectors.json`: payloads written by the Java encoder (hybrid rows, prefix/suffix and constant columns, nested headers, nulls) that every SDK must decode to the same data; the Java test fails if the encoder output drifts.

- Python (`jdogo.encode_legible_keys`, `format_prompt`, `instruction_for`) and TypeScript (`encodeLegibleKeys`, `formatPrompt`, `instructionFor`) ports of the AUTO table encoder. Previously the SDKs could only write the older compact form (ID deltas, `^` repeats), which is not what the benchmarks measured.
- `conformance_encode_vectors.json` (245 cases: the 200 playground shapes and the live datasets with questions), written by the Java tests. Python matches Java byte for byte on all of them; TypeScript on 175, and by value on the 70 that hold values `JSON.parse` cannot keep apart (`5.0` vs `5`, integer-like keys).
- `DocCodec.encodeLegibleKeysDense`: wide sparse rows as one CSV table (empty cell = absent) instead of `@:` hybrid rows, for experiments only. Live runs rejected it: DeepSeek V4.1 Flash 15/26 vs 25/26 for hybrid rows (p = 0.002), Mistral Large 4 73% vs 100%. Plain CSV on sparse data scored 18/26 (p = 0.02). See `LIVE_CRITICAL_NESTED_SPARSE.md`.
- `OptimizationOptions.plainCsv(true)`: when the chosen table uses no JDogo feature it is sent as plain CSV with no `@` and no instruction (ledger: 27 fewer tokens per prompt). Off by default until live runs confirm accuracy. `JDogoAI.decodePayload` reads either form.
- Live benchmark items gain `JDOGO_DENSE`, `CSV` and `MARKDOWN` prompts (CSV and Markdown only for flat data), so runs can answer "why not just CSV?". Existing prompts are unchanged.
- `scripts/live_benchmark_openrouter.py`: `--budget-usd` (refuses to start above the estimate, stops before passing it), `--dry-run` cost estimate, `--resume` from the JSONL log, `--datasets` / `--max-cases-per-dataset`, datasets interleaved by default, and an immediate stop on HTTP 402/403 (credit or key limit) instead of thousands of failing calls.

- Benchmark items v3 (`LiveTestItemGeneratorV3`, `scripts/live_test_items_v3.json`): flat datasets with random, uneven values and only questions that need reading the table (lookups, small distinct counts). The v2 flat questions were guessable ("20" answered a third of `users`). A test caps any single answer at 20% of a dataset.

### Changed
- AUTO prompts label JDogo row tables with their row count, "Data (60 rows):" (`OptimizationResult.layoutCounted`, Python `layout_counted`, TypeScript `layoutCounted`). Gemini 2.5 Flash answered counting questions exactly 29/66 times instead of 20/66 (p = 0.004), ahead of JSON (23) and TOON (22). No regression on DeepSeek or GPT-4o-mini. `CostEstimator` counts the label.
- AUTO instruction for nested tables lists each row's cells in order ("Each row's cells, in order: order_id, status, customer_id, …; items is a list in [ ] …") instead of the generic `col{a,b}` line. DeepSeek V4.1 Flash wrote 16% fewer output tokens (p = 0.002) at the same input size. See `LIVE_FIX_ROUND.md`.
- AUTO instruction names each prefix or suffix column ("Header 'email$@corp.example' is column email: add '@corp.example' after each value."): −32% output on `users3` (p = 0.001). Constant columns keep the generic line: naming them did not help (+11% output, p = 0.19).
- Same instruction changes in the Python and TypeScript `instruction_for` / `instructionFor`, still byte-identical to Java.
- `plainCsv` stays off by default: same accuracy, but without the instruction DeepSeek wrote 41% more output.

### Fixed
- Python and TypeScript decoders stopped a bare value at `:`, so timestamps, URLs and `key: value` text in a cell failed to decode (12 of the 203 Java AUTO payloads). They now stop where Java does.
- Python decoder: an empty cell before `;` or `]` inside a list item returned an internal placeholder, and an unwrapped nested object consumed one separator too many, shifting later fields.
- Live benchmark: `JDOGO_AUTO` was recorded as a copy of `JDOGO_LEGIBLE_KEYS` whenever both ran in one call, even when the two prompts differed (small tables).
- Python and TypeScript SDKs did not decode suffix columns (`col$S`), chained affixes, or `~` (null) inside an affix column, so they returned wrong values for AUTO payloads.
- AUTO on small tables attached an instruction describing prefix, suffix and null markers even when the payload used none of them (up to 22 tokens per prompt); it now names only the features present.

## [2.1.0-RC1] - 2026-11-21

### Summary
Internal developer preview (never tagged or published): head-to-head benchmarks against TOON 2.0.9, an adaptive token optimizer with an accuracy-first policy (`ACCURACY_FIRST`), a paired non-inferiority framework (Newcombe Method 10), and first live runs against Google, Anthropic and OpenAI models.

> The figures below were measured on the benchmark suite as it stood on 2026-11-21. The current measurements, on 60 production payloads and TOON's own published dataset, are in the README and on the website's Benchmarks page, and replace these.

### Added
- **Official TOON 2.0.9 Head-to-Head Benchmarks**:
  - Integrated `dev.toonformat:jtoon:2.0.9` as an official first-class comparison baseline and format adapter in `jdogo-toon-adapter`.
  - Verified **33.4% overall token reduction vs TOON** across the 800-row benchmark suite (**-40.8%** on enterprise tables, **-20.0%** on short-string tables).
  - Comprehensive ablation testing across indentation (0, 1, 2) and delimiters (comma, tab, pipe), establishing JDogo's fundamental structural syntax efficiency (2 tokens/row savings from newline-delimited syntax + 3 tokens from header compactness).

- **200-Case Comprehensive Lossless Fidelity Audit**:
  - Expanded test suite from 100 to **200 edge cases** across 8 categories: Tabular (25), Nested (25), Irregular (25), Edge values (25), Global & Multi-Lingual (35), AI Agents & Reasoning (25), Enterprise & Scale (25), and Extreme Delimiters (15).
  - Maintained **100% (200/200) lossless roundtrip fidelity** for dynamic JDogo and JDogo Optimized, compared to 192/200 for TOON and 197/200 for Apache Avro.
  - Automated JSON results export to `target/benchmarks/results.json` via `ComparisonResultsExportTest`.

- **Adaptive AI Token Optimizer (`JDogoAI`) & Comprehension Safety Invariants**:
  - Created `AccuracyRiskEstimator` with heuristic risk scoring based on model capabilities, context density, and dictionary indirection hazards.
  - Implemented `OptimizationPolicy.ACCURACY_FIRST` as default: strictly enforces pure tabular `JDogo Standard` (or `JSON`) on tables with $\ge 20$ rows and for all unvalidated models, resolving off-by-one dictionary indexing misalignments while preserving 35–45% token savings over JSON and beating TOON.
  - Unit-tested byte-for-byte character parity between AUTO and canonical Standard prompts via `testAutoSelectsStandardAndProducesByteIdenticalPromptForEnterpriseData`.

- **Rigorous Paired Non-Inferiority Verification (Newcombe Method 10)**:
  - Deployed `PermanentNonInferiorityBenchmark.java` and `StatisticalNonInferiorityBenchmarkTest.java` evaluating matched task outcomes $(n_{11}, n_{10}, n_{01}, n_{00})$ using Newcombe Method 10 paired score intervals with continuity correction.
  - Derived exact two-sided 95% CI sample size gates under zero regressions ($n_{01}=0$):
    - Standard Margin ($\Delta = 0.05$): **$N \ge 73$** (at $N=72$, lower bound is $-5.065\%$; at $N=73$, lower bound is $-4.999\%$).
    - Strict Margin ($\Delta = 0.02$): **$N \ge 189$** (at $N=183$, lower bound is $-2.056\%$; at $N=189$, lower bound is $-1.992\%$).
  - Boundary unit tests added and verified in `StatisticalNonInferiorityBenchmarkTest`.

- **Commercial Multi-Model Evaluation & Append-Only Failure Ledger**:
  - Live 100-row enterprise benchmark across Google Gemini 2.5 Flash, Anthropic Claude Haiku 5.5, and OpenAI GPT-4o-mini.
  - `JDOGO_STANDARD` passed **100% of tasks (6/6)** with lowest input tokens, lowest latency, and lowest billed cost per correct answer across all three platforms.
  - Established append-only diagnostic failure ledger (`FAIL-001` through `FAIL-005`) documenting model, payload, actual vs expected output, latency, and spend.
  - Reconciled undefined cost per correct answer to `N/A (0 correct answers)` with actual dollar spend reported.

---

## [2.0.0] - 2026-11-19

### Summary
Major architectural rewrite, performance revolution, and multi-language expansion of the JDogo serialization engine into an enterprise-grade context exchange platform for autonomous AI agents, LLM context windows, and distributed microservices.

### Added
- **Core Engine & Serialization Performance**:
  - Direct-to-wire streaming serialization achieving **280+ MB/s single-threaded JVM throughput** (1.7× faster than Jackson JSON, 5.2× faster than TOON).
  - Hoisting of nested object trees into dotted columnar headers (`customer.address.city`).
  - Columnar run-length compression (`^`) for repeated cell values.
  - Monotonic integer delta encoding (`+`) and dictionary substitution (`@col@val1;val2`).
  - Cached Java 17 `MethodHandle` introspection for records and JavaBeans POJOs.
  - Streaming `BoundedReader` with configurable byte limits (`maxPayloadBytes`), hard recursion limit (`maxDepth`), and class allowlists.
  - GraalVM Native Image Reachability Metadata (`reflect-config.json`, `native-image.properties`).

- **Real BPE Tokenization & 100-Case Fidelity Audit**:
  - Replaced rough regex estimates with real byte-pair encoding (BPE) via JTokkit (`cl100k_base` and `o200k_base`).
  - **100 / 100 (100.0%) Lossless Round-Trip Fidelity** verified by automated test suite (`Comparison100CasesTest`) across diverse real-world schemas, primitive types, nulls, and nested arrays.

- **Local LLM Tool Calling & Grammar Engine**:
  - `JDogoGbnfGenerator`: Automatically compiles Java 17 records into formal GBNF grammar rules for `llama.cpp`, Ollama, and vLLM.
  - Constrained decoding forces local LLMs to strictly emit valid JDogo wire without syntax errors.

- **Zero-Copy Columnar Vector Extraction**:
  - `JDogoColumnarReader` & `JDogoColumnarBatch` across Java, Python, and TypeScript.
  - Single-pass parsing directly into primitive arrays and columnar dictionaries (`to_dict()`, `to_pandas()`, `to_polars()`).

- **Interactive Playground Expansion (`http://localhost:8090`)**:
  - **Executive Sales Engine**: Real-time LLM fleet ROI calculator and 1-click Markdown Pitch Deck export.
  - **Live LLM Arena**: Dual side-by-side prompt execution on Google Gemini (`gemini-1.5-flash`, `gemini-1.5-pro`) and OpenAI / Codex (`gpt-4o-mini`, `gpt-4o`) REST APIs + zero-credential simulation mode.
  - **9-Format Competitor Benchmarking Matrix**: Simultaneous real BPE measurement across Minified JSON, Pretty JSON, YAML, XML, TOON 2.0.9, Apache Avro 1.12.2, JDogo Compact, JDogo Typed, and JDogo Compiled.
  - **4-Run Historical Evolution Matrix**: Side-by-side performance tracking across benchmark iterations proving 272–291 MB/s sustained compiled speed with zero phase drift.

- **Cross-Language SDKs (`sdk/python` and `sdk/typescript`)**:
  - `sdk/python`: Zero-dependency Python 3.9+ package with `dumps`, `loads`, `to_columnar_dict`, `to_pandas`, `StreamingJDogoReader`, and AI adapters (`JDogoDocumentCompressor`, `JDogoOutputParser` for LangChain/LlamaIndex).
  - `sdk/typescript`: Zero-dependency TypeScript / Node.js package with dual CommonJS / ESM support, `StreamingJDogoDecoder`, `toColumnar`, and Vercel AI SDK integration.
  - Standard cross-language test vectors validated via `conformance_tests.json`.

- **Enterprise Governance & CI/CD**:
  - Multi-OS (Ubuntu, macOS) and multi-language GitHub Actions CI matrix for Java 17/21, Python 3.9–3.12, and Node.js 18–22 (`.github/workflows/ci.yml`).
  - Automated release publication workflow for Maven Central, PyPI, and npm (`.github/workflows/release.yml`).
  - Formal Apache 2.0 `LICENSE`, responsible disclosure `SECURITY.md`, and `CONTRIBUTING.md`.

- **Integrations**:
  - `jdogo-spring-boot-starter`: Auto-configured `HttpMessageConverter` for Spring Boot 3+.
  - `jdogo-spring-ai`: Prompt context compaction filter.
  - `jdogo-mcp`: Model Context Protocol tool result compactor.
  - `jdogo-jackson`: Jackson `ObjectMapper` module and `JsonNode` tree codec.
  - `jdogo-cli`: Executable CLI tool.

### Changed
- Preserved original JDogo 1.0.0 DOC class and full backwards compatibility under module `jdogo-legacy`.
- Restructured repository layout into clean, industry-standard monorepo architecture.

---

## [1.0.0] - Historical Release
- Initial release of JDogo by Khaled Mosad featuring "Java Detailed Object Go" (DOC format).
