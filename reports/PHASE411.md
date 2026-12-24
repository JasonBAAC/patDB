# Phase 4.11 / v0.11.0

Offline stabilization increment. Existing PRD preserved; production remains disabled.

- TXN-001: offline new ingestion stages content-addressed blobs before a single SQLite transaction for revision, asset rows, outbox and application relation. Existing direct Store.put callers may omit asset rows.
- TXN-008: partition-local application_relation table populated on Store.put; no historical migration or cross-partition normalization yet.
- TXN-013: injected SQL failure after asset writes and during replacement revision; rollback and retry tested.
- Existing task RUNNING/FAILED checkpoint permits explicit source resubmission; no independent recovery journal or automatic replay. Filesystem and checkpoint remain outside the partition transaction; orphan blobs may remain after rollback. Missing assets still follow existing policy.
- TXN-002 through 007, 009 through 012 remain open. TXN-014: RC blocked. No live API, Windows, or 50GB SSD verification. DuckDB optional dependency unavailable if skipped in validation.

Next: durable journal with source locator and revision-safe replay, orphan reporting, historical relation backfill, then remaining worker and synchronization work.
