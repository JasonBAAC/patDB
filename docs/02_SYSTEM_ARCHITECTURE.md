# 시스템 구조

논리 흐름: CLI → Orchestrator → Provider Adapter → Raw Storage → Parser → Normalizer → Validator → Canonical JSON → DB Loader(SQLite3 / DuckDB / MongoDB).

- 세 DB는 Canonical JSON을 기준으로 각각 독립 적재 [Q15-F][DEC-003]. Canonical 저장소는 `canonical.CanonicalStore`(append-only 압축 JSONL [Q31-D], 삭제 API 없음 [DEC-004])로 구현됨. 수집 Pipeline(`collect`, `ingest_cpc`, KR `kr_pipeline.collect_kr`)은 SQLite 수집 테이블 Commit 뒤 출원의 현재 Row를 Canonical에 기록(`canonical.publish_current`, 내용이 같으면 생략, 재실행 시 누락분 보충). DuckDB·SQLite 적재기는 `duckdb_loader.load_duckdb`·`load_sqlite`로 구현(각각 Canonical에서 직접 적재). MongoDB 적재기는 구현 연기(소유자 결정 2026-12-24). SQLite3 적재 후 DuckDB 동기화 방식 [Q123-B]은 대체됨. Q122(SQLite3 Source of Truth), Q124·Q125·Q204(DuckDB 동기화)는 영향 검토 대상.
- 역할: SQLite3 운영·조회, DuckDB 분석 [Q121-D], MongoDB 국가코드별 Collection·Document 단위 (원문 109), 초기 단일 서버 [Q52].
- DB 적재 시점은 Configuration으로 선택 [Q69-D]. 초기 구축과 증분 동시 수행 여부 설정 [Q53].
- 작업 단위: 국가 + 날짜 범위 + 데이터 종류 [Q73-D]. 실행 모드: 전체·증분·지정 범위·개별 재수집 [Q74-D].
- 진행 상태는 별도 관리용 SQLite3 DB [Q75-D]. 분할 DB별 Single Writer [Q201-D]. 영구 작업 Queue + 제한된 메모리 Queue [Q195-D][Q196-D].
- 병렬: Async I/O + Thread Pool + Process Pool [Q181-D].

## 관련 확정 요구사항 (등록부 발췌)

- [Q47] Graph DB용 추가 데이터 수집 범위: Configuration에서 선택
- [Q182-D] CPU 및 RAM 자동 감지: CPU·RAM·디스크 자동 감지 및 수동 Override
- [Q183-D] Worker 수 결정 방식: 자동 산정·최대값 제한·수동 설정
- [Q184-D] Worker 동적 조절: CPU·RAM·Queue·API 응답·디스크 상태 기반 조절
- [Q185-D] 작업 우선순위: 우선순위 Queue 및 대기시간 기반 보정
- [Q186-D] 국가별 병렬 수집: 국가별 독립 Queue 및 전체 자원 제한
- [Q197-D] Backpressure 정책: 단계별 생산량 조절 및 상위 Pipeline 일시 정지
- [Q199-D] 대용량 파일 다운로드: Streaming Download·임시 파일·재개 가능 여부 확인
- [Q200-D] 작업 간 데이터 전달: 크기·유형 기반 객체 및 파일 참조 혼합
- [Q206-D] SSD I/O 관리: DB·다운로드·압축·변환·분석 통합 I/O 관리
- [Q207-D] 메모리 사용량 제한: 시스템·프로세스·Worker·Queue별 메모리 관리
