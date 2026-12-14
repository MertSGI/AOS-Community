# Changelog

## 0.1.0 — 2026-12-14

Initial public release of AOS Community Edition.

- Added in-memory and SQLite worker/session lease coordination, including claim contention, expiration, generation and stale-owner checks.
- Added explicit run lifecycle and single-controller JSONL journal reconstruction.
- Added dependency-based work graphs, decision-category routing, bounded review loops and separate evidence categories.
- Added lexical changed-path scope validation and bounded handoff metadata.
- Included an offline demo, two reproducible examples, and regression tests for coordination and governance primitives.
- Published under Apache-2.0 with contribution and security guidance.
- No external runtime dependencies, provider credentials, hosted execution or deployment automation are required.

This is an early release of reusable primitives, not a production-certified authorization system or autonomous coding service.
