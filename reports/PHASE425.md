# Phase 4.25 — Reference Reconciliation & Legacy Backfill

Partial offline implementation. Reconcile SQLite revisions against hash-verified USPTO XML, ordered asset identities, manifest rows and both copies of asset bytes. Zero expected assets is valid. Pending intents and detected issues block apply. Backfill only entirely absent rows from a matching manifest; no filename-only inference or overwrite. Explicit --apply; default advisory. Transactions per revision, not workspace-wide atomic. Cooperative writer lock only. No deletion or production authority.

CLI: patent-collector reconcile-references --workspace workspace [--apply]

Remaining: partial-row repair, complete manifest/intent lifecycle and unmatched manifest checks, DuckDB mirror reconciliation, registry integration, additional crash injection, Windows/live API validation. Existing PRD/config unchanged. Next: complete these checks before deletion approval design.
