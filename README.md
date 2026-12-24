# Patent Collector 0.58.0

특허문헌 수집·정규화·적재 시스템 (USPTO ODP, KIPRIS Plus → SQLite3 / DuckDB / MongoDB). Production 비활성.

- 요구사항: 승인 원문 `2026_patentDB_PRD.md`, 등록부 `requirements.json` / `docs/01_REQUIREMENTS_REGISTER.md`, 설계 `docs/00`~`docs/22`
- 남은 Blocker와 구현 불일치: `OPEN_ISSUES.md`

## 운영 환경: Linux / WSL2 Ubuntu (DEC-005)

- Python 3.12 기본 (Q271-D). `pyproject.toml`의 하한은 3.11.
- WSL2에서는 저장소와 `workspace/`를 Linux ext4 파일 시스템(예: `~/patent-collector`)에 둔다. Windows `/mnt/c`는 소규모 입력·출력 및 파일 교환용이다 (원문 21.4). WSL2 가상 디스크 여유 용량을 모니터링한다.
- Windows 기본 개발(Q272)은 DEC-005로 대체되었다. `scripts/validate_windows.ps1`과 아래 Phase 이력의 Windows 관련 문구는 이력으로만 남긴다.

## 설치 및 기본 확인

저장소 루트에서 실행한다.

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -e ".[dev,storage]"
.venv/bin/python -m patent_collector version
.venv/bin/python -m patent_collector init
.venv/bin/python -m patent_collector --config workspace/configs/default.yaml config validate
.venv/bin/python -m patent_collector doctor
.venv/bin/python -m pytest -q
```

- `storage` extra는 DuckDB를 설치한다. 빼고 설치하면 DuckDB 테스트 일부가 skip된다.
- `uv` 기반 설치(Q273-D)는 아직 준비되지 않았다. 현재 검증된 절차는 위의 venv + pip다.
- 기본 설정은 패키지에 포함되어 있다. 다른 파일을 쓰려면 subcommand 앞에 `--config`를 준다. `init`은 기존 설정을 덮어쓰지 않는다.
- `doctor`는 로컬 디스크와 SQLite를 검사하고 API Key 존재 여부만 보고한다. API는 호출하지 않는다.
- API Key는 dotenv 환경변수로 둔다 (원문). `.env.example`은 문서용이며 자동으로 로드되지 않는다. `.env`는 git에서 제외된다.
- 종료 코드: 0 성공, 1 디스크 부족, 2 잘못된 입력 또는 작업 오류.

## KR 문헌 수집 (KIPRIS Plus, 제한 실행)

Production은 비활성 상태입니다. 실제 호출은 `--live`와 1~100 범위의 `--limit`을 지정한 제한 실행만 허용합니다. 인증키는 환경변수 `KIPRIS_ACCESS_KEY`에서만 읽습니다.

```bash
set -a; . ./.env; set +a   # 키를 셸 환경으로만 읽음 (화면·로그에 출력하지 않음)
python -m patent_collector collect-kr --workspace workspace --open-date 20150903 --live --limit 1
# 한 배치 최대 100건, --repeat이면 남은 출원을 배치로 이어서 수집 (배치별 진행 상황은 stderr)
python -m patent_collector collect-kr --workspace workspace --open-date 20150903 --live --limit 100 --repeat
```

결과 Report(JSON)에는 인증키와 다운로드 `arg`가 포함되지 않습니다.

```bash
python -m patent_collector reparse --workspace workspace --country KR   # 저장된 원본으로 다시 파싱 (API 호출 없음)
python -m patent_collector load --workspace workspace --country KR      # Canonical → SQLite·DuckDB 적재 + 점검
```

## Phase 이력

아래는 Phase 4.1~4.58 작업 기록이다. 당시 상태를 그대로 담고 있어 현재 요구사항과 다를 수 있다. 예: "원문 미확보", "CPC role null", "USPTO paths blank", Windows 기준 안내. 현재 기준은 위 문서들을 따른다. 각 Phase의 상세 기록은 `reports/`에 있다.

### Phase 4.1
Python 3.11+, Windows PowerShell 기준 설치 안내(DEC-005로 대체). PRD snapshot: prd/. API adapters, DuckDB runtime, database migrations, collection, and parsing were not implemented at this phase.

## Phase 4.2 / v0.2.0
Core primitives: DocumentId, PatentRecord, Claim, Classification, Asset, SHA-256, strict date normalization, UTC, environment credentials, allowlisted JSON logs, error registry enum, safe path, disk guard, atomic no-overwrite creation, state transitions. Configuration loader is now in config.py; CLI remains compatible.

Provisional: identifier grammar, CPC role null, date formats, model fields. No provider-specific identifier mapping or deleted-claim policy is inferred. Partition year and quota reset remain unset. Atomic creation requires hard-link support; disk check is not a concurrent reservation; path validation assumes trusted workspace. Logging masks literal configured secrets, not arbitrary encoded variants. State transitions are in-memory only. No live API, DB migration, Windows or crash-durability validation. Production remains disabled. See prd/OPEN_ISSUES.md for inherited blockers.

## Phase 4.3 (v0.3.0) — offline API contracts

Run `python -m pytest -q` from repository root. `api.py` provides an injectable offline transport, retry handling, raw response storage, CPC parsing, and candidate USPTO search/documents request builders. No live HTTP transport or collection CLI is enabled. USPTO paths intentionally remain blank because the retained PRD forbids guessing endpoints. Search payload and pagination are provisional; KIPRIS search and foreign endpoints remain blocked. CPC role remains null pending Q61 wording. Quota is shared only when the same Quota instance is supplied, counts attempts, and has no automatic reset or persistence. Raw bodies are content-addressed; request provenance and response metadata are not yet persisted. Retry-After supports integer seconds only. Mock timeout tests simulate errors rather than enforce network timeouts. Production remains disabled. No live credentials, Windows testing, or database ingestion performed.

## Phase 4.4 (v0.4.0)
Offline parser and candidate partitioned storage added. See reports/PHASE44.md and VALIDATION.txt. Production remains disabled.

## Phase 4.5 offline fixture collection

`python -m patent_collector collect-fixtures --workspace workspace --year 2026 patent.xml`

Run after installing the package. The year is explicit and not an approved automatic partition rule. Re-submit the same files to resume; successful hashes are skipped. JSON report is printed to stdout. No live API requests. See reports/PHASE45.md for limitations. DuckDB replay is an unverified candidate (`patent_collector.pipeline.sync_partition`; removed 2026-12-24, replaced by `load_duckdb`/`load_sqlite` from canonical).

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
