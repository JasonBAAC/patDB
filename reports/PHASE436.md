# Phase 4.36 — Migration Safety & Operational Diagnostics

- MSO-001: schema-probe CLI, exit 10 on incompatible or missing DB.
- MSO-002/003: exact declared types, composite PK and required NOT NULL checks; migration preflight fails closed. Missing legacy tables are not automatically created. This is not a complete schema or data compatibility certification.
- MSO-004/005: dry-run includes schema report and deduplicated missing snapshot byte estimate; excludes database growth, WAL and temporary overhead. Existing per-write disk protection remains.
- MSO-006: independent offset/limit for each journal table; pages may shift during concurrent writes.
- MSO-008: report written to same-directory temporary file, flushed and atomically replaced; directory fsync not implemented.
- MSO-007/009/010/011/012: full suite timed out at 15 seconds (bounded environment run); DuckDB and pytest-timeout absent; benchmark and Windows verification outstanding. Production disabled.

Commands: `patent-collector schema-probe --database workspace/collection.sqlite`; `patent-collector migrate-legacy --workspace workspace --dry-run`; `patent-collector recovery-journal --workspace workspace --limit 100 --offset 100`.

Next: isolate slow tests, validate pagination across actual pages, complete migration space budget and compatibility checks, run full suite with storage dependencies.
