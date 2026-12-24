# Phase 4.26 - Reconciliation Hardening

Partial delivery. Production and deletion remain disabled. Existing PRD unchanged.

- Require verified manifest and completed recovery journal for every revision; flag orphan manifests and journals.
- Restore missing ordinals only if all surviving rows exactly match the verified manifest.
- Recheck revision digest, existing rows, XML, assets, snapshots, manifest and journal inside the SQLite write transaction. Verify resulting rows before commit. Stop on first apply failure; earlier revision commits remain durable.
- Tests cover partial restoration, missing manifest and rollback on second insert failure.
- Remaining: persistent registry integration, workspace-wide fingerprint, task-state cross-check, DuckDB mirror, external-writer race protection, crash/restart testing, Windows and live APIs. Cooperative writer lock is not protection against arbitrary external writes.
- Full regression executed; previous timeout cause not established. See VALIDATION.txt for actual results.
