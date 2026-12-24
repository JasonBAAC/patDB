# Phase 4.19 / v0.19.0

Manifest-first asset publication: snapshot all present assets, commit the manifest, then publish verified blobs via the existing replay path. A crash before or after blob publication can be recovered without original input files. Migration snapshot publication is tested for restart and idempotency.

Validation: see VALIDATION.txt. Three new subprocess crash tests. Existing PRD unchanged. Production remains disabled.

Limitations: crash before manifest commit still fails closed; no automatic inference of missing source assets. No temporary-file quarantine or orphan deletion; existing audit is non-destructive. Legacy migration only reconstructs manifests from existing complete revision references; missing references remain unresolved. No power-loss durability guarantee, Windows validation, live API validation, or large-scale SSD benchmark. DuckDB dependency unavailable. No schema changes.

Next: pre-manifest recovery protocol, temporary file inventory/quarantine, conservative legacy reference backfill, DuckDB and Windows integration.
