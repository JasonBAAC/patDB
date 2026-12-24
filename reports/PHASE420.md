# Phase 4.20 / v0.20.0

Partial implementation: pre-manifest recovery and lifecycle inventory.

- Commit asset intent (source name, expected hash, size and status) before snapshot creation. Existing verified snapshots are reused; missing snapshots require the original matching bytes. Never silently downgrade a PRESENT intent.
- Publish manifest before final blob; clear intent after manifest commit. Legacy entries without evidence remain unresolved.
- Audit includes pending intent and manifest references in orphan candidate detection; reports noncanonical filenames and logical file bytes across asset and recovery directories. No automatic quarantine or deletion. Byte count is not physical disk allocation.
- Crash tests cover before and after snapshot creation, not a mid-write or power failure. Recovery before intent commit remains unsupported. Source loss before snapshot completion cannot be recovered without another copy.
- SQLite additive journal table; no partition schema changes. Existing PRD and production gate unchanged.
- Remaining: quarantine/restore, legacy backfill improvements, mid-write crash, DuckDB and Windows integration, live API and capacity validation.
