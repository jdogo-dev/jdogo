# Contributing to jdogo

Thanks for helping. This repository is the hub: the jdogo.dev website and playground server, docs, benchmarks, demos and the cross-language checks. The implementations live in [jdogo-java](https://github.com/jdogo-dev/jdogo-java), [jdogo-python](https://github.com/jdogo-dev/jdogo-python) and [jdogo-js](https://github.com/jdogo-dev/jdogo-js), included here as submodules under `sdk/`. General guidelines, the code of conduct and the security policy are in [jdogo-dev/.github](https://github.com/jdogo-dev/.github).

## Set up

```bash
git clone --recurse-submodules https://github.com/jdogo-dev/jdogo
cd jdogo
mvn -q install
npm ci --prefix sdk/typescript && npm run build --prefix sdk/typescript
```

Java 17+, Python 3.9+ and Node 18+.

## Before you open a pull request

| Change | Run |
|---|---|
| The server, benchmarks or examples | `mvn -q verify` |
| An implementation (`sdk/java`, `sdk/python`, `sdk/typescript`) | Open the pull request in that implementation's repository, then update the submodule here |
| Anything the encoders or decoders touch | `python3 scripts/fuzz_codecs.py --count 500 --seed 1`, plus `fuzz_streams.py`, `fuzz_typed.py`, `fuzz_malformed.py`, `fuzz_context.py` |
| The playground API (`jdogo-playground`) | `mvn -q -pl jdogo-playground verify`, then `python3 scripts/api_smoke_test.py --url http://localhost:8090` |
| Benchmark evidence (`benchmarks/evidence/`) | `python3 scripts/build_studio_evidence.py`, `python3 scripts/build_readme_images.py`, `python3 scripts/generate_grounded_compute_docs.py`; then sync it into [jdogo-website](https://github.com/jdogo-dev/jdogo-website) |
| Website, docs or playground UI | Open the pull request in [jdogo-website](https://github.com/jdogo-dev/jdogo-website) |
| Spec rules or fixtures | Open the pull request in [jdogo-spec](https://github.com/jdogo-dev/jdogo-spec) first, then update the `spec` submodule here |

A change in how a value is written must land in all three implementations ([jdogo-java](https://github.com/jdogo-dev/jdogo-java), [jdogo-python](https://github.com/jdogo-dev/jdogo-python), [jdogo-js](https://github.com/jdogo-dev/jdogo-js)) with the spec fixtures that test it. CI checks that all three pin the same spec version.

Use [Conventional Commits](https://www.conventionalcommits.org/) for pull-request titles (`fix(core): …`, `feat(mcp): …`). By contributing you agree that your contribution is licensed under the Apache License 2.0.

## Releasing

See [RELEASING.md](RELEASING.md): tag the SDK repositories, check the published packages, then tag this repository.
