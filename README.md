# AOS Community Edition

[![Tests](https://github.com/MertSGI/AOS-Community/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/MertSGI/AOS-Community/actions/workflows/ci.yml) [![License: Apache-2.0](https://img.shields.io/badge/License-Apache--2.0-blue.svg)](LICENSE) [![Python 3.12+](https://img.shields.io/badge/python-3.12%2B-blue.svg)](https://www.python.org/)

AOS (Agent Operating System) Community Edition is a Python toolkit for coordinating AI-assisted development work without confusing an agent's claim with permission or verified evidence.

**Early, offline-first version 0.1.0.** It provides standalone governance and coordination primitives, without provider execution adapters, deployment automation, or hosted services.

## What you can build

- Worker/session registration and time-limited task leases, with in-memory and SQLite backends.
- Explicit run lifecycle and local append-only JSONL event history with restart reconstruction.
- Dependency-aware work graphs with progress based on run state.
- Human escalation categories and bounded review cycles.
- Separate evidence records for claims, observations, verification, and controller dispositions.
- Repository-relative changed-path checking and bounded checkpoint handoffs.

These are composable primitives for maintainers, not a hosted autonomous agent. They do not call any models or execute code on behalf of a user. Model/provider integration is left to the application.

## Quick start

Requirements: Python 3.12 or later. There are no third-party runtime dependencies.

```bash
python -m pip install .
python -m aos_community demo
```

The demo registers a fictional worker, acquires a real in-memory lease, checks a sample changed-path list, records an observation, releases the lease, and marks the review complete. The release step remains a separate human decision. It makes no network calls or Git changes. The example's review result is not real repository verification.

## Examples and roadmap

See [runnable local examples](examples/README.md), the [release changelog](CHANGELOG.md), and the [roadmap](ROADMAP.md). Looking for a contribution? Browse the [open issues](https://github.com/MertSGI/AOS-Community/issues).

## Integrate

```python
from aos_community.coordination import InMemoryCoordinationBackend, WorkerIdentity
from aos_community.authority_router import AuthorityRouter

backend = InMemoryCoordinationBackend()
worker = WorkerIdentity("worker-a", "session-1", ["python"])
backend.register_worker(worker)
claim = backend.try_claim("review-pr-42", worker, ttl_seconds=60)
print(claim.disposition.value)

decision = AuthorityRouter().route_decision(
    "release-42", "production_deploy", "Release", "Review required"
)
assert not decision.can_autonomously_resolve
```

For local coordination across process instances, replace the in-memory backend with `SQLiteCoordinationBackend("coordination.db")`. This is not designed as shared network storage or multi-host distributed coordination.

## Tests

```bash
python -m pip install -e ".[dev]"
python -m pytest
```

The suite includes upstream-derived worker and lease contract tests, SQLite concurrency and corruption tests, run-journal recovery, task dependency tests, review tests and Community Edition regressions.

## Trust boundaries and limitations

- The library is designed for trusted controller callers. It does not authenticate callers, sandbox an agent, or authorize OS/Git/network operations. Work-graph and decision classification are advisory coordination primitives, not enforcement of deployment policy.
- A caller must retrieve a trustworthy changed-path list, handle Git renames/symlinks, and enforce filesystem boundaries separately; scope checks only compare relative path strings.
- A recorded claim or a run marked completed is not proof that a test ran. Evidence producer/identity and Git SHA are caller-supplied and must be independently verified by an integrating controller. The evidence index and task graph are in memory.
- A JSONL journal is local, single-controller state; it is not cryptographically authenticated or safe for mutually untrusted concurrent writers. Treat it as sensitive and protect it from tampering.
- Context pack metadata is size-bounded, but arbitrary input is not guaranteed to be sanitized. Never put credentials, personal data, raw prompts, or private transcripts in it.
- This early release is not production-certified. Hosted orchestration, live provider adapters, PR automation, and distributed multi-host work are deliberately out of scope for this edition.

## License

Apache-2.0. See [LICENSE](LICENSE) and [NOTICE](NOTICE).

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) and [SECURITY.md](SECURITY.md). The project welcomes narrowly scoped improvements to reusable maintainer workflows and test coverage.
