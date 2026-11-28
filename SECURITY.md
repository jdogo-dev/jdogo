# Security Policy

## Supported Versions

| Version | Supported          |
| ------- | ------------------ |
| 2.1.x   | :white_check_mark: |
| 2.0.x   | :white_check_mark: |
| < 2.0   | :x:                |

## Reporting a Vulnerability

If you discover a security vulnerability within JDogo, please report it privately:

1. **Email**: Send details to `khaled.mos3ad.mohamed@gmail.com`.
2. **Subject**: `[SECURITY VULNERABILITY] JDogo - Brief Description`.
3. **Information**:
   - Description of the issue and potential impact.
   - Minimal reproduction code or test payload.
   - Proposed fix or mitigation if available.

We will acknowledge receipt within 48 hours and work with you to release a patched version before public disclosure.

## Security Architecture & Threat Model

For an exhaustive analysis of JDogo's defense-in-depth mitigations against deserialization attacks, recursion limits (`maxDepth`), payload byte boundaries (`maxPayloadBytes`), multi-lingual Unicode sanitization, and delimiter injection guards, see [docs/security.md](docs/security.md).

