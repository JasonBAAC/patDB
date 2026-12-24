# Phase 4.42 — Pagination hardening (partial)
- HMAC-SHA256 cursor authentication using PATENT_COLLECTOR_CURSOR_KEY (minimum 32 bytes; operator must supply a random secret). Scope is canonical workspace path and table. Legacy unsigned cursors are rejected; restart traversal. No key is stored by the application.
- Logical ordered table fingerprint is calculated inside the same read transaction as the page. Changed contents cause restart, not silent continuation. Identical restored contents are not detected. Full-table scan per page is deliberately conservative and may be expensive.
- Writer initialization creates mixed-direction ordering indexes; read-only queries do not migrate legacy databases. Query-plan tests cover first-page ordering only.
- Production remains disabled. WAL peak, process tree, dependency installation, full isolated regression and large-scale performance remain open.
