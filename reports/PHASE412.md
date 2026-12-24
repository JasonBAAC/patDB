# Phase 4.12 / 0.12.0
Offline recovery increment; production remains disabled. Existing PRD retained.

Journal in collection.sqlite, immutable XML copy in recovery/raw. States PREPARED, BLOB_READY, DB_COMMITTED, COMPLETED. Checkpoint is committed before COMPLETED. Recovery replays incomplete entries in insertion order; existing matching raw digest is reused rather than creating a revision. Run only with collectors stopped. Original asset directory is retained as a path, not snapshotted; missing assets may remain missing. No automatic deletion. Legacy tasks without journal entries require manual replay. No process fencing, power-loss guarantee, cross-partition atomicity or automatic startup recovery. Historical same-digest reversion is treated as replay in collection, not a new revision. Relation backfill inserts missing rows only. Asset backfill remains manual. No orphan scan yet. Tests simulate interruptions with KeyboardInterrupt, not OS kill. DuckDB and live APIs not verified.

Commands: patent-collector recover --workspace workspace; patent-collector backfill-relations --workspace workspace US 2026.

Next: asset snapshot integrity, orphan reporting, legacy journal migration, worker fencing and DuckDB integration before RC.
