# 필드 매핑

- KIPRIS `patentCpcInfo`: `CooperativepatentclassificationNumber` → raw_code 및 공백 제거 code, `CooperativepatentclassificationDate` → raw_version 및 괄호 제거 version, 원본 순서 보존 [Q55-KR-CPC].
- CPC 주·부분류: API가 구분을 제공하지 않으면 전문 XML에서 확인한 후 저장 [Q61-D]. XML에서도 확인되지 않을 때만 NULL. 구현: USPTO XML은 `main-cpc`→MAIN, `further-cpc`→FURTHER (원문 9261~9262, `parser.cpc_roles`). KIPRIS XML의 CPC 구분 Tag는 원문에서 확인되지 않아 NULL 유지.
- applicantCountry: API에 명시된 출원인 국가만 저장 [Q62-A].
- assigneeName: 확인 가능한 현재 권리자 [Q63-C].
- serialNumber: API에서 제공되는 Serial Number [Q12-D] 중 KIPRIS는 문헌 고유 Serial Number인 경우에만 저장 [Q72-B].
- 국가별 30개 필드 상세 Mapping은 원문 PART 6(KIPRIS)·PART 11(USPTO)을 따른다.
