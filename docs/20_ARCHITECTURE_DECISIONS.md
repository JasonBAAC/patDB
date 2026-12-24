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
| SQLite outbox → DuckDB 증분 동기화 | 재검토 | Q123-B 대체(DEC-003) |
| SQLite3·DuckDB COUNTRY_YEAR 분할 | 확정 | Q67, DEC-006 |
| 출원번호 PK 단일 Row 저장 | 확정 | Q3-C, DEC-002 |
| Linux/WSL2 운영 | 확정 | DEC-005 |
| Bounded queue, Single Writer | 확정 | Q195-D, Q201-D |

신규 결정은 PROPOSED 상태로 추가하며, 승인 원문과 충돌 시 원문과 소유자 결정을 우선한다.
