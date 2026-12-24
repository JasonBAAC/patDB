# Changelog

2026-12-22 v1.0-rc1: 확인 가능한 Phase 3 설계 통합, 요구사항 상태 분리, 최소 DDL 및 설정 후보 추가. 기존 Golden Dataset 합계 정정.
2026-12-24: 승인 원문 2026_patentDB_PRD.md 추가 및 Q1~Q300 대조. requirements.json·요구사항 등록부를 원문 근거로 갱신(Q38=A 소유자 확정). Phase 산출물을 reports/로 이동.
2026-12-24: 소유자 결정 DEC-001(MongoDB 유지), DEC-002(저장 단위 Q3-C, Q93 대체) 등록부 반영.
2026-12-24: 소유자 결정 DEC-003~007 반영(세 DB 독립 적재, Canonical 보존, Linux/WSL2, DB 파일 분할, Specification JSON). Q29·Q123·Q272 대체.
2026-12-24: DEC-004 Raw 원본 보존으로 확장(Q86 일부 수정), DEC-007 abstract 포함 JSON 통일(Q41 일부 수정).
2026-12-24: 설계 문서 docs/00·02~20을 확정 요구사항과 DEC-001~007 기준으로 갱신, 추적성 매트릭스 재생성(미연결 0건). partition_year_basis=DOCUMENT_PUBLICATION_YEAR(Q127-D).
2026-12-24: README를 Linux/WSL2 기준 설치·운영 안내로 갱신(DEC-005). Phase 이력은 보존.
2026-12-24: CPC role Q61-D(USPTO main-cpc/further-cpc) 구현, 디스크 5단계 판정 및 doctor 보고 추가.
2026-12-24: Canonical append-only 압축 JSONL 저장소(canonical.py) 추가. Job 상태 대응표, MongoDB 적재기 연기, 디스크 단계 대응 보류 결정 기록.
2026-12-24: SQLite 저장소를 출원번호 키(DEC-008, US18123456)로 전환. 등록문헌 우선 선택, application_document·application_dataset 추가, 기존 문헌 키 Partition 거부.
2026-12-24: Canonical→DuckDB 독립 적재기(duckdb_loader.py) 추가.
2026-12-24: KIPRIS 공개특허 XML 파서(parse_kipris) 추가, KIPRIS CPC를 Row의 cpc 셀(| 구분)로 병합(DEC-009).
2026-12-24: 수집 Pipeline의 Canonical 기록(publish_current), Canonical→SQLite 적재기(load_sqlite), 실제 KIPRIS XML Fixture 추가.
2026-12-24: sync_partition(SQLite outbox→DuckDB 동기화)·outbox·stream_reconcile·mirror_assets·CLI sync 제거, mirror_report를 Canonical 대조 점검으로 교체.
2026-12-24: KR 문헌 수집 Pipeline(kr_pipeline.collect_kr, CLI collect-kr --live --limit) 및 실제 HTTP 전송(api.HttpTransport, Q225-D·Q226-D) 추가. 기본은 차단.
2026-12-24: KIPRIS 공개일 검색 docsStart 규칙 실측 반영(1부터 세는 Record 위치, Page 30건, SearchStartNumber=docsStart-1).
2026-12-24: KIPRIS 전문파일정보 실제 요소 이름(fullTextFileInfo) 허용, collect-kr Report는 특허 목록 대신 건수 표시.
2026-12-24: KIPRIS 등록공보(KR_RegisterPatent) 파싱, 일부 전문만 파싱된 출원은 PARTIAL로 재시도, 실제 등록·공개공보 Fixture 추가.
2026-12-25: DEC-010(KIPRIS_ACCESS_KEY), DEC-011(KR_PublicationDate=등록공보 발행일), DEC-012(배치 최대 100건, collect-kr --repeat) 반영.
2026-12-25: CLI 실패 메시지에 CoreError 코드 이름 표시(예: CoreError(API)).
2026-12-25: KIPRIS PCT 국내단계 본문(PCTPatentCAFDOC) 지원, EUC-KR 선언 파일을 CP949로 복호화, 기타 최상위 요소 보존.
2026-12-25: 저장된 원본에서 KR 문헌 다시 파싱(reparse_kr, CLI reparse), CLI load(적재+점검) 추가.
2026-12-25: 2026-01-12 공개분(특허 691건) 수집·적재, OPEN_ISSUES 정리, 작업 인계 문서(reports/SESSION_2026-12-25.md) 추가.
