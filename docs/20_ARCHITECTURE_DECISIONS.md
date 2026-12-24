# ADR

| 결정 | 상태 | 근거 |
|---|---|---|
| Python 3.12 기본, 3.13 호환 검증 | 확정 | Q271-D |
| uv 설치, pyproject.toml 패키지 | 확정 | Q273-D, Q274-D |
| pytest | 확정 | Q242-D |
| Typer(CLI), Pydantic(설정 검증), lxml(XML) | 확정 | 원문 17246, Q211 확정표(15495), 14869 |
| HTTPX | PROPOSED | 원문은 `respx`(HTTPX Mock)만 명시 (15630) |
| SHA-256 | 확정 | Q151-D, Q154-D |
| 세 DB(SQLite3·DuckDB·MongoDB) 독립 적재 | 확정 | Q15-F, DEC-001, DEC-003 |
| SQLite outbox → DuckDB 증분 동기화 | 제거 (소유자 결정 2026-12-24) | Q123-B 대체(DEC-003). `sync_partition`·`outbox`·`stream_reconcile`·`mirror_assets`·CLI `sync` 제거, 기존 데이터는 보존. 적재는 `load_duckdb`·`load_sqlite` |
| KR 수집 Pipeline: 초당 10건, kr_task 테이블, job id `collect-kr:<공개일>`, 분할 연도 = 공개일 연도, 실제 실행은 `--live`+`--limit`(1~100, DEC-012)·`--repeat` | PROPOSED(배치 상한은 DEC-012로 확정) | 원문 근거 없음. docsStart 규칙은 실측으로 확인(docs/03) |
| Canonical 기록 시점: SQLite 수집 테이블 Commit 뒤 현재 Row 기록, job_id `collect:<연도>`·`cpc:<연도>`, parser_version=패키지 버전, schema_version `1` | PROPOSED | 원문 근거 없음 |
| DuckDB `application_current` 테이블, 전체 스캔, 분할별 트랜잭션 | PROPOSED | 원문 근거 없음 |
| SQLite3·DuckDB COUNTRY_YEAR 분할 | 확정 | Q67, DEC-006 |
| 출원번호 PK 단일 Row 저장, 키 형식 `US18123456` | 확정 | Q3-C, DEC-002, DEC-008 |
| 기존 문헌 키 Partition은 거부(변환 없음, 삭제 없음) | 확정 | 소유자 결정 2026-12-24 |
| `application_document`·`application_dataset` 보조 테이블 | PROPOSED | 원문 근거 없음 |
| Linux/WSL2 운영 | 확정 | DEC-005 |
| Bounded queue, Single Writer | 확정 | Q195-D, Q201-D |
| Job 상태명은 구현 유지, 원문 상태와 대응표만 관리 (`13`) | 확정 | 소유자 결정 2026-12-24 |
| Canonical 저장소: append-only 압축 JSONL, 출원 단위 revision | 확정 | Q31-D, Q3-C, DEC-003, DEC-004 |
| Canonical 압축 gzip, 국가별 불변 Segment, 스캔 기반 revision 조회 | PROPOSED | 원문 근거 없음 |
| MongoDB 적재기 구현 연기 (요구사항 DEC-001은 유지) | 확정 | 소유자 결정 2026-12-24 |
| 디스크 단계별 대응은 보고만 유지 | 확정 | 소유자 결정 2026-12-24 |

신규 결정은 PROPOSED 상태로 추가하며, 승인 원문과 충돌 시 원문과 소유자 결정을 우선한다.
