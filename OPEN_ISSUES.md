# Blockers / Open Issues

최종 갱신: 2026-12-25. 진행 요약은 `reports/SESSION_2026-12-25.md`.

## 해소됨

- ~~Q1~56 원문 및 Q57~65, Q68~70, Q72 선택지 의미, Q73~300 권장안 원문 미확보.~~ 해소(2026-12-24): 승인 원문 `2026_patentDB_PRD.md`로 Q1~Q300 대조 완료(`docs/21_SOURCE_RECONCILIATION.md`). Q38은 원문상 미확정이었으며 소유자가 A(PatentDB 전용 ID)로 확정.
- ~~분할 연도·적재 시점 미정~~ 해소(2026-12-24): Q127-D 문헌 발행연도, Q69-D 설정 선택. 설계 문서 반영.
- ~~SQLite→DuckDB outbox 동기화~~ 제거(2026-12-24): 세 DB 독립 적재(DEC-003) 중 Canonical→SQLite·DuckDB 적재기 구현(`load_sqlite`·`load_duckdb`, CLI `load`), `sync_partition` 제거.
- ~~KR 수집 Pipeline 미구현~~ 해소: `collect-kr`(KIPRIS Plus 실제 API, `--live`·배치 최대 100건·`--repeat`, DEC-012). 실측 반영: docsStart 규칙, 전문파일정보 요소 `fullTextFileInfo`, 등록공보 `KR_RegisterPatent`(발행일 `KR_PublicationDate`, DEC-011), PCT 본문 `PCTPatentCAFDOC`, EUC-KR 선언 파일의 CP949 글자.
- ~~KIPRIS 실제 인증·응답 미검증~~ 해소(KIPRIS만): 2015-09-03 공개분 특허 511건, 2026-01-12 공개분 특허 691건 전체 수집(실패 0). 인증키 환경변수 `KIPRIS_ACCESS_KEY`(DEC-010).
- ~~CPC 병합 규칙 미정~~ 해소: KIPRIS CPC를 Row의 `cpc` 셀에 `|` 구분(DEC-009).
- ~~실제 프로그램 및 테스트 미구현~~ 해소: 테스트 387개 통과(2026-12-25).

## 남은 사항

- **저장 용량**: 출원 1건이 수집 DB·SQLite 적재·DuckDB 적재·Canonical에 각각 저장되고, 문헌 payload가 본문 텍스트와 XML을 함께 담아 2026년 문헌은 건당 약 140KB. 1,202건에 `workspace/db` 978MB. 원문 목표 1,000만 건·50GB 예산과 맞지 않음. 적재 테이블 위치(SQLite는 수집 테이블과 같은 파일)·payload 형식은 PROPOSED이므로 규모 확대 전 결정 필요.
- **Canonical 기록 성능**: append마다 기존 Segment 전체를 읽음(PROPOSED). 재파싱 511건에 약 5분. 출원별 최신 Revision 색인 등 개선 필요.
- KIPRIS HTTPS 지원 미확인(현재 `plus.kipris.or.kr`만 HTTP 예외, Q225-D).
- USPTO: 전체 XML·실제 이미지/화학구조 파일 미확보, 실제 API(인증, quota reset, 해외 API 계약) 미검증. 원문에는 US12674003 XML 샘플과 API 응답 샘플만 포함. USPTO 문헌은 `reparse` 대상 아님.
- 전체 DDL(MongoDB 포함) 미확정. MongoDB 적재기 미구현(소유자 결정으로 연기).
- 구현과 확정 요구사항의 나머지 차이: CPC role은 USPTO만 구현(KIPRIS XML 구분 Tag 원문 미확인), 디스크 5단계는 판정·보고만(단계별 대응은 소유자 결정으로 보류), Job 상태명은 구현 유지·대응표 기록(소유자 결정).
- 영향 검토 대상: Q82·Q84·Q98·Q122·Q124·Q125·Q135~Q137·Q148·Q158·Q204.
- 이전 Golden Dataset 합계 오류: 열거된 목표 합계는 125건(기존 표기 120건).
