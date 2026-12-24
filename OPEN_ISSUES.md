# Blockers

- ~~Q1~56 원문 및 Q57~65, Q68~70, Q72 선택지 의미, Q73~300 권장안 원문 미확보.~~ 해소(2026-12-24): 승인 원문 `2026_patentDB_PRD.md`로 Q1~Q300 대조 완료(`docs/21_SOURCE_RECONCILIATION.md`). Q38은 원문상 미확정이었으며 소유자가 A(PatentDB 전용 ID)로 확정.
- 전체 USPTO XML 및 실제 이미지/화학구조 파일 미확보. (원문에는 KIPRIS·US12674003 XML 샘플과 API 응답 샘플만 포함)
- API 실제 인증, HTTPS, quota reset 및 해외 API 계약 미검증.
- 전체 DB 스키마, 적재 시점, 분할 연도 미확정. (원문 근거: Q67 COUNTRY_YEAR, Q69-D Configuration 선택. 상세 설계 반영 여부 미대조)
- 실제 프로그램 및 테스트 미구현.
- 이전 Golden Dataset 합계 오류: 열거된 목표 합계는 125건(기존 표기 120건).
