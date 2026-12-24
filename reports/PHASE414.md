# Phase 4.14 / v0.14.0
Partial offline stabilization. Production remains disabled.
- Persist asset manifest by year and XML digest before BLOB_READY; replay from verified snapshots without source files after this boundary.
- Cooperative SQLite exclusive workspace lock for collect, recover, sync, worker, asset audit and relation backfill. Reentrant within the same thread. Direct Store/Operations access is not covered.
- Preserve previously PRESENT manifest rows on ordinary reinput; reject changed hashes.
- Existing journal schema is extended additively; legacy pending rows still depend on original source and cannot prove historical asset completeness. Historical asset backfill is not implemented.
- No periodic heartbeat or partition-level fencing; existing task token checks remain. No automatic snapshot retention or deletion. Existing free-space checks retained.
- Crash before manifest commit, corrupt snapshot, power loss, Windows and live APIs remain unverified. DuckDB skips are recorded in VALIDATION.txt.
- Next: legacy backfill with explicit uncertainty, complete writer coverage and lease semantics, pre-manifest crash handling, capacity planning, DuckDB/Windows integration.
