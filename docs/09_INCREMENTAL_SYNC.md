# 증분 업데이트

- 세 DB는 Canonical JSON 기준 독립 적재 [DEC-003]. DuckDB·SQLite: `load_duckdb(root, country)`·`load_sqlite(root, country)`가 같은 규칙으로 Canonical 최신 Revision을 COUNTRY_YEAR 분할 [Q67]의 `application_current`에 반영한다. SQLite는 수집 테이블과 같은 분할 파일을 쓰되, 수집 분할 연도는 작업 연도이고 적재 분할 연도는 발행연도라 다른 파일일 수 있다(PROPOSED). 연도는 `payload.publication_date`의 발행연도 [Q127-D], 미확인은 UNKNOWN [Q131-D]. 분할이 바뀌면 이전 분할 Row는 논리 삭제 [Q143-D]. Canonical보다 앞선 Revision이나 Canonical에 없는 출원, 기존 문헌 키 분할은 쓰기 전에 거부한다. 실행마다 Canonical 전체를 읽는다(PROPOSED). 기존 "SQLite outbox → DuckDB 동기화" 설계는 Q123-B 대체로 재검토 대상. 현재 구현(`pipeline.sync_partition`)도 이 방식이므로 영향 검토 필요 (Q124·Q125·Q204).
- 증분 주기: Configuration [Q33-E], 국가·소스별 독립 설정 [Q283-D]. 원문 운영 기본값: KR·US 증분 24시간, 실패 작업 재시도 6시간 (원문 9.3).
- 변경 감지: 업무 식별자 UNIQUE + 원본 해시 + 변경 감지 [Q139-D]. 기존 데이터 변경 시 설정에 따라 C 또는 D, 기본 C [Q83-E].
- 정정공보 원본 및 변경 이력 보존 후 최종 DB 반영 [Q20-D]. 등록문헌 미확보 시 공개문헌 임시 저장 후 교체 [Q19-B]. 공개공보 없는 등록특허는 등록일 보조 검색 [Q39].
- 변경 이력: 문헌 및 주요 서지정보 변경 이력 유지 [Q32-D].
