# Phase 4.22 — Durable Quarantine Recovery & Storage Reclamation (partial)

Implemented: quarantine inventory with integrity checks, additive nullable creation timestamp migration, advisory retention plan (default 30 days), SHA-256 duplicate analysis, process-exit tests after file move for quarantine and restore. Existing rows without timestamps are excluded from retention candidates. Estimated bytes are logical size, not measured physical reclamation. No deletion command is enabled; candidates are advisory and reference completeness is not established. Production remains disabled.

CLI: quarantine-list, reclamation-plan --days 30, duplicate-assets (each requires --workspace).

Outstanding: full state transition validation, crash injection at every boundary, snapshot crash tests, authoritative reference/backfill validation, deletion approval and journal, DuckDB/Windows integration, live APIs and production gate. No physical power-loss guarantee. Existing PRD/configuration retained.
