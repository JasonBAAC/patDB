# Blockers

- ~~Q1~56 원문 및 Q57~65, Q68~70, Q72 선택지 의미, Q73~300 권장안 원문 미확보.~~ 해소(2026-12-24): 승인 원문 `2026_patentDB_PRD.md`로 Q1~Q300 대조 완료(`docs/21_SOURCE_RECONCILIATION.md`). Q38은 원문상 미확정이었으며 소유자가 A(PatentDB 전용 ID)로 확정.
- 전체 USPTO XML 및 실제 이미지/화학구조 파일 미확보. (원문에는 KIPRIS·US12674003 XML 샘플과 API 응답 샘플만 포함)
- API 실제 인증, HTTPS, quota reset 및 해외 API 계약 미검증.
- 분할 연도(Q127-D 문헌 발행연도)·적재 시점(Q69-D) 해소, 설계 문서 반영 완료(2026-12-24). 전체 DDL(MongoDB 포함) 미확정.
- SQLite 저장소는 출원번호 키(DEC-008)·등록문헌 우선 선택으로 전환됨(2026-12-24). KIPRIS CPC는 Row의 `cpc` 셀로 병합(DEC-009), KR 공개특허 XML 파서 구현(2026-12-24). 실제 KIPRIS XML 원본(1020140022331)으로 파서 검증 완료. 수집 Pipeline의 Canonical 기록, Canonical→DuckDB·SQLite 적재기 구현(2026-12-24). KR 수집 Pipeline(`collect-kr`) 구현, `sync_partition` 제거(2026-12-24). KR 등록공보 XML(`KR_RegisterPatent`) 실제 응답으로 확인·파서 반영(2026-12-24, 발행일 필드는 DEC-011로 확정). 남은 사항: KR 수집 Pipeline 실제 API 검증 일부 완료(공개일 검색 Page 구조·docsStart 의미 실측 2026-12-24), 전문파일정보·다운로드 실제 응답 실측. 2015-09-03 공개분 전체 수집(2026-12-25): 특허 511건 중 481 성공·3 부분·27 보류, 실패 0. 보류·부분 30건은 PCT 본문(PCTPatentCAFDOC)·CP949 글자 미지원 때문이었고 파서 수정 후 내려받은 814개 파일 모두 파싱됨(다음 실행에서 재시도), KIPRIS HTTPS 지원 미확인(현재 HTTP 예외). 인증키 환경변수는 `KIPRIS_ACCESS_KEY`로 통일(DEC-010).
- 구현과 확정 요구사항 불일치: 세 DB 독립 적재(DEC-003)는 Canonical 저장소만 구현, DB별 적재기 미구현(현재 SQLite→DuckDB 동기화), MongoDB 미구현(소유자 결정으로 연기), CPC role은 USPTO만 구현(KIPRIS XML 구분 Tag 원문 미확인), 디스크 5단계는 판정·보고만 구현(단계별 대응은 소유자 결정으로 보류), Job 상태명은 구현 유지·대응표 기록(소유자 결정).
- 실제 프로그램 및 테스트 미구현.
- 이전 Golden Dataset 합계 오류: 열거된 목표 합계는 125건(기존 표기 120건).
