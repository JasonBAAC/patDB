# 필드 매핑

- KIPRIS `patentCpcInfo`: `CooperativepatentclassificationNumber` → raw_code 및 공백 제거 code, `CooperativepatentclassificationDate` → raw_version 및 괄호 제거 version, 원본 순서 보존 [Q55-KR-CPC]. 출원 Row에는 정리된 code를 응답 순서대로, 동일 code 중복을 제거해 하나의 셀 `cpc`에 `|`로 결합 [DEC-009] (예: `H04L1/0009|H04W72/042`). 원본 응답과 code·version 목록은 `application_dataset`에 보존. CPC가 바뀌면 Row의 새 Revision을 만들고 이전 Revision의 부속 파일·관계 정보를 이어받는다.
- KIPRIS 전문 XML(`KR_OpenPatent`) Path: 원문 9100~9120 Mapping 적용 (`parser.parse_kipris`). applicationNumber `KR_ApplicationInformation/KR_ApplicationNumber`, publicationNumber `KR_OpenNumber`, publicationDate `KR_OpenDate`, inventionTitle `description/invention-title`, abstract `abstract/summary`, allClaims `claims/claim`, drawingPath `drawings/figure/img`, thumbnailPath `abstract/abstract-figure/p/img`. Kind Code는 `KR_DocumentType` 괄호 안 값만 사용, 없으면 NULL (원문 7.2). 날짜는 숫자 연·월·일만 읽어 `YYYY-MM-DD`로 정규화 [Q95-D].
- CPC 주·부분류: API가 구분을 제공하지 않으면 전문 XML에서 확인한 후 저장 [Q61-D]. XML에서도 확인되지 않을 때만 NULL. 구현: USPTO XML은 `main-cpc`→MAIN, `further-cpc`→FURTHER (원문 9261~9262, `parser.cpc_roles`). KIPRIS XML의 CPC 구분 Tag는 원문에서 확인되지 않아 NULL 유지.
- applicantCountry: API에 명시된 출원인 국가만 저장 [Q62-A].
- assigneeName: 확인 가능한 현재 권리자 [Q63-C].
- serialNumber: API에서 제공되는 Serial Number [Q12-D] 중 KIPRIS는 문헌 고유 Serial Number인 경우에만 저장 [Q72-B].
- 국가별 30개 필드 상세 Mapping은 원문 PART 6(KIPRIS)·PART 11(USPTO)을 따른다.
