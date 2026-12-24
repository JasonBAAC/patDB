# Phase 4.50 — Stable Lock Anchor & Restore Preflight

Partial implementation. Production remains blocked. The hard-link anchor pins the original lock inode across processes; a surviving anchor rejects a missing or replaced primary name. Legacy workspaces bootstrap on first access. Both names must be protected by workspace permissions; deleting the anchor permits re-bootstrap, and deleting/replacing both names or ABA races are not prevented. Hard-link support is required; Windows/NTFS and backup portability are unverified. No automatic repair is provided. Do not delete either name while any process is active.

`restore_preflight.validate_candidate(path)` checks SQLite integrity and generation tokens in a read-only transaction. It is not complete schema validation, a restore command, or proof of later candidate identity. Actual restore, rollback, crash recovery and epoch integration remain unimplemented. No production data or API was accessed.

Targeted tests: 24 passed, exit 0. Collection: 194. Earlier full run (before preflight addition) timed out; no final exit or XML. DuckDB import failed; no installation attempted. Existing PRD unchanged.

Next: explicit anchor provisioning/migration and missing-anchor detection, staged restore with durable recovery record, full schema checks, external RevisionJournal protection, bounded isolated regression, DuckDB/Windows/WAL/process-tree validation.
