# Phase 4.17 / v0.17.0

Implemented independent thread heartbeat with its own Operations connection, fail-closed checkpoint on heartbeat error, and per-task monotonic acquisition generation using existing attempts counter as token prefix. Existing UUID tokens remain valid until expiry; no schema migration required. Removed the long operations transaction around collection to permit heartbeat writes. Workspace writer lock remains mandatory for cooperating collection workers. Generation is per task, not global or enforced independently by destination storage.

Tests: independent renewal beyond initial lease; actual subprocess kill and expired task takeover; stale completion rejected. See VALIDATION.txt. Process kill test covers task acquisition only, not interrupted asset or database commits.

Outstanding: atomic destination fencing, direct storage callers, commit crash injection, migration restart, legacy asset backfill, DuckDB dependency, Windows and live APIs. Production remains disabled. Next phase should prioritize destination fencing and crash injection before enabling production.
