# Phase 4.33 - Legacy Evidence Migration and Crash Recovery Validation

- Extend existing migration with read-only dry-run, planned count and per-record diagnostics.
- Require completed journal, succeeded task, no pending intent and verified raw XML / asset identity and live blob size/hash before creating missing manifests.
- Existing manifests are skipped, not repaired. Apply is per record and cooperative writer locked; dry-run is advisory and not a cross-database snapshot. Legacy schemas missing task/intent tables are not supported by dry-run.
- `patent-collector migrate-legacy --workspace PATH --dry-run` previews; omit flag to apply (backward-compatible).
- `patent-collector recovery-journal --workspace PATH --limit 100` reads mirror operations and checkpoints, without creating a journal. Limit is per table, not pagination.
- Added optional DuckDB process-death tests before/after commit; not executed because DuckDB unavailable. Existing SQLite process-death tests executed.
- Full suite attempted but timed out; targeted results in VALIDATION.txt. No production enablement, live API calls, Windows validation or large partition benchmark.
