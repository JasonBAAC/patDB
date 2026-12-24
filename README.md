# Patent Collector 0.2.0 - Phase 4.1

Python 3.11+; from this directory on Windows PowerShell:

```powershell
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e ".[dev]"
.\.venv\Scripts\python.exe -m patent_collector version
.\.venv\Scripts\python.exe -m patent_collector init
.\.venv\Scripts\python.exe -m patent_collector --config workspace/configs/default.yaml config validate
.\.venv\Scripts\python.exe -m patent_collector doctor
.\.venv\Scripts\python.exe -m pytest -q
```

Default configuration is bundled; use --config before subcommands to select a file. init does not overwrite existing config. doctor checks local disk and SQLite and reports key presence only; no API calls. .env.example is documentation only, not automatically loaded. Exit codes: 0 success, 1 insufficient disk, 2 invalid input or operation error.

PRD snapshot: prd/. Production remains disabled. API adapters, DuckDB runtime, database migrations, collection, and parsing are not implemented. Candidate DDL is not executed. Missing requirement originals remain blockers (prd/OPEN_ISSUES.md). Python version floor and dependency ranges are provisional engineering choices. No Windows or clean installation test has been performed. Next: Phase 4.2 core models, IDs, hashing, logging and error handling.

## Phase 4.2 / v0.2.0
Core primitives: DocumentId, PatentRecord, Claim, Classification, Asset, SHA-256, strict date normalization, UTC, environment credentials, allowlisted JSON logs, error registry enum, safe path, disk guard, atomic no-overwrite creation, state transitions. Configuration loader is now in config.py; CLI remains compatible.

Provisional: identifier grammar, CPC role null, date formats, model fields. No provider-specific identifier mapping or deleted-claim policy is inferred. Partition year and quota reset remain unset. Atomic creation requires hard-link support; disk check is not a concurrent reservation; path validation assumes trusted workspace. Logging masks literal configured secrets, not arbitrary encoded variants. State transitions are in-memory only. No live API, DB migration, Windows or crash-durability validation. Production remains disabled. See prd/OPEN_ISSUES.md for inherited blockers.

## Phase 4.3 (v0.3.0) — offline API contracts

Run `python -m pytest -q` from repository root. `api.py` provides an injectable offline transport, retry handling, raw response storage, CPC parsing, and candidate USPTO search/documents request builders. No live HTTP transport or collection CLI is enabled. USPTO paths intentionally remain blank because the retained PRD forbids guessing endpoints. Search payload and pagination are provisional; KIPRIS search and foreign endpoints remain blocked. CPC role remains null pending Q61 wording. Quota is shared only when the same Quota instance is supplied, counts attempts, and has no automatic reset or persistence. Raw bodies are content-addressed; request provenance and response metadata are not yet persisted. Retry-After supports integer seconds only. Mock timeout tests simulate errors rather than enforce network timeouts. Production remains disabled. No live credentials, Windows testing, or database ingestion performed.

## Phase 4.4 (v0.4.0)
Offline parser and candidate partitioned storage added. See reports/PHASE44.md and VALIDATION.txt. Production remains disabled.

## Phase 4.5 offline fixture collection

`python -m patent_collector collect-fixtures --workspace workspace --year 2026 patent.xml`

Run after installing the package. The year is explicit and not an approved automatic partition rule. Re-submit the same files to resume; successful hashes are skipped. JSON report is printed to stdout. No live API requests. See reports/PHASE45.md for limitations. DuckDB replay is an unverified candidate (`patent_collector.pipeline.sync_partition`).

## Phase 4.6
See reports/PHASE46.md for offline operational primitives and limitations.

## Phase 4.7 offline worker

After `plan`, run `python -m patent_collector run-job --workspace workspace JOB_ID fixture.xml` with the complete local US XML inventory for the job. Publication dates must fall inside the planned range. Reuse the same inventory on retry. Empty date windows indicate only that no supplied fixture matched. No live collection is enabled. See reports/PHASE47.md for limitations.

## Phase 4.8 (v0.8.0)
See reports/PHASE48.md for partial offline provider integration and limitations. Production remains disabled.

## Phase 4.9
See reports/PHASE49.md and VALIDATION.txt for partial offline implementation and outstanding work.

## Phase 4.10
See reports/PHASE410.md for partial stabilization and audit CLI. Production remains disabled.

## Phase 4.11
See reports/PHASE411.md for atomic offline ingestion and limitations. Production remains disabled.

## Phase 4.12
See reports/PHASE412.md for offline recovery and relation backfill commands and limitations.

## Phase 4.13
See reports/PHASE413.md. Run `patent-collector audit-assets --workspace workspace` with all writers stopped; add `--repair` to restore verified snapshots. Production remains disabled.

Phase 4.14: see reports/PHASE414.md and VALIDATION.txt. Production disabled.

## Phase 4.15
See reports/PHASE415.md. Offline `migrate-legacy --workspace PATH` backfills verified legacy manifests and snapshots; production remains disabled.

## Phase 4.16
See reports/PHASE416.md for cooperative commit fencing and remaining limitations. Production remains disabled.

## Phase 4.17
See reports/PHASE417.md and VALIDATION.txt for independent heartbeat, acquisition generation and remaining limitations. Production remains disabled.

### Phase 4.18 (0.18.0)
Offline commit ownership barrier and subprocess crash/replay tests. See reports/PHASE418.md. Production remains disabled.

Phase 4.19: see reports/PHASE419.md and VALIDATION.txt. Production disabled.

## Phase 4.20
See reports/PHASE420.md for implementation scope and limitations. Production remains disabled.

## Phase 4.21
See reports/PHASE421.md for quarantine commands and limitations.

## Phase 4.22
See reports/PHASE422.md for scope and limitations. New read-only management commands: quarantine-list, reclamation-plan, duplicate-assets. Production and permanent deletion remain disabled.

## v0.23.0
See reports/PHASE423.md. Run `patent-collector asset-references --workspace workspace` for advisory census.

## Phase 4.24
See [reports/PHASE424.md](reports/PHASE424.md) for advisory reference registry and validation limitations.

## Phase 4.25
See reports/PHASE425.md for advisory reconciliation and explicit legacy backfill.

## Phase 4.26
See reports/PHASE426.md and VALIDATION.txt. Production remains disabled.

## Phase 4.27

Registry integration and advisory mirror checks: see reports/PHASE427.md. Production remains disabled.

## Phase 4.28
See reports/PHASE428.md for recovery procedure and limitations.

## Phase 4.29
See reports/PHASE429.md for candidate mirror asset synchronization and outstanding validation gates.

## Phase 4.30
See reports/PHASE430.md. Production remains disabled.

Phase 4.31: see reports/PHASE431.md (partial implementation).

## Phase 4.32
See [reports/PHASE432.md](reports/PHASE432.md) for streaming reconciliation and manifest validation status.

## Phase 4.33
See reports/PHASE433.md for migration dry-run and recovery journal commands. Production remains disabled.

## Phase 4.34
Run `python scripts/validate_release.py --report reports/release-validation.json` from source checkout after installing `pip install -e ".[dev,storage]"`. Exit 1 blocks regression readiness; exit 0 does not enable production. Windows wrapper: `scripts/validate_windows.ps1`. See reports/PHASE434.md.

## Phase 4.35
See reports/PHASE435.md. Release remains blocked. Install dev and storage extras before validation.

### Phase 4.36 (v0.36.0)
See reports/PHASE436.md for migration preflight, schema-probe CLI, snapshot size estimate, journal offset and atomic validation reports. Production remains disabled.

## Phase 4.37
Run `python scripts/regression_groups.py --timeout 30 --report regression-groups.json` for isolated module diagnostics. Migration now checks estimated total capacity before writing; estimates are heuristic. See reports/PHASE437.md. Production remains disabled.

## Phase 4.38
Run `python scripts/regression_groups.py --report regression-groups.json --resume --max-groups 3` repeatedly. Use `--module test_cli.py` for selection and `--retry-failed` to retry failures/skips. Exit 1 means the full isolated gate has not passed, including partial batches. Use one runner per report. Source/dependency/timeout changes invalidate checkpoints. Production remains disabled.

### Phase 4.39
Regression reports now use a persistent SQLite lock sidecar (do not delete while a runner is active). Invalid checkpoints are preserved as `.corrupt-*` files. See reports/PHASE439.md and reports/storage-calibration.json. All 33 modules executed in batches; 145 passed and 5 skipped. Production remains disabled.

### Phase 4.40
Run `python scripts/measure_migration_peak.py` for synthetic logical workspace peak sampling. Results are not guaranteed bounds. Install optional dependencies on a connected target using `python -m pip install -e ".[dev,storage]"`, then rerun regression groups with a fresh fingerprint. Production remains disabled.

### Journal cursor pagination (0.41.0)
`python -m patent_collector journal-page --workspace PATH --table operations --limit 100`
Pass the returned `next_cursor` as `--cursor` on the next request; null means end. Use `checkpoints` for revision checkpoints. Pages are read-only and not a shared snapshot; traverse a quiescent journal for complete results. Tokens are not authentication credentials.

### Phase 4.42 journal pagination
Set `PATENT_COLLECTOR_CURSOR_KEY` in the environment to a securely generated random secret of at least 32 bytes before requesting multi-page results. Keep it stable across calls and do not log it. Old cursors are invalid; restart without a cursor after upgrade, workspace relocation, key rotation or journal change. Each page hashes the complete selected table; this is not a performance optimization or a persistent snapshot. Existing journals receive ordering indexes when their normal writer initializes.


## Phase 4.43
See reports/PHASE443.md for generation-based pagination, benchmark limitations and validation status. Run `python scripts/benchmark_pagination.py` for synthetic measurements.

## Phase 4.44
See reports/PHASE444.md and reports/deep-pagination-benchmark.json. Production remains blocked.

## Phase 4.45
See reports/PHASE445.md and reports/benchmark-445.json. Production remains blocked.

## Phase 4.46
See reports/PHASE446.md for offline restore epoch rotation and validation limitations. Production remains blocked.

Phase 4.47: see reports/PHASE447.md; production remains blocked.

Phase 4.48: see reports/PHASE448.md; production remains blocked.

Phase 4.49: see reports/PHASE449.md; production remains blocked.

Phase 4.50: see reports/PHASE450.md (partial implementation; production blocked).

Phase 4.51: see reports/PHASE451.md. Restore preparation only; production blocked.

Phase 4.52: see reports/PHASE452.md. Experimental restore preparation blocks subsequent guarded access; no recovery/commit API.

## Phase 4.53
See reports/PHASE453.md. Development-only cancellation; production remains blocked.

## Phase 4.54
See reports/PHASE454.md. Developer-only restore intent; production blocked.

## Phase 4.55
See reports/PHASE455.md. Experimental offline restore only; Production BLOCKED.

## Phase 4.56
See reports/PHASE456.md. Experimental explicit offline rollback; Production blocked.

Phase 4.57: operation-ID terminal retries and cursor integration tests; 9 targeted passed; full regression timed out; Production BLOCKED. See reports/PHASE457.md.

## Phase 4.58
See reports/PHASE458.md. Experimental opt-in recovery; production blocked.
