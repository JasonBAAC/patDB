# Phase 4.13 / v0.13.0
Partial implementation, production disabled. Prior PRD unchanged.
- AST-001: content-addressed independent asset copies for newly observed assets; no complete per-job snapshot manifest yet.
- AST-002/003: audit all SQLite document_asset references; report orphan candidates, missing and corrupt blobs; explicit repair from verified snapshots. No automatic deletion. Stop all writers before audit/repair.
- Preserve existing PRESENT metadata on replay; reject changed asset hashes for same revision. Pre-commit recovery still depends on original source inventory.
- AST-010: existing free-space guard applies to snapshot and repair writes; additional storage consumption, no retention policy.
- AST-011: subprocess abrupt exit at DB_COMMITTED boundary tested; not power loss or external kill.
- AST-004 through 009 remain open (backfill, migration, locking, heartbeat, fencing, revision policy). AST-012 DuckDB unavailable. AST-013 release gate closed.
- Next: durable per-job asset manifest and replay, legacy migration/backfill, workspace writer exclusion, lease fencing, DuckDB integration.
