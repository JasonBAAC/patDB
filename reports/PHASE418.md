# Phase 4.18 — Storage fencing and crash recovery

Worker commits now hold an Operations SQLite BEGIN IMMEDIATE ownership barrier while committing the destination database. Ownership is checked after acquiring the barrier; competing task acquisition is serialized. This is not a distributed atomic transaction and a lease can expire during a commit. Direct Store.put acquires the existing workspace writer lock; raw SQL and other direct mutation APIs are not universally protected. Existing revision asset updates in collection now use the guarded commit helper.

Tests terminate a subprocess using os._exit immediately before or after the revision commit, remove original input files, replay the durable journal, and check one revision, outbox event and asset reference. A separate test verifies competing acquisition is blocked by the barrier. These are offline fixture tests, not production worker crash tests.

Remaining: asset-write crash injection, migration interruption and legacy asset backfill, comprehensive storage fencing, DuckDB dependency and integration, Windows and disk-scale validation, live APIs. Production stays disabled. Existing PRD and country/year partitions unchanged.
