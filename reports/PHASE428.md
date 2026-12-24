# Phase 4.28 - Durable Registry Recovery (partial)

A SQLite pending marker is committed before reconciliation writes and cleared only after registry refresh without reported census issues. Re-run reconcile-references --apply to revalidate and recover; no automatic startup replay. The marker is advisory, not a transaction spanning databases. Existing production/deletion gates remain disabled.

Logical fingerprint covers SQLite partition and collection SQL dumps, including schema and payload. It is not a canonical cross-engine snapshot, excludes files and DuckDB, and is not an atomic snapshot across databases. Cooperative writer locking does not prevent external SQL writers. Zero-asset SQLite revisions require an empty manifest and verified XML without asset references. DuckDB asset coverage remains unresolved.

Tests: see VALIDATION.txt. DuckDB installation failed (no matching distribution); Windows, power-loss, live APIs and production not verified. Process exit test covers post-commit/pre-refresh only. Pending marker is not a per-revision journal; recovery requires explicit apply and can be blocked by unrelated issues. No PRD/config changes.

Next: Phase 4.29: mirror asset replication and validation, canonical streaming fingerprint, per-operation recovery journal, external-writer fencing and broader crash matrix.
