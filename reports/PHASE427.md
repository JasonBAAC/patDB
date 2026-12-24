# Phase 4.27 — Persistent Registry Integration & Cross-Database Consistency

- Reconciliation reports before/after advisory census fingerprints and refreshes registry on successful explicit apply (including no-op apply).
- Requires SUCCEEDED task alongside COMPLETED journal; rechecks task inside revision transaction.
- Read-only mirror comparison checks full revision rows and applied event keys. Missing mirror is reported as MISSING, not a blocker (offline SQLite-only operation remains supported); orphan or unreadable mirror blocks apply.
- Registry refresh is separate from revision transactions. A refresh failure is reported; already committed revisions remain committed. Registry is advisory, not deletion authority.
- Fingerprint is census-based, not a complete workspace or database-content fingerprint. Non-cooperative writers and process-kill recovery remain unverified.
- DuckDB installation attempted but package unavailable; actual mirror comparison remains untested. Mirror stores revisions/events, not asset rows. No automatic mirror repair.
- Existing PRD/configuration unchanged. Production and deletion disabled.

Next: DuckDB-enabled integration tests, registry coverage semantics (zero assets and mirror-only revision rows), crash injection, durable refresh recovery, full logical fingerprint and production gate review.
