# Security policy

This early-stage library is intended for trusted local maintainer workflows. Avoid connecting it directly to untrusted agents, public execution endpoints or production credentials.

Use synthetic data in test reports. Do not include secrets, private repository contents, or live credential material in public issues. For a suspected vulnerability, use GitHub's private vulnerability reporting when enabled; otherwise contact the repository maintainer privately before disclosing operational details.

## Scope
Task leases coordinate registered sessions; they are not authentication. Path checks are lexical, and state/evidence are supplied by trusted callers. The library is not a sandbox or security certification.
