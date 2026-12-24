# Phase 4.16 / v0.16.0

Partial implementation: cooperative lease renewal and commit fencing for offline worker collection. Existing workspace writer lock and operations BEGIN IMMEDIATE are retained. A context-local guard renews only a valid task token before collection journal and partition commits, including existing-revision asset updates. Expired tokens cannot renew or finish; takeover issues a new UUID. Acquisition samples time after obtaining the SQLite write lock.

This is not a distributed fencing protocol: UUIDs are ownership tokens, not monotonic fencing counters. Renewal is synchronous at checkpoints, not a background heartbeat. Long operations can expire; a commit may cross the expiry boundary after validation, but cooperating takeover is blocked by the operations transaction. Separate databases and filesystem writes are not atomic; existing journal recovery remains necessary. Direct storage callers are not fenced. No new migration/backfill or crash-injection coverage. Production remains disabled.

Tests: deterministic expiry, takeover, stale completion rejection, guarded rollback and context reset. Full suite 76 passed, 2 skipped (DuckDB unavailable). Windows, real APIs, SSD scale and concurrent process crash tests not validated.

Next: independent heartbeat design, monotonic fencing and resource-side enforcement, process crash tests, migration backfill and DuckDB validation.
