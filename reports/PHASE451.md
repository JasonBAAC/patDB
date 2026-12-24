# Phase 4.51 — Durable Restore State & Anchor Lifecycle

Partial implementation. Initialization marker is created exclusively and synced before anchor bootstrap; existing matching pairs are adopted. Missing anchor with marker or primary alone is rejected. Interrupted initialization requires offline intervention; no automatic repair. Marker and both links can still be removed together. Legacy adoption needs write access. Directory fsync is POSIX only.

Restore preparation is a library function, not a production CLI. Under exclusive cooperative guard it validates live and candidate, checks estimated disk space (default 10 GiB reserve), creates separate SQLite backup snapshots, validates them, compares sqlite_master definitions exactly, computes snapshot SHA-256 and writes STAGED prepared.json. No live replacement, epoch rotation, rollback, recovery gate or full state machine. Snapshot hash does not pin original candidate before backup. Disk estimate is not a hard reservation; tests override reserve to zero. External clients must be stopped. Failed staging artifacts retained. No automatic deletion.

29 targeted tests passed, exit 0; 199 collected. Earlier full run timed out before final summary and preceded final staging changes. DuckDB absent. Production remains blocked. Windows, power-loss durability, WAL peak, process tree, live APIs and full regression unverified.
