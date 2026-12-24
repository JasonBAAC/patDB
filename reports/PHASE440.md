# Phase 4.40 — Dependency Closure & Peak Storage Validation

- DEP-001/002: separate pip attempts failed: no matching distributions available. Existing optional dependency ranges retained.
- DEP-003: five DuckDB tests still skipped; DEP-004: all 33 modules rerun under new fingerprint, 148 passed, 5 skipped, zero failures/errors.
- DEP-005/006/007: cross-process lock, source fingerprint invalidation and timeout child termination tests added and passed. Descendant survival and Windows taskkill not independently verified.
- DEP-008/009: synthetic SQLite migration sampled at requested 1 ms interval, 64 KiB, 1 MiB, 8 MiB assets. Rollback journal observed; no WAL observed. External temp and physical allocation excluded; not a guaranteed peak. No reduction to capacity policy.
- DEP-010/011: index compatibility and cursor pagination deferred.
- DEP-012: release blocked; production disabled. No live API calls or Windows validation.

Next: obtain dependencies on target Windows environment, rerun all tests, verify process tree cleanup, WAL-mode and external temp peaks, index compatibility and cursor pagination. PRD unchanged.
