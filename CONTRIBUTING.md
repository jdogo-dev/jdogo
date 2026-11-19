# Contributing to JDogo

We welcome contributions to the JDogo ecosystem!

## Development Workflow

1. Fork and clone the repository.
2. Ensure you have **JDK 17+**, **Python 3.9+**, and **Node.js 18+** installed.
3. Build the full reactor:
   ```bash
   mvn clean test
   ```
4. Run Python SDK tests:
   ```bash
   python -m unittest discover -s sdk/python/tests
   ```
5. Run TypeScript SDK tests:
   ```bash
   npm test --prefix sdk/typescript
   ```

## Pull Request Guidelines

- All tests must pass cleanly.
- Maintain **100% lossless fidelity**: ensure `Comparison100CasesTest` passes with 100/100 cases.
- Follow existing formatting conventions for Java, Python, and TypeScript.
- Provide descriptive commit messages following the Conventional Commits specification.
