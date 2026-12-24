# 21. 승인 원문 대조 결과 (Source Reconciliation)

- 승인 원문: `2026_patentDB_PRD.md` (SHA-256 `954302720264d77f15119ed0f9eb71b1537677d74c70faaf41a3b09da1a1b2a3`), 2026-12-24 소유자 승인 확인
- 대조 대상: `requirements.json` Q1~Q300 (원문 반영 전 상태: SOURCE_MISSING 56, APPROVED_OPTION_UNRESOLVED 241, CONFIRMED_TEXT 5)
- 도구: `scripts/reconcile_source.py` → `reports/source-reconciliation.json` (원문 문자열만 추출, 추정 없음)
- 결과: 300/300 원문 근거 확인, 등록부 응답 문자와 불일치 0건
- 반영: 2026-12-24 `requirements.json`·`01_REQUIREMENTS_REGISTER.md` 갱신. Q38은 소유자 결정으로 A(PatentDB 전용 ID) 확정. 아래 표의 "등록부 기존 상태"는 갱신 전 값

## 근거 유형

| 유형 | 건수 | 의미 |
|---|---:|---|
| USER_REPLY | 35 | Q1~Q35: 원문에 남은 사용자 답변 원문 |
| CONFIRMED_TABLE_v0.4 | 20 | Q36~Q55: 사용자 답변 원문은 없고, 원문 PRD v0.4 PART 1 확정표에 기재된 값 |
| CITED_LETTER | 13 | Q57~Q65, Q68~Q70, Q72: 사용자 답변 원문은 없고, 원문의 후속 PRD에서 `Qnn-X`로 인용된 선택지 |
| CITED_TEXT | 4 | Q56, Q66, Q67, Q71: 자유서술 답변으로, 원문 후속 PRD에서 인용된 내용 |
| RECOMMENDED_FORM_ACCEPTED | 228 | Q73~Q300: 권장안이 미리 채워진 답변 양식과 "권장안을 모두 확정" 기록 |

## 검토 필요 사항 (추정하지 않음)

1. **Q38 KIPRIS Plus ID 사용 범위**: 원문 확정표에는 "미확정"으로 기재됨. 2026-12-24 소유자가 A(PatentDB 전용 ID)로 확정.
2. **Q36~Q72**: 사용자 답변 문장 자체는 원문에 없고 후속 PRD의 재기술만 존재. 원문 전체를 승인했으므로 근거로 인정 가능하나, 등록부에는 근거 유형을 구분해 기록할 것을 제안.
3. **자유서술 답변 Q5, Q7, Q26**: Q26 "제안대로 진행"은 원문 Q26 본문의 제안을 가리킴. 선택지 문자로 환원하지 않음.
4. **Q3**: 답변 "C"와 함께 "applicationNumber가 primary key"라는 추가 진술 있음(권장안 B와 다름).
5. OPEN_ISSUES의 비문항 항목(전체 USPTO XML·실제 이미지 파일, 실제 API 인증·quota 검증)은 원문으로 해소되지 않음. 원문에 포함된 것은 XML 샘플(KIPRIS, US12674003)과 API 응답 샘플까지임.

## 문항별 대조표

| ID | 질문(원문 줄) | 확정 답변 | 선택지 의미(원문) | 근거(줄) | 등록부 기존 상태 |
|---|---|---|---|---|---|
| Q1 | 구축하려는 특허 DB의 예상 규모는 어느 정도인가요? (2030) | E | 1,000만 건 이상 | USER_REPLY (2278) | SOURCE_MISSING |
| Q2 | 특허문헌의 수집 방식은 무엇인가요? (2042) | D | 특정 기간의 특허문헌 전체 수집 | USER_REPLY (2279) | SOURCE_MISSING |
| Q3 | 특허 DB의 기본 저장 단위는 무엇인가요? (2054) | C applicationNumber가 primary key 입니다. | 출원번호 기준으로 하나의 Row에 공개·등록문헌을 함께 저장 | USER_REPLY (2280) | SOURCE_MISSING |
| Q4 | 공개특허와 등록특허 중 어떤 문헌을 수집하나요? (2067) | D | 등록문헌이 있으면 등록문헌, 없으면 공개문헌 | USER_REPLY (2281) | SOURCE_MISSING |
| Q5 | 미국 외 특허의 우선 수집 대상은 어디인가요? (2079) | 초기 개발에서는 US와 KR을 우선 검증한 후 JP, CN, EP, WO 등으로 확장 |  | USER_REPLY (2282) | SOURCE_MISSING |
| Q6 | 특허명세서의 언어는 어떻게 관리할까요? (2093) | A | 원문만 저장 | USER_REPLY (2283) | SOURCE_MISSING |
| Q7 | KIPRIS Plus에서 현재 사용 가능한 API 상품은 무엇인가요? (2107) | API 명세서(특허/실용 등록공보)는 다음과 같다 |  | USER_REPLY (2284) | SOURCE_MISSING |
| Q8 | 원본 XML 및 JSON도 별도로 저장할까요? (2117) | D | 원본 데이터를 압축하여 저장 | USER_REPLY (2303) | SOURCE_MISSING |
| Q9 | SQLite3 명세서 Column 내부의 저장 형식은 무엇인가요? (2128) | B | 문단번호를 포함한 JSON String | USER_REPLY (2304) | SOURCE_MISSING |
| Q10 | 원본 XML에 문단번호가 없다면 어떻게 처리할까요? (2138) | B | 문단 단위로 내부 문단번호 생성 | USER_REPLY (2305) | SOURCE_MISSING |
| Q11 | `rep_ind_Claim`의 정확한 의미는 무엇인가요? (2149) | C | 대표 독립항 하나 | USER_REPLY (2306) | SOURCE_MISSING |
| Q12 | `serialNumber`는 어떤 값인가요? (2162) | D | API에서 제공되는 Serial Number | USER_REPLY (2307) | SOURCE_MISSING |
| Q13 | 특허 도면은 어느 수준까지 처리할까요? (2172) | B | 전체 도면 페이지 수집 | USER_REPLY (2308) | SOURCE_MISSING |
| Q14 | 기존 30개 필드 외에 추가 필드를 허용할까요? (2184) | D | 기존 30개 필드는 유지하고 확장 Metadata를 별도 관리 | USER_REPLY (2309) | SOURCE_MISSING |
| Q15 | 세 DB는 어떤 방식으로 운영할 예정인가요? (2199) | F | Canonical JSON을 기준으로 세 DB에 독립적으로 적재 | USER_REPLY (2310) | SOURCE_MISSING |
| Q16 | 초기 수집 대상 기간 (4032) | D | 2020년 이후 | USER_REPLY (4356) | SOURCE_MISSING |
| Q17 | 초기 수집 시 날짜 기준 (4045) | B | 공개일 | USER_REPLY (4357) | SOURCE_MISSING |
| Q18 | 공개문헌과 등록문헌의 본문 저장 범위 (4059) | C | 최종 DB는 등록문헌 우선, 원본 저장소에는 두 문헌 모두 보존 | USER_REPLY (4358) | SOURCE_MISSING |
| Q19 | 등록문헌 전문 수집 실패 시 처리 (4071) | B | 공개문헌을 임시 저장하고 추후 등록문헌으로 교체 | USER_REPLY (4359) | SOURCE_MISSING |
| Q20 | 정정공보 처리 (4086) | D | 정정공보 원본 및 변경 이력을 보존하고 최종 DB에 반영 | USER_REPLY (4360) | SOURCE_MISSING |
| Q21 | KIPRIS Plus 전문 XML 제공 여부 (4099) | C | XML 및 PDF 모두 제공 | USER_REPLY (4361) | SOURCE_MISSING |
| Q22 | PDF 전문 처리 정책 (4113) | D | 서지정보와 청구항만 저장하고 전문은 추후 처리 | USER_REPLY (4363) | SOURCE_MISSING |
| Q23 | 대표 독립항 선정 기준 (4127) | C | API 지정 대표 독립항 우선, 없으면 첫 번째 독립항 | USER_REPLY (4364) | SOURCE_MISSING |
| Q24 | exemplaryClaim 저장 형태 (4139) | A | 대표 청구항 번호 | USER_REPLY (4365) | SOURCE_MISSING |
| Q25 | 생성 문단번호 Prefix (4152) | B | `detailedDescription-G0001` | USER_REPLY (4366) | SOURCE_MISSING |
| Q26 | 이미지 Argument 동작 방식 (4163) | 제안대로 진행 |  | USER_REPLY (4367) | SOURCE_MISSING |
| Q27 | 이미지 저장 형식 (4176) | C | 원본 및 PNG 모두 저장 | USER_REPLY (4368) | SOURCE_MISSING |
| Q28 | Thumbnail 처리 (4190) | B | API 대표도면 우선, 없으면 첫 번째 도면 사용 | USER_REPLY (4369) | SOURCE_MISSING |
| Q29 | SQLite3 및 DuckDB 파일 분할 (4201) | A | DB 종류별 단일 파일 | USER_REPLY (4370) | SOURCE_MISSING |
| Q30 | 원본 압축 저장 방식 (4212) | E | 파일 유형별 최적 압축 방식 적용 | USER_REPLY (4371) | SOURCE_MISSING |
| Q31 | Canonical JSON 물리적 저장 형식 (4224) | D | 압축 JSONL | USER_REPLY (4372) | SOURCE_MISSING |
| Q32 | 변경 이력 보존 정책 (4236) | D | 문헌 변경 이력과 주요 서지정보 변경 이력 유지 | USER_REPLY (4373) | SOURCE_MISSING |
| Q33 | 증분 업데이트 실행 주기 (4247) | E | Configuration으로 설정 | USER_REPLY (4374) | SOURCE_MISSING |
| Q34 | 특허 유형 수집 범위 (4259) | A | 모든 국가에서 특허만 수집 | USER_REPLY (4375) | SOURCE_MISSING |
| Q35 | 시스템 운영 환경 (4272) | C | Linux Server | USER_REPLY (4376) | SOURCE_MISSING |
| Q36 | KIPRIS Plus 기본 Rate Limit (6270) | Configuration 기반, 기본값 40 requests/sec |  | CONFIRMED_TABLE_v0.4 (6663) | SOURCE_MISSING |
| Q37 | KIPRIS Plus 일일 호출 제한 (6284) | 없음 |  | CONFIRMED_TABLE_v0.4 (6664) | SOURCE_MISSING |
| Q38 | KIPRIS Plus ID 사용 범위 (6296) | 미확정 |  | CONFIRMED_TABLE_v0.4 (6665) | SOURCE_MISSING |
| Q39 | 공개공보가 없는 등록특허 처리 (6307) | 등록일 보조 검색으로 추가 수집 |  | CONFIRMED_TABLE_v0.4 (6666) | SOURCE_MISSING |
| Q40 | 전문 XML 미확보 시 PDF 원본 저장 (6317) | 저장하지 않음 |  | CONFIRMED_TABLE_v0.4 (6667) | SOURCE_MISSING |
| Q41 | Specification JSON 타입 통일 (6332) | abstract는 String, 나머지는 JSON Object |  | CONFIRMED_TABLE_v0.4 (6668) | SOURCE_MISSING |
| Q42 | 복수 값 데이터 타입 (6354) | JSON Array |  | CONFIRMED_TABLE_v0.4 (6669) | SOURCE_MISSING |
| Q43 | 출원번호 표준 형식 (6368) | 국가 코드 포함 및 국가별 정규화 |  | CONFIRMED_TABLE_v0.4 (6670) | SOURCE_MISSING |
| Q44 | Family Information 구조 (6386) | 국가·출원번호·문헌번호·관계 유형 포함 JSON |  | CONFIRMED_TABLE_v0.4 (6671) | SOURCE_MISSING |
| Q45 | 특허 상태 관리 (6397) | 표준 상태는 currentStatus, 원본 상태는 Metadata |  | CONFIRMED_TABLE_v0.4 (6672) | SOURCE_MISSING |
| Q46 | 확장 Metadata 저장 위치 (6407) | 압축 JSONL 및 조회용 Metadata DB |  | CONFIRMED_TABLE_v0.4 (6673) | SOURCE_MISSING |
| Q47 | Graph DB용 추가 데이터 수집 범위 (6420) | Configuration에서 선택 |  | CONFIRMED_TABLE_v0.4 (6674) | SOURCE_MISSING |
| Q48 | drawingPath 저장 대상 (6434) | PNG 이미지 경로 |  | CONFIRMED_TABLE_v0.4 (6675) | SOURCE_MISSING |
| Q49 | Thumbnail 크기 정책 (6446) | 설정 가능, 기본 최대 1024px |  | CONFIRMED_TABLE_v0.4 (6676) | SOURCE_MISSING |
| Q50 | 초기 구축 완료 목표 기간 (6460) | 1개월 이내 |  | CONFIRMED_TABLE_v0.4 (6677) | SOURCE_MISSING |
| Q51 | Linux Server Hardware 사양 (6472) | WSL2 Ubuntu |  | CONFIRMED_TABLE_v0.4 (6678) | SOURCE_MISSING |
| Q52 | MongoDB 운영 방식 (6489) | 초기 단일 서버, 향후 확장 |  | CONFIRMED_TABLE_v0.4 (6679) | SOURCE_MISSING |
| Q53 | 초기 구축과 증분 업데이트 동시 수행 (6501) | 동시 수행 여부 설정 가능 |  | CONFIRMED_TABLE_v0.4 (6680) | SOURCE_MISSING |
| Q54 | MongoDB Document 크기 제한 초과 (6511) | 별도 Overflow Collection |  | CONFIRMED_TABLE_v0.4 (6681) | SOURCE_MISSING |
| Q55 | API 명세서 및 응답 샘플 확보 (6526) | 제공된 요청 및 응답 샘플 반영 |  | CONFIRMED_TABLE_v0.4 (6682) | SOURCE_MISSING |
| Q56 | 실제 명세서 전문 XML 제공 (8744) | Q56의 **KIPRIS Plus 실제 명세서 전문 XML 예시**를 확인했습니다. |  | CITED_TEXT (9067) | SOURCE_MISSING |
| Q57 | KIPRIS 전체 도면 확보 방식 (8763) | B | XML에 도면 다운로드 경로가 포함됨 | CITED_LETTER (9353) | APPROVED_OPTION_UNRESOLVED |
| Q58 | USPTO 전체 도면 확보 방식 (8775) | A | 전문 XML에 이미지 다운로드 경로 포함 | CITED_LETTER (9354) | APPROVED_OPTION_UNRESOLVED |
| Q59 | PDF 임시 다운로드 허용 여부 (8785) | C | Configuration에서 선택 | CITED_LETTER (9355) | APPROVED_OPTION_UNRESOLVED |
| Q60 | 삭제 청구항 처리 (8801) | A | 삭제 청구항을 allClaims에 포함 | CITED_LETTER (9356) | APPROVED_OPTION_UNRESOLVED |
| Q61 | CPC 구분 미제공 시 처리 (8813) | D | 전문 XML에서 구분을 확인한 후 저장 | CITED_LETTER (9352) | APPROVED_OPTION_UNRESOLVED |
| Q62 | applicantCountry 의미 (8826) | A | API에 명시된 출원인 국가만 저장 | CITED_LETTER (9437) | APPROVED_OPTION_UNRESOLVED |
| Q63 | assigneeName 의미 (8838) | C | 확인 가능한 현재 권리자 | CITED_LETTER (9438) | APPROVED_OPTION_UNRESOLVED |
| Q64 | briefSummary Section 정의 (8851) | D | 국가별 XML 구조에 따라 Mapping 규칙 설정 | CITED_LETTER (9439) | APPROVED_OPTION_UNRESOLVED |
| Q65 | 1개월 목표 범위 (8872) | A | 프로그램 개발 및 전체 데이터 구축을 포함한 1개월 | CITED_LETTER (9429) | APPROVED_OPTION_UNRESOLVED |
| Q66 | 저장장치 사양 (8883) | \| 현재 여유 공간 \| 50GB \| |  | CITED_TEXT (9425) | CONFIRMED_TEXT |
| Q67 | DB 기본 분할 모드 (8898) | 기본값은 기존 Q67에 따라 두 DB 모두 `COUNTRY_YEAR`입니다. |  | CITED_TEXT (10959) | CONFIRMED_TEXT |
| Q68 | 초기 Production 이미지 설정 (8909) | B | Text DB 먼저 구축하고 이미지는 후속 수집 | CITED_LETTER (9358) | APPROVED_OPTION_UNRESOLVED |
| Q69 | DB 적재 시점 (8922) | D | Configuration으로 선택 | CITED_LETTER (9357) | APPROVED_OPTION_UNRESOLVED |
| Q70 | 해외 국가별 KIPRIS API 명세 (8933) | D | US/KR 구축 이후 검토 | CITED_LETTER (9350) | APPROVED_OPTION_UNRESOLVED |
| Q71 | USPTO ODP Rate Limit (8948) | Q71에서 제공한 주간 1,200,000회 제한을 Patent File Wrapper Documents API 그룹에 적용합니다. |  | CITED_TEXT (13004) | CONFIRMED_TEXT |
| Q72 | KIPRIS SerialNumber 의미 (8959) | B | 문헌 고유 Serial Number인 경우에만 저장 | CITED_LETTER (9440) | APPROVED_OPTION_UNRESOLVED |
| Q73 | 특허 수집 작업의 실행 단위 (9496) | D | 국가 + 날짜 범위 + 데이터 종류 단위 | RECOMMENDED_FORM_ACCEPTED (9733) | APPROVED_OPTION_UNRESOLVED |
| Q74 | 수집 실행 모드 (9511) | D | 전체 수집 + 증분 수집 + 지정 범위 재수집 + 개별 특허 재수집 | RECOMMENDED_FORM_ACCEPTED (9735) | APPROVED_OPTION_UNRESOLVED |
| Q75 | 수집 진행 상태 저장 방식 (9522) | D | 별도의 관리용 SQLite3 DB에 저장 | RECOMMENDED_FORM_ACCEPTED (9737) | APPROVED_OPTION_UNRESOLVED |
| Q76 | 프로그램 비정상 종료 후 재실행 (9535) | D | 체크포인트와 개별 특허 처리 상태를 기준으로 미완료 작업만 재시작 | RECOMMENDED_FORM_ACCEPTED (9739) | APPROVED_OPTION_UNRESOLVED |
| Q77 | API 오류 발생 시 재시도 정책 (9546) | D | 오류 유형별 재시도 + Exponential Backoff + Jitter + Retry-After 적용 | RECOMMENDED_FORM_ACCEPTED (9741) | APPROVED_OPTION_UNRESOLVED |
| Q78 | 최대 API 재시도 횟수 (9559) | D | API 및 오류 유형별 설정 가능, 기본값 5회 | RECOMMENDED_FORM_ACCEPTED (9743) | APPROVED_OPTION_UNRESOLVED |
| Q79 | 최종 수집 실패 특허 처리 (9570) | D | 실패 전용 Queue에 등록하고 별도 재처리 기능 제공 | RECOMMENDED_FORM_ACCEPTED (9745) | APPROVED_OPTION_UNRESOLVED |
| Q80 | USPTO 주간 Rate Limit 운영 기준 (9581) | E | 설정 가능, 기본값 90% \| 1,080,000 | RECOMMENDED_FORM_ACCEPTED (9747) | APPROVED_OPTION_UNRESOLVED |
| Q81 | API 호출 한도 도달 시 처리 (9597) | D | 해당 API 작업 일시 중지 + 다른 작업 계속 + 한도 복구 후 자동 재개 | RECOMMENDED_FORM_ACCEPTED (9749) | APPROVED_OPTION_UNRESOLVED |
| Q82 | 중복 특허 수집 방지 방식 (9608) | E | 출원 단위와 개별 특허 문헌 단위를 분리하여 각각 중복 관리 | RECOMMENDED_FORM_ACCEPTED (9751) | APPROVED_OPTION_UNRESOLVED |
| Q83 | 기존 특허 데이터 변경 시 처리 (9622) | E | 설정에 따라 C 또는 D 선택, 기본값 C | RECOMMENDED_FORM_ACCEPTED (9753) | APPROVED_OPTION_UNRESOLVED |
| Q84 | 원본 API 응답 보존 정책 (9636) | E | 데이터 종류별 보존 정책 설정 가능 | RECOMMENDED_FORM_ACCEPTED (9755) | APPROVED_OPTION_UNRESOLVED |
| Q85 | 데이터 저장공간 부족 시 처리 (9650) | D | 경고·수집 중단 임계값을 각각 설정 가능 | RECOMMENDED_FORM_ACCEPTED (9757) | APPROVED_OPTION_UNRESOLVED |
| Q86 | 저장공간 부족 시 자동 정리 범위 (9670) | D | 임시 파일·캐시·보존기간 만료 원본 삭제, DB 및 최종 산출물은 보호 | RECOMMENDED_FORM_ACCEPTED (9759) | APPROVED_OPTION_UNRESOLVED |
| Q87 | 작업별 상태 관리 수준 (9681) | D | 수집·파싱·검증·적재·이미지 처리 상태 개별 관리 | RECOMMENDED_FORM_ACCEPTED (9761) | APPROVED_OPTION_UNRESOLVED |
| Q88 | API 요청 및 작업 로그 관리 (9694) | D | 구조화된 JSON 로그 + 관리 DB에 작업 요약 저장 | RECOMMENDED_FORM_ACCEPTED (9763) | APPROVED_OPTION_UNRESOLVED |
| Q89 | 로그 보존 기간 (9705) | D | 설정 가능, 기본값 30일 | RECOMMENDED_FORM_ACCEPTED (9765) | APPROVED_OPTION_UNRESOLVED |
| Q90 | 개별 특허 재처리 기능 (9716) | D | 재다운로드·재파싱·재검증·재적재·이미지 재처리를 개별 선택 가능 | RECOMMENDED_FORM_ACCEPTED (9767) | APPROVED_OPTION_UNRESOLVED |
| Q91 | 특허번호 원본 보존 방식 (9898) | C | 원본 특허번호와 정규화된 특허번호 모두 저장 | RECOMMENDED_FORM_ACCEPTED (10412) | APPROVED_OPTION_UNRESOLVED |
| Q92 | 특허 문헌 고유 식별자 생성 방식 (9910) | E | D 방식의 업무 식별자와 내부 DB용 ID를 함께 사용 | RECOMMENDED_FORM_ACCEPTED (10413) | APPROVED_OPTION_UNRESOLVED |
| Q93 | 출원 단위와 문헌 단위의 관계 (9929) | C | 출원·문헌 테이블 분리 및 관계 테이블 추가 | RECOMMENDED_FORM_ACCEPTED (10414) | APPROVED_OPTION_UNRESOLVED |
| Q94 | Kind Code 처리 (9941) | C | 원본 Kind Code와 정규화된 문헌 유형 저장 | RECOMMENDED_FORM_ACCEPTED (10415) | APPROVED_OPTION_UNRESOLVED |
| Q95 | 날짜 데이터 정규화 (9961) | D | 논리적 표준은 `YYYY-MM-DD`, DB별 적합한 자료형 사용 | RECOMMENDED_FORM_ACCEPTED (10416) | APPROVED_OPTION_UNRESOLVED |
| Q96 | 누락 데이터 처리 (9974) | D | `NULL` 저장 및 필요 시 누락 원인 별도 기록 | RECOMMENDED_FORM_ACCEPTED (10417) | APPROVED_OPTION_UNRESOLVED |
| Q97 | 원본에 없는 신규 필드 발견 시 처리 (9987) | D | JSON 필드에 저장하고 스키마 변경 검토 대상으로 등록 | RECOMMENDED_FORM_ACCEPTED (10418) | APPROVED_OPTION_UNRESOLVED |
| Q98 | 명세서 저장 형식 (10002) | E | Plain Text + HTML + 원본 XML 보존 정책 연동 | RECOMMENDED_FORM_ACCEPTED (10419) | APPROVED_OPTION_UNRESOLVED |
| Q99 | 명세서 Section 분리 방식 (10016) | D | 모든 Section과 하위 Section을 계층형으로 저장 | RECOMMENDED_FORM_ACCEPTED (10420) | APPROVED_OPTION_UNRESOLVED |
| Q100 | 국가별 Section 명칭 정규화 (10045) | C | 원본 명칭과 공통 Section 유형 모두 저장 | RECOMMENDED_FORM_ACCEPTED (10421) | APPROVED_OPTION_UNRESOLVED |
| Q101 | 명세서 문단번호 보존 (10069) | D | 원본 문단 ID, 문단번호, 문단 순서를 모두 저장 | RECOMMENDED_FORM_ACCEPTED (10422) | APPROVED_OPTION_UNRESOLVED |
| Q102 | 명세서 내 위첨자·아래첨자 처리 (10101) | D | HTML 태그 유지 및 Plain Text용 변환 별도 수행 | RECOMMENDED_FORM_ACCEPTED (10423) | APPROVED_OPTION_UNRESOLVED |
| Q103 | 명세서 내 목록 처리 (10118) | D | HTML 계층 구조와 Plain Text 목록 표현 모두 유지 | RECOMMENDED_FORM_ACCEPTED (10424) | APPROVED_OPTION_UNRESOLVED |
| Q104 | 명세서 내 도면 참조 처리 (10129) | D | 원본 표현 보존 + 도면번호 추출 + 실제 도면 연결 | RECOMMENDED_FORM_ACCEPTED (10425) | APPROVED_OPTION_UNRESOLVED |
| Q105 | XML에 정의되지 않은 태그 처리 (10142) | D | 내부 텍스트 추출 + 원본 구조 보존 + 미지원 태그 로그 기록 | RECOMMENDED_FORM_ACCEPTED (10426) | APPROVED_OPTION_UNRESOLVED |
| Q106 | 청구항 저장 단위 (10157) | D | 개별 청구항 + 전체 텍스트 조회 지원 + 청구항 관계 관리 | RECOMMENDED_FORM_ACCEPTED (10427) | APPROVED_OPTION_UNRESOLVED |
| Q107 | 독립항·종속항 판별 (10170) | D | API 및 XML 구조 우선, 텍스트 분석 보완 | RECOMMENDED_FORM_ACCEPTED (10428) | APPROVED_OPTION_UNRESOLVED |
| Q108 | 청구항 종속 관계 저장 (10181) | D | 별도 청구항 관계 테이블로 저장 | RECOMMENDED_FORM_ACCEPTED (10429) | APPROVED_OPTION_UNRESOLVED |
| Q109 | 복수 종속 청구항 처리 (10208) | C | 모든 참조 청구항 및 AND/OR 관계 보존 | RECOMMENDED_FORM_ACCEPTED (10430) | APPROVED_OPTION_UNRESOLVED |
| Q110 | 중첩된 `claim-text` 처리 (10220) | D | 계층·순서·줄바꿈·수식·이미지 참조 모두 보존 | RECOMMENDED_FORM_ACCEPTED (10431) | APPROVED_OPTION_UNRESOLVED |
| Q111 | 청구항 분석용 파생 데이터 (10233) | D | 독립항 수·종속항 수·전체 청구항 수·종속 깊이 등 계산 지원 | RECOMMENDED_FORM_ACCEPTED (10432) | APPROVED_OPTION_UNRESOLVED |
| Q112 | 화학 구조식 처리 (10250) | D | 이미지·본문 위치·화학식 ID·CDX/MOL 참조정보 보존 | RECOMMENDED_FORM_ACCEPTED (10433) | APPROVED_OPTION_UNRESOLVED |
| Q113 | 수학식 처리 (10272) | D | 원본 구조·텍스트·이미지 중 제공되는 형식을 보존 | RECOMMENDED_FORM_ACCEPTED (10434) | APPROVED_OPTION_UNRESOLVED |
| Q114 | 특허 명세서 내 표 처리 (10283) | D | HTML Table + 구조화된 JSON 변환 지원 | RECOMMENDED_FORM_ACCEPTED (10435) | APPROVED_OPTION_UNRESOLVED |
| Q115 | 서열 목록(Sequence Listing) 처리 (10303) | D | 참조정보 저장 + 파일 다운로드 및 상세 파싱 여부 설정 가능 | RECOMMENDED_FORM_ACCEPTED (10436) | APPROVED_OPTION_UNRESOLVED |
| Q116 | 본문 내 이미지 참조 처리 (10316) | D | 이미지 관리 데이터 연결 + HTML 렌더링 + 누락 상태 관리 | RECOMMENDED_FORM_ACCEPTED (10437) | APPROVED_OPTION_UNRESOLVED |
| Q117 | 이미지 파일 미확보 시 처리 (10329) | D | 이미지 누락 표시 + 텍스트 저장 + 이미지 별도 재처리 Queue 등록 | RECOMMENDED_FORM_ACCEPTED (10438) | APPROVED_OPTION_UNRESOLVED |
| Q118 | 파서 버전 관리 (10344) | D | 국가별 파서 버전 + 정규화 스키마 버전 저장 | RECOMMENDED_FORM_ACCEPTED (10439) | APPROVED_OPTION_UNRESOLVED |
| Q119 | 데이터 무결성 검증 (10357) | D | C + 청구항·도면·화학식 참조 무결성 검증 | RECOMMENDED_FORM_ACCEPTED (10440) | APPROVED_OPTION_UNRESOLVED |
| Q120 | 데이터 원본 추적성 (10370) | D | C + 원본 해시·파서 버전·정규화 버전·처리 작업 ID 저장 | RECOMMENDED_FORM_ACCEPTED (10441) | APPROVED_OPTION_UNRESOLVED |
| Q121 | SQLite3와 DuckDB의 역할 구분 (10756) | D | SQLite3는 운영·조회용, DuckDB는 분석용으로 구분 | RECOMMENDED_FORM_ACCEPTED (11370) | APPROVED_OPTION_UNRESOLVED |
| Q122 | 기준 데이터베이스(Source of Truth) (10767) | A | SQLite3 | RECOMMENDED_FORM_ACCEPTED (11371) | APPROVED_OPTION_UNRESOLVED |
| Q123 | SQLite3와 DuckDB 적재 방식 (10780) | B | SQLite3 적재 후 DuckDB 동기화 | RECOMMENDED_FORM_ACCEPTED (11372) | APPROVED_OPTION_UNRESOLVED |
| Q124 | DuckDB 동기화 시점 (10791) | D | 건수·시간·작업 완료 기준을 설정 가능하도록 구성 | RECOMMENDED_FORM_ACCEPTED (11373) | APPROVED_OPTION_UNRESOLVED |
| Q125 | DuckDB 적재 실패 처리 (10804) | D | SQLite3 데이터 유지·동기화 Queue 등록·정합성 검증 | RECOMMENDED_FORM_ACCEPTED (11374) | APPROVED_OPTION_UNRESOLVED |
| Q126 | 데이터베이스 재구성 기능 (10817) | D | 전체·국가·연도·테이블 단위 재구성 | RECOMMENDED_FORM_ACCEPTED (11375) | APPROVED_OPTION_UNRESOLVED |
| Q127 | COUNTRY_YEAR의 연도 기준 (10832) | D | 문헌 발행연도 | RECOMMENDED_FORM_ACCEPTED (11376) | APPROVED_OPTION_UNRESOLVED |
| Q128 | 데이터베이스 파일명 규칙 (10858) | D | 국가코드_연도 + 별도 스키마 버전 관리 | RECOMMENDED_FORM_ACCEPTED (11377) | APPROVED_OPTION_UNRESOLVED |
| Q129 | 데이터베이스 생성 시점 (10889) | C | 해당 국가·연도 데이터 최초 적재 시 생성 | RECOMMENDED_FORM_ACCEPTED (11378) | APPROVED_OPTION_UNRESOLVED |
| Q130 | 분할 DB 관리 방식 (10899) | D | Partition Registry 및 파일시스템 정합성 검증 | RECOMMENDED_FORM_ACCEPTED (11379) | APPROVED_OPTION_UNRESOLVED |
| Q131 | 연도가 확인되지 않는 특허 문헌 (10910) | D | UNKNOWN 분할에 임시 저장 후 재분류 | RECOMMENDED_FORM_ACCEPTED (11380) | APPROVED_OPTION_UNRESOLVED |
| Q132 | 분할 DB 간 통합 조회 (10926) | D | 국가·연도 선택 및 전체 통합 조회 지원 | RECOMMENDED_FORM_ACCEPTED (11381) | APPROVED_OPTION_UNRESOLVED |
| Q133 | 분할 방식 변경 지원 (10939) | D | 분할 모드 변경 및 검증 가능한 Migration 지원 | RECOMMENDED_FORM_ACCEPTED (11382) | APPROVED_OPTION_UNRESOLVED |
| Q134 | 내부 Primary Key 자료형 (10965) | E | 전역 업무 식별자와 로컬 INTEGER 병행 | RECOMMENDED_FORM_ACCEPTED (11383) | APPROVED_OPTION_UNRESOLVED |
| Q135 | 출원 고유 식별자(Application Key) (10979) | D | 국가별 번호 정규화 규칙을 적용한 국가코드 + 출원번호 | RECOMMENDED_FORM_ACCEPTED (11384) | APPROVED_OPTION_UNRESOLVED |
| Q136 | 문헌 고유 식별자(Document Key) (10995) | D | 국가코드 + 정규화 문헌번호 + Kind Code 및 예외 처리 | RECOMMENDED_FORM_ACCEPTED (11385) | APPROVED_OPTION_UNRESOLVED |
| Q137 | 분할 DB 간 출원·문헌 관계 (11013) | D | 전역 식별자 및 관리 DB의 경량 문헌 위치 인덱스 사용 | RECOMMENDED_FORM_ACCEPTED (11386) | APPROVED_OPTION_UNRESOLVED |
| Q138 | Foreign Key 정책 (11026) | D | DB 내부 제약조건 적용 및 분할 DB 간 논리적 무결성 검증 | RECOMMENDED_FORM_ACCEPTED (11387) | APPROVED_OPTION_UNRESOLVED |
| Q139 | 데이터 중복 방지 (11037) | D | 업무 식별자 UNIQUE + 원본 해시 + 변경 감지 | RECOMMENDED_FORM_ACCEPTED (11388) | APPROVED_OPTION_UNRESOLVED |
| Q140 | 복수 언어 데이터 저장 (11048) | D | 언어코드·원문 여부·번역 출처를 포함한 다국어 레코드 | RECOMMENDED_FORM_ACCEPTED (11389) | APPROVED_OPTION_UNRESOLVED |
| Q141 | 데이터 업데이트 방식 (11065) | D | 변경 필드 업데이트 및 하위 레코드 관계 정합성 유지 | RECOMMENDED_FORM_ACCEPTED (11390) | APPROVED_OPTION_UNRESOLVED |
| Q142 | 데이터 변경 이력 (11078) | D | 변경 이력 보존 수준을 설정 가능하도록 구성 | RECOMMENDED_FORM_ACCEPTED (11391) | APPROVED_OPTION_UNRESOLVED |
| Q143 | 데이터 삭제 방식 (11098) | D | 논리 삭제 기본, 명시적 물리 삭제 및 보존 정책 지원 | RECOMMENDED_FORM_ACCEPTED (11392) | APPROVED_OPTION_UNRESOLVED |
| Q144 | SQLite3 트랜잭션 단위 (11111) | D | 문헌 단위 원자성을 보장하는 Batch 트랜잭션 | RECOMMENDED_FORM_ACCEPTED (11393) | APPROVED_OPTION_UNRESOLVED |
| Q145 | Batch 적재 크기 (11124) | D | 설정 가능한 Batch 크기 및 메모리 제한 | RECOMMENDED_FORM_ACCEPTED (11394) | APPROVED_OPTION_UNRESOLVED |
| Q146 | 데이터베이스 인덱스 정책 (11150) | D | 필수 인덱스 및 선택적 분석 인덱스 구분 | RECOMMENDED_FORM_ACCEPTED (11395) | APPROVED_OPTION_UNRESOLVED |
| Q147 | 특허 전문 검색 (11165) | D | SQLite3 FTS5 기본 및 검색 모듈 확장 구조 | RECOMMENDED_FORM_ACCEPTED (11396) | APPROVED_OPTION_UNRESOLVED |
| Q148 | 명세서 중복 저장 최적화 (11193) | D | 문단·Section 기반 저장 및 전체 명세서 캐시 설정 | RECOMMENDED_FORM_ACCEPTED (11397) | APPROVED_OPTION_UNRESOLVED |
| Q149 | 데이터베이스 내 바이너리 파일 저장 (11206) | D | 외부 파일시스템 기본 및 선택적 BLOB 저장 지원 | RECOMMENDED_FORM_ACCEPTED (11398) | APPROVED_OPTION_UNRESOLVED |
| Q150 | 데이터베이스 스키마 변경 및 Migration (11219) | D | 버전별 Migration·사전 검증·복구 정책·변경 이력 | RECOMMENDED_FORM_ACCEPTED (11399) | APPROVED_OPTION_UNRESOLVED |
| Q151 | 물리적 파일 저장 구조 (11711) | D | SHA-256 기반 실제 파일 저장 + 문헌별 논리적 Manifest | RECOMMENDED_FORM_ACCEPTED (12564) | APPROVED_OPTION_UNRESOLVED |
| Q152 | 원본 파일명 관리 (11724) | D | 원본 파일명·정규화 파일명·물리적 저장 경로 모두 관리 | RECOMMENDED_FORM_ACCEPTED (12565) | APPROVED_OPTION_UNRESOLVED |
| Q153 | 파일 경로 저장 방식 (11735) | D | Storage Root 기준 상대 경로 및 경로 해석 모듈 | RECOMMENDED_FORM_ACCEPTED (12566) | APPROVED_OPTION_UNRESOLVED |
| Q154 | 파일 무결성 해시 (11748) | D | SHA-256 기본 및 제공되는 원본 체크섬 추가 검증 | RECOMMENDED_FORM_ACCEPTED (12567) | APPROVED_OPTION_UNRESOLVED |
| Q155 | 동일 파일 중복 제거 범위 (11759) | D | 전체 국가·연도·문헌 간 바이너리 중복 제거 | RECOMMENDED_FORM_ACCEPTED (12568) | APPROVED_OPTION_UNRESOLVED |
| Q156 | 문헌별 파일 Manifest (11772) | D | DB 기준 관리 및 JSON Manifest 생성·재생성 지원 | RECOMMENDED_FORM_ACCEPTED (12569) | APPROVED_OPTION_UNRESOLVED |
| Q157 | 원본 XML 및 JSON 저장 방식 (11789) | D | 압축 방식 설정 및 원본 데이터 복원 지원 | RECOMMENDED_FORM_ACCEPTED (12570) | APPROVED_OPTION_UNRESOLVED |
| Q158 | 원본 API 응답 보존 범위 (11810) | D | 성공 응답 보존 및 실패 응답 선택적 보존 | RECOMMENDED_FORM_ACCEPTED (12571) | APPROVED_OPTION_UNRESOLVED |
| Q159 | PDF 파일 처리 (11823) | D | 기존 Q59 정책을 유지하며 임시 처리·검증·예외 보존 설정 지원 | RECOMMENDED_FORM_ACCEPTED (12572) | APPROVED_OPTION_UNRESOLVED |
| Q160 | PDF 추출 실패 시 처리 (11850) | D | 임시 보존·재처리 Queue·보존 기간 설정 | RECOMMENDED_FORM_ACCEPTED (12573) | APPROVED_OPTION_UNRESOLVED |
| Q161 | 압축 패키지 처리 (11863) | D | 선택 추출·무결성 검증·원본 보존 정책 설정 | RECOMMENDED_FORM_ACCEPTED (12574) | APPROVED_OPTION_UNRESOLVED |
| Q162 | 원본 파일 변경 감지 (11876) | D | 제공되는 ETag·수정일·파일 크기·SHA-256 종합 비교 | RECOMMENDED_FORM_ACCEPTED (12575) | APPROVED_OPTION_UNRESOLVED |
| Q163 | 전체 도면 수집 방식 (11893) | D | 기존 Q57·Q58 정책 유지 및 국가별 Drawing Adapter 구성 | RECOMMENDED_FORM_ACCEPTED (12576) | APPROVED_OPTION_UNRESOLVED |
| Q164 | 도면 번호 및 순서 관리 (11914) | D | 원본 도면 번호·표시 순서·정규화 번호·하위 도면 관리 | RECOMMENDED_FORM_ACCEPTED (12577) | APPROVED_OPTION_UNRESOLVED |
| Q165 | 이미지 원본 형식 보존 (11938) | D | 원본 보존 및 필요 시 표시용 이미지 생성 | RECOMMENDED_FORM_ACCEPTED (12578) | APPROVED_OPTION_UNRESOLVED |
| Q166 | TIFF 이미지 처리 (11951) | D | 원본 TIFF 보존·페이지별 PNG 변환·캐시 관리 | RECOMMENDED_FORM_ACCEPTED (12579) | APPROVED_OPTION_UNRESOLVED |
| Q167 | 이미지 해상도 및 압축 정책 (11964) | D | 원본 유지 및 용도별 해상도·압축 설정 | RECOMMENDED_FORM_ACCEPTED (12580) | APPROVED_OPTION_UNRESOLVED |
| Q168 | 썸네일 생성 방식 (11984) | D | 생성 방식 설정 및 캐시 관리 | RECOMMENDED_FORM_ACCEPTED (12581) | APPROVED_OPTION_UNRESOLVED |
| Q169 | 대표 도면 선정 방식 (11997) | D | API 제공 대표 도면 우선·대체 규칙·사용자 지정 지원 | RECOMMENDED_FORM_ACCEPTED (12582) | APPROVED_OPTION_UNRESOLVED |
| Q170 | 이미지 수집 실패 처리 (12010) | D | 텍스트 적재·이미지 참조 유지·재처리 Queue 등록 | RECOMMENDED_FORM_ACCEPTED (12583) | APPROVED_OPTION_UNRESOLVED |
| Q171 | 화학 구조식 파일 관리 (12027) | D | 이미지·CDX·MOL 참조 및 확보 가능한 원본 파일 관리 | RECOMMENDED_FORM_ACCEPTED (12584) | APPROVED_OPTION_UNRESOLVED |
| Q172 | 수학식 파일 관리 (12053) | D | 제공되는 원본 표현·MathML·이미지·참조 모두 관리 | RECOMMENDED_FORM_ACCEPTED (12585) | APPROVED_OPTION_UNRESOLVED |
| Q173 | 표 내부 이미지 처리 (12066) | D | HTML Table·구조화 JSON·셀 위치·이미지 참조 연결 | RECOMMENDED_FORM_ACCEPTED (12586) | APPROVED_OPTION_UNRESOLVED |
| Q174 | 서열 목록 파일 관리 (12089) | D | ST.25·ST.26 구분·원본 참조·선택적 다운로드 및 파싱 | RECOMMENDED_FORM_ACCEPTED (12587) | APPROVED_OPTION_UNRESOLVED |
| Q175 | HTML 내 이미지 연결 방식 (12109) | D | 논리적 파일 참조 및 렌더링 시 실제 경로 해석 | RECOMMENDED_FORM_ACCEPTED (12588) | APPROVED_OPTION_UNRESOLVED |
| Q176 | OCR 지원 범위 (12135) | D | OCR 확장 인터페이스 및 선택적 실행 | RECOMMENDED_FORM_ACCEPTED (12589) | APPROVED_OPTION_UNRESOLVED |
| Q177 | 저장공간 임계값 (12152) | D | 단계별 경고·자동 정리·수집 제한·안전 중지 | RECOMMENDED_FORM_ACCEPTED (12590) | APPROVED_OPTION_UNRESOLVED |
| Q178 | 자동 파일 정리 정책 (12174) | D | 파일 유형·참조 여부·보존 기간·재생성 가능 여부 기반 정리 | RECOMMENDED_FORM_ACCEPTED (12591) | APPROVED_OPTION_UNRESOLVED |
| Q179 | 파일 무결성 및 정합성 검증 (12199) | D | 다운로드 시 검증·선택적 정기 검사·복구 Queue | RECOMMENDED_FORM_ACCEPTED (12592) | APPROVED_OPTION_UNRESOLVED |
| Q180 | 파일 수집 및 처리 설정 (12221) | D | 환경·국가·파일 유형별 설정 및 실행 시 Override | RECOMMENDED_FORM_ACCEPTED (12593) | APPROVED_OPTION_UNRESOLVED |
| Q181 | 기본 병렬 처리 모델 (12817) | D | Async I/O + Thread Pool + Process Pool 혼합 | RECOMMENDED_FORM_ACCEPTED (13841) | APPROVED_OPTION_UNRESOLVED |
| Q182 | CPU 및 RAM 자동 감지 (12830) | D | CPU·RAM·디스크 자동 감지 및 수동 Override | RECOMMENDED_FORM_ACCEPTED (13842) | APPROVED_OPTION_UNRESOLVED |
| Q183 | Worker 수 결정 방식 (12853) | D | 자동 산정·최대값 제한·수동 설정 | RECOMMENDED_FORM_ACCEPTED (13843) | APPROVED_OPTION_UNRESOLVED |
| Q184 | Worker 동적 조절 (12879) | D | CPU·RAM·Queue·API 응답·디스크 상태 기반 조절 | RECOMMENDED_FORM_ACCEPTED (13844) | APPROVED_OPTION_UNRESOLVED |
| Q185 | 작업 우선순위 (12892) | D | 우선순위 Queue 및 대기시간 기반 보정 | RECOMMENDED_FORM_ACCEPTED (13845) | APPROVED_OPTION_UNRESOLVED |
| Q186 | 국가별 병렬 수집 (12919) | D | 국가별 독립 Queue 및 전체 자원 제한 | RECOMMENDED_FORM_ACCEPTED (13846) | APPROVED_OPTION_UNRESOLVED |
| Q187 | HTTP Client 관리 (12936) | D | 데이터 소스별 Connection Pool 및 Keep-Alive | RECOMMENDED_FORM_ACCEPTED (13847) | APPROVED_OPTION_UNRESOLVED |
| Q188 | API 동시 요청 제한 (12949) | D | 전체·국가·API 그룹·Endpoint별 제한 | RECOMMENDED_FORM_ACCEPTED (13848) | APPROVED_OPTION_UNRESOLVED |
| Q189 | Rate Limiter 구현 (12970) | D | Token Bucket 및 기간별 호출량 제한 | RECOMMENDED_FORM_ACCEPTED (13849) | APPROVED_OPTION_UNRESOLVED |
| Q190 | USPTO ODP 주간 호출 제한 (12993) | D | 영구 호출량 기록·공유 API 그룹·안전 예산 관리 | RECOMMENDED_FORM_ACCEPTED (13850) | APPROVED_OPTION_UNRESOLVED |
| Q191 | KIPRIS Plus 호출 제한 (13028) | D | 서비스·API·인증키별 제한 및 사용량 기록 | RECOMMENDED_FORM_ACCEPTED (13851) | APPROVED_OPTION_UNRESOLVED |
| Q192 | API 호출량 집계 기준 (13057) | D | 전체 시도·성공·실패·재시도·차감 추정량 구분 | RECOMMENDED_FORM_ACCEPTED (13852) | APPROVED_OPTION_UNRESOLVED |
| Q193 | HTTP Timeout 설정 (13081) | D | 연결·읽기·전체 요청·파일 다운로드별 Timeout | RECOMMENDED_FORM_ACCEPTED (13853) | APPROVED_OPTION_UNRESOLVED |
| Q194 | API 응답 속도 저하 대응 (13103) | D | 응답 지연·429·503·Retry-After 기반 호출량 조절 | RECOMMENDED_FORM_ACCEPTED (13854) | APPROVED_OPTION_UNRESOLVED |
| Q195 | Queue 저장 방식 (13120) | D | 영구 작업 Queue + 제한된 메모리 Queue | RECOMMENDED_FORM_ACCEPTED (13855) | APPROVED_OPTION_UNRESOLVED |
| Q196 | Queue 최대 크기 (13146) | D | 작업 유형별 건수 및 메모리 사용량 제한 | RECOMMENDED_FORM_ACCEPTED (13856) | APPROVED_OPTION_UNRESOLVED |
| Q197 | Backpressure 정책 (13170) | D | 단계별 생산량 조절 및 상위 Pipeline 일시 정지 | RECOMMENDED_FORM_ACCEPTED (13857) | APPROVED_OPTION_UNRESOLVED |
| Q198 | 대용량 XML 처리 (13190) | D | 파일 크기 기반 DOM·Streaming 자동 선택 | RECOMMENDED_FORM_ACCEPTED (13858) | APPROVED_OPTION_UNRESOLVED |
| Q199 | 대용량 파일 다운로드 (13210) | D | Streaming Download·임시 파일·재개 가능 여부 확인 | RECOMMENDED_FORM_ACCEPTED (13859) | APPROVED_OPTION_UNRESOLVED |
| Q200 | 작업 간 데이터 전달 (13225) | D | 크기·유형 기반 객체 및 파일 참조 혼합 | RECOMMENDED_FORM_ACCEPTED (13860) | APPROVED_OPTION_UNRESOLVED |
| Q201 | SQLite3 Writer 구조 (13251) | D | 분할 DB별 Single Writer 및 전체 Writer 수 제한 | RECOMMENDED_FORM_ACCEPTED (13861) | APPROVED_OPTION_UNRESOLVED |
| Q202 | SQLite3 Journal 설정 (13275) | D | WAL 기본·Checkpoint 관리·환경별 설정 | RECOMMENDED_FORM_ACCEPTED (13862) | APPROVED_OPTION_UNRESOLVED |
| Q203 | SQLite3 Batch 적재 (13297) | D | 문헌 원자성 유지·건수·용량·시간 기반 Batch | RECOMMENDED_FORM_ACCEPTED (13863) | APPROVED_OPTION_UNRESOLVED |
| Q204 | DuckDB 동기화 성능 (13317) | D | 변경 이벤트 기반 증분 Batch 동기화 | RECOMMENDED_FORM_ACCEPTED (13864) | APPROVED_OPTION_UNRESOLVED |
| Q205 | DuckDB 메모리 및 Thread 설정 (13338) | D | RAM·CPU 기반 자동 설정 및 수동 Override | RECOMMENDED_FORM_ACCEPTED (13865) | APPROVED_OPTION_UNRESOLVED |
| Q206 | SSD I/O 관리 (13360) | D | DB·다운로드·압축·변환·분석 통합 I/O 관리 | RECOMMENDED_FORM_ACCEPTED (13866) | APPROVED_OPTION_UNRESOLVED |
| Q207 | 메모리 사용량 제한 (13389) | D | 시스템·프로세스·Worker·Queue별 메모리 관리 | RECOMMENDED_FORM_ACCEPTED (13867) | APPROVED_OPTION_UNRESOLVED |
| Q208 | 성능 지표 수집 (13409) | D | Pipeline·API·DB·자원·오류 통합 Metrics | RECOMMENDED_FORM_ACCEPTED (13868) | APPROVED_OPTION_UNRESOLVED |
| Q209 | Benchmark 및 성능 합격 기준 (13437) | D | 국가·문헌·파일·작업 유형별 Benchmark 및 회귀 테스트 | RECOMMENDED_FORM_ACCEPTED (13869) | APPROVED_OPTION_UNRESOLVED |
| Q210 | Graceful Shutdown (13465) | D | 단계별 안전 종료·제한시간·Checkpoint·재개 지원 | RECOMMENDED_FORM_ACCEPTED (13870) | APPROVED_OPTION_UNRESOLVED |
| Q211 | 기본 설정 파일 형식 (14079) | D | YAML 기본 및 내부 Typed Configuration | RECOMMENDED_FORM_ACCEPTED (15384) | APPROVED_OPTION_UNRESOLVED |
| Q212 | 설정 파일 분리 구조 (14096) | D | 기본·환경·기능·국가별 설정 분리 | RECOMMENDED_FORM_ACCEPTED (15385) | APPROVED_OPTION_UNRESOLVED |
| Q213 | 설정값 적용 우선순위 (14143) | D | 다단계 설정 병합 및 명시적 우선순위 | RECOMMENDED_FORM_ACCEPTED (15386) | APPROVED_OPTION_UNRESOLVED |
| Q214 | 설정 병합 방식 (14170) | D | Deep Merge 및 자료형별 병합 규칙 | RECOMMENDED_FORM_ACCEPTED (15387) | APPROVED_OPTION_UNRESOLVED |
| Q215 | 실행 환경 구분 (14193) | D | Development·Test·Benchmark·Production | RECOMMENDED_FORM_ACCEPTED (15388) | APPROVED_OPTION_UNRESOLVED |
| Q216 | 설정값 검증 (14213) | D | Schema·자료형·범위·상호 의존성 검증 | RECOMMENDED_FORM_ACCEPTED (15389) | APPROVED_OPTION_UNRESOLVED |
| Q217 | 설정 변경 적용 시점 (14238) | D | 설정 유형별 적용 시점 구분 | RECOMMENDED_FORM_ACCEPTED (15390) | APPROVED_OPTION_UNRESOLVED |
| Q218 | 설정 버전 및 Migration (14265) | D | 독립 Schema Version·Migration·백업 | RECOMMENDED_FORM_ACCEPTED (15391) | APPROVED_OPTION_UNRESOLVED |
| Q219 | API 인증정보 저장 방식 (14292) | D | OS Credential Store·환경변수·보호된 Secret 파일 | RECOMMENDED_FORM_ACCEPTED (15392) | APPROVED_OPTION_UNRESOLVED |
| Q220 | Secret Reference 표현 방식 (14314) | D | Provider별 Secret Reference | RECOMMENDED_FORM_ACCEPTED (15393) | APPROVED_OPTION_UNRESOLVED |
| Q221 | 인증정보 암호화 및 파일 보호 (14350) | D | OS 보안 저장소 우선·필요 시 표준 암호화 | RECOMMENDED_FORM_ACCEPTED (15394) | APPROVED_OPTION_UNRESOLVED |
| Q222 | 다중 API Key 관리 (14365) | D | Credential Registry 및 인증 범위별 호출량 관리 | RECOMMENDED_FORM_ACCEPTED (15395) | APPROVED_OPTION_UNRESOLVED |
| Q223 | 인증정보 오류 및 만료 대응 (14389) | D | 인증 범위별 작업 중지·알림·재개 | RECOMMENDED_FORM_ACCEPTED (15396) | APPROVED_OPTION_UNRESOLVED |
| Q224 | 로그 및 데이터 내 인증정보 마스킹 (14411) | D | 로그·오류·DB·Manifest·설정 Snapshot 통합 마스킹 | RECOMMENDED_FORM_ACCEPTED (15397) | APPROVED_OPTION_UNRESOLVED |
| Q225 | HTTP 및 TLS 보안 (14450) | D | HTTPS 기본·인증서 검증·예외 정책 관리 | RECOMMENDED_FORM_ACCEPTED (15398) | APPROVED_OPTION_UNRESOLVED |
| Q226 | API Endpoint 및 외부 URL 제한 (14476) | D | Domain·Scheme·Port·Redirect·IP 검증 | RECOMMENDED_FORM_ACCEPTED (15399) | APPROVED_OPTION_UNRESOLVED |
| Q227 | 외부 XML 보안 (14503) | D | XXE·Entity Expansion·외부 리소스·크기 제한 | RECOMMENDED_FORM_ACCEPTED (15400) | APPROVED_OPTION_UNRESOLVED |
| Q228 | JSON 및 API 응답 검증 (14544) | D | 응답 크기·Schema·자료형·오류 응답 통합 검증 | RECOMMENDED_FORM_ACCEPTED (15401) | APPROVED_OPTION_UNRESOLVED |
| Q229 | 압축파일 보안 (14570) | D | Zip Bomb·Path Traversal·Symlink·용량 통합 검증 | RECOMMENDED_FORM_ACCEPTED (15402) | APPROVED_OPTION_UNRESOLVED |
| Q230 | PDF·이미지·화학 구조식 파일 보안 (14597) | D | Magic Bytes·형식·크기·처리 격리·실행 방지 | RECOMMENDED_FORM_ACCEPTED (15403) | APPROVED_OPTION_UNRESOLVED |
| Q231 | SQL Injection 방지 (14627) | D | Parameterized Query 및 동적 식별자 Allowlist | RECOMMENDED_FORM_ACCEPTED (15404) | APPROVED_OPTION_UNRESOLVED |
| Q232 | SQLite3 및 DuckDB 접근 권한 (14653) | D | 모듈별 접근 정책·Read-only 연결·OS 권한 | RECOMMENDED_FORM_ACCEPTED (15405) | APPROVED_OPTION_UNRESOLVED |
| Q233 | 데이터베이스 및 파일 암호화 (14677) | D | OS 저장장치 암호화 우선·추가 암호화 선택 지원 | RECOMMENDED_FORM_ACCEPTED (15406) | APPROVED_OPTION_UNRESOLVED |
| Q234 | HTML 렌더링 보안 (14703) | D | Allowlist Sanitization·CSP·외부 리소스 차단 | RECOMMENDED_FORM_ACCEPTED (15407) | APPROVED_OPTION_UNRESOLVED |
| Q235 | 파일 경로 및 파일명 보안 (14735) | D | 경로 검증·Storage Root 격리·예약어 처리 | RECOMMENDED_FORM_ACCEPTED (15408) | APPROVED_OPTION_UNRESOLVED |
| Q236 | 외부 파일 및 프로그램 실행 제한 (14759) | D | 실행 Allowlist·Shell 금지·Timeout·자원 제한 | RECOMMENDED_FORM_ACCEPTED (15409) | APPROVED_OPTION_UNRESOLVED |
| Q237 | 설정 변경 이력 및 실행 Snapshot (14787) | D | 변경 이력·설정 Hash·Job별 Snapshot | RECOMMENDED_FORM_ACCEPTED (15410) | APPROVED_OPTION_UNRESOLVED |
| Q238 | 감사 로그 및 보안 이벤트 (14813) | D | 일반·감사·보안 로그 분리 및 구조화 | RECOMMENDED_FORM_ACCEPTED (15411) | APPROVED_OPTION_UNRESOLVED |
| Q239 | Python Dependency 관리 (14847) | D | 버전 고정·Lock File·취약점 검사·업데이트 검증 | RECOMMENDED_FORM_ACCEPTED (15412) | APPROVED_OPTION_UNRESOLVED |
| Q240 | 보안 정책 위반 및 복구 (14888) | D | 위험도별 격리·중지·감사·승인 기반 복구 | RECOMMENDED_FORM_ACCEPTED (15413) | APPROVED_OPTION_UNRESOLVED |
| Q241 | 테스트 계층 구성 (15588) | D | 다계층 테스트 및 목적별 독립 실행 | RECOMMENDED_FORM_ACCEPTED (16844) | APPROVED_OPTION_UNRESOLVED |
| Q242 | 테스트 프레임워크 (15612) | D | pytest 기반 통합 테스트 도구 구성 | RECOMMENDED_FORM_ACCEPTED (16845) | APPROVED_OPTION_UNRESOLVED |
| Q243 | 테스트 디렉터리 구조 (15635) | D | 계층·데이터 소스·Fixture별 분리 | RECOMMENDED_FORM_ACCEPTED (16846) | APPROVED_OPTION_UNRESOLVED |
| Q244 | 테스트 환경 격리 (15676) | D | DB·파일·인증정보·Queue·설정 전체 격리 | RECOMMENDED_FORM_ACCEPTED (16847) | APPROVED_OPTION_UNRESOLVED |
| Q245 | API 테스트 방식 (15701) | D | Mock·Replay·Contract·Live API 혼합 | RECOMMENDED_FORM_ACCEPTED (16848) | APPROVED_OPTION_UNRESOLVED |
| Q246 | Golden Dataset 구성 (15721) | D | 국가·문헌 유형·복잡도·예외 유형별 구성 | RECOMMENDED_FORM_ACCEPTED (16849) | APPROVED_OPTION_UNRESOLVED |
| Q247 | Golden Dataset 규모 (15748) | D | 테스트 목적별 단계적 확대 | RECOMMENDED_FORM_ACCEPTED (16850) | APPROVED_OPTION_UNRESOLVED |
| Q248 | 테스트 데이터 및 기대 결과 관리 (15771) | D | 원본·기대 결과·Hash·검증 이력 통합 관리 | RECOMMENDED_FORM_ACCEPTED (16851) | APPROVED_OPTION_UNRESOLVED |
| Q249 | 서지정보 검증 (15804) | D | 원본·정규화·필수값·출처 통합 검증 | RECOMMENDED_FORM_ACCEPTED (16852) | APPROVED_OPTION_UNRESOLVED |
| Q250 | 날짜 및 특허번호 검증 (15831) | D | 형식·의미·정규화·충돌·원본 보존 검증 | RECOMMENDED_FORM_ACCEPTED (16853) | APPROVED_OPTION_UNRESOLVED |
| Q251 | 출원인·권리자·발명자 검증 (15846) | D | 역할·순서·원본 필드·정규화 Mapping 검증 | RECOMMENDED_FORM_ACCEPTED (16854) | APPROVED_OPTION_UNRESOLVED |
| Q252 | IPC 및 CPC 검증 (15861) | D | 코드·버전·분류 역할·출처·중복 통합 검증 | RECOMMENDED_FORM_ACCEPTED (16855) | APPROVED_OPTION_UNRESOLVED |
| Q253 | 명세서 Section 검증 (15887) | D | Section·계층·순서·원본 태그·Mapping 검증 | RECOMMENDED_FORM_ACCEPTED (16856) | APPROVED_OPTION_UNRESOLVED |
| Q254 | 문단 및 인라인 XML 검증 (15912) | D | 문단·순서·인라인·참조·공백 통합 검증 | RECOMMENDED_FORM_ACCEPTED (16857) | APPROVED_OPTION_UNRESOLVED |
| Q255 | 청구항 검증 (15952) | D | 청구항 구조·계층·상태·참조 통합 검증 | RECOMMENDED_FORM_ACCEPTED (16858) | APPROVED_OPTION_UNRESOLVED |
| Q256 | 삭제 청구항 및 비연속 청구항 검증 (15977) | D | 삭제·취소·비연속 번호·참조 관계 통합 검증 | RECOMMENDED_FORM_ACCEPTED (16859) | APPROVED_OPTION_UNRESOLVED |
| Q257 | 표·수학식·화학식 검증 (16001) | D | 원본 구조·HTML·파일·참조 무결성 통합 검증 | RECOMMENDED_FORM_ACCEPTED (16860) | APPROVED_OPTION_UNRESOLVED |
| Q258 | 서열 목록 및 기타 부속 문서 검증 (16024) | D | 참조·파일·형식·Hash·상태 통합 검증 | RECOMMENDED_FORM_ACCEPTED (16861) | APPROVED_OPTION_UNRESOLVED |
| Q259 | 도면 및 이미지 검증 (16052) | D | 원본 참조·파일·순서·변환·품질 통합 검증 | RECOMMENDED_FORM_ACCEPTED (16862) | APPROVED_OPTION_UNRESOLVED |
| Q260 | 원본 파일 및 부속 파일 무결성 (16077) | D | Manifest·Hash·참조·저장 상태 통합 검증 | RECOMMENDED_FORM_ACCEPTED (16863) | APPROVED_OPTION_UNRESOLVED |
| Q261 | SQLite3 검증 (16103) | D | Schema·FK·FTS5·트랜잭션·분할·무결성 검증 | RECOMMENDED_FORM_ACCEPTED (16864) | APPROVED_OPTION_UNRESOLVED |
| Q262 | DuckDB 검증 (16127) | D | Schema·증분·삭제·집계·분할·동기화 검증 | RECOMMENDED_FORM_ACCEPTED (16865) | APPROVED_OPTION_UNRESOLVED |
| Q263 | 데이터 중복 및 Idempotency 검증 (16152) | D | 문헌·파일·Queue·이벤트·재처리 통합 검증 | RECOMMENDED_FORM_ACCEPTED (16866) | APPROVED_OPTION_UNRESOLVED |
| Q264 | 데이터 완전성 및 품질 평가 (16181) | D | 다차원 Data Quality 평가 및 상태 관리 | RECOMMENDED_FORM_ACCEPTED (16867) | APPROVED_OPTION_UNRESOLVED |
| Q265 | 오류 및 예외 상황 테스트 (16210) | D | Fault Injection 기반 전체 Pipeline 검증 | RECOMMENDED_FORM_ACCEPTED (16868) | APPROVED_OPTION_UNRESOLVED |
| Q266 | 강제 종료 및 장애 복구 테스트 (16236) | D | Pipeline 단계별 강제 종료 및 복구 검증 | RECOMMENDED_FORM_ACCEPTED (16869) | APPROVED_OPTION_UNRESOLVED |
| Q267 | 성능 및 장시간 안정성 테스트 (16260) | D | Benchmark·Stress·Soak·회귀 테스트 | RECOMMENDED_FORM_ACCEPTED (16870) | APPROVED_OPTION_UNRESOLVED |
| Q268 | 보안 테스트 (16285) | D | Phase 2.8 보안 정책 전체 자동 검증 | RECOMMENDED_FORM_ACCEPTED (16871) | APPROVED_OPTION_UNRESOLVED |
| Q269 | 테스트 자동화 및 결과 관리 (16316) | D | 자동 실행·Report·이력·회귀 비교 | RECOMMENDED_FORM_ACCEPTED (16872) | APPROVED_OPTION_UNRESOLVED |
| Q270 | Production Release Gate (16358) | D | 기능·정합성·보안·복구·성능 통합 합격 기준 | RECOMMENDED_FORM_ACCEPTED (16873) | APPROVED_OPTION_UNRESOLVED |
| Q271 | Python 지원 버전 (17084) | D | Python 3.12 기본 및 3.13 호환성 검증 | RECOMMENDED_FORM_ACCEPTED (18550) | APPROVED_OPTION_UNRESOLVED |
| Q272 | 운영체제 지원 범위 (17107) | D | Windows 우선 개발 및 Linux 호환 아키텍처 | RECOMMENDED_FORM_ACCEPTED (18551) | APPROVED_OPTION_UNRESOLVED |
| Q273 | 프로그램 설치 방식 (17128) | D | uv 기반 재현 가능한 설치 및 자동 초기화 | RECOMMENDED_FORM_ACCEPTED (18552) | APPROVED_OPTION_UNRESOLVED |
| Q274 | 프로젝트 패키징 방식 (17165) | D | pyproject.toml 기반 모듈형 Python Package | RECOMMENDED_FORM_ACCEPTED (18553) | APPROVED_OPTION_UNRESOLVED |
| Q275 | 배포 형태 (17208) | D | 초기 소스코드·Wheel 지원 및 추후 실행파일·Container 확장 | RECOMMENDED_FORM_ACCEPTED (18554) | APPROVED_OPTION_UNRESOLVED |
| Q276 | 사용자 인터페이스 (17233) | D | CLI 우선 및 GUI·Web UI 확장 가능 구조 | RECOMMENDED_FORM_ACCEPTED (18555) | APPROVED_OPTION_UNRESOLVED |
| Q277 | CLI 명령어 체계 (17253) | D | 수집·관리·검증·운영 전체 Subcommand 체계 | RECOMMENDED_FORM_ACCEPTED (18556) | APPROVED_OPTION_UNRESOLVED |
| Q278 | 초기 설정 방식 (17288) | D | Setup Wizard 및 비대화형 초기화 동시 지원 | RECOMMENDED_FORM_ACCEPTED (18557) | APPROVED_OPTION_UNRESOLVED |
| Q279 | Preflight Check (17324) | D | 전체 실행 조건 검사 및 위험도별 실행 제한 | RECOMMENDED_FORM_ACCEPTED (18558) | APPROVED_OPTION_UNRESOLVED |
| Q280 | CLI 실행 결과 및 반환 코드 (17354) | D | 표준 반환 코드·구조화 출력·로그·Job ID | RECOMMENDED_FORM_ACCEPTED (18559) | APPROVED_OPTION_UNRESOLVED |
| Q281 | 운영 실행 모드 (17395) | D | 수동·정기·증분·복구·유지보수 실행 | RECOMMENDED_FORM_ACCEPTED (18560) | APPROVED_OPTION_UNRESOLVED |
| Q282 | 스케줄링 방식 (17418) | D | OS Scheduler 우선 및 내부 Scheduler 확장 | RECOMMENDED_FORM_ACCEPTED (18561) | APPROVED_OPTION_UNRESOLVED |
| Q283 | 증분 수집 실행 주기 (17439) | D | 국가·데이터 소스별 독립 설정 | RECOMMENDED_FORM_ACCEPTED (18562) | APPROVED_OPTION_UNRESOLVED |
| Q284 | 중복 실행 및 프로세스 잠금 (17464) | D | 작업·국가·Partition·쓰기 자원별 잠금 | RECOMMENDED_FORM_ACCEPTED (18563) | APPROVED_OPTION_UNRESOLVED |
| Q285 | 백그라운드 실행 및 프로세스 관리 (17488) | D | Foreground·Background·Supervisor 통합 관리 | RECOMMENDED_FORM_ACCEPTED (18564) | APPROVED_OPTION_UNRESOLVED |
| Q286 | 운영 상태 모니터링 (17524) | D | Job·Worker·API·DB·Storage 통합 모니터링 | RECOMMENDED_FORM_ACCEPTED (18565) | APPROVED_OPTION_UNRESOLVED |
| Q287 | 운영 상태 표시 방식 (17550) | D | Terminal Dashboard·JSON·운영 Report | RECOMMENDED_FORM_ACCEPTED (18566) | APPROVED_OPTION_UNRESOLVED |
| Q288 | API 사용량 및 Rate Limit 운영 (17590) | D | Provider·API Group·기간별 Quota 통합 관리 | RECOMMENDED_FORM_ACCEPTED (18567) | APPROVED_OPTION_UNRESOLVED |
| Q289 | 운영 알림 방식 (17624) | D | 이벤트 기반 알림 및 채널별 Adapter | RECOMMENDED_FORM_ACCEPTED (18568) | APPROVED_OPTION_UNRESOLVED |
| Q290 | 운영 장애 심각도 및 대응 정책 (17648) | D | 심각도·영향 범위·자동 복구·승인 정책 | RECOMMENDED_FORM_ACCEPTED (18569) | APPROVED_OPTION_UNRESOLVED |
| Q291 | 백업 대상 (17674) | D | 데이터 중요도 및 재생성 가능성 기반 계층형 백업 | RECOMMENDED_FORM_ACCEPTED (18570) | APPROVED_OPTION_UNRESOLVED |
| Q292 | 백업 생성 방식 (17702) | D | DB별 안전한 Snapshot·Manifest·Hash 검증 | RECOMMENDED_FORM_ACCEPTED (18571) | APPROVED_OPTION_UNRESOLVED |
| Q293 | 백업 주기 및 보존 기간 (17724) | D | 저장공간 기반 계층형 백업 및 보존 정책 | RECOMMENDED_FORM_ACCEPTED (18572) | APPROVED_OPTION_UNRESOLVED |
| Q294 | 복구 방식 (17748) | D | Job·문헌·Partition·DB·전체 시스템 선택 복구 | RECOMMENDED_FORM_ACCEPTED (18573) | APPROVED_OPTION_UNRESOLVED |
| Q295 | 프로그램 업데이트 및 버전 관리 (17793) | D | 독립 버전 관리 및 검증된 업데이트·Rollback | RECOMMENDED_FORM_ACCEPTED (18574) | APPROVED_OPTION_UNRESOLVED |
| Q296 | DB Migration 운영 (17829) | D | Versioned Migration·사전 검증·백업·재개·Rollback | RECOMMENDED_FORM_ACCEPTED (18575) | APPROVED_OPTION_UNRESOLVED |
| Q297 | SSD 저장공간 관리 (17878) | D | 동적 용량 관리·임계치·안전 중지·정리 정책 | RECOMMENDED_FORM_ACCEPTED (18576) | APPROVED_OPTION_UNRESOLVED |
| Q298 | 로그 Rotation 및 데이터 보존 (17931) | D | 로그 유형별 Rotation·압축·보존·감사 정책 | RECOMMENDED_FORM_ACCEPTED (18577) | APPROVED_OPTION_UNRESOLVED |
| Q299 | 정기 유지보수 및 운영 문서 (17958) | D | 자동 유지보수·검증·재처리·운영 Runbook | RECOMMENDED_FORM_ACCEPTED (18578) | APPROVED_OPTION_UNRESOLVED |
| Q300 | 최종 PRD 및 개발 산출물 체계 (18004) | D | 통합 PRD·개발 명세·Schema·테스트·AI 개발 지침 패키지 | RECOMMENDED_FORM_ACCEPTED (18579) | APPROVED_OPTION_UNRESOLVED |
