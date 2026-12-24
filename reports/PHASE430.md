# Phase 4.30 / v0.30.0
Operation-level mirror recovery journal (partial implementation).
- Each sync attempt records RUNNING, source logical hash, partition and timestamp in mirror-operations.sqlite. Successful final checks mark VERIFIED; exceptions mark FAILED with exception class only. A subsequent attempt marks prior RUNNING attempts INTERRUPTED and replays existing additive sync. No automatic rollback of committed mirror revisions.
- Fingerprints use ordered rows, canonical JSON and length framing, with batches of 256. Source changes between initial and final checks fail verification; this is not a cross-database snapshot or protection against transient external changes.
- Existing PRD/configuration unchanged; production remains disabled.
- Pending: per-revision journal, evidence/blob verification, streaming asset reconciliation, external writer fencing, hard-kill integration tests, DuckDB engine and full regression validation. Journal is attempt-level only; no automatic scheduling or retry.
