# Contributing

1. Open an issue describing the maintainer workflow or reproducible defect.
2. Keep changes focused on offline coordination and governance primitives.
3. Run the pytest suite and add a focused regression test.
4. Separate observed results from proposed or simulated behavior.
5. Do not add real repositories, customer data, credentials, or private artifacts to fixtures.

When proposing a provider integration, keep authentication and execution external to the core and explain the trust boundary. No public or production mutation may be inferred from a run state.
