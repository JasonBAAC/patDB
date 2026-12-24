# Phase 4.24 — Reference Completeness & Recovery Validation

Partial implementation; production and permanent deletion remain disabled.

- RCV-001/002: baseline regression completed (99 passed, 2 skipped); current regression 103 passed, 2 skipped. Prior timeout root cause not established; plugin-disabled attempt also timed out. DuckDB unavailable.
- RCV-003/009: persistent advisory SQLite census, deterministic JSON SHA-256 fingerprint, explicit refresh, current/stale/missing/corrupt status. No automatic refresh or deletion authority.
- RCV-005/006/007: detect orphan asset rows, symlink DB root, missing/corrupt raw and asset snapshots. Full expected ordinal and manifest equivalence checks remain pending. Empty asset coverage remains conservatively unresolved.
- RCV-004: existing migrate-legacy retained; no new backfill.
- RCV-008/010/011/012/013: DuckDB integration, approval token, deletion journal, snapshot crash matrix and Windows verification pending.
- RCV-014: gate remains closed.

CLI: `patent-collector reference-registry --workspace workspace --refresh` persists the advisory census; omit --refresh to compare against a fresh scan. Exit 10 on issues or non-current status. Registry is not used as deletion authority. Refresh uses configured disk reserve. Fingerprint detects changes to observed references/issues, not all possible source changes. No live API calls.

Next phase 4.25: expected asset ordinal validation against raw XML, manifest/intent reconciliation, explicit legacy backfill evidence, DuckDB and crash tests; retain deletion prohibition.
