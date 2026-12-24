# Phase 4.7 / v0.7.0 (partial integration)

Offline US fixture job runner, date routing to COUNTRY_YEAR, immutable inventory signature, lease renewal before each write, serialized cooperating workers via operations SQLite write lock. Existing collection checkpoints enable replay after interruption. Empty date windows mean no matching supplied fixtures, not verified absence of patents. Production remains disabled.

PersistentQuota injection into Client tested across restart; not a live provider integration. No background heartbeat; long writes may outlast lease, and legacy collect-fixtures bypasses the worker lock. Separate databases are not atomically committed together; replay is not a full exactly-once guarantee. Fixture files must remain unchanged during execution. Existing checkpoint semantics remain unchanged.

INT-001/003 partial implemented; INT-004/005 partial (renewal and cooperative lock); INT-006 offline integration test; INT-014 basic state report; INT-015 regression executed; INT-016 production blocked. INT-002/007/008/009/010/011/012/013 remain open. DuckDB unavailable, Windows and real API untested. Existing PRD retained without inventing missing decisions.

Next: persistent per-document checkpoints with revision fencing, provider adapters and CPC mapping, asset associations, DuckDB recovery and Windows verification.
