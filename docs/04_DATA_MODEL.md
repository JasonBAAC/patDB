# 공통 데이터 모델

- 저장 단위: 출원번호(applicationNumber) PK 기준 하나의 Row에 공개·등록문헌을 함께 저장 [Q3-C][DEC-002]. 출원·문헌 테이블 분리 [Q93-C]는 대체됨. Q82(중복 관리)·Q135~Q137(Application/Document Key, 분할 DB 간 관계)은 DEC-002 기준으로 영향 검토 필요.
- 출원번호: 국가 코드 포함 및 국가별 정규화 [Q43]. 키 형식은 구분자 없는 `US18123456`·`KR1020050050026` [DEC-008] (원문 2705·7149). 공백·`/`·`,`·`-`를 제거하고 Kind Code는 붙이지 않으며, 그 밖의 형식은 거부한다 (`core.normalize_application_number`).
- 문헌 선택: 등록문헌 우선, 공개문헌은 등록문헌이 없을 때만 Row의 본문 [Q4-D] (원문 PART 5.4). 문서 유형은 XML Root Tag로 판정 (`us-patent-grant`→GRANT, `us-patent-application`→PUBLICATION). 수집된 모든 문헌의 번호·Kind·선택 여부는 `application_document`에 기록 (PROPOSED). KIPRIS CPC 같은 출원 단위 Dataset은 `application_dataset`에 별도 보관 (PROPOSED). 원본·정규화 번호 모두 저장 [Q91-C]. Kind Code 원본과 정규화 문헌 유형 저장 [Q94-C].
- 필드: 기존 30개 필드 유지, 확장 Metadata 별도 관리 [Q14-D] (압축 JSONL 및 조회용 Metadata DB [Q46]).
- Specification Column: abstract 포함 JSON 타입으로 통일 [Q9-B][Q41][DEC-007]. 문단번호 포함 [Q9-B], 없으면 문단 단위 생성 [Q10-B], 생성 Prefix 예 `detailedDescription-G0001` [Q25-B]. Q98(Plain Text+HTML+원본 XML)·Q148(문단·Section 기반 저장)은 영향 검토.
- 청구항: rep_ind_Claim은 대표 독립항 하나 [Q11-C], API 지정 우선·없으면 첫 독립항 [Q23-C], exemplaryClaim은 대표 청구항 번호 [Q24-A].
- 복수 값은 JSON Array [Q42]. Family는 국가·출원번호·문헌번호·관계 유형 JSON [Q44]. 표준 상태 currentStatus, 원본 상태는 Metadata [Q45].
- 날짜: 논리 표준 `YYYY-MM-DD`, DB별 자료형 [Q95-D]. 누락은 NULL과 누락 원인 기록 [Q96-D].
- 분할 연도: 문헌 발행연도 [Q127-D] (`partition_year_basis: DOCUMENT_PUBLICATION_YEAR`). 연도 미확인은 UNKNOWN 분할 후 재분류 [Q131-D].
- 추적성: 원본 해시·파서 버전·정규화 버전·작업 ID 저장 [Q120-D].

## 관련 확정 요구사항 (등록부 발췌)

- [Q92-E] 특허 문헌 고유 식별자 생성 방식: D 방식의 업무 식별자와 내부 DB용 ID를 함께 사용
- [Q97-D] 원본에 없는 신규 필드 발견 시 처리: JSON 필드에 저장하고 스키마 변경 검토 대상으로 등록
- [Q134-E] 내부 Primary Key 자료형: 전역 업무 식별자와 로컬 INTEGER 병행
- [Q138-D] Foreign Key 정책: DB 내부 제약조건 적용 및 분할 DB 간 논리적 무결성 검증
- [Q140-D] 복수 언어 데이터 저장: 언어코드·원문 여부·번역 출처를 포함한 다국어 레코드
- [Q141-D] 데이터 업데이트 방식: 변경 필드 업데이트 및 하위 레코드 관계 정합성 유지
- [Q142-D] 데이터 변경 이력: 변경 이력 보존 수준을 설정 가능하도록 구성
