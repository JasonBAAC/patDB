# Phase 4.41 — Schema Compatibility & Cursor Pagination

- SQLite schema probe now checks full, unique, ascending BINARY indexes on (year,digest), including implicit primary-key indexes. No schema writes.
- `journal-page --workspace PATH --table operations|checkpoints --limit 100 [--cursor TOKEN]` returns items and next_cursor. Existing offset report remains compatible. Sort updated DESC then primary-key fields ASC. Tokens are versioned, table-scoped, canonical base64 JSON, not authenticated or workspace-bound. Stable traversal requires unchanged rows; concurrent updates may cause duplicates or omissions. No new performance indexes installed; large-table performance unverified.
- Full pytest output reported 158 passed, 5 skipped; outer execution timed out, so process exit and XML not confirmed. Isolated runner checkpoint incomplete (8/34 modules). Release remains blocked. No live API or Windows validation.
- Deferred: WAL peak, process-tree verification, offline dependency installation procedure, full isolated regression closure.
