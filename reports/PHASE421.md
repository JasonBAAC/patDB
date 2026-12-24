# Phase 4.21 / v0.21.0
Explicit quarantine, restore, interrupted-operation rollback and capacity reporting.
Use CLI quarantine-asset --workspace ROOT RELATIVE, restore-asset --workspace ROOT ID,
recover-quarantine --workspace ROOT, storage-capacity --workspace ROOT.
No automatic deletion. Cooperative writer lock and SQLite intent precede hard-link/unlink.
Quarantine does not reclaim disk space. Capacity reports logical and unique-inode bytes,
not physical allocation. Existing minimum free space remains unchanged.
Limitations: no power-loss durability guarantee, external writers unsupported, DuckDB
quarantine blocked when .duckdb files detected; Windows not tested. Filename-based
candidate detection remains conservative only with complete SQLite reference inventory.
Legacy backfill and mid-snapshot crash testing deferred. Production remains disabled.
