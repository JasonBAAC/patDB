# Phase 4.8 / v0.8.0 (partial)

Implemented: DATA-001/002 offline document parsing adapter and pipeline integration; DATA-003/004 partial KIPRIS CPC adapter and explicit application-scoped revision ingestion; DATA-008/009 partial local asset inventory with hashes and missing status. DATA-010 remains open: inventory not persisted or linked to document revisions. CPC uses a provisional synthetic kind code CPC and explicit caller-supplied partition year; it is not a publication record or verified publication-year mapping. No automatic Worker integration for KR. No live API requests.

Remaining: DATA-005/006/007/010/011/012/013/014/015/016 (except offline regression). No verified foreign KIPRIS contracts, full drawings acquisition, background heartbeat, complete fencing, ZIP recovery, Windows or DuckDB validation. Existing production gate, quota, partition configuration and PRD preserved. Asset inventory does not verify file format or completeness beyond XML references. No new CLI for CPC or assets. Existing storage limitations remain. No claim of production readiness.

Tests: see VALIDATION.txt. Four new tests cover adapter parsing, CPC idempotence, asset presence/missing and path traversal rejection.
