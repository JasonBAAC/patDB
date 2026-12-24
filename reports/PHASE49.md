# Phase 4.9 / v0.9.0 (partial offline implementation)

Implemented: REC-004/005 SQLite revision-scoped asset inventory and content-addressed copies; REC-006 local missing asset reconciliation on checkpoint replay; REC-008 additional ZIP compression ratio limit (default 1000, configurable); REC-003 partial application-reference mapping. Existing PRD retained. No live calls.

Decisions: asset status is mutable per revision, not an audit history; asset bytes are immutable by hash. Missing assets do not block document success. Replay requires original XML and adjacent assets. Asset reconciliation is a separate transaction after document revision commit; orphan blobs possible. Replay errors on completed checkpoints may propagate. Legacy revisions are not automatically backfilled. Asset relations are not synced to DuckDB. ZIP partial recovery, CPC worker integration and application linkage, heartbeat/fencing, checkpoint redesign, CLI, full bibliographic mapping, Windows and production validation remain open. DuckDB unavailable; two tests skipped. No claim of production readiness.

Next: Phase 4.10 should prioritize these open P0 items before release candidate approval.
