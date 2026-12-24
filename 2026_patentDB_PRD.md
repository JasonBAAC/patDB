
특허문헌 Database를 구축하는 Project를 진행하려고 해. 목적은 특허의 본문 정보(text, image)를 DB화하여 다양한 특허 Task에 활용(예시, RAG DB, Graph DB 구축 등)할 기본자료로 활용하기 위함이야.
다음의 전체 단계를 상세히 설명해 주고, 불명확한 점은 나를 인터뷰하여 내용을 보완해 줘.
아직은 python으로 코드는 구현하지는 말고, 단계별로 자세한 PRD를 작성해줘.


# 특허문헌 정보를 받아오는 방식은 다음과 같다.

## 소스는 다음의 두 곳이다.
### Kipris Plus의 API 서비스와 USPTO ODP의 API 서비스이다.
### USPTO ODP에서는 미국(US) 특허문헌 정보만을 받아온다.
### Kipris Plus에서는 대한민국(KR) 특허문헌 정보 및 미국 외 국가들의 특허문헌 정보를 받아온다. 
### 각 API Key 값은 dotenv를 이용하여 환경변수 처리해 줘.

## 받아오는 항목(필드)은 다음과 같다.
### USPTO ODP에서 받아오는 특허(Utility Patent)문헌의 항목은 다음과 같다.
   applicationNumber **
   applicationType
   applicationDate
   applicantName
   applicantCountry
   currentStatus
   publicationNumber
   publicationDate
   patentNumber
   grantDate
   ptaDays
   assigneeName
   familyInfo
   cpcMain
   cpcFurther
   cpcSearched
   numberOfClaims
   numberOfFigures
   exemplaryClaim
   inventionTitle
   abstract
   allClaims
   rep_ind_Claim
   briefSummary
   detailedDescription
   briefSummaryBackground
   briefSummarySummary
   drawingPath
   thumbnailPath
   serialNumber(if any)

### Kipris Plus에서 받아오는 특허문헌의 항목도 위의 USPTO ODP로부터의 항목과 같다.


# 받아온 정보를 저장하는 방식은 다음과 같다.

## 다음의 세 곳 DB에 적재한다.
### SQLite3를 이용하여 파일에 적재한다.
### DuckDB를 이용하여 파일에 적재한다.
### MongoDB에 적재한다.

## 적재/저장하는 형태는 다음과 같다.
### 적재/저장 방식은 필드 형태 저장과 JSON 형태 저장의 두가지이다.
### 필드 형태 저장은 위 특허문헌 항목을 제목으로 하는 COLUMN에 호출된 값을 저장한다.
### JSON 형태 저장은 다음 형식을 따른다(각 Document).
{
   "app":{
      "applicationNumber":"____",
      "applicationType":"____",
      "applicationDate":"____",
      "applicantName":"____",
      "applicantCountry":"____",
      "currentStatus":"____",
      "publicationNumber":"____",
      "publicationDate":"____",
      "patentNumber":"____",
      "grantDate":"____",
      "ptaDays":"____",
      "assigneeName":"____",
      "familyInfo":"____"
   },
   "class":{
      "cpcMain":"____",
      "cpcFurther":"____",
      "cpcSearched":"____"
   },
   "meta":{
      "numberOfClaims":"____",
      "numberOfFigures":"____",
      "exemplaryClaim":"____",
      "inventionTitle":"____"
   },
   "specification":{
      "abstract":"____",
      "allClaims":"____",
      "rep_ind_Claim":"____",
      "briefSummary":"____",
      "detailedDescription":"____",
      "briefSummaryBackground":"____",
      "briefSummarySummary":"____"
   },
   "image":{
      "drawingPath":"____",
      "thumbnailPath":"____"
   },
   "serialNumber":"____"
}
### specification 내의 항목은 원본 xml 내용에 문장번호나 문단번호가 들어있다면, 해당 key 값과 문단번호 값을 조합하여 내부 key 값으로 설정하고, 그 내용을 value값에 표시한다. (예시: {"detailedDescription": "____"}  => {"detailedDescription": {"detailedDescription-0001": "____", "detailedDescription-0002": "____"}}


### SQLite3의 각 Table은 두자리 국가 코드(예시, KR, US 등)로 구성하고, 각 국가 Table에는 받아오는 항목(필드)를 각 COLUMN별로 ROW 단위로 적재한다(특허명세서의 본문 필드도 마찬가지).
### DuckDB의 각 Table은 두자리 국가 코드(예시, KR, US 등)로 구성하고, 각 국가 Table에는 받아오는 항목(필드) 중 기본 서지정보는 COLUMN별로, Specification 내용 필드는 JSON 형태로 구성하여 단일 COLUMN에 ROW 단위로 적재한다.
### MongoDB의 각 Collection은 두자리 국가 코드(예시, KR, US 등)로 구성하고, 각 국가 Collection에는 Document 단위로 적재한다.

# ==========================================================================================


# 특허문헌 통합 Database 구축 Project
## Product Requirements Document (PRD) v0.1

현재 요청하신 내용을 바탕으로 **Patent Document Database 구축 프로젝트**의 전체 아키텍처, 데이터 수집, 정규화, XML Parsing, 이미지 처리, DB 적재, 데이터 검증 및 운영 관리까지 단계별 PRD를 작성하겠습니다.

단순히 API에서 특허 데이터를 호출하여 DB에 저장하는 프로그램이 아니라, 향후 다양한 특허 분석 및 AI Application에서 공통으로 사용할 수 있는 **Patent Data Foundation**을 구축하는 것을 목표로 설계하였습니다.

아직 Python 코드는 구현하지 않으며, 이번 단계에서는 요구사항 정의와 설계에 집중하겠습니다.

확정되지 않은 요구사항은 **[협의 필요]**, 제가 추가로 제안하는 설계는 **[설계 제안]**으로 표시하겠습니다. 마지막에는 요구사항을 구체화하기 위한 인터뷰 항목을 정리하겠습니다.

---

# 1. Project Overview

## 1.1 프로젝트 기본 정보

| 구분 | 내용 |
|---|---|
| Project Name | Patent Document Database |
| Project 약칭 | PatentDB (가칭) |
| 문서 버전 | PRD v0.1 |
| 개발 언어 | Python (향후 구현) |
| 데이터 소스 | KIPRIS Plus API, USPTO ODP API |
| 데이터 대상 | 국내외 특허문헌 |
| 데이터 유형 | Structured Text, XML, JSON, Image |
| Database | SQLite3, DuckDB, MongoDB |
| API 인증 관리 | dotenv 기반 환경변수 |
| 주요 목적 | 특허 분석 및 AI 활용을 위한 공통 데이터 기반 구축 |
| 현재 단계 | 요구사항 정의 및 시스템 설계 |

## 1.2 프로젝트 목적

국가별로 상이한 특허 데이터의 제공 형식, XML 구조, 필드명 및 이미지 형식을 통합하고, 표준화된 특허문헌 데이터베이스를 구축한다.

구축된 Database는 특정 Application에 종속되지 않고, 다양한 특허 관련 Task의 원천 데이터로 활용할 수 있어야 한다.

| 활용 분야 | 세부 활용 목적 |
|---|---|
| RAG Database | 특허명세서 기반 질의응답 |
| Vector Database | 특허문헌 및 문단 단위 Embedding |
| Graph Database | 특허 간 인용, Family, 출원인, 기술 관계 분석 |
| Patent Search | 키워드 및 Semantic Search |
| Patent Classification | 기술 분류 및 CPC 기반 분석 |
| Patent Landscape | 기술 동향 및 경쟁사 분석 |
| Claim Analysis | 독립항·종속항 분석 및 구성요소 추출 |
| Claim Chart | 특허 청구항과 제품·기술 간 비교 |
| Patent Summarization | 특허문헌 자동 요약 |
| Multimodal RAG | 특허 도면 및 본문 통합 검색 |
| Similarity Analysis | 유사 특허문헌 검색 |
| Patent Monitoring | 신규 공개·등록 및 상태 변경 모니터링 |
| LLM Dataset | 특허 특화 AI 학습 및 평가용 데이터 구축 |

## 1.3 프로젝트 범위

이번 프로젝트의 범위는 특허 데이터의 수집부터 저장 및 검증까지로 정의한다.

| 기능 | 개발 범위 |
|---|---|
| API 연동 | 포함 |
| 특허문헌 검색 및 수집 | 포함 |
| 원본 XML 및 JSON 확보 | 포함 |
| 특허명세서 Parsing | 포함 |
| 특허 도면 수집 | 포함 |
| 국가별 데이터 정규화 | 포함 |
| SQLite3 적재 | 포함 |
| DuckDB 적재 | 포함 |
| MongoDB 적재 | 포함 |
| 중복 데이터 관리 | 포함 |
| 데이터 업데이트 | 포함 |
| 데이터 품질 검증 | 포함 |
| 수집 이력 및 오류 관리 | 포함 |
| Vector Embedding 생성 | 후속 프로젝트 |
| RAG Application 구현 | 후속 프로젝트 |
| Graph DB 구축 | 후속 프로젝트 |
| 특허 검색 GUI | 협의 필요 |
| LLM 기반 특허 분석 | 후속 프로젝트 |

**핵심 설계 원칙은 원천 데이터 구축 영역과 실제 특허 분석 Application 영역을 분리하는 것이다.**

---

# 2. 전체 시스템 Architecture

## 2.1 Logical Architecture

```text
┌──────────────────────────────────────────────┐
│               Data Input Layer               │
│                                              │
│  Application No. / Publication No.           │
│  Patent No. / Search Query / Input File      │
└──────────────────────┬───────────────────────┘
                       │
                       ▼
┌──────────────────────────────────────────────┐
│              Country Routing Layer           │
│                                              │
│       US             KR / Other Countries   │
└────────┬───────────────────────┬─────────────┘
         │                       │
         ▼                       ▼
┌─────────────────┐    ┌─────────────────────┐
│   USPTO ODP     │    │     KIPRIS Plus     │
│   API Adapter   │    │     API Adapter     │
└────────┬────────┘    └──────────┬──────────┘
         │                        │
         └────────────┬───────────┘
                      ▼
┌──────────────────────────────────────────────┐
│               Raw Data Layer                 │
│                                              │
│    Original XML / JSON / Image / Metadata   │
└──────────────────────┬───────────────────────┘
                       ▼
┌──────────────────────────────────────────────┐
│             Parsing & Processing             │
│                                              │
│  Bibliographic Parser                        │
│  Specification Parser                       │
│  Claim Parser                                │
│  Classification Parser                       │
│  Image Processor                             │
│  Family Information Parser                   │
└──────────────────────┬───────────────────────┘
                       ▼
┌──────────────────────────────────────────────┐
│            Data Normalization Layer          │
│                                              │
│  Standard Field Mapping                      │
│  Paragraph / Claim ID Generation             │
│  Data Type Conversion                        │
│  Canonical Patent JSON                       │
└──────────────────────┬───────────────────────┘
                       ▼
┌──────────────────────────────────────────────┐
│               Validation Layer               │
│                                              │
│  Schema / Completeness / Duplicate Check     │
└──────────────────────┬───────────────────────┘
                       ▼
┌──────────────────────────────────────────────┐
│              Database Load Layer             │
│                                              │
│   SQLite3         DuckDB         MongoDB     │
│   Flat Fields     Hybrid         JSON Doc    │
└──────────────────────┬───────────────────────┘
                       ▼
┌──────────────────────────────────────────────┐
│            Downstream Applications           │
│                                              │
│  RAG / Vector DB / Graph DB / Patent Search  │
│  Claim Analysis / Multimodal AI              │
└──────────────────────────────────────────────┘
```

## 2.2 Architecture 핵심 설계 원칙

### ① 데이터 수집과 저장의 분리

API 호출 결과를 곧바로 DB에 적재하지 않는다.

API에서 확보한 데이터를 Parsing하고 표준 JSON 구조로 변환한 후, 이를 각 DB의 저장 방식에 맞게 변환한다.

### ② Single Canonical Data Model

**[설계 제안]**

SQLite3, DuckDB, MongoDB에 각각 독립적인 데이터 변환 로직을 구현하지 않고, 공통 표준 데이터 모델(Canonical Data Model)을 사용한다.

```text
USPTO 원본 데이터 ──┐
                    ├── Standard Patent JSON
KIPRIS 원본 데이터 ─┘           │
                               ├── SQLite3 Writer
                               ├── DuckDB Writer
                               └── MongoDB Writer
```

이를 통해 세 DB에 적재된 특허 정보의 일관성을 확보한다.

### ③ 원본 데이터 보존

**[설계 제안]**

API로부터 확보한 원본 XML, JSON, 이미지 파일을 별도로 보존한다.

향후 Parsing 방식이나 DB Schema가 변경되더라도 API를 다시 호출하지 않고 원본 데이터를 재처리할 수 있도록 한다.

### ④ 국가별 확장성 확보

국가별 특허 데이터 형식이 다르더라도 DB에 적재되는 최종 필드명과 데이터 구조는 동일하게 유지한다.

### ⑤ 특허문헌의 구조적 정보 보존

특허명세서를 단순한 하나의 Text로만 저장하지 않는다.

문단번호, 청구항번호, 도면번호 등의 정보를 보존하여 향후 RAG 및 Graph DB에서 참조할 수 있도록 한다.

---

# 3. 전체 개발 단계 정의

프로젝트를 다음 14개 단계로 구분한다.

| Phase | 단계 | 주요 산출물 |
|---|---|---|
| 01 | 프로젝트 환경 설정 | 환경변수 및 Configuration |
| 02 | 특허 입력 및 식별 | 표준 특허 식별정보 |
| 03 | API 연동 및 검증 | API Adapter 및 필드 매핑표 |
| 04 | 원본 데이터 수집 | Raw XML, JSON, Image |
| 05 | 표준 데이터 모델 정의 | Canonical JSON Schema |
| 06 | 서지정보 Parsing | 정규화된 서지정보 |
| 07 | 명세서 Parsing | 문단 단위 명세서 데이터 |
| 08 | 청구항 Parsing | 청구항 및 독립항 정보 |
| 09 | 이미지 처리 | 도면 및 Thumbnail |
| 10 | 데이터 정규화 및 검증 | Validated Patent Document |
| 11 | Database 구축 및 적재 | SQLite3, DuckDB, MongoDB |
| 12 | 중복 및 업데이트 관리 | Upsert 및 Version 관리 |
| 13 | Batch Processing 및 운영 | 수집 이력, 오류, 재처리 |
| 14 | 통합 테스트 및 확장성 검증 | 최종 검증 결과 |

---

# 4. Phase 01. 프로젝트 환경 설정

## 4.1 목적

API 인증정보, DB 연결정보, 저장 경로 및 프로그램 실행 환경을 소스코드와 분리하여 관리한다.

## 4.2 프로젝트 Directory 구조

**[설계 제안]**

```text
PatentDB/
│
├── .env
├── .env.example
├── .gitignore
├── README.md
├── pyproject.toml
│
├── config/
│   ├── settings.yaml
│   ├── country_codes.yaml
│   ├── field_mapping.yaml
│   └── api_config.yaml
│
├── src/
│   ├── api/
│   │   ├── uspto/
│   │   └── kipris/
│   │
│   ├── parsers/
│   │   ├── bibliographic/
│   │   ├── specification/
│   │   ├── claims/
│   │   └── images/
│   │
│   ├── models/
│   ├── normalizers/
│   ├── validators/
│   │
│   ├── database/
│   │   ├── sqlite/
│   │   ├── duckdb/
│   │   └── mongodb/
│   │
│   ├── pipelines/
│   └── utils/
│
├── data/
│   ├── input/
│   ├── raw/
│   ├── processed/
│   ├── images/
│   ├── failed/
│   └── export/
│
├── db/
│   ├── patent.sqlite3
│   └── patent.duckdb
│
├── schemas/
│   └── patent_schema.json
│
├── logs/
├── tests/
└── docs/
    ├── PRD/
    ├── API/
    └── DataDictionary/
```

## 4.3 환경변수 정의

API Key 및 DB 연결정보는 `.env` 파일을 이용하여 관리한다.

| 환경변수 | 설명 |
|---|---|
| USPTO_ODP_API_KEY | USPTO ODP 인증 Key |
| KIPRIS_PLUS_API_KEY | KIPRIS Plus 인증 Key |
| MONGODB_URI | MongoDB 연결 URI |
| MONGODB_DATABASE | MongoDB Database 명칭 |
| SQLITE_DB_PATH | SQLite3 파일 경로 |
| DUCKDB_DB_PATH | DuckDB 파일 경로 |
| RAW_DATA_PATH | 원본 데이터 저장 경로 |
| IMAGE_DATA_PATH | 이미지 저장 경로 |
| LOG_PATH | Log 저장 경로 |
| API_TIMEOUT | API 응답 대기시간 |
| API_MAX_RETRIES | API 최대 재시도 횟수 |

## 4.4 보안 요구사항

| ID | 요구사항 |
|---|---|
| ENV-001 | API Key를 Python 소스코드에 직접 작성하지 않는다. |
| ENV-002 | `.env` 파일은 Git 관리 대상에서 제외한다. |
| ENV-003 | `.env.example`에는 실제 인증정보를 포함하지 않는다. |
| ENV-004 | Log에 API Key 및 MongoDB 인증정보를 기록하지 않는다. |
| ENV-005 | 실행 시 필수 환경변수의 존재 여부를 검증한다. |
| ENV-006 | 저장 경로를 변경하더라도 소스코드 수정이 필요하지 않아야 한다. |

## 4.5 완료 기준

API 인증정보 및 DB 설정정보를 소스코드와 독립적으로 변경할 수 있고, 필수 환경변수 누락 시 프로그램이 명확한 오류 메시지를 제공해야 한다.

---

# 5. Phase 02. 특허 입력 및 식별

## 5.1 입력 방식

**[협의 필요]**

특허 데이터를 수집하기 위한 입력 방식을 다음과 같이 제안한다.

| 입력 방식 | 입력 예시 | 설명 |
|---|---|---|
| Application Number | US 18/123,456 | 출원번호 기반 |
| Publication Number | US20240123456A1 | 공개번호 기반 |
| Patent Number | US12345678B2 | 등록번호 기반 |
| CSV | patents.csv | 대량 특허 목록 |
| Excel | patents.xlsx | 대량 특허 목록 |
| JSON | patents.json | 시스템 간 데이터 연계 |
| Search Query | CPC, Applicant 등 | 검색 조건 기반 |
| Date Range | 특정 공개일 구간 | 기간별 일괄 수집 |

초기 MVP에서는 특허번호 기반 단건 수집과 CSV·Excel 기반 대량 수집을 우선 구현하는 것을 제안한다.

## 5.2 국가 Routing

| 국가 코드 | 대상 | API Source |
|---|---|---|
| US | 미국 | USPTO ODP |
| KR | 대한민국 | KIPRIS Plus |
| JP | 일본 | KIPRIS Plus |
| CN | 중국 | KIPRIS Plus |
| EP | 유럽특허청 | KIPRIS Plus |
| WO | PCT 국제공개 | KIPRIS Plus |
| TW | 대만 | KIPRIS Plus |
| DE | 독일 | KIPRIS Plus |
| 기타 | 기타 국가 및 특허청 | KIPRIS Plus 지원 범위 내 |

EP와 WO는 엄밀하게는 국가 코드가 아닌 특허청 또는 국제기구 코드이다. 따라서 내부적으로는 `countryCode`를 사용하더라도 의미상 **Publication Authority Code**로 정의하는 것을 권장한다.

## 5.3 특허번호 정규화

동일한 특허번호가 여러 형태로 입력될 수 있으므로 정규화 절차가 필요하다.

| 원본 입력 예시 | 정규화 예시 |
|---|---|
| US 18/123,456 | US18123456 |
| 18/123,456 | US18123456 |
| KR 10-2024-0012345 | KR1020240012345 |
| US 2024/0123456 A1 | US20240123456A1 |
| US 12,345,678 B2 | US12345678B2 |

정규화된 번호와 함께 원본 번호도 보존하는 것을 권장한다. 실제 정규화 규칙은 국가별 번호 체계에 따라 정의해야 한다.

## 5.4 특허문헌의 Unique Key

사용자가 `applicationNumber`에 `**` 표시를 하였으므로 이를 중요 식별 필드로 간주하였다.

다만 출원번호와 특허문헌번호는 서로 다른 개념이다.

```text
하나의 Application
        │
        ├── 공개특허문헌 A1
        │
        ├── 등록특허문헌 B2
        │
        └── 정정특허문헌 등
```

동일한 출원번호라도 공개문헌과 등록문헌의 청구항 및 명세서가 서로 다를 수 있다.

따라서 다음 세 가지 식별정보를 구분하는 것을 제안한다.

| 식별정보 | 역할 | 예시 |
|---|---|---|
| applicationNumber | 출원 단위 식별 | US18123456 |
| documentId | 문헌 단위 식별 | US20240123456A1 |
| serialNumber | 프로젝트 내부 관리번호 | P000000001 |

### 저장 단위 비교

| 구분 | 출원 단위 저장 | 문헌 단위 저장 |
|---|---|---|
| Primary Key | applicationNumber | documentId |
| 동일 출원 공개·등록문헌 | 하나의 Row | 별도의 Row |
| 청구항 변경 보존 | 별도 처리 필요 | 가능 |
| 데이터 중복 | 상대적으로 적음 | 상대적으로 많음 |
| 특허 이력 분석 | 제한적 | 유리 |
| Claim Analysis | 최신 청구항 중심 | 문헌별 분석 가능 |
| RAG 활용 | 단순 | 문헌별 출처 관리 가능 |
| Graph DB 활용 | 출원 중심 | 출원·문헌 관계 표현 가능 |

**[설계 제안] 문헌 단위 저장 방식을 권장한다.**

다만 이 부분은 전체 DB 구조를 결정하는 핵심 사항이므로 인터뷰를 통해 확정해야 한다.

---

# 6. Phase 03. API 연동 및 검증

## 6.1 API Adapter 설계

두 API의 응답 구조가 다르므로 각각 독립적인 Adapter를 구성한다.

| Adapter | 역할 |
|---|---|
| USPTO Adapter | 미국 특허 데이터 수집 |
| KIPRIS Adapter | 대한민국 및 미국 외 특허 데이터 수집 |
| Common API Client | Timeout, Retry, Rate Limit 등 공통 처리 |
| Country Router | 국가별 API 선택 |
| Response Handler | 응답 검증 및 오류 분류 |

## 6.2 USPTO ODP 데이터 수집

미국 특허문헌 중 Utility Patent를 수집 대상으로 한다.

| 데이터 구분 | 수집 대상 |
|---|---|
| Bibliographic Data | 출원번호, 출원일, 공개번호, 등록번호 등 |
| Applicant Data | 출원인, 국가 |
| Assignment Data | 양수인 정보 |
| Classification | CPC 분류 |
| Application Status | 출원 및 등록 상태 |
| Patent Term Adjustment | PTA Days |
| Family Data | 관련 출원 및 Family 정보 |
| Full Text | 요약, 청구항, 상세한 설명 |
| Drawing | 특허 도면 |
| Thumbnail | 대표 도면 |

## 6.3 KIPRIS Plus 데이터 수집

대한민국 및 미국 외 특허문헌을 대상으로 동일한 표준 필드 구성을 적용한다.

국가별로 제공되는 정보의 범위가 상이할 수 있으므로 국가별 API Capability를 별도로 정의한다.

## 6.4 API Capability 검증

**이 단계는 실제 개발 착수 전 반드시 수행해야 한다.**

요청하신 30개 필드가 USPTO ODP 및 KIPRIS Plus의 단일 API 응답에서 모두 제공된다고 전제해서는 안 된다.

특히 서지정보 API와 특허 전문 데이터 제공 서비스가 분리되어 있을 수 있으며, 국가 및 서비스 상품별로 접근 가능한 데이터가 다를 수 있다.

| 검증 대상 | 검증 사항 |
|---|---|
| USPTO ODP | 이용 가능한 API Endpoint |
| KIPRIS Plus | 가입 및 신청된 API 서비스 |
| Full Text | 원본 XML 제공 여부 |
| Claims | 전체 청구항 제공 여부 |
| Drawings | 원본 도면 또는 PDF 제공 여부 |
| Family | 제공되는 Family의 범위 |
| CPC | Main, Further, Searched 구분 가능 여부 |
| PTA | 미국 특허 PTA 정보 제공 여부 |
| Status | 법적 상태 및 출원 진행 상태 제공 범위 |
| Rate Limit | 초당·일일 호출 제한 |
| Historical Coverage | 국가별 수집 가능 연도 |
| License | 데이터 저장 및 사내 활용 허용 범위 |

### API 필드 매핑표

실제 API 응답을 확보한 후 다음과 같은 Field Mapping Table을 작성한다.

| Standard Field | USPTO Source | KIPRIS Source | 처리 방식 |
|---|---|---|---|
| applicationNumber | 확인 필요 | 확인 필요 | 정규화 |
| applicationDate | 확인 필요 | 확인 필요 | 날짜 변환 |
| abstract | 확인 필요 | 확인 필요 | XML Parsing |
| allClaims | 확인 필요 | 확인 필요 | Claim Parsing |
| detailedDescription | 확인 필요 | 확인 필요 | Paragraph Parsing |
| numberOfClaims | 확인 필요 | 확인 필요 | 직접 수집 또는 계산 |
| rep_ind_Claim | 확인 필요 | 확인 필요 | 독립항 판별 |
| thumbnailPath | 확인 필요 | 확인 필요 | 수집 또는 생성 |

현재 PRD에서는 실제 API 명세 및 응답 샘플을 확인하지 않았으므로 구체적인 Endpoint나 XML Tag 이름을 임의로 확정하지 않는다.

## 6.5 API 오류 처리

| 오류 유형 | 처리 방법 |
|---|---|
| 인증 오류 | 수집 중단 및 인증정보 확인 |
| 호출 제한 초과 | 대기 후 재호출 |
| Network Timeout | 제한된 횟수 내 재시도 |
| Server Error | Backoff 적용 후 재시도 |
| 특허문헌 미존재 | Not Found 상태 기록 |
| 응답 형식 오류 | 원본 응답 보존 및 오류 기록 |
| 일부 필드 누락 | 누락 필드 기록 후 부분 처리 |
| 이미지 다운로드 실패 | 이미지 수집만 재처리 가능하도록 관리 |

---

# 7. Phase 04. 원본 데이터 수집 및 보존

## 7.1 Raw Data Layer

**[설계 제안]**

원본 데이터와 가공 데이터를 분리하여 저장한다.

```text
data/
└── raw/
    ├── US/
    │   └── US20240123456A1/
    │       ├── bibliographic.json
    │       ├── specification.xml
    │       ├── family.json
    │       ├── status.json
    │       └── source_metadata.json
    │
    └── KR/
        └── KR20240012345A/
            ├── bibliographic.xml
            ├── specification.xml
            └── source_metadata.json
```

파일명과 구성은 실제 API 응답에 따라 달라질 수 있다.

## 7.2 원본 데이터 보존의 목적

| 목적 | 설명 |
|---|---|
| Reprocessing | Parser 변경 시 재처리 |
| Traceability | 가공 데이터의 원본 추적 |
| Debugging | 데이터 오류 원인 분석 |
| API Cost 절감 | 동일 데이터 반복 호출 방지 |
| Data Recovery | DB 손상 시 재구축 |
| Schema Migration | 새로운 필드 추가 시 재가공 |
| Data Verification | 원본 특허문헌과 비교 |

## 7.3 수집 Metadata

특허 데이터와 별도로 다음 정보를 관리한다.

| Field | 설명 |
|---|---|
| source | USPTO_ODP 또는 KIPRIS_PLUS |
| sourceEndpoint | 호출한 API 식별정보 |
| retrievedAt | API 호출 완료 시각 |
| responseStatus | 응답 상태 |
| rawFilePath | 원본 파일 경로 |
| rawChecksum | 원본 파일 Hash |
| parserVersion | Parser 버전 |
| schemaVersion | 표준 Schema 버전 |
| processingStatus | 데이터 처리 상태 |

이 정보는 사용자가 정의한 특허 필드와 구분하여 관리한다.

---

# 8. Phase 05. Standard Patent Data Model

## 8.1 표준 데이터 그룹

사용자가 정의한 JSON 구조를 기본으로 사용한다.

| Group | 필드 수 | 설명 |
|---|---:|---|
| app | 13 | 기본 서지정보 |
| class | 3 | 특허 분류정보 |
| meta | 4 | 특허문헌 메타정보 |
| specification | 7 | 특허명세서 본문 |
| image | 2 | 이미지 경로정보 |
| serialNumber | 1 | 관리번호 |
| **합계** | **30** | 사용자 정의 필드 |

## 8.2 Data Dictionary

아래 데이터 타입은 초기 설계 제안이다.

### A. Application Information

| Field | Data Type | 설명 |
|---|---|---|
| applicationNumber | String | 특허 출원번호 |
| applicationType | String | 출원 유형 |
| applicationDate | Date | 출원일 |
| applicantName | Array[String] | 출원인 목록 |
| applicantCountry | Array[String] | 출원인 국가 목록 |
| currentStatus | String | 현재 특허 상태 |
| publicationNumber | String | 공개번호 |
| publicationDate | Date | 공개일 |
| patentNumber | String | 등록번호 |
| grantDate | Date | 등록일 |
| ptaDays | Integer | 특허기간 조정 일수 |
| assigneeName | Array[String] | 양수인 목록 |
| familyInfo | Array[Object] | Family 관련 정보 |

### B. Classification Information

| Field | Data Type | 설명 |
|---|---|---|
| cpcMain | Array[String] | 주요 CPC |
| cpcFurther | Array[String] | 추가 CPC |
| cpcSearched | Array[String] | 심사 검색 CPC |

### C. Document Metadata

| Field | Data Type | 설명 |
|---|---|---|
| numberOfClaims | Integer | 전체 청구항 수 |
| numberOfFigures | Integer | 도면 수 |
| exemplaryClaim | String | 대표 청구항 |
| inventionTitle | String | 발명의 명칭 |

### D. Specification Information

| Field | Data Type | 설명 |
|---|---|---|
| abstract | String / Object | 요약 |
| allClaims | Object | 전체 청구항 |
| rep_ind_Claim | Object | 대표 독립항 또는 독립항 정보 |
| briefSummary | String / Object | 발명의 개요 |
| detailedDescription | String / Object | 발명의 상세한 설명 |
| briefSummaryBackground | String / Object | 발명의 배경 |
| briefSummarySummary | String / Object | 발명의 요약 |

### E. Image Information

| Field | Data Type | 설명 |
|---|---|---|
| drawingPath | Array[String] | 특허 도면 경로 |
| thumbnailPath | String | 대표 도면 경로 |

### F. Management Information

| Field | Data Type | 설명 |
|---|---|---|
| serialNumber | String | 내부 관리번호 또는 사용자 지정 번호 |

## 8.3 추가 관리 필드 제안

RAG 및 Graph DB 활용과 데이터 운영을 고려할 때 다음 필드가 추가로 필요할 수 있다.

| Field | 필요성 | 설명 |
|---|---|---|
| documentId | 매우 높음 | 문헌 단위 Unique ID |
| countryCode | 매우 높음 | 국가 및 특허청 코드 |
| kindCode | 매우 높음 | A1, B1, B2 등의 문헌 종류 |
| languageCode | 높음 | 특허명세서 언어 |
| source | 높음 | 데이터 수집처 |
| retrievedAt | 높음 | 데이터 수집 시점 |
| updatedAt | 높음 | 최종 갱신 시점 |
| schemaVersion | 높음 | Schema 버전 |
| contentHash | 높음 | 문헌 변경 및 중복 판별 |
| priorityInfo | 높음 | 우선권 정보 |
| citationInfo | 높음 | 인용 및 피인용 정보 |
| inventorName | 보통 | 발명자 정보 |
| ipcMain | 보통 | 주요 IPC 분류 |
| figureDescription | 높음 | 도면의 간단한 설명 |

특히 Graph DB를 후속 프로젝트로 고려한다면 `citationInfo`, `priorityInfo`는 수집 단계부터 확보하는 것이 유리하다.

단, 사용자 승인 전에는 기존 30개 필드를 임의로 변경하지 않는다.

## 8.4 표준 JSON 예시

다음은 가상의 데이터를 이용한 표준 JSON 구조 예시이다.

```json
{
  "app": {
    "applicationNumber": "US18123456",
    "applicationType": "Utility",
    "applicationDate": "2023-03-15",
    "applicantName": [
      "Example Display Co., Ltd."
    ],
    "applicantCountry": [
      "KR"
    ],
    "currentStatus": "Granted",
    "publicationNumber": "US20240123456A1",
    "publicationDate": "2024-04-18",
    "patentNumber": "US12345678B2",
    "grantDate": "2025-05-20",
    "ptaDays": 120,
    "assigneeName": [
      "Example Display Co., Ltd."
    ],
    "familyInfo": [
      {
        "countryCode": "KR",
        "applicationNumber": "KR1020230012345"
      }
    ]
  },
  "class": {
    "cpcMain": [
      "H10K50/10"
    ],
    "cpcFurther": [
      "H10K59/10"
    ],
    "cpcSearched": []
  },
  "meta": {
    "numberOfClaims": 20,
    "numberOfFigures": 8,
    "exemplaryClaim": "1",
    "inventionTitle": "Display Apparatus"
  },
  "specification": {
    "abstract": "A display apparatus is disclosed.",
    "allClaims": {
      "allClaims-0001": "A display apparatus comprising...",
      "allClaims-0002": "The display apparatus of claim 1..."
    },
    "rep_ind_Claim": {
      "rep_ind_Claim-0001": "A display apparatus comprising..."
    },
    "briefSummary": {
      "briefSummary-0005": "The present disclosure relates to..."
    },
    "detailedDescription": {
      "detailedDescription-0010": "FIG. 1 illustrates...",
      "detailedDescription-0011": "Referring to FIG. 1..."
    },
    "briefSummaryBackground": {
      "briefSummaryBackground-0001": "Various display devices..."
    },
    "briefSummarySummary": {
      "briefSummarySummary-0005": "An aspect of the disclosure..."
    }
  },
  "image": {
    "drawingPath": [
      "images/US/US20240123456A1/FIG_0001.png",
      "images/US/US20240123456A1/FIG_0002.png"
    ],
    "thumbnailPath": "images/US/US20240123456A1/thumbnail.png"
  },
  "serialNumber": "P000000001"
}
```

## 8.5 데이터 타입 설계 원칙

모든 값을 String으로 저장하는 방식보다 실제 데이터의 의미에 맞는 타입을 적용하는 것을 권장한다.

| 데이터 | 권장 타입 | 이유 |
|---|---|---|
| 출원번호 | String | 선행 0 및 문자 보존 |
| 날짜 | Date 또는 ISO String | 기간 검색 |
| 청구항 수 | Integer | 통계 및 집계 |
| PTA | Integer | 수치 분석 |
| 출원인 | Array | 복수 출원인 대응 |
| CPC | Array | 복수 분류 대응 |
| Family | Array of Objects | 관계 정보 표현 |
| 명세서 | String / Object | 문단 구조 보존 |
| 미제공 데이터 | Null | 미제공 상태 구분 |

---

# 9. Phase 06. 서지정보 Parsing

## 9.1 목적

API별 상이한 서지정보를 표준 데이터 모델로 변환한다.

## 9.2 날짜 정규화

모든 날짜는 논리적으로 ISO 8601 형식으로 통일한다.

| 원본 예시 | 변환 결과 |
|---|---|
| 20240315 | 2024-03-15 |
| 2024.03.15 | 2024-03-15 |
| 2024/03/15 | 2024-03-15 |
| March 15, 2024 | 2024-03-15 |

## 9.3 출원인 및 양수인 처리

복수 출원인 및 복수 양수인이 존재할 수 있으므로 하나의 String으로 병합하지 않고 Array로 관리하는 것을 권장한다.

다만 `applicantName`과 `applicantCountry`를 별도 Array로 관리하면 두 정보 간 대응관계가 불명확해질 수 있다.

향후 Graph DB 활용을 위해서는 다음과 같은 보조 구조도 검토할 필요가 있다.

```json
{
  "applicants": [
    {
      "name": "Company A",
      "country": "KR"
    },
    {
      "name": "Company B",
      "country": "US"
    }
  ]
}
```

## 9.4 특허 상태 정규화

국가별 특허 상태 표현을 통합한다.

| 표준 상태 예시 | 의미 |
|---|---|
| FILED | 출원 |
| PENDING | 심사 진행 중 |
| PUBLISHED | 공개 |
| GRANTED | 등록 |
| ABANDONED | 포기 |
| WITHDRAWN | 취하 |
| EXPIRED | 존속기간 만료 |
| LAPSED | 권리 소멸 |
| REJECTED | 거절 |
| UNKNOWN | 확인 불가 |

단, 공개 여부, 심사 상태, 등록 상태 및 권리 유효 상태는 서로 다른 개념이다.

따라서 원본 상태값을 보존하고, 표준화된 상태값은 별도의 매핑 규칙에 따라 생성해야 한다.

## 9.5 Family Information

`familyInfo`는 단순 String이 아닌 구조화된 관계정보로 저장하는 것을 권장한다.

```json
[
  {
    "countryCode": "US",
    "applicationNumber": "US18123456",
    "publicationNumber": "US20240123456A1",
    "relationshipType": "CONTINUATION"
  },
  {
    "countryCode": "KR",
    "applicationNumber": "KR1020230012345",
    "relationshipType": "PRIORITY"
  }
]
```

Family의 정의 및 관계 유형은 실제 API가 제공하는 정보를 확인한 후 확정한다.

---

# 10. Phase 07. 특허명세서 XML Parsing

이 단계는 향후 RAG DB 및 특허 분석 Application의 성능에 직접적인 영향을 미치는 핵심 단계이다.

## 10.1 Parsing 대상

| Field | Parsing 대상 |
|---|---|
| abstract | 요약 |
| allClaims | 전체 청구항 |
| rep_ind_Claim | 독립항 |
| briefSummary | 발명의 개요 |
| detailedDescription | 상세한 설명 |
| briefSummaryBackground | 배경기술 |
| briefSummarySummary | 발명의 요약 |

## 10.2 XML 구조 분석

국가별, 문헌별 XML Schema가 서로 다를 수 있으므로 하나의 고정된 XML Parser에 의존하지 않는다.

```text
Original XML
     │
     ▼
XML Format Detection
     │
     ├── US XML Parser
     ├── KR XML Parser
     ├── JP XML Parser
     ├── CN XML Parser
     └── Common XML Parser
              │
              ▼
      Standard Specification
```

## 10.3 문단번호 처리

사용자가 요청한 방식을 적용한다.

### 원본 XML 예시

```xml
<description>
    <p num="0001">
        The present disclosure relates to a display device.
    </p>
    <p num="0002">
        FIG. 1 illustrates a display apparatus.
    </p>
</description>
```

### 변환 결과

```json
{
  "detailedDescription": {
    "detailedDescription-0001":
      "The present disclosure relates to a display device.",
    "detailedDescription-0002":
      "FIG. 1 illustrates a display apparatus."
  }
}
```

### Key 생성 규칙

```text
{standardFieldName}-{originalParagraphNumber}
```

| 원본 문단번호 | 생성 Key |
|---|---|
| 0001 | detailedDescription-0001 |
| 0012 | detailedDescription-0012 |
| 0100 | detailedDescription-0100 |
| 0005 | briefSummaryBackground-0005 |

## 10.4 문단번호가 없는 경우

**[협의 필요]**

원본 XML에 문단번호가 존재하지 않는 경우 다음 두 가지 방식이 가능하다.

| 방식 | 설명 |
|---|---|
| Option A | 전체 Text를 String으로 저장 |
| Option B | 문단을 구분하여 내부 문단번호 생성 |

### Option A

```json
{
  "detailedDescription":
    "First paragraph...\n\nSecond paragraph..."
}
```

### Option B

```json
{
  "detailedDescription": {
    "detailedDescription-G0001": "First paragraph...",
    "detailedDescription-G0002": "Second paragraph..."
  }
}
```

`G`는 Generated ID를 의미한다.

향후 RAG DB에서 문단 단위 검색 및 Citation을 활용하려면 **Option B를 권장한다.**

단, 시스템에서 생성한 문단번호를 실제 특허문헌의 공식 문단번호와 혼동하지 않도록 해야 한다.

## 10.5 명세서 구조 보존

Parsing 과정에서 다음 정보가 손실되지 않도록 설계한다.

| 정보 | 처리 원칙 |
|---|---|
| Paragraph | 문단 구분 유지 |
| Heading | 제목 및 Section 정보 보존 |
| Subscript | 아래첨자 보존 |
| Superscript | 위첨자 보존 |
| Chemical Formula | 화학식 정보 보존 |
| Mathematical Formula | 수식 정보 보존 |
| Table | 표 구조 또는 원본 참조 보존 |
| Drawing Reference | FIG. 1 등의 도면 참조 보존 |
| Reference Numeral | 구성요소 참조번호 보존 |
| Special Character | Unicode 기반 보존 |
| Language | 원문 언어 유지 |
| Paragraph Order | 원본 문단 순서 보존 |

특히 특허명세서에서는 구성요소 참조번호가 기술적 의미를 가지므로 불필요한 숫자라고 판단하여 제거하지 않는다.

## 10.6 문단 단위 Unique ID

향후 RAG DB 및 Graph DB 활용을 위해 다음 형태의 ID를 제안한다.

```text
US20240123456A1:detailedDescription:0001
US20240123456A1:detailedDescription:0002
US20240123456A1:allClaims:0001
```

JSON 내부 Key는 사용자 정의 형식을 유지하고, 후속 시스템에서 문헌 ID를 결합하여 전역 Unique ID를 생성한다.

## 10.7 Section 간 중복 처리

`briefSummary`, `briefSummaryBackground`, `briefSummarySummary`는 원본 XML 구조에 따라 일부 내용이 중복될 수 있다.

중복 내용이 있더라도 원본의 구조를 유지할 것인지, 각 Section을 상호 배타적으로 분리할 것인지 결정해야 한다.

원천 DB에서는 구조를 보존하고, RAG DB 생성 시 중복을 제거하는 방식을 권장한다.

---

# 11. Phase 08. Claim Parsing

## 11.1 청구항 저장

청구항은 Claim Number 단위로 분리하여 저장한다.

```json
{
  "allClaims": {
    "allClaims-0001":
      "A display apparatus comprising: ...",
    "allClaims-0002":
      "The display apparatus of claim 1, wherein ...",
    "allClaims-0003":
      "The display apparatus of claim 2, wherein ...",
    "allClaims-0004":
      "A method of manufacturing a display apparatus ..."
  }
}
```

## 11.2 독립항 판별

독립항과 종속항을 구분하는 기능을 구현한다.

| Claim No. | Claim Type | Dependency |
|---|---|---|
| 1 | Independent | 없음 |
| 2 | Dependent | Claim 1 |
| 3 | Dependent | Claim 2 |
| 4 | Independent | 없음 |

판별 우선순위는 원본 XML의 청구항 관계정보, 명시적인 Claim Reference, 국가 및 언어별 청구항 표현 분석 순서로 설정한다.

단순히 Claim 1을 참조하는 문장이 없다는 이유만으로 독립항으로 확정하지 않으며, 판별이 불명확한 경우 `UNKNOWN`으로 관리한다.

## 11.3 rep_ind_Claim 정의

**[협의 필요]**

`rep_ind_Claim`이 다음 중 어떤 의미인지 확인이 필요하다.

| Option | 의미 |
|---|---|
| A | 첫 번째 독립항 |
| B | 모든 독립항 |
| C | 특허청이 지정한 대표 독립항 |
| D | 별도 분석을 통해 선정한 핵심 독립항 |

향후 Claim Analysis를 고려하면 모든 독립항을 저장하는 Option B가 활용도가 높다.

```json
{
  "rep_ind_Claim": {
    "rep_ind_Claim-0001": "A display apparatus...",
    "rep_ind_Claim-0004": "A manufacturing method..."
  }
}
```

## 11.4 Claim Dependency Graph

**[설계 제안]**

향후 Graph DB 구축을 고려하여 청구항 간 종속관계를 보조 데이터로 생성할 수 있다.

```text
Claim 1
  ├── Claim 2
  │     └── Claim 3
  └── Claim 5

Claim 4
  ├── Claim 6
  └── Claim 7
```

이때 종속관계가 복수인 다중종속항도 처리할 수 있어야 한다.

## 11.5 exemplaryClaim 정의

`exemplaryClaim`은 API에서 제공되는 대표 청구항인지, 대표 청구항의 번호인지, 대표 청구항 전문인지 확인이 필요하다.

`rep_ind_Claim`과 역할이 중복되지 않도록 정의해야 한다.

---

# 12. Phase 09. 이미지 및 특허 도면 처리

## 12.1 이미지 저장 방식

사용자 요청에 따라 DB에는 이미지 파일 자체가 아닌 경로를 저장한다.

```text
Patent Document
       │
       ├── Text Data ─────── Database
       │
       └── Image Data ────── File Storage
                                 │
                                 └── Path → Database
```

## 12.2 이미지 Directory 구조

```text
data/
└── images/
    ├── US/
    │   └── US20240123456A1/
    │       ├── original/
    │       │   ├── drawing_0001.tif
    │       │   └── drawing_0002.tif
    │       ├── processed/
    │       │   ├── FIG_0001.png
    │       │   └── FIG_0002.png
    │       └── thumbnail.png
    │
    └── KR/
        └── KR20240012345A/
            ├── original/
            ├── processed/
            └── thumbnail.png
```

## 12.3 이미지 처리 요구사항

| ID | 요구사항 |
|---|---|
| IMG-001 | 특허 도면 원본을 확보할 수 있어야 한다. |
| IMG-002 | 문헌별 이미지 저장 경로를 분리한다. |
| IMG-003 | 원본 이미지와 변환 이미지를 구분한다. |
| IMG-004 | TIFF, PNG, JPEG, PDF 등 실제 제공 형식을 처리한다. |
| IMG-005 | 후속 AI 활용용 이미지 형식은 PNG를 기본으로 검토한다. |
| IMG-006 | 이미지 변환 시 기술적 정보가 손실되지 않아야 한다. |
| IMG-007 | 대표 도면 또는 Thumbnail을 저장한다. |
| IMG-008 | 다운로드 실패 시 개별 이미지 재수집이 가능해야 한다. |
| IMG-009 | DB에 저장된 경로와 실제 파일의 존재 여부를 검증한다. |
| IMG-010 | 이미지 파일 Hash를 이용한 중복 확인이 가능해야 한다. |

## 12.4 도면번호와 이미지 파일의 관계

특허 도면은 반드시 이미지 파일 하나당 FIG 하나로 구성되는 것은 아니다.

```text
Drawing Page 1
 ├── FIG. 1
 ├── FIG. 2A
 └── FIG. 2B

Drawing Page 2
 ├── FIG. 3
 └── FIG. 4
```

따라서 다음 세 가지 정보를 구분할 필요가 있다.

| 구분 | 설명 |
|---|---|
| Drawing Page | 원본 도면 페이지 |
| Figure | 명세서에서 정의한 도면번호 |
| Image File | 저장된 실제 이미지 파일 |

`numberOfFigures`는 다운로드한 이미지 파일 수와 동일하지 않을 수 있다.

## 12.5 도면과 본문의 연결

Multimodal RAG 및 Graph DB를 고려하면 도면과 본문의 관계를 표현할 수 있어야 한다.

```text
FIG. 1
  │
  ├── detailedDescription-0010
  ├── detailedDescription-0011
  └── detailedDescription-0012
```

**[설계 제안]** 향후 도면별 참조 문단 및 도면 설명을 관리할 수 있도록 확장 가능한 구조를 마련한다.

## 12.6 이미지 경로 정책

절대경로보다는 공통 저장소를 기준으로 한 상대경로를 권장한다.

| 방식 | 예시 |
|---|---|
| 절대경로 | D:/PatentDB/data/images/US/... |
| 상대경로 | images/US/US20240123456A1/FIG_0001.png |

상대경로를 사용하면 DB와 이미지 저장소를 다른 서버로 이전하기 쉽다.

---

# 13. Phase 10. 데이터 정규화 및 검증

## 13.1 데이터 정규화 정책

| 항목 | 정책 |
|---|---|
| 특허번호 | 국가별 정규화 |
| 날짜 | YYYY-MM-DD |
| 국가 코드 | 대문자 2자리 |
| 언어 코드 | ISO 언어 코드 기반 |
| Text Encoding | UTF-8 |
| 공백 | 불필요한 공백 정리 |
| 문단 구분 | 원본 구조 유지 |
| 특수문자 | 기술적 의미가 있는 문자 보존 |
| CPC | 표준화된 분류코드 |
| 복수 값 | Array 형태 |
| 누락 값 | Null 또는 빈 Array |
| 이미지 경로 | 상대경로 |

## 13.2 Null 처리 정책

데이터가 존재하지 않는 경우와 수집에 실패한 경우를 구분한다.

| 상황 | 저장값 | 관리 상태 |
|---|---|---|
| 해당 필드가 적용되지 않음 | null | NOT_APPLICABLE |
| API에서 제공하지 않음 | null | NOT_SUPPORTED |
| API 응답에 값이 없음 | null | MISSING |
| 실제 데이터가 없음 | [] 또는 null | EMPTY |
| 수집 실패 | null | FETCH_FAILED |
| Parsing 실패 | null | PARSE_FAILED |

예를 들어 KR 특허의 미국 PTA 값이 `null`인 경우와 미국 특허의 PTA 수집에 실패한 경우는 서로 다르게 관리한다.

## 13.3 데이터 검증 항목

| 검증 항목 | 설명 |
|---|---|
| Schema Validation | 필드 및 데이터 타입 검증 |
| Required Field Validation | 필수 식별정보 존재 여부 |
| Country Validation | 국가 코드 검증 |
| Date Validation | 날짜 형식 및 논리적 관계 |
| Claim Validation | 청구항 수 및 번호 검증 |
| Paragraph Validation | 문단 Key 중복 검증 |
| Image Validation | 이미지 파일 존재 여부 |
| JSON Validation | JSON 구조 유효성 |
| Duplicate Validation | 동일 문헌 중복 여부 |
| Cross DB Validation | 세 DB의 데이터 일치 여부 |

## 13.4 처리 상태

| Status | 의미 |
|---|---|
| SUCCESS | 필수 데이터 정상 처리 |
| PARTIAL | 일부 데이터 누락 |
| FAILED | 필수 데이터 처리 실패 |
| SKIPPED | 중복 등으로 처리 생략 |
| RETRY_PENDING | 재처리 예정 |

일부 필드가 누락된 특허문헌이라도 핵심 식별정보와 유효한 데이터가 있다면 부분 적재할 수 있도록 설계하는 것을 권장한다.

---

# 14. Phase 11. Database 구축 및 적재

## 14.1 DB별 역할

세 가지 DB는 동일한 원천 특허 데이터를 서로 다른 저장 구조로 관리한다.

| 구분 | SQLite3 | DuckDB | MongoDB |
|---|---|---|---|
| 저장 구조 | Flat Column | Hybrid | Nested JSON |
| 저장 단위 | Row | Row | Document |
| 국가별 구분 | Table | Table | Collection |
| 기본 서지정보 | Column | Column | Nested Field |
| 명세서 | 개별 Column | 단일 JSON Column | Nested Object |
| 이미지 | 경로 Column | 경로 Column | Nested Object |
| 주요 활용 | 로컬 조회 | 분석 및 집계 | Document 기반 활용 |
| 설치 형태 | 파일 | 파일 | DB Server |
| SQL 지원 | 지원 | 지원 | MongoDB Query |

---

## 14.2 SQLite3 설계

### 14.2.1 Database 구조

```text
patent.sqlite3
│
├── US
├── KR
├── JP
├── CN
├── EP
├── WO
└── ...
```

각 국가 Table은 동일한 30개 특허 필드를 기본 Column으로 가진다.

### 14.2.2 Column Schema

| Column | SQLite Type |
|---|---|
| applicationNumber | TEXT |
| applicationType | TEXT |
| applicationDate | TEXT |
| applicantName | TEXT |
| applicantCountry | TEXT |
| currentStatus | TEXT |
| publicationNumber | TEXT |
| publicationDate | TEXT |
| patentNumber | TEXT |
| grantDate | TEXT |
| ptaDays | INTEGER |
| assigneeName | TEXT |
| familyInfo | TEXT |
| cpcMain | TEXT |
| cpcFurther | TEXT |
| cpcSearched | TEXT |
| numberOfClaims | INTEGER |
| numberOfFigures | INTEGER |
| exemplaryClaim | TEXT |
| inventionTitle | TEXT |
| abstract | TEXT |
| allClaims | TEXT |
| rep_ind_Claim | TEXT |
| briefSummary | TEXT |
| detailedDescription | TEXT |
| briefSummaryBackground | TEXT |
| briefSummarySummary | TEXT |
| drawingPath | TEXT |
| thumbnailPath | TEXT |
| serialNumber | TEXT |

### 14.2.3 명세서 저장 방식

SQLite3에서는 각 명세서 항목을 별도 Column으로 저장한다.

| applicationNumber | abstract | allClaims | detailedDescription |
|---|---|---|---|
| US18123456 | 요약 Text | 전체 청구항 | 상세한 설명 |
| US18123457 | 요약 Text | 전체 청구항 | 상세한 설명 |

**[협의 필요]** SQLite3의 각 명세서 Column 내부 저장값은 다음 두 가지 방식이 가능하다.

| 방식 | 저장 형태 | 장점 |
|---|---|---|
| A | Plain Text | 일반적인 Text 검색에 편리 |
| B | JSON String | 문단번호 및 구조 보존 |

JSON String 방식은 Column 자체는 분리되어 있으면서 내부 문단 구조를 보존할 수 있다.

따라서 SQLite3에서도 문단번호가 존재하는 항목은 JSON String으로 저장하는 것을 권장한다.

### 14.2.4 Index 설계

| Index 대상 | 목적 |
|---|---|
| applicationNumber | 출원번호 검색 |
| publicationNumber | 공개번호 검색 |
| patentNumber | 등록번호 검색 |
| applicationDate | 출원일 검색 |
| publicationDate | 공개일 검색 |
| grantDate | 등록일 검색 |
| currentStatus | 상태별 검색 |
| serialNumber | 관리번호 검색 |
| documentId (추가 시) | 문헌 식별 및 중복 방지 |

추가로 SQLite FTS5를 이용한 명세서 전문검색 기능을 후속 단계에서 검토할 수 있다.

---

## 14.3 DuckDB 설계

### 14.3.1 Database 구조

```text
patent.duckdb
│
├── US
├── KR
├── JP
├── CN
├── EP
├── WO
└── ...
```

### 14.3.2 Hybrid Schema

DuckDB에서는 기본 서지정보, 분류정보, 메타정보 및 이미지 경로를 개별 Column으로 구성한다.

7개의 Specification 필드는 `specification`이라는 하나의 JSON Column에 저장한다.

| Column | DuckDB Type |
|---|---|
| applicationNumber | VARCHAR |
| applicationType | VARCHAR |
| applicationDate | DATE |
| applicantName | VARCHAR[] |
| applicantCountry | VARCHAR[] |
| currentStatus | VARCHAR |
| publicationNumber | VARCHAR |
| publicationDate | DATE |
| patentNumber | VARCHAR |
| grantDate | DATE |
| ptaDays | INTEGER |
| assigneeName | VARCHAR[] |
| familyInfo | JSON |
| cpcMain | VARCHAR[] |
| cpcFurther | VARCHAR[] |
| cpcSearched | VARCHAR[] |
| numberOfClaims | INTEGER |
| numberOfFigures | INTEGER |
| exemplaryClaim | VARCHAR |
| inventionTitle | VARCHAR |
| specification | JSON |
| drawingPath | VARCHAR[] |
| thumbnailPath | VARCHAR |
| serialNumber | VARCHAR |

사용자 정의 필드 기준 총 24개 Column으로 구성된다.

### 14.3.3 Specification JSON

```json
{
  "abstract": "A display apparatus...",
  "allClaims": {
    "allClaims-0001": "A display apparatus comprising...",
    "allClaims-0002": "The display apparatus of claim 1..."
  },
  "rep_ind_Claim": {
    "rep_ind_Claim-0001": "A display apparatus comprising..."
  },
  "briefSummary": null,
  "detailedDescription": {
    "detailedDescription-0001": "FIG. 1 illustrates...",
    "detailedDescription-0002": "Referring to FIG. 1..."
  },
  "briefSummaryBackground": null,
  "briefSummarySummary": null
}
```

### 14.3.4 DuckDB 활용 목적

DuckDB는 특히 다음과 같은 분석 작업에 활용한다.

| 분석 항목 | 활용 예시 |
|---|---|
| 연도별 출원 동향 | 출원일 기준 집계 |
| 출원인별 분석 | 기업별 특허 건수 |
| CPC 분석 | 기술 분야별 특허 분포 |
| 국가별 비교 | 복수 국가 Table 통합 조회 |
| 청구항 통계 | 평균 청구항 수 |
| 특허 상태 분석 | 등록 및 소멸 현황 |
| RAG 데이터 추출 | JSON 내부 문단 추출 |
| Parquet Export | 대량 분석용 데이터셋 생성 |

---

## 14.4 MongoDB 설계

### 14.4.1 Database 구조

```text
PatentDB
│
├── US (Collection)
├── KR (Collection)
├── JP (Collection)
├── CN (Collection)
├── EP (Collection)
├── WO (Collection)
└── ...
```

### 14.4.2 Document 구조

MongoDB는 사용자가 정의한 전체 JSON 구조를 그대로 BSON Document 형태로 저장한다.

```text
Document
│
├── _id
├── app
│   ├── applicationNumber
│   ├── applicationType
│   └── ...
├── class
│   ├── cpcMain
│   └── ...
├── meta
│   ├── inventionTitle
│   └── ...
├── specification
│   ├── abstract
│   ├── allClaims
│   ├── detailedDescription
│   └── ...
├── image
│   ├── drawingPath
│   └── thumbnailPath
└── serialNumber
```

### 14.4.3 MongoDB Index

| Index 대상 | 목적 |
|---|---|
| app.applicationNumber | 출원번호 검색 |
| app.publicationNumber | 공개번호 검색 |
| app.patentNumber | 등록번호 검색 |
| app.applicationDate | 기간 검색 |
| app.applicantName | 출원인 검색 |
| app.currentStatus | 상태 검색 |
| class.cpcMain | 기술 분류 검색 |
| serialNumber | 관리번호 검색 |
| _id | Document Unique ID |

### 14.4.4 MongoDB Document 크기 제한

MongoDB의 단일 BSON Document 크기 제한은 16 MiB이다.

일반적인 특허명세서는 저장 가능할 것으로 예상되지만, 매우 긴 특허문헌은 제한을 초과할 수 있다.

따라서 적재 전 Document 크기를 검증하고, 제한을 초과할 경우 별도 저장 또는 Document 분할 정책을 적용할 수 있도록 설계해야 한다.

---

## 14.5 세 DB 간 데이터 일관성

```text
Canonical Patent JSON
         │
         ├── Flattening ─────── SQLite3
         │
         ├── Hybrid Mapping ─── DuckDB
         │
         └── BSON Mapping ───── MongoDB
```

세 DB의 물리적 데이터 타입은 다를 수 있지만, 논리적인 데이터 내용은 동일해야 한다.

### 적재 상태 관리 예시

| Document ID | SQLite3 | DuckDB | MongoDB | Overall |
|---|---|---|---|---|
| US20240123456A1 | Success | Success | Success | Complete |
| KR20240012345A | Success | Success | Failed | Partial |
| JP2024012345A | Failed | Pending | Pending | Failed |

세 DB 간에는 단일 DB Transaction을 그대로 적용할 수 없으므로, 적재 이력과 재처리 기능을 통해 최종적으로 일관성을 확보하는 방식을 제안한다.

---

# 15. Phase 12. 중복 및 데이터 업데이트 관리

## 15.1 중복 처리

동일한 특허문헌이 여러 번 입력되어도 중복 Row 또는 Document가 생성되지 않아야 한다.

```text
Patent Input
     │
     ▼
Unique Key Check
     │
     ├── 신규 문헌 → Insert
     │
     └── 기존 문헌
           │
           ├── 동일 데이터 → Skip
           └── 변경 데이터 → Update
```

## 15.2 업데이트 유형

| 데이터 | 업데이트 특성 |
|---|---|
| applicationNumber | 일반적으로 고정 |
| applicationDate | 일반적으로 고정 |
| publicationNumber | 공개 시 추가 |
| patentNumber | 등록 시 추가 |
| grantDate | 등록 시 추가 |
| currentStatus | 지속 변경 가능 |
| assigneeName | 변경 가능 |
| familyInfo | 추가 및 변경 가능 |
| ptaDays | 정정 가능 |
| Specification | 문헌 버전별 관리 필요 |
| Drawing | 문헌 버전별 관리 필요 |

## 15.3 Content Hash

동일한 데이터를 반복 적재하는 것을 방지하기 위해 Hash를 활용한다.

| Hash | 목적 |
|---|---|
| rawHash | 원본 파일 변경 확인 |
| specificationHash | 명세서 변경 확인 |
| imageHash | 이미지 변경 확인 |
| metadataHash | 서지정보 변경 확인 |
| contentHash | 전체 표준 데이터 변경 확인 |

## 15.4 Version 관리

**[협의 필요]**

| 방식 | 설명 |
|---|---|
| Latest Only | 최신 데이터만 유지 |
| Full History | 변경 이력 전체 유지 |
| Hybrid | 최신 DB와 별도 변경 이력 유지 |

원본 문헌과 동적으로 변경되는 특허 상태정보를 분리하고, 최신 데이터와 변경 이력을 함께 관리하는 Hybrid 방식을 권장한다.

---

# 16. Phase 13. Batch Processing 및 운영 관리

## 16.1 Batch Processing Workflow

```text
Input Patent List
       │
       ▼
Input Validation
       │
       ▼
Duplicate Check
       │
       ▼
API Routing
       │
       ▼
API Fetch
       │
       ▼
Raw Data Save
       │
       ▼
XML / JSON Parsing
       │
       ▼
Image Processing
       │
       ▼
Normalization
       │
       ▼
Data Validation
       │
       ▼
Database Loading
       │
       ▼
Result Report
```

## 16.2 처리 상태 관리

| Status | 의미 |
|---|---|
| PENDING | 처리 대기 |
| FETCHING | API 호출 중 |
| FETCHED | 데이터 수집 완료 |
| PARSING | 데이터 Parsing 중 |
| PARSED | Parsing 완료 |
| VALIDATED | 검증 완료 |
| LOADING | DB 적재 중 |
| COMPLETED | 전체 적재 완료 |
| PARTIAL | 부분 완료 |
| FAILED | 실패 |

## 16.3 Batch 중단 및 재개

대량의 특허문헌을 수집하는 과정에서 프로그램이 중단되더라도 처음부터 다시 수집하지 않아야 한다.

Checkpoint 및 처리 상태를 기반으로 미완료 문헌만 재처리하도록 설계한다.

## 16.4 Log 관리

| Log | 기록 내용 |
|---|---|
| API Log | API 호출 결과 |
| Processing Log | Parsing 및 변환 결과 |
| Database Log | DB 적재 결과 |
| Error Log | 오류 상세정보 |
| Validation Log | 데이터 품질 검증 결과 |
| Batch Log | 전체 Batch 처리 이력 |

## 16.5 Batch 결과 Report

| 항목 | 결과 예시 |
|---|---:|
| 전체 요청 문헌 | 10,000 |
| 신규 수집 문헌 | 8,500 |
| 기존 문헌 업데이트 | 1,000 |
| 중복 Skip | 300 |
| 부분 완료 | 150 |
| 실패 | 50 |
| 정상 완료율 | 98% |

위 수치는 Report 형식을 설명하기 위한 가상 예시이며, 실제 성능 목표는 아니다.

## 16.6 대량 처리 설계

API 호출은 허용된 Rate Limit 내에서 병렬 처리를 검토하고, DB 적재는 각 DB의 동시 쓰기 특성에 맞게 설계한다.

SQLite3와 DuckDB는 여러 수집 Worker가 무제한으로 동시에 파일에 쓰는 방식보다, 수집 Queue와 전용 Writer를 분리하는 구조가 안정적이다.

---

# 17. Phase 14. 통합 테스트 및 품질 검증

## 17.1 Test Case

| Test ID | 테스트 항목 | 검증 기준 |
|---|---|---|
| TC-001 | 미국 특허 수집 | USPTO API Routing 정상 |
| TC-002 | 한국 특허 수집 | KIPRIS API Routing 정상 |
| TC-003 | 해외 특허 수집 | 국가별 Routing 정상 |
| TC-004 | 출원번호 정규화 | 동일 번호 식별 |
| TC-005 | XML Parsing | 원본 Text 보존 |
| TC-006 | 문단번호 Parsing | 원본 번호 유지 |
| TC-007 | 청구항 Parsing | 청구항 번호 유지 |
| TC-008 | 독립항 추출 | 독립항 정상 판별 |
| TC-009 | 이미지 다운로드 | 파일 정상 생성 |
| TC-010 | Thumbnail 생성 | 대표 이미지 확보 |
| TC-011 | SQLite3 적재 | 개별 Column 정상 저장 |
| TC-012 | DuckDB 적재 | Specification JSON 저장 |
| TC-013 | MongoDB 적재 | Nested Document 정상 저장 |
| TC-014 | 중복 데이터 처리 | 중복 문헌 생성 방지 |
| TC-015 | 업데이트 처리 | 변경 데이터 정상 반영 |
| TC-016 | API 실패 | 재시도 및 오류 기록 |
| TC-017 | Batch 중단 | 미완료 지점부터 재개 |
| TC-018 | DB 적재 실패 | 실패 DB만 재처리 |
| TC-019 | Cross DB 검증 | 논리적 데이터 일치 |
| TC-020 | 다국어 처리 | 원문 문자 손실 없음 |
| TC-021 | 대용량 문헌 | 크기 제한 및 예외 처리 |
| TC-022 | 원본 재처리 | API 재호출 없이 DB 재구축 |

## 17.2 품질 목표

다음은 초기 제안 목표이다.

| 품질 지표 | 목표 |
|---|---|
| 필수 식별정보 유효성 | 적재 문헌 기준 100% |
| 동일 문헌 중복 발생 | 0건 |
| JSON Schema 오류 | 정상 적재 문헌 기준 0건 |
| 세 DB 논리적 데이터 일치율 | 전체 적재 완료 문헌 기준 100% |
| 원본 문단번호 보존율 | 원본 번호 존재 문단 기준 100% |
| 원본 데이터 추적 가능률 | 100% |
| 실패 문헌 재처리 가능률 | 100% |
| 이미지 경로 유효성 | 이미지 수집 완료 문헌 기준 100% |
| API Key 노출 | 0건 |

실제 수집 성공률, 처리 속도, 일일 처리량은 API 서비스 검증 및 목표 데이터 규모 확정 이후 결정한다.

---

# 18. 향후 RAG 및 Graph DB 확장 설계

## 18.1 RAG DB 구축 연계

```text
Patent Database
      │
      ▼
Specification Extraction
      │
      ▼
Paragraph / Claim Chunking
      │
      ▼
Metadata Attachment
      │
      ▼
Embedding
      │
      ▼
Vector Database
      │
      ▼
Patent RAG Application
```

RAG DB의 Chunk는 다음과 같은 정보를 가질 수 있다.

```json
{
  "chunkId": "US20240123456A1:detailedDescription:0001",
  "documentId": "US20240123456A1",
  "applicationNumber": "US18123456",
  "section": "detailedDescription",
  "paragraphNumber": "0001",
  "text": "The present disclosure relates to...",
  "languageCode": "en",
  "figureReferences": [
    "FIG. 1"
  ]
}
```

이 구조를 활용하면 AI가 특허문헌을 기반으로 답변할 때 해당 문헌번호와 문단번호를 근거로 제공할 수 있다.

## 18.2 Graph DB 구축 연계

향후 Graph DB에서는 다음과 같은 관계를 구성할 수 있다.

```text
(Applicant)
     │
   FILED
     │
(Application)
     │
 HAS_DOCUMENT
     │
(Patent Document) ── CITES ── (Patent Document)
     │
     ├── CLASSIFIED_AS ── (CPC)
     │
     ├── HAS_CLAIM ────── (Claim)
     │                        │
     │                    DEPENDS_ON
     │                        │
     │                     (Claim)
     │
     ├── HAS_PARAGRAPH ── (Paragraph)
     │                        │
     │                    REFERENCES
     │                        │
     └── HAS_FIGURE ───── (Figure)
```

| Node | 관계 |
|---|---|
| Applicant | FILED |
| Assignee | OWNS |
| Application | HAS_DOCUMENT |
| Patent Document | CITES |
| Patent Family | HAS_MEMBER |
| CPC | CLASSIFIED_AS |
| Claim | DEPENDS_ON |
| Paragraph | REFERENCES |
| Figure | ILLUSTRATES |
| Priority Application | CLAIMS_PRIORITY_TO |

이를 위해서는 현재 정의된 30개 필드 외에도 인용정보, 우선권 정보 및 청구항 종속관계 등의 추가 확보가 필요하다.

---

# 19. 개발 Milestone 제안

전체 기능을 한 번에 구현하기보다는 단계별로 검증하면서 확장하는 것을 권장한다.

| Milestone | 개발 범위 | 완료 조건 |
|---|---|---|
| M0 | API Feasibility Test | 필드별 수집 가능 여부 확인 |
| M1 | 미국·한국 특허 단건 수집 | 원본 XML 및 JSON 확보 |
| M2 | Canonical Data Model | 30개 표준 필드 변환 |
| M3 | Specification Parser | 문단번호 및 청구항 구조 보존 |
| M4 | Image Pipeline | 도면 및 Thumbnail 저장 |
| M5 | SQLite3 | 국가별 Flat Table 적재 |
| M6 | DuckDB | Hybrid Table 적재 |
| M7 | MongoDB | Nested Document 적재 |
| M8 | Cross DB Validation | 세 DB 일관성 검증 |
| M9 | Batch Processing | 대량 수집 및 재처리 |
| M10 | 해외 국가 확장 | 국가별 Parser 추가 |
| M11 | Downstream Readiness | RAG 및 Graph DB 연계 검증 |

---

# 20. 요구사항 구체화를 위한 인터뷰

지금까지 작성한 PRD는 사용자 요구사항을 기반으로 한 초기 설계안이다.

실제 구현 단계에서 구조적인 변경을 최소화하려면 아래 사항을 먼저 확정하는 것이 중요하다.

인터뷰는 3회에 걸쳐 진행하는 것을 제안한다.

| 인터뷰 | 주제 | 목적 |
|---|---|---|
| Round 1 | 프로젝트 범위 및 데이터 식별 | 전체 Architecture 확정 |
| Round 2 | 데이터 구조 및 Parsing | Data Schema 확정 |
| Round 3 | DB 및 운영 환경 | 구현 상세 요구사항 확정 |

---

# Interview Round 1. 프로젝트 범위 및 핵심 설계

우선 아래 15개 질문에 대해 답변해 주시면 좋겠습니다. 각 질문에 권장하는 기본안도 함께 표시하였습니다.

## Q1. 구축하려는 특허 DB의 예상 규모는 어느 정도인가요?

| 선택 | 규모 |
|---|---|
| A | 1만 건 이하 |
| B | 1만~10만 건 |
| C | 10만~100만 건 |
| D | 100만~1,000만 건 |
| E | 1,000만 건 이상 |

데이터 규모에 따라 Batch 처리, 저장 용량, Index, DB 적재 전략이 달라집니다.

## Q2. 특허문헌의 수집 방식은 무엇인가요?

| 선택 | 방식 |
|---|---|
| A | 사용자가 직접 특허번호 입력 |
| B | Excel 또는 CSV에 특허번호 목록 제공 |
| C | 출원인, CPC, 키워드 등 검색 조건 입력 |
| D | 특정 기간의 특허문헌 전체 수집 |
| E | 위 방식 모두 지원 |

**권장: 초기 A+B, 이후 C+D 확장**

## Q3. 특허 DB의 기본 저장 단위는 무엇인가요? ★

| 선택 | 저장 단위 |
|---|---|
| A | 출원번호 기준으로 하나의 Row |
| B | 공개문헌과 등록문헌을 각각 별도 Row로 저장 |
| C | 출원번호 기준으로 하나의 Row에 공개·등록문헌을 함께 저장 |
| D | Application DB와 Document DB를 별도로 구성 |

**권장: B**

특히 `applicationNumber **`에서 별표가 Primary Key를 의미하는 것인지 확인하고 싶습니다.

## Q4. 공개특허와 등록특허 중 어떤 문헌을 수집하나요?

| 선택 | 수집 대상 |
|---|---|
| A | 공개특허만 |
| B | 등록특허만 |
| C | 공개특허와 등록특허 모두 |
| D | 등록문헌이 있으면 등록문헌, 없으면 공개문헌 |
| E | 정정문헌 등 모든 문헌 버전 |

**권장: C**

## Q5. 미국 외 특허의 우선 수집 대상은 어디인가요?

| 국가 및 특허청 | 수집 우선순위 |
|---|---|
| KR | 확인 필요 |
| JP | 확인 필요 |
| CN | 확인 필요 |
| EP | 확인 필요 |
| WO | 확인 필요 |
| TW | 확인 필요 |
| 기타 | 확인 필요 |

초기 개발에서는 US와 KR을 우선 검증한 후 JP, CN, EP, WO 등으로 확장하는 것을 권장합니다.

## Q6. 특허명세서의 언어는 어떻게 관리할까요?

| 선택 | 방식 |
|---|---|
| A | 원문만 저장 |
| B | 원문과 영어 번역문 저장 |
| C | 원문과 한국어 번역문 저장 |
| D | 원문, 영어, 한국어 모두 저장 |
| E | API가 제공하는 번역문만 추가 저장 |

**권장: A 또는 E**

원천 DB 구축과 번역 처리 Pipeline은 분리하는 것이 좋습니다.

## Q7. KIPRIS Plus에서 현재 사용 가능한 API 상품은 무엇인가요? ★

KIPRIS Plus에서 신청한 서비스 명칭이나 API 명세서가 있는지 확인하고 싶습니다.

특히 해외 특허 전문 XML, 전체 청구항, 도면 이미지, Family 정보의 이용 가능 여부가 중요합니다.

USPTO ODP 역시 이용 중인 API 서비스 범위를 확인해야 합니다.

API 명세서나 응답 샘플을 제공해 주시면 이후 PRD에서 실제 Endpoint 및 XML Tag 단위의 필드 매핑표까지 작성할 수 있습니다. 실제 API Key는 공유하지 않으셔도 됩니다.

## Q8. 원본 XML 및 JSON도 별도로 저장할까요?

| 선택 | 방식 |
|---|---|
| A | 원본 XML, JSON 모두 저장 |
| B | 원본 XML만 저장 |
| C | 가공된 데이터만 저장 |
| D | 원본 데이터를 압축하여 저장 |

**권장: A 또는 D**

## Q9. SQLite3 명세서 Column 내부의 저장 형식은 무엇인가요? ★

| 선택 | 방식 |
|---|---|
| A | 순수 Text |
| B | 문단번호를 포함한 JSON String |
| C | Text Column과 JSON Column 모두 구성 |

**권장: B**

## Q10. 원본 XML에 문단번호가 없다면 어떻게 처리할까요?

| 선택 | 방식 |
|---|---|
| A | 전체 Text를 하나의 String으로 저장 |
| B | 문단 단위로 내부 문단번호 생성 |
| C | 문장 단위로 내부 문장번호 생성 |
| D | 원문 String과 생성된 문단 구조를 모두 저장 |

**권장: B**

## Q11. `rep_ind_Claim`의 정확한 의미는 무엇인가요? ★

| 선택 | 의미 |
|---|---|
| A | 첫 번째 독립항 |
| B | 전체 독립항 |
| C | 대표 독립항 하나 |
| D | 별도 규칙으로 선정한 핵심 독립항 |

**권장: B**

추가로 `exemplaryClaim`은 대표 청구항의 번호인지, 전문 Text인지 확인이 필요합니다.

## Q12. `serialNumber`는 어떤 값인가요?

| 선택 | 의미 |
|---|---|
| A | 프로그램에서 자동 생성하는 일련번호 |
| B | 입력 Excel에 포함된 사용자 관리번호 |
| C | 기존 사내 특허관리 시스템의 관리번호 |
| D | API에서 제공되는 Serial Number |
| E | 선택적으로 입력하는 별도 식별번호 |

## Q13. 특허 도면은 어느 수준까지 처리할까요?

| 선택 | 방식 |
|---|---|
| A | 대표 도면만 수집 |
| B | 전체 도면 페이지 수집 |
| C | 전체 도면을 FIG 단위로 분리 |
| D | FIG 단위 분리 및 도면번호 인식 |
| E | FIG 분리 및 본문 참조관계까지 구축 |

**권장: 초기 B, 향후 D+E**

## Q14. 기존 30개 필드 외에 추가 필드를 허용할까요?

| 선택 | 방식 |
|---|---|
| A | 정의한 30개 필드만 사용 |
| B | 시스템 관리 필드만 추가 |
| C | Graph DB 및 RAG용 특허정보도 추가 |
| D | 기존 30개 필드는 유지하고 확장 Metadata를 별도 관리 |

**권장: D**

특히 다음 항목은 확보를 권장합니다.

`documentId`, `countryCode`, `kindCode`, `languageCode`, `priorityInfo`, `citationInfo`, `figureDescription`, `source`, `retrievedAt`, `contentHash`

## Q15. 세 DB는 어떤 방식으로 운영할 예정인가요?

| 선택 | 방식 |
|---|---|
| A | 항상 세 DB에 동시 적재 |
| B | 실행 시 적재할 DB 선택 |
| C | SQLite3를 기본 DB로 하고 나머지는 변환 |
| D | DuckDB를 기본 DB로 하고 나머지는 변환 |
| E | MongoDB를 기본 DB로 하고 나머지는 변환 |
| F | Canonical JSON을 기준으로 세 DB에 독립적으로 적재 |

**권장: F**

Canonical JSON을 공통 원천으로 사용하되, 실행 옵션에 따라 전체 DB 또는 특정 DB만 적재할 수 있는 구조가 유연합니다.

---

# 21. 인터뷰 답변 양식

편하게 아래 형식으로 답변해 주시면 됩니다. 잘 모르겠거나 아직 결정하지 않은 항목은 `권장안 적용` 또는 `추후 결정`이라고 답변하셔도 됩니다.

```text
Q1. 예상 데이터 규모:
Q2. 특허 수집 방식:
Q3. 기본 저장 단위:
Q4. 공개/등록문헌 수집 범위:
Q5. 우선 수집 국가:
Q6. 명세서 언어:
Q7. API 이용 상품:
Q8. 원본 데이터 저장:
Q9. SQLite 명세서 저장 형식:
Q10. 문단번호 미존재 시 처리:
Q11. rep_ind_Claim / exemplaryClaim 의미:
Q12. serialNumber 의미:
Q13. 이미지 처리 범위:
Q14. 추가 필드 허용 여부:
Q15. DB 운영 방식:

기타 추가 요구사항:
```

---

# 22. PRD 향후 발전 계획

| Version | 주요 내용 |
|---|---|
| v0.1 | 전체 Architecture 및 초기 요구사항 정의 |
| v0.2 | Round 1 인터뷰 반영 및 프로젝트 범위 확정 |
| v0.3 | API 명세 및 Field Mapping 상세화 |
| v0.4 | XML Parsing 및 Data Schema 확정 |
| v0.5 | DB Schema 및 적재 정책 확정 |
| v0.6 | Batch Processing 및 운영 정책 확정 |
| v0.9 | 전체 요구사항 및 Test Case 통합 |
| v1.0 | 최종 개발용 PRD 확정 |
| 이후 | Python 구현 착수 |

---

# 23. 현재 PRD에서 가장 중요하게 검토해야 할 사항

이번 프로젝트에서는 다음 다섯 가지가 전체 시스템의 완성도를 결정할 것으로 판단합니다.

| 중요도 | 설계 사항 | 이유 |
|---|---|---|
| ★★★★★ | API별 실제 Full Text 수집 가능 범위 | 프로젝트 구현 가능성 결정 |
| ★★★★★ | Application과 Document의 구분 | DB Primary Key 및 저장 단위 결정 |
| ★★★★★ | Canonical JSON 구조 | 세 DB의 일관성 확보 |
| ★★★★★ | 문단·청구항·도면 식별체계 | RAG 및 Graph DB 활용성 결정 |
| ★★★★☆ | 원본 데이터 보존 | 재처리 및 장기적인 확장성 확보 |

**현재 PRD의 가장 큰 미확정 사항은 API에서 실제 제공하는 데이터의 범위와 특허문헌의 저장 단위입니다.** API의 최신 공식 명세 및 실제 응답을 아직 검증하지 않았기 때문에 모든 필드를 두 API만으로 확보할 수 있다고 확정하지 않았습니다.

또한 원본 데이터 보존, 문헌 단위 Unique ID, 복수 값의 Array 처리, Content Hash, Canonical JSON 등의 구조는 제가 확장성과 데이터 일관성을 고려하여 추가로 제안한 사항이며, 아직 확정된 요구사항은 아닙니다.

우선 **Interview Round 1**에 대한 답변을 바탕으로 PRD v0.2를 작성하고, 이후 API별 Field Mapping, XML Parsing 규칙, 국가별 예외처리 및 세 DB의 상세 Schema를 순차적으로 확정하면 좋겠습니다.

# ==========================================================================================

Q1. 예상 데이터 규모: E
Q2. 특허 수집 방식: D
Q3. 기본 저장 단위: C applicationNumber가 primary key 입니다.
Q4. 공개/등록문헌 수집 범위: D
Q5. 우선 수집 국가: 초기 개발에서는 US와 KR을 우선 검증한 후 JP, CN, EP, WO 등으로 확장
Q6. 명세서 언어: A
Q7. API 이용 상품: API 명세서(특허/실용 등록공보)는 다음과 같다
서비스분류 제공 항목
일반 검색 • 단어 • 번호
항목별 검색
• 발명의 명칭 • 초록 • IPC • 전체검색 • 청구범위
• 출원번호 • 공개번호 • 공고번호 • 등록번호 • 우선권주장번호
• 국제출원번호 • 국제공개번호 • 출원일자 • 공개일자 • 공고일자
• 등록일자 • 우선권주장일자 • 국제출원일자 • 국제공개일자 • 출원인정보
• 발명자정보 • 대리인정보 • 등록권자정보 • 자유검색 • CPC
서지정보
• 서지상세정보 • 서지요약정보 • IPC • 패밀리출원번호 • 초록
• 국제출원정보 • 청구항 • 출원인 • 발명자 • 대리인
• 우선권정보 • 지정국 • 선행기술조사문헌 • 행정처리 • 국가연구개발 사업정보
• CPC • 패밀리정보
도면 전문 /
• 공개전문 PDF • 공고전문 PDF • 정정공고 PDF • 공개책자 • 공보책자
• 대표도면 • 모든전문및대표도유무 • 전문파일정보 • 정정공보PDF_V2 • 표준화 공고전문PDF
부가기능 • 코드 조회 IPC • 속보서비스 • 변동정보 • 변동정보2 • 서지정보 조회 과제번호 ( )
• 최종 변동일자
Q8. 원본 데이터 저장: D
Q9. SQLite 명세서 저장 형식: B
Q10. 문단번호 미존재 시 처리: B
Q11. rep_ind_Claim / exemplaryClaim 의미: C
Q12. serialNumber 의미: D
Q13. 이미지 처리 범위: B
Q14. 추가 필드 허용 여부: D
Q15. DB 운영 방식: F

기타 추가 요구사항: Argument(--image NO)를 통해 데이터 유형 중 특허 도면(Image)과 관련된 후속 절차를 진행할 것인지 사용자에게 문의

# ==========================================================================================

# Patent Document Database Project
## PRD v0.2 — Round 1 인터뷰 반영 및 대규모 데이터 Architecture 설계

Round 1 인터뷰 결과를 반영하여 프로젝트의 핵심 요구사항을 구체화하겠습니다.

특히 이번 인터뷰에서 확정된 다음 네 가지 사항은 전체 시스템 Architecture에 상당한 영향을 미칩니다.

- **1,000만 건 이상의 특허 데이터 구축**
- **applicationNumber를 Primary Key로 사용**
- **등록문헌 우선, 미등록 시 공개문헌 사용**
- **Canonical JSON을 기준으로 세 DB에 독립적으로 적재**

따라서 기존 PRD v0.1의 기본 구조를 유지하면서 대규모 데이터 처리, 출원 단위 데이터 관리, 증분 업데이트, 원본 데이터 압축 저장 및 선택적 이미지 처리에 관한 설계를 강화하겠습니다.

이번 단계에서도 Python 코드는 구현하지 않습니다.

---

# PART 1. 프로젝트 요구사항 확정

## 1.1 Round 1 인터뷰 결과

| ID | 구분 | 확정 요구사항 | 상태 |
|---|---|---|---|
| Q1 | 데이터 규모 | 1,000만 건 이상 | 확정 |
| Q2 | 수집 방식 | 특정 기간의 특허문헌 전체 수집 | 확정 |
| Q3 | 저장 단위 | 출원번호 기준 하나의 Row/Document | 확정 |
| Q4 | 문헌 우선순위 | 등록문헌 우선, 미등록 시 공개문헌 | 확정 |
| Q5 | 대상 국가 | US, KR 우선 개발 후 JP, CN, EP, WO 확장 | 확정 |
| Q6 | 명세서 언어 | 원문만 저장 | 확정 |
| Q7 | API 서비스 | KIPRIS Plus 특허/실용 등록공보 서비스 | 상세 검증 필요 |
| Q8 | 원본 데이터 | 압축하여 별도 저장 | 확정 |
| Q9 | SQLite3 명세서 | 각 Column에 JSON String 저장 | 확정 |
| Q10 | 문단번호 미존재 | 문단 단위 내부 번호 생성 | 확정 |
| Q11 | 대표 독립항 | 대표 독립항 하나 | 선정 기준 협의 필요 |
| Q12 | serialNumber | API에서 제공하는 Serial Number | 확정 |
| Q13 | 이미지 | 전체 도면 페이지 수집 | 확정 |
| Q14 | 추가 필드 | 기존 30개 필드 유지, 확장 Metadata 별도 관리 | 확정 |
| Q15 | DB 운영 | Canonical JSON 기준 독립 적재 | 확정 |
| Q16 | 이미지 처리 옵션 | `--image NO` Argument 지원 | 세부 동작 협의 필요 |

## 1.2 PRD v0.1 대비 주요 변경사항

| 설계 항목 | v0.1 | v0.2 |
|---|---|---|
| 데이터 규모 | 미확정 | 1,000만 건 이상 |
| 수집 방식 | 번호 및 목록 중심 | 기간 기반 전체 수집 |
| Primary Key | documentId 권장 | applicationNumber |
| 저장 단위 | 문헌 단위 권장 | 출원 단위 |
| 명세서 선택 | 공개·등록 별도 저장 | 등록문헌 우선 |
| 원본 데이터 | 일반 파일 | 압축 파일 |
| SQLite 명세서 | 미확정 | JSON String |
| 문단번호 생성 | 선택 사항 | 자동 생성 |
| 번역 | 미확정 | 수행하지 않음 |
| 이미지 처리 | 기본 처리 | Argument 기반 선택 |
| 추가 Metadata | 추가 필드 제안 | 별도 관리 |
| 처리 Architecture | 일반 Batch | 대규모 증분 처리 |

---

# PART 2. 대규모 데이터 구축 Architecture

## 2.1 시스템 설계 목표

1,000만 건 이상의 특허문헌을 수집하는 경우 단순한 API 호출 및 DB Insert 프로그램으로는 운영상 한계가 발생할 수 있다.

따라서 시스템을 다음 다섯 개의 독립적인 Pipeline으로 구분한다.

| Pipeline | 역할 |
|---|---|
| Discovery Pipeline | 수집 대상 특허번호 탐색 |
| Acquisition Pipeline | API 호출 및 원본 데이터 확보 |
| Processing Pipeline | Parsing, 정규화 및 검증 |
| Persistence Pipeline | Canonical Data 및 DB 적재 |
| Maintenance Pipeline | 신규 문헌, 등록문헌, 상태 변경 업데이트 |

## 2.2 전체 Architecture

```text
┌──────────────────────────────────────────────────┐
│                CLI / Configuration               │
│                                                  │
│ country / date range / image / database / mode   │
└────────────────────────┬─────────────────────────┘
                         │
                         ▼
┌──────────────────────────────────────────────────┐
│               Collection Planner                 │
│                                                  │
│  국가별 수집 계획 / 기간 분할 / Batch 생성          │
└────────────────────────┬─────────────────────────┘
                         │
                         ▼
┌──────────────────────────────────────────────────┐
│               Discovery Pipeline                 │
│                                                  │
│  기간 검색 / Pagination / 출원번호 수집             │
└────────────────────────┬─────────────────────────┘
                         │
                         ▼
┌──────────────────────────────────────────────────┐
│                Persistent Job Queue              │
│                                                  │
│  applicationNumber / Priority / Status / Retry   │
└────────────────────────┬─────────────────────────┘
                         │
             ┌───────────┴───────────┐
             ▼                       ▼
┌─────────────────────┐   ┌────────────────────────┐
│     USPTO ODP       │   │      KIPRIS Plus       │
│        US           │   │      KR / Others       │
└──────────┬──────────┘   └────────────┬───────────┘
           └──────────────┬───────────┘
                          ▼
┌──────────────────────────────────────────────────┐
│               Compressed Raw Storage             │
│                                                  │
│  XML / JSON / PDF / Image / Source Metadata      │
└────────────────────────┬─────────────────────────┘
                         │
                         ▼
┌──────────────────────────────────────────────────┐
│              Document Selection Engine           │
│                                                  │
│  등록문헌 존재 → 등록문헌                           │
│  등록문헌 미존재 → 공개문헌                         │
└────────────────────────┬─────────────────────────┘
                         │
                         ▼
┌──────────────────────────────────────────────────┐
│               Processing Pipeline                │
│                                                  │
│  Bibliographic Parser                            │
│  Specification Parser                            │
│  Claim Parser                                    │
│  Paragraph ID Generator                          │
│  Image Processor (Optional)                      │
│  Normalizer / Validator                          │
└────────────────────────┬─────────────────────────┘
                         │
                         ▼
┌──────────────────────────────────────────────────┐
│               Canonical Data Storage             │
│                                                  │
│  Standard Patent JSON + Extended Metadata        │
└────────────────────────┬─────────────────────────┘
                         │
          ┌──────────────┼──────────────┐
          ▼              ▼              ▼
┌────────────────┐ ┌──────────────┐ ┌──────────────┐
│    SQLite3     │ │    DuckDB    │ │   MongoDB    │
│  Flat Columns  │ │    Hybrid    │ │   Document   │
└────────────────┘ └──────────────┘ └──────────────┘
                         │
                         ▼
┌──────────────────────────────────────────────────┐
│             Maintenance & Monitoring             │
│                                                  │
│  Incremental Update / Recovery / Validation      │
└──────────────────────────────────────────────────┘
```

## 2.3 시스템 구성 모듈

| Module | 주요 역할 | 필수 여부 |
|---|---|---|
| Configuration Manager | 환경변수 및 설정 관리 | 필수 |
| Collection Planner | 수집 기간 및 작업 분할 | 필수 |
| Country Router | 국가별 API 선택 | 필수 |
| Patent Discovery | 수집 대상 출원번호 탐색 | 필수 |
| Job Queue | 수집 작업 관리 | 필수 |
| API Client | API 통신 공통 처리 | 필수 |
| USPTO Adapter | 미국 특허 수집 | 필수 |
| KIPRIS Adapter | 한국 및 해외 특허 수집 | 필수 |
| Raw Data Manager | 원본 압축 저장 | 필수 |
| Document Selector | 등록·공개문헌 선택 | 필수 |
| Specification Parser | 명세서 구조 분석 | 필수 |
| Claim Parser | 청구항 및 독립항 분석 | 필수 |
| Image Processor | 전체 도면 처리 | 선택 실행 |
| Canonical Builder | 표준 JSON 생성 | 필수 |
| Metadata Manager | 확장 Metadata 관리 | 필수 |
| Data Validator | 데이터 검증 | 필수 |
| SQLite Writer | SQLite3 적재 | 선택 실행 |
| DuckDB Writer | DuckDB 적재 | 선택 실행 |
| MongoDB Writer | MongoDB 적재 | 선택 실행 |
| Update Manager | 신규 및 변경 문헌 갱신 | 필수 |
| Recovery Manager | 실패 작업 복구 | 필수 |
| Monitoring Manager | 진행률 및 통계 관리 | 필수 |

---

# PART 3. 데이터 규모 및 Storage 설계

## 3.1 예상 데이터 규모

최소 목표 규모를 1,000만 출원으로 설정한다.

단, 하나의 출원에 공개문헌과 등록문헌이 모두 존재할 수 있으므로 실제 수집하는 원본 문헌 수는 최종 DB의 Row 수보다 많을 수 있다.

| 항목 | 기준 |
|---|---:|
| 최소 목표 출원 수 | 10,000,000 |
| 최종 DB 저장 단위 | 출원 |
| 출원별 최종 Row 수 | 1 |
| 출원별 원본 문헌 수 | 1개 이상 |
| DB 종류 | 3개 |
| 원본 데이터 저장 | 압축 |
| 이미지 저장 | 선택적 |

## 3.2 예상 저장 용량

다음은 실제 API 응답을 측정하기 전의 가정에 기반한 용량 시나리오이다.

| 데이터 구분 | 출원당 평균 크기 가정 | 1,000만 건 기준 |
|---|---:|---:|
| 압축 원본 데이터 | 50 KB | 500 GB |
| Canonical JSON | 100 KB | 1 TB |
| SQLite3 데이터 | 100 KB | 1 TB |
| DuckDB 데이터 | 50 KB | 500 GB |
| MongoDB 데이터 | 100 KB | 1 TB |
| 전체 도면 | 500 KB | 5 TB |
| 확장 Metadata | 5 KB | 50 GB |
| 합계 |  | 약 9.05 TB |

위 용량은 인덱스, 백업, 임시 파일, 공개·등록문헌 중복 보관 및 DB 엔진별 실제 압축률을 제외한 예시이다.

### 이미지 수집 여부에 따른 용량 비교

| 구분 | 이미지 미포함 | 이미지 포함 |
|---|---:|---:|
| 기본 데이터 | 4.05 TB | 4.05 TB |
| 이미지 | 0 TB | 5 TB |
| 총 예상 용량 | 4.05 TB | 9.05 TB |

따라서 추가 요청하신 `--image NO` 옵션은 단순한 편의 기능이 아니라, 데이터 구축 비용과 처리 시간을 제어하는 중요한 기능으로 정의한다.

실제 용량 산정은 US 및 KR 표본 데이터를 수집하여 측정한 후 확정한다.

## 3.3 수집 처리량 시나리오

1,000만 건을 수집할 때 API 호출량은 다음과 같이 계산할 수 있다.

출원당 평균 API 호출 횟수를 5회로 가정하면 총 5,000만 회의 API 호출이 필요하다.

| 일일 API 호출 가능량 | 예상 소요 기간 |
|---:|---:|
| 10,000회 | 5,000일 |
| 100,000회 | 500일 |
| 500,000회 | 100일 |
| 1,000,000회 | 50일 |
| 5,000,000회 | 10일 |

실패 재시도, 검색 API 호출, 이미지 다운로드 및 업데이트 호출은 제외한 계산이다.

**1,000만 건 이상의 프로젝트에서는 API Rate Limit 및 대량 데이터 제공 서비스 이용 가능 여부가 개발 성능보다 먼저 검증되어야 한다.**

API 이외의 Bulk Data 방식은 현재 확정된 수집 방식에 포함하지 않되, API만으로 목표 규모 달성이 어려운 경우 대안으로 협의한다.

---

# PART 4. 기간 기반 특허 수집 설계

## 4.1 Collection Planner

특정 기간에 해당하는 전체 특허문헌을 수집하기 위해 Collection Planner를 구성한다.

Collection Planner는 다음 정보를 입력받는다.

| Parameter | 설명 |
|---|---|
| country | 수집 대상 국가 |
| start_date | 수집 시작일 |
| end_date | 수집 종료일 |
| date_type | 검색 기준 날짜 |
| image | 이미지 처리 여부 |
| database | 적재 대상 DB |
| mode | 실행 모드 |
| workers | 병렬 처리 Worker 수 |
| resume | 이전 작업 재개 여부 |

## 4.2 CLI Argument 설계

**[설계 제안]** 향후 Python 구현 시 사용할 실행 인터페이스를 다음과 같이 정의한다.

아래 내용은 실제 구현 코드가 아닌 CLI 사용 명세이다.

```text
patentdb collect
    --country US
    --start-date 2024-01-01
    --end-date 2024-12-31
    --date-type publication
    --image NO
    --database ALL
    --mode INITIAL
```

| Argument | 허용 값 | 기본값 제안 |
|---|---|---|
| `--country` | US, KR, JP, CN, EP, WO, ALL | 필수 입력 |
| `--start-date` | YYYY-MM-DD | 필수 입력 |
| `--end-date` | YYYY-MM-DD | 필수 입력 |
| `--date-type` | application, publication, grant | publication |
| `--image` | YES, NO, ASK | ASK |
| `--database` | SQLITE, DUCKDB, MONGODB, ALL, NONE | ALL |
| `--mode` | INITIAL, INCREMENTAL, REPROCESS | INITIAL |
| `--workers` | 양의 정수 | 설정 파일 참조 |
| `--resume` | YES, NO | YES |

`--database NONE`은 DB 적재 없이 Canonical JSON까지만 생성하는 모드이다.

## 4.3 날짜 검색 기준

**[협의 필요]**

특정 기간의 특허문헌 전체 수집이라는 요구사항에서 기준 날짜를 확정해야 한다.

| 날짜 기준 | 의미 | 특징 |
|---|---|---|
| applicationDate | 출원일 기준 | 특정 연도 출원 집단 구축에 적합 |
| publicationDate | 공개일 기준 | 신규 공개문헌 수집에 적합 |
| grantDate | 등록일 기준 | 신규 등록문헌 수집에 적합 |
| modifiedDate | 최종 변동일 기준 | 기존 데이터 업데이트에 적합 |

초기 구축과 지속적인 업데이트의 날짜 기준은 다르게 적용할 수 있다.

예를 들어 초기 구축은 출원일 기준으로 수행하고, 이후에는 공개일·등록일·최종 변동일을 이용하여 신규 문헌 및 변경 문헌을 확보할 수 있다.

단, 비공개 출원은 출원일 검색을 하더라도 수집할 수 없으므로 과거 기간에 대한 재검색이 필요할 수 있다.

## 4.4 검색 기간 자동 분할

대규모 기간 검색에서 API의 검색 결과 제한 및 Pagination 제한을 고려하여 기간을 자동으로 분할한다.

```text
전체 수집 기간
2020-01-01 ~ 2020-12-31
          │
          ▼
       월 단위 분할
          │
          ├── 2020-01
          ├── 2020-02
          └── ...
                 │
                 ▼
          결과 건수 확인
                 │
        ┌────────┴────────┐
        ▼                 ▼
    제한 이내          제한 초과
        │                 │
        ▼                 ▼
    Pagination         일 단위 분할
```

| ID | 요구사항 |
|---|---|
| DISC-001 | 국가별 검색 가능 기간을 설정할 수 있어야 한다. |
| DISC-002 | 검색 기간을 자동 분할할 수 있어야 한다. |
| DISC-003 | 검색 결과 제한 초과 시 더 작은 기간으로 재분할한다. |
| DISC-004 | Pagination 누락 여부를 검증한다. |
| DISC-005 | 검색 결과의 applicationNumber를 정규화한다. |
| DISC-006 | 동일 출원번호가 반복 검색되어도 중복 Job을 생성하지 않는다. |
| DISC-007 | 검색 기간별 완료 상태를 저장한다. |
| DISC-008 | API 호출 실패 시 해당 검색 구간만 재처리한다. |
| DISC-009 | 일 단위 분할로도 결과 제한을 해결하지 못하면 추가 검색 조건 또는 공식 대량 제공 방식으로 처리한다. |
| DISC-010 | 수집 기간 경계에서 문헌이 누락되지 않도록 검증한다. |

## 4.5 Discovery와 상세 수집의 분리

검색 결과를 얻는 즉시 모든 상세정보를 수집하는 구조는 피한다.

```text
Step 1. 검색 대상 특허번호 확보
                ↓
Step 2. 수집 대상 목록 저장
                ↓
Step 3. 기존 DB와 중복 확인
                ↓
Step 4. 상세정보 수집 Job 생성
                ↓
Step 5. API 상세정보 호출
```

이 구조를 사용하면 검색 작업과 상세정보 수집 작업을 독립적으로 재개하거나 재실행할 수 있다.

---

# PART 5. applicationNumber 기반 데이터 모델

## 5.1 Primary Key 정책

사용자 요구사항에 따라 `applicationNumber`를 Primary Key로 확정한다.

| Database | Primary Key |
|---|---|
| SQLite3 | applicationNumber |
| DuckDB | applicationNumber |
| MongoDB | `_id`에 applicationNumber 사용 |

MongoDB에서는 `app.applicationNumber`에도 동일한 값을 유지한다.

국가별 Table 및 Collection이 분리되어 있으므로 해당 국가 내에서 정규화된 출원번호의 유일성을 보장한다.

## 5.2 Application과 Document의 관계

```text
Application
applicationNumber = US18123456
          │
          ├── Publication Document
          │   US20240123456A1
          │
          └── Granted Document
              US12345678B2
```

최종 DB에는 출원번호 기준 하나의 Row 또는 Document만 저장한다.

다만 원본 저장소에서는 공개문헌과 등록문헌을 구분하여 관리할 수 있도록 한다.

## 5.3 최종 저장 구조

| applicationNumber (PK) | publicationNumber | patentNumber | Specification Source |
|---|---|---|---|
| US18123456 | US20240123456A1 | US12345678B2 | Grant |
| US18123457 | US20240123457A1 | NULL | Publication |
| US18123458 | NULL | US12345679B1 | Grant |

공개번호와 등록번호는 하나의 Row에서 함께 관리하되, 명세서 본문은 선택된 하나의 문헌을 기준으로 저장한다.

이는 Q3의 출원 단위 통합 저장과 Q4의 등록문헌 우선 정책을 결합한 설계이다.

**[협의 필요]** 공개명세서와 등록명세서의 전문을 하나의 Row 안에 모두 저장하려는 의도였다면 추가 구조가 필요하다. 현재 v0.2에서는 두 문헌의 식별정보를 함께 저장하고 본문은 등록문헌을 우선하는 것으로 해석하였다.

## 5.4 Document Selection Engine

| 공개문헌 | 등록문헌 | 선택 결과 |
|---|---|---|
| 존재 | 존재 | 등록문헌 |
| 존재 | 미존재 | 공개문헌 |
| 미존재 | 존재 | 등록문헌 |
| 미존재 | 미존재 | 수집 보류 |
| 존재 | 존재하나 전문 수집 실패 | 별도 예외 정책 적용 |

### 문헌 선택 Flow

```text
applicationNumber
        │
        ▼
등록번호 존재 여부 확인
        │
   ┌────┴────┐
  YES        NO
   │          │
   ▼          ▼
등록문헌     공개번호 확인
   │          │
   │     ┌────┴────┐
   │    YES        NO
   │     │          │
   │     ▼          ▼
   │   공개문헌    수집 보류
   │     │
   └──┬──┘
      ▼
Canonical JSON 생성
```

## 5.5 공개문헌에서 등록문헌으로 전환

최초 수집 당시 공개문헌만 존재하다가 이후 등록되는 경우를 처리해야 한다.

### 최초 수집

| Field | Value |
|---|---|
| applicationNumber | US18123456 |
| publicationNumber | US20240123456A1 |
| patentNumber | null |
| grantDate | null |
| currentStatus | PUBLISHED |
| allClaims | 공개문헌 청구항 |
| detailedDescription | 공개문헌 명세서 |
| drawingPath | 공개문헌 도면 경로 |

### 등록 이후 업데이트

| Field | Value |
|---|---|
| applicationNumber | US18123456 |
| publicationNumber | US20240123456A1 |
| patentNumber | US12345678B2 |
| grantDate | 2025-05-20 |
| currentStatus | GRANTED |
| allClaims | 등록문헌 청구항 |
| detailedDescription | 등록문헌 명세서 |
| drawingPath | 등록문헌 도면 경로 또는 null |

Primary Key는 변경하지 않는다.

등록문헌으로 전환할 때는 명세서, 청구항, 도면 등 문헌에 종속되는 정보를 하나의 논리적 Version으로 갱신한다.

공개문헌의 청구항과 등록문헌의 상세한 설명이 혼합되는 상황을 방지해야 한다.

## 5.6 확장 Metadata를 이용한 문헌 추적

기존 30개 필드는 변경하지 않고 별도 Metadata를 이용하여 현재 선택된 문헌을 추적한다.

```json
{
  "applicationNumber": "US18123456",
  "countryCode": "US",
  "activeDocument": {
    "documentId": "US12345678B2",
    "documentType": "GRANT",
    "kindCode": "B2",
    "languageCode": "en"
  },
  "availableDocuments": [
    {
      "documentId": "US20240123456A1",
      "documentType": "PUBLICATION"
    },
    {
      "documentId": "US12345678B2",
      "documentType": "GRANT"
    }
  ],
  "contentVersion": 2
}
```

위 예시는 확장 Metadata 구조 제안이며, 기존 특허 JSON에는 추가하지 않는다.

---

# PART 6. API 서비스 분석 및 수집 전략

## 6.1 KIPRIS Plus 제공 서비스 분석

제공해 주신 API 명세를 기준으로 서비스를 다음과 같이 분류한다.

| 서비스 분류 | 주요 역할 | Pipeline |
|---|---|---|
| 일반 검색 | 단어 및 번호 검색 | Discovery |
| 항목별 검색 | 기간별·조건별 특허 탐색 | Discovery |
| 서지정보 | 기본 서지정보 및 청구항 수집 | Acquisition |
| 도면 전문 | PDF 및 대표도면 확보 | Acquisition |
| 부가기능 | 신규 및 변동 문헌 탐색 | Maintenance |

## 6.2 KIPRIS Plus 서비스별 활용 계획

| 제공 항목 | 활용 목적 | 우선순위 |
|---|---|---|
| 출원일자 검색 | 초기 기간별 수집 | 높음 |
| 공개일자 검색 | 신규 공개문헌 수집 | 높음 |
| 등록일자 검색 | 신규 등록문헌 수집 | 높음 |
| 서지상세정보 | 기본 서지정보 수집 | 높음 |
| 서지요약정보 | 간략 정보 및 사전 검증 | 보통 |
| 초록 | abstract 수집 | 높음 |
| 청구항 | allClaims 수집 | 높음 |
| CPC | 분류정보 수집 | 높음 |
| 패밀리정보 | familyInfo 수집 | 높음 |
| 패밀리출원번호 | Family 식별정보 확보 | 높음 |
| 공개전문 PDF | 공개명세서 확보 | 높음 |
| 공고전문 PDF | 등록명세서 확보 | 높음 |
| 정정공고 PDF | 정정문헌 확보 | 협의 필요 |
| 대표도면 | thumbnailPath 생성 | 선택 |
| 전문파일정보 | 전문 제공 여부 및 파일 확인 | 높음 |
| 모든전문및대표도유무 | 다운로드 가능 여부 확인 | 높음 |
| 변동정보 | 기존 특허 변경사항 탐색 | 높음 |
| 변동정보2 | 증분 업데이트 | 높음 |
| 최종 변동일자 | Update Checkpoint | 높음 |
| 우선권정보 | 확장 Metadata | 보통 |
| 선행기술조사문헌 | Graph DB용 확장 Metadata | 보통 |
| 행정처리 | currentStatus 보조 정보 | 높음 |

## 6.3 KIPRIS Plus 필드 매핑 초안

제공해 주신 서비스 목록을 기준으로 작성한 매핑 후보이다. 실제 응답 필드와의 일대일 매핑은 아직 검증되지 않았다.

| 표준 Field | API 서비스 후보 | 처리 방식 | 검증 상태 |
|---|---|---|---|
| applicationNumber | 서지상세정보 | 직접 매핑 | 확인 필요 |
| applicationType | 서지상세정보 | 직접 또는 코드 변환 | 확인 필요 |
| applicationDate | 서지상세정보 | 날짜 변환 | 확인 필요 |
| applicantName | 출원인 | 복수 값 처리 | 확인 필요 |
| applicantCountry | 출원인 | 국가 코드 변환 | 확인 필요 |
| currentStatus | 서지상세정보, 행정처리 | 상태 정규화 | 확인 필요 |
| publicationNumber | 서지상세정보 | 직접 매핑 | 확인 필요 |
| publicationDate | 서지상세정보 | 날짜 변환 | 확인 필요 |
| patentNumber | 서지상세정보 | 직접 매핑 | 확인 필요 |
| grantDate | 서지상세정보 | 날짜 변환 | 확인 필요 |
| ptaDays | 국가별 제도 정보 | 적용 여부 확인 | 미확정 |
| assigneeName | 등록권자 관련 정보 | 권리자 의미 확인 | 확인 필요 |
| familyInfo | 패밀리정보 | 구조화 | 확인 필요 |
| cpcMain | CPC | Main 구분 확인 | 확인 필요 |
| cpcFurther | CPC | Further 구분 확인 | 확인 필요 |
| cpcSearched | CPC | Searched 구분 확인 | 미확정 |
| numberOfClaims | 청구항 | 직접 매핑 또는 계산 | 확인 필요 |
| numberOfFigures | 전문 및 도면 | 직접 매핑 또는 계산 | 확인 필요 |
| exemplaryClaim | 청구항 | 대표항 정보 확인 | 미확정 |
| inventionTitle | 서지상세정보 | 직접 매핑 | 확인 필요 |
| abstract | 초록 | 직접 매핑 | 확인 필요 |
| allClaims | 청구항 | 청구항별 구조화 | 확인 필요 |
| rep_ind_Claim | 청구항 | 대표 독립항 선정 | 규칙 필요 |
| briefSummary | 전문 데이터 | Section Parsing | 미확정 |
| detailedDescription | 전문 데이터 | Paragraph Parsing | 미확정 |
| briefSummaryBackground | 전문 데이터 | Section Parsing | 미확정 |
| briefSummarySummary | 전문 데이터 | Section Parsing | 미확정 |
| drawingPath | 도면 전문 | 파일 저장 후 경로 생성 | 확인 필요 |
| thumbnailPath | 대표도면 | 파일 저장 후 경로 생성 | 확인 필요 |
| serialNumber | API 응답 | 직접 매핑 | 미확정 |

## 6.4 핵심 기술 검증 사항: XML과 PDF

이번에 제공해 주신 KIPRIS Plus 서비스 목록에서 가장 중요하게 확인해야 할 부분이다.

현재 목록에는 다음 전문 제공 항목이 명시되어 있다.

- 공개전문 PDF
- 공고전문 PDF
- 정정공고 PDF
- 공개책자 및 공보책자
- 전문파일정보
- 표준화 공고전문 PDF

그러나 **특허명세서 전문 XML을 제공하는 서비스가 목록에 명시적으로 나타나 있지 않다.**

API 응답 자체가 XML이라는 것과 특허명세서 전문이 구조화된 XML로 제공된다는 것은 서로 다른 의미이다.

### Case A. 명세서 전문 XML을 제공하는 경우

```text
Specification XML
        ↓
XML Tag Parsing
        ↓
Section Classification
        ↓
Paragraph Number Extraction
        ↓
Canonical JSON
```

### Case B. 명세서 전문 PDF만 제공하는 경우

```text
Specification PDF
        ↓
PDF Text Extraction
        ↓
Page Layout Analysis
        ↓
Section Classification
        ↓
Paragraph Number Extraction
        ↓
Canonical JSON
```

### Case C. 이미지 기반 PDF만 제공하는 경우

```text
Scanned PDF
        ↓
OCR
        ↓
Text Reconstruction
        ↓
Section Classification
        ↓
Paragraph Reconstruction
        ↓
Canonical JSON
```

| 비교 항목 | XML | Text PDF | Scanned PDF |
|---|---|---|---|
| 문단번호 보존 | 용이 | 조건부 가능 | OCR 정확도에 의존 |
| Section 구분 | 구조 기반 | 제목 및 Layout 분석 | OCR 및 Layout 분석 |
| 청구항 구분 | 용이 | 추가 분석 필요 | 오류 가능성 높음 |
| 표 및 수식 보존 | 상대적으로 유리 | 어려움 | 어려움 |
| 처리 속도 | 빠름 | 상대적으로 느림 | 느림 |
| 대규모 처리 적합성 | 높음 | 중간 | 낮음 |

1,000만 건 이상을 구축하는 프로젝트에서는 XML 전문 확보 여부가 처리 비용 및 데이터 품질에 큰 영향을 미친다.

따라서 API 검증 단계에서 **명세서 전문 XML 확보 가능 여부를 최우선 검증 항목으로 설정한다.**

## 6.5 USPTO ODP API 검증

USPTO ODP 역시 다음 항목을 구분하여 확인해야 한다.

| 데이터 구분 | 확인 대상 |
|---|---|
| Application Metadata | 출원 및 서지정보 |
| Patent Status | 출원 진행 상태 |
| Assignment | 권리 이전 정보 |
| PTA | 특허기간 조정 정보 |
| Continuity | Continuation, Divisional 등 |
| Classification | CPC 정보 |
| Document Retrieval | 특허 관련 문서 |
| Publication Full Text | 공개명세서 전문 |
| Grant Full Text | 등록명세서 전문 |
| Drawing Data | 도면 이미지 |
| Bulk Data | 대량 데이터 확보 가능성 |

현재 USPTO ODP의 실제 Endpoint별 응답 명세를 확보하지 않았으므로 전문 XML 및 도면을 포함한 모든 항목의 수집 가능성을 확정하지 않는다.

---

# PART 7. Raw Data Storage 설계

## 7.1 압축 원본 저장 정책

사용자 요구사항에 따라 원본 데이터는 압축하여 저장한다.

단, 1,000만 건 이상에서는 출원번호마다 Directory와 여러 개의 파일을 생성할 경우 파일 수가 지나치게 많아질 수 있다.

예를 들어 출원당 원본 파일이 평균 5개라면 5,000만 개의 파일을 관리해야 한다.

따라서 대규모 파일 저장 방식 자체를 별도 설계 대상으로 정의한다.

## 7.2 저장 방식 비교

| 방식 | 설명 | 장점 | 단점 |
|---|---|---|---|
| Individual GZIP | 원본 파일별 압축 | 개별 접근 용이 | 파일 수 증가 |
| Application ZIP | 출원별 ZIP 파일 | 출원 단위 관리 | 1,000만 개 이상 파일 |
| Batch Archive | 여러 출원 단위 압축 | 파일 수 감소 | 개별 접근 복잡 |
| JSONL + Zstandard | Batch 단위 구조화 압축 | 대량 순차 처리 유리 | Binary 별도 처리 필요 |
| Object Storage | 객체 단위 저장 | 확장성 | 인프라 필요 |

## 7.3 권장 Raw Storage 구조

**[설계 제안]** 초기에는 파일 시스템 기반으로 구현하되, 국가·연도·Batch 단위로 분할하고 향후 Object Storage로 확장할 수 있도록 한다.

```text
storage/
│
├── raw/
│   ├── US/
│   │   ├── 2023/
│   │   │   ├── 01/
│   │   │   │   ├── batch_000001.tar.zst
│   │   │   │   ├── batch_000002.tar.zst
│   │   │   │   └── manifest.jsonl
│   │   │   └── 02/
│   │   └── 2024/
│   └── KR/
│
├── canonical/
│   ├── US/
│   │   └── 2024/
│   │       ├── batch_000001.jsonl.zst
│   │       └── batch_000002.jsonl.zst
│   └── KR/
│
├── metadata/
│   ├── US/
│   └── KR/
│
└── images/
    ├── US/
    └── KR/
```

압축 형식은 GZIP, ZIP, Zstandard 등을 실제 데이터로 비교한 후 확정한다.

## 7.4 Manifest 관리

압축 파일 내부에 저장된 특허문헌의 위치를 추적하기 위한 Manifest를 관리한다.

```json
{
  "applicationNumber": "US18123456",
  "documentId": "US12345678B2",
  "source": "USPTO_ODP",
  "fileType": "XML",
  "archivePath": "raw/US/2024/01/batch_000001.tar.zst",
  "memberPath": "US18123456/grant.xml",
  "checksum": "SHA256_VALUE",
  "retrievedAt": "2026-12-18T00:00:00Z"
}
```

## 7.5 원본 저장 요구사항

| ID | 요구사항 |
|---|---|
| RAW-001 | API 응답 원본을 압축 저장한다. |
| RAW-002 | 공개문헌과 등록문헌 원본을 구분한다. |
| RAW-003 | 원본 데이터의 무결성을 Hash로 검증한다. |
| RAW-004 | 압축 파일 내부의 특정 문헌을 추적할 수 있어야 한다. |
| RAW-005 | Parser 변경 시 원본 데이터로부터 재처리할 수 있어야 한다. |
| RAW-006 | 동일한 원본 데이터의 불필요한 중복 저장을 방지한다. |
| RAW-007 | 원본 데이터 손상 시 해당 문헌 또는 Batch를 식별한다. |
| RAW-008 | API Key가 포함된 URL이나 인증정보는 저장하지 않는다. |
| RAW-009 | 압축 완료 및 무결성 검증 전에는 원본 임시 파일을 삭제하지 않는다. |

---

# PART 8. Specification 및 Claim 처리 상세화

## 8.1 명세서 문단 구조

원본 문단번호가 존재하는 경우 원본 번호를 그대로 보존한다.

```json
{
  "detailedDescription": {
    "detailedDescription-0001": "Original paragraph 1...",
    "detailedDescription-0002": "Original paragraph 2...",
    "detailedDescription-0010": "Original paragraph 10..."
  }
}
```

원본 번호가 연속되지 않더라도 임의로 재정렬하거나 재번호를 부여하지 않는다.

## 8.2 문단번호가 없는 경우

사용자 요구사항에 따라 문단 단위로 내부 번호를 생성한다.

```json
{
  "detailedDescription": {
    "detailedDescription-G0001": "First paragraph...",
    "detailedDescription-G0002": "Second paragraph...",
    "detailedDescription-G0003": "Third paragraph..."
  }
}
```

### 문단 ID 생성 규칙

| 상황 | Key 형식 |
|---|---|
| 원본 문단번호 존재 | `fieldName-0001` |
| 원본 문단번호 미존재 | `fieldName-G0001` |
| 원본 청구항 번호 존재 | `allClaims-0001` |
| 대표 독립항 | `rep_ind_Claim-0001` |

`G` Prefix는 시스템에서 생성한 번호임을 구분하기 위한 설계 제안이다.

## 8.3 문단 순서 보존

JSON Object의 Key만으로 원본 문단 순서를 복원하는 방식에는 한계가 있을 수 있다.

따라서 확장 Metadata에 원본 문단 순서와 생성 여부를 별도로 기록하는 방안을 제안한다.

```json
{
  "paragraphMetadata": {
    "detailedDescription": [
      {
        "key": "detailedDescription-0001",
        "sequence": 1,
        "numberType": "ORIGINAL"
      },
      {
        "key": "detailedDescription-G0001",
        "sequence": 2,
        "numberType": "GENERATED"
      }
    ]
  }
}
```

## 8.4 다국어 원문 보존

| 국가 | 기본 명세서 언어 예시 | 처리 정책 |
|---|---|---|
| US | English | 원문 보존 |
| KR | Korean | 원문 보존 |
| JP | Japanese | 원문 보존 |
| CN | Chinese | 원문 보존 |
| EP | English, German, French | 실제 문헌 언어 보존 |
| WO | 복수 언어 | 실제 공개 언어 보존 |

번역문 생성 및 저장은 이번 프로젝트 범위에서 제외한다.

## 8.5 rep_ind_Claim 처리

`rep_ind_Claim`은 대표 독립항 하나만 저장한다.

```json
{
  "rep_ind_Claim": {
    "rep_ind_Claim-0001": "A display apparatus comprising..."
  }
}
```

다만 대표 독립항을 선택하는 규칙은 아직 확정되지 않았다.

### 대표 독립항 선정 방식

| Option | 선정 방식 | 특징 |
|---|---|---|
| A | 첫 번째 독립항 | 일관성 및 구현 용이 |
| B | API에서 지정한 대표 독립항 | 제공되는 경우 원본 정보 활용 |
| C | 가장 짧은 독립항 | 단순하지만 대표성 보장 어려움 |
| D | 장치 독립항 우선 | 특정 기술 분야에 유리할 수 있음 |
| E | API 대표항 우선, 미제공 시 첫 번째 독립항 | 범용적인 처리 가능 |
| F | AI 분석을 통한 대표 독립항 선정 | 비용 및 판단 기준 문제 |

**권장안은 Option E이다.**

1,000만 건 이상의 데이터 구축 단계에서는 LLM을 이용한 대표 독립항 선정이 비용과 재현성 측면에서 부담이 될 수 있으므로 규칙 기반으로 처리하는 것이 적합하다.

## 8.6 exemplaryClaim과 rep_ind_Claim 구분

| Field | 제안하는 의미 |
|---|---|
| exemplaryClaim | API 또는 원본 문헌에서 제공하는 대표 청구항 번호 |
| rep_ind_Claim | 선정된 대표 독립항의 전문 |

예를 들어 API에서 대표 청구항을 1항으로 지정한 경우 다음과 같이 저장한다.

```json
{
  "meta": {
    "exemplaryClaim": "1"
  },
  "specification": {
    "rep_ind_Claim": {
      "rep_ind_Claim-0001": "A display apparatus comprising..."
    }
  }
}
```

이 정의는 Round 2 인터뷰에서 확정한다.

---

# PART 9. 이미지 선택 처리 설계

## 9.1 Image Processing Argument

사용자 추가 요구사항을 반영하여 `--image` Argument를 정의한다.

| Argument | 동작 |
|---|---|
| `--image YES` | 전체 도면 및 대표도면 처리 |
| `--image NO` | 이미지 관련 후속 절차 생략 |
| `--image ASK` | 실행 시작 시 사용자에게 이미지 처리 여부 문의 |
| Argument 미입력 | ASK 적용 제안 |

## 9.2 사용자 문의 방식

`--image ASK` 또는 Argument가 입력되지 않은 경우 다음과 같이 문의하는 방식을 제안한다.

```text
==================================================
Patent Document Database - Collection Configuration
==================================================

Country       : US
Start Date    : 2024-01-01
End Date      : 2024-12-31
Database      : ALL
Mode          : INITIAL

특허 도면(Image) 관련 후속 절차를 진행하시겠습니까?

[Y] YES - 전체 도면 및 대표도면 수집
[N] NO  - Text 및 서지정보만 수집

Select [Y/N]:
==================================================
```

`--image NO`가 명시적으로 입력된 경우에는 사용자의 의사가 이미 정해진 것으로 간주하여 추가 문의 없이 이미지 처리를 생략하는 것을 제안한다.

## 9.3 이미지 처리 Flow

```text
Patent Acquisition
        │
        ▼
Text / Bibliographic Processing
        │
        ▼
Image Option Check
        │
   ┌────┴────┐
  YES        NO
   │          │
   ▼          │
도면 존재 확인  │
   │          │
전체 도면 수집  │
   │          │
대표도면 수집   │
   │          │
이미지 검증     │
   │          │
경로 생성      │
   │          │
   └────┬─────┘
        ▼
Canonical JSON 생성
        │
        ▼
Database Loading
```

## 9.4 `--image NO` 적용 범위

| 처리 항목 | YES | NO |
|---|---|---|
| 서지정보 수집 | 수행 | 수행 |
| 명세서 전문 수집 | 수행 | 수행 |
| 청구항 수집 | 수행 | 수행 |
| 전문 PDF 다운로드 | 필요 시 수행 | 필요 시 수행 |
| 명세서 Text 추출 | 수행 | 수행 |
| 도면 전용 API 호출 | 수행 | 생략 |
| 도면 페이지 추출 | 수행 | 생략 |
| 이미지 파일 저장 | 수행 | 생략 |
| 대표도면 다운로드 | 수행 | 생략 |
| Thumbnail 생성 | 수행 | 생략 |
| 이미지 Hash 생성 | 수행 | 생략 |
| 이미지 파일 검증 | 수행 | 생략 |
| drawingPath | 저장 | 신규 문헌은 null |
| thumbnailPath | 저장 | 신규 문헌은 null |
| numberOfFigures | 수집 또는 계산 | 원본 정보에서 확보 가능한 경우 저장 |

중요한 점은 `--image NO`라고 하더라도 명세서 Text를 추출하기 위해 전문 PDF가 필요하다면 PDF는 다운로드해야 한다는 것이다.

이 경우 PDF에 포함된 도면을 별도의 이미지 파일로 추출하지 않는다.

## 9.5 이미지 미수집 시 JSON 구조

```json
{
  "image": {
    "drawingPath": null,
    "thumbnailPath": null
  }
}
```

별도 확장 Metadata에는 이미지 미수집 사유를 기록한다.

```json
{
  "imageProcessing": {
    "enabled": false,
    "status": "SKIPPED_BY_USER",
    "drawingDownloaded": false,
    "thumbnailDownloaded": false
  }
}
```

## 9.6 이미지 처리 상태

| Status | 의미 |
|---|---|
| NOT_REQUESTED | 이미지 수집 요청 없음 |
| SKIPPED_BY_USER | 사용자 옵션으로 생략 |
| PENDING | 이미지 수집 대기 |
| DOWNLOADING | 다운로드 중 |
| PROCESSING | 이미지 변환 중 |
| COMPLETED | 정상 완료 |
| PARTIAL | 일부 이미지 수집 완료 |
| NOT_AVAILABLE | 원본 도면 미제공 |
| FAILED | 이미지 처리 실패 |
| STALE | 기존 이미지가 현재 선택 문헌과 불일치 |

## 9.7 이미지 후속 수집 기능

**[설계 제안]**

초기에는 `--image NO`로 전체 특허 Text DB를 구축한 후 필요한 국가, 기간 또는 특허에 대해서만 이미지를 추가 수집할 수 있도록 한다.

```text
patentdb image
    --country US
    --start-date 2024-01-01
    --end-date 2024-12-31
    --status NOT_COLLECTED
```

이 기능을 실행할 때 기존 명세서와 서지정보는 불필요하게 다시 수집하지 않는다.

## 9.8 기존 이미지 보호 정책

이미지가 이미 수집된 특허를 `--image NO`로 다시 처리하는 경우 기존 이미지 경로를 무조건 null로 변경하면 안 된다.

| 상황 | 처리 정책 |
|---|---|
| 신규 문헌 + NO | 이미지 경로 null |
| 기존 문헌 + NO + 동일 문헌 Version | 기존 이미지 유지 |
| 기존 문헌 + YES | 이미지 수집 또는 검증 |
| 공개문헌에서 등록문헌으로 전환 + NO | 현재 이미지 경로 null, 기존 이미지 별도 보존 |
| 공개문헌에서 등록문헌으로 전환 + YES | 등록문헌 이미지 수집 |
| 이미지 다운로드 실패 | 실패 상태 기록 및 재처리 |

등록명세서와 공개문헌 도면이 잘못 연결되는 상황을 방지하는 것이 핵심이다.

---

# PART 10. Canonical Data Storage

## 10.1 Canonical JSON의 역할

Canonical JSON은 SQLite3, DuckDB, MongoDB의 공통 원천 데이터이다.

```text
Raw Data
    ↓
Canonical JSON
    │
    ├── SQLite3
    ├── DuckDB
    └── MongoDB
```

세 DB는 독립적으로 생성하거나 재구축할 수 있어야 한다.

## 10.2 Canonical JSON 저장 단위

논리적 저장 단위는 하나의 출원번호에 대응하는 JSON Object이다.

물리적 저장 단위는 대규모 처리를 고려하여 Batch 단위 JSON Lines 형식을 제안한다.

| 항목 | 정책 |
|---|---|
| Logical Record | JSON Object |
| Physical Format | JSONL |
| Encoding | UTF-8 |
| Compression | Zstandard 또는 GZIP |
| Partition | 국가 / 기준 연도 / Batch |
| Unique Key | applicationNumber |
| Schema Version | 확장 Metadata에서 관리 |

JSONL은 한 줄에 하나의 JSON Object를 저장하는 형식이므로 대규모 순차 처리에 적합하다.

## 10.3 Canonical JSON Schema

기존 30개 필드를 그대로 유지한다.

| Group | 필드 수 |
|---|---:|
| app | 13 |
| class | 3 |
| meta | 4 |
| specification | 7 |
| image | 2 |
| serialNumber | 1 |
| 합계 | 30 |

확장 Metadata는 별도 저장한다.

## 10.4 Canonical Version 관리

동일 출원에 대한 데이터가 변경되면 새로운 Canonical Version을 생성할 수 있도록 한다.

```text
applicationNumber: US18123456

Version 1
 └── Publication Specification

Version 2
 └── Grant Specification

Version 3
 └── Updated Assignee Information
```

최종 DB에는 최신 유효 Version만 반영한다.

Canonical Storage에서 과거 Version을 얼마나 오래 보존할지는 별도 운영 정책으로 확정한다.

---

# PART 11. Database 상세 설계

## 11.1 DB별 확정 구조

| 구분 | SQLite3 | DuckDB | MongoDB |
|---|---|---|---|
| 국가 구분 | Table | Table | Collection |
| 저장 단위 | Row | Row | Document |
| Primary Key | applicationNumber | applicationNumber | `_id` = applicationNumber |
| 사용자 정의 필드 | 30개 Column | 24개 Column | 30개 Nested Field |
| Specification | 7개 JSON String Column | 1개 JSON Column | Nested Object |
| 이미지 | 경로 | 경로 | 경로 |
| 확장 Metadata | 별도 관리 | 별도 관리 | 별도 관리 |
| 적재 방식 | 독립 적재 | 독립 적재 | 독립 적재 |

## 11.2 SQLite3

SQLite3에서는 각 국가별 Table을 생성하고 30개 필드를 각각 Column으로 관리한다.

| Field Group | Column 수 | 저장 형태 |
|---|---:|---|
| app | 13 | TEXT / INTEGER |
| class | 3 | JSON String |
| meta | 4 | TEXT / INTEGER |
| specification | 7 | JSON String |
| image | 2 | TEXT / JSON String |
| serialNumber | 1 | TEXT |
| 합계 | 30 | |

### Specification 저장 예시

| applicationNumber | abstract | allClaims | detailedDescription |
|---|---|---|---|
| US18123456 | JSON String | JSON String | JSON String |

각 Column 내부에는 문단번호 또는 청구항번호를 포함한 JSON을 저장한다.

### 대규모 SQLite3 고려사항

1,000만 건 이상의 특허 전문을 하나의 SQLite3 파일에 저장하는 것은 기술적으로 검토할 수 있지만, 실제 운영에서는 파일 크기, 백업 시간, 복구 시간 및 쓰기 처리량을 함께 고려해야 한다.

| 설계 항목 | 제안 |
|---|---|
| Transaction | Batch 단위 Commit |
| Writer | 전용 Writer |
| Journal | WAL 적용 검토 |
| Index | 필수 검색 필드 중심 |
| Full Text Index | 초기 구축에서는 제외 검토 |
| Integrity Check | 정기 검증 |
| Backup | DB 일관성을 보장하는 방식 사용 |
| 파일 분할 | 실제 용량 측정 후 결정 |

## 11.3 DuckDB

DuckDB에서는 7개의 Specification 필드를 하나의 JSON Column으로 통합한다.

| Field Group | Column 수 |
|---|---:|
| app | 13 |
| class | 3 |
| meta | 4 |
| specification | 1 |
| image | 2 |
| serialNumber | 1 |
| 합계 | 24 |

대량 적재 및 분석에 적합하도록 Canonical Batch를 이용한 일괄 적재를 우선 검토한다.

| 설계 항목 | 제안 |
|---|---|
| Primary Key | applicationNumber |
| Specification Type | JSON |
| 날짜 Type | DATE |
| 복수 값 | LIST |
| Family | JSON |
| 적재 방식 | Batch Insert |
| 분석 Export | Parquet |
| Writer | 단일 쓰기 프로세스 중심 |

## 11.4 MongoDB

MongoDB는 사용자 정의 JSON 구조를 유지한다.

```json
{
  "_id": "US18123456",
  "app": {
    "applicationNumber": "US18123456"
  },
  "class": {},
  "meta": {},
  "specification": {},
  "image": {},
  "serialNumber": null
}
```

위 구조는 Primary Key 배치를 설명하기 위해 일부 필드를 생략한 예시이며, 실제 Document에는 30개 표준 필드를 모두 포함한다.

| 설계 항목 | 제안 |
|---|---|
| `_id` | applicationNumber |
| Collection | 국가별 |
| Insert | Bulk Write |
| Update | Upsert |
| Schema Validation | 적용 |
| Document 크기 | 16 MiB 제한 검증 |
| Index | 조회 패턴 기반 |
| Sharding | 실제 규모 및 인프라에 따라 검토 |

## 11.5 DB 파일 분할 정책

**[협의 필요]**

1,000만 건 이상이라는 규모를 고려하면 SQLite3 및 DuckDB 파일의 물리적 분할 여부를 결정해야 한다.

### Option A. DB 종류별 단일 파일

```text
db/
├── patent.sqlite3
└── patent.duckdb
```

각 파일 내부에 US, KR, JP 등의 Table이 존재한다.

### Option B. 국가별 파일

```text
db/
├── sqlite/
│   ├── US.sqlite3
│   ├── KR.sqlite3
│   └── JP.sqlite3
└── duckdb/
    ├── US.duckdb
    ├── KR.duckdb
    └── JP.duckdb
```

각 파일 내부의 특허 Table 명칭은 국가 코드로 유지한다.

### Option C. 국가 및 연도별 파일

```text
db/
├── sqlite/
│   ├── US_2020.sqlite3
│   ├── US_2021.sqlite3
│   └── KR_2020.sqlite3
└── duckdb/
    ├── US_2020.duckdb
    ├── US_2021.duckdb
    └── KR_2020.duckdb
```

| 비교 항목 | A. 단일 파일 | B. 국가별 | C. 국가·연도별 |
|---|---|---|---|
| 사용 편의성 | 높음 | 높음 | 중간 |
| 전체 국가 통합 조회 | 용이 | 추가 처리 | 추가 처리 |
| 백업 및 복구 | 부담 큼 | 상대적으로 용이 | 용이 |
| 국가별 재구축 | 상대적으로 어려움 | 용이 | 용이 |
| 파일 크기 제어 | 어려움 | 중간 | 용이 |
| 업데이트 관리 | 단순 | 비교적 단순 | 복잡 |
| 전체 PK 유일성 관리 | 국가 Table 내 | 국가 파일 내 | 파일 간 추가 검증 필요 |

초기 요구사항에는 Option A가 가장 직접적으로 부합한다. 다만 대규모 운영 측면에서는 Option B도 충분히 검토할 가치가 있다.

---

# PART 12. 확장 Metadata 및 Control Database

## 12.1 확장 Metadata의 목적

기존 30개 특허 필드를 유지하면서 운영 및 후속 AI 활용에 필요한 정보를 별도로 관리한다.

확장 Metadata는 크게 네 가지로 구분한다.

| Metadata Group | 역할 |
|---|---|
| Source Metadata | 데이터 출처 및 원본 추적 |
| Processing Metadata | Parsing 및 검증 이력 |
| Document Metadata | 공개·등록문헌 Version 관리 |
| Extended Patent Metadata | RAG 및 Graph DB 활용 |

## 12.2 Source Metadata

| Field | 설명 |
|---|---|
| applicationNumber | 출원번호 |
| countryCode | 국가 코드 |
| source | 데이터 제공처 |
| sourceEndpoint | API 서비스 식별정보 |
| retrievedAt | 수집 시각 |
| rawArchivePath | 압축 원본 경로 |
| rawMemberPath | 압축 내부 파일 경로 |
| rawChecksum | 원본 Hash |

## 12.3 Processing Metadata

| Field | 설명 |
|---|---|
| parserVersion | Parser 버전 |
| schemaVersion | Schema 버전 |
| processingStatus | 처리 상태 |
| missingFields | 누락 필드 |
| fieldAvailability | 필드별 제공 여부 |
| validationErrors | 검증 오류 |
| contentHash | Canonical Data Hash |
| imageProcessing | 이미지 처리 상태 |

## 12.4 Document Metadata

| Field | 설명 |
|---|---|
| activeDocumentId | 현재 선택 문헌 |
| activeDocumentType | PUBLICATION / GRANT |
| kindCode | 문헌 종류 코드 |
| languageCode | 원문 언어 |
| availableDocuments | 확보 가능한 문헌 목록 |
| contentVersion | Canonical Version |
| lastModifiedAt | 최종 변경 시각 |

## 12.5 Extended Patent Metadata

| Field | 활용 목적 |
|---|---|
| priorityInfo | 우선권 관계 분석 |
| citationInfo | 인용관계 Graph |
| inventorInfo | 발명자 분석 |
| ipcInfo | IPC 기반 분석 |
| applicantInfo | 출원인·국가 대응관계 |
| claimDependencies | 청구항 종속관계 |
| paragraphMetadata | 문단 순서 및 번호 출처 |
| figureDescription | 도면 설명 |
| figureReferences | 본문과 도면 관계 |
| legalStatusHistory | 법적 상태 변경 이력 |

실제 API에서 확보 가능한 항목부터 저장하고, 추가 분석이 필요한 항목은 후속 Pipeline에서 생성할 수 있도록 한다.

## 12.6 Control Database

**[설계 제안]**

특허 본문 DB와 별도로 프로젝트 운영용 Control Database를 구성한다.

```text
control.sqlite3
│
├── collection_runs
├── search_partitions
├── patent_jobs
├── raw_manifests7
├── document_versions
├── database_load_status
├── api_usage
├── update_checkpoints
├── failed_jobs
└── validation_results
```

Control Database는 특허문헌 자체를 검색하거나 분석하기 위한 DB가 아니라, 수집 Pipeline을 운영하기 위한 DB이다.

### 주요 관리 Table

| Table | 역할 |
|---|---|
| collection_runs | 전체 실행 이력 |
| search_partitions | 기간별 검색 완료 상태 |
| patent_jobs | 출원별 작업 상태 |
| raw_manifests | 원본 데이터 위치 |
| document_versions | 문헌 Version 관리 |
| database_load_status | DB별 적재 상태 |
| api_usage | API 사용량 관리 |
| update_checkpoints | 증분 업데이트 기준점 |
| failed_jobs | 실패 및 재처리 작업 |
| validation_results | 품질 검증 결과 |

대규모 병렬 또는 분산 처리가 필요해지는 경우 Control Database 및 Job Queue의 저장 엔진을 변경할 수 있도록 설계한다.

---

# PART 13. 초기 구축 및 증분 업데이트

## 13.1 실행 모드

| Mode | 목적 |
|---|---|
| INITIAL | 최초 기간별 데이터 구축 |
| INCREMENTAL | 신규 및 변경 문헌 수집 |
| REPROCESS | 원본 데이터를 이용한 재처리 |
| RETRY | 실패 문헌 재처리 |
| IMAGE_ONLY | 이미지 추가 수집 |
| DB_REBUILD | Canonical JSON 기반 DB 재구축 |
| VALIDATE | 데이터 무결성 검증 |

## 13.2 INITIAL Mode

```text
기간 설정
    ↓
특허 검색
    ↓
출원번호 목록 생성
    ↓
상세정보 수집
    ↓
원본 압축 저장
    ↓
Canonical JSON 생성
    ↓
DB 적재
    ↓
완료 Checkpoint 저장
```

## 13.3 INCREMENTAL Mode

KIPRIS Plus에서 제공하는 속보서비스, 변동정보, 변동정보2, 최종 변동일자 등을 활용하는 것을 검토한다.

```text
Last Successful Checkpoint
            ↓
신규 공개문헌 탐색
            ↓
신규 등록문헌 탐색
            ↓
변동 문헌 탐색
            ↓
applicationNumber 비교
            ↓
     ┌──────┴──────┐
     ▼             ▼
 신규 출원       기존 출원
     │             │
   Insert        Update
     │             │
     └──────┬──────┘
            ▼
    Checkpoint Update
```

## 13.4 변경 유형별 처리

| 변경 유형 | 처리 방식 |
|---|---|
| 신규 공개문헌 | 신규 출원 Insert |
| 신규 등록문헌 | 기존 출원 Update 또는 신규 Insert |
| 출원 상태 변경 | currentStatus Update |
| 권리자 변경 | assigneeName Update |
| Family 변경 | familyInfo Update |
| PTA 변경 | ptaDays Update |
| CPC 변경 | Classification Update |
| 정정문헌 발생 | 문헌 선택 정책에 따라 처리 |
| 이미지 추가 수집 | image 관련 필드 Update |
| Parser 변경 | 원본 기반 Reprocess |
| DB 손상 | Canonical 기반 Rebuild |

## 13.5 Checkpoint 정책

Checkpoint는 API 호출이 완료된 시점이 아니라, 해당 검색 구간의 작업이 지속적으로 복구 가능한 상태로 기록된 시점에 갱신한다.

실패한 문헌이 존재하는 경우 해당 작업은 재처리 Queue에 남아 있어야 한다.

이렇게 하면 Checkpoint가 앞서 진행되더라도 실패 문헌이 영구적으로 누락되는 상황을 방지할 수 있다.

## 13.6 증분 업데이트 주기

**[협의 필요]**

| 업데이트 방식 | 설명 |
|---|---|
| Manual | 사용자 실행 시 업데이트 |
| Daily | 매일 신규 및 변동 문헌 확인 |
| Weekly | 매주 업데이트 |
| Monthly | 매월 업데이트 |
| Hybrid | 신규 문헌과 상태 변경 주기를 다르게 적용 |

초기 구축과 정기 업데이트가 동시에 진행될 수 있도록 별도의 Job Queue 또는 작업 우선순위를 관리하는 방안을 제안한다.

---

# PART 14. 대규모 처리 성능 및 안정성

## 14.1 Worker Architecture

```text
Persistent Job Queue
          │
          ▼
┌──────────────────────────────┐
│ API Acquisition Workers      │
│ Worker 1 / 2 / 3 / ...       │
└──────────────┬───────────────┘
               ▼
┌──────────────────────────────┐
│ Raw Data Storage             │
└──────────────┬───────────────┘
               ▼
┌──────────────────────────────┐
│ Parsing Workers              │
│ Worker 1 / 2 / 3 / ...       │
└──────────────┬───────────────┘
               ▼
┌──────────────────────────────┐
│ Canonical Batch Storage      │
└──────────────┬───────────────┘
               │
       ┌───────┼───────┐
       ▼       ▼       ▼
    SQLite   DuckDB   MongoDB
    Writer   Writer   Writer
```

## 14.2 성능 요구사항

| ID | 요구사항 |
|---|---|
| PERF-001 | 1,000만 건 이상을 처리할 수 있도록 설계한다. |
| PERF-002 | 전체 특허 목록을 메모리에 동시에 적재하지 않는다. |
| PERF-003 | Streaming 기반으로 데이터를 처리한다. |
| PERF-004 | API Rate Limit을 초과하지 않는다. |
| PERF-005 | 수집 및 Parsing Worker를 독립적으로 설정한다. |
| PERF-006 | Batch 단위 DB 적재를 지원한다. |
| PERF-007 | 중단 후 재개 시 완료 문헌을 불필요하게 재처리하지 않는다. |
| PERF-008 | 이미지 처리 여부를 독립적으로 제어한다. |
| PERF-009 | 저장 공간 부족을 감지하고 안전하게 중단한다. |
| PERF-010 | Queue 적체 시 신규 작업 유입을 제어한다. |
| PERF-011 | 처리량 및 예상 완료 시간을 확인할 수 있어야 한다. |
| PERF-012 | 특정 DB 장애가 다른 DB의 적재를 불필요하게 중단시키지 않는다. |

## 14.3 성능 검증 단계

| 단계 | 테스트 규모 | 목적 |
|---|---:|---|
| POC | 100건 | API 및 필드 확인 |
| Pilot 1 | 1,000건 | Parsing 정확도 |
| Pilot 2 | 10,000건 | Batch 안정성 |
| Pilot 3 | 100,000건 | 처리량 및 저장 용량 |
| Scale Test | 1,000,000건 | 장기 운영 및 DB 성능 |
| Production | 10,000,000건 이상 | 실제 데이터 구축 |

초기에는 US와 KR을 각각 테스트하여 국가별 차이를 확인한다.

## 14.4 Monitoring Dashboard 요구사항

향후 CLI 진행률 또는 별도 Dashboard에서 다음 항목을 확인할 수 있도록 한다.

```text
========================================================
PatentDB Collection Status
========================================================
Country                 : US
Mode                    : INITIAL
Image Processing        : NO

Discovered Applications : 1,000,000
Queued Applications     :   250,000
Completed Applications  :   720,000
Partial Applications    :    20,000
Failed Applications     :    10,000

SQLite3 Loaded          :   720,000
DuckDB Loaded           :   719,800
MongoDB Loaded          :   719,500

API Requests Today      :    85,000
Processing Rate         :    12.5 patents/sec
Storage Used            :   245.8 GB

Progress                : 72.0%
========================================================
```

위 수치는 출력 형식을 설명하기 위한 가상 데이터이다.

---

# PART 15. 개발 Milestone 재정의

| Milestone | 개발 내용 | 완료 기준 |
|---|---|---|
| M0 | API Feasibility 검증 | 필드별 제공 여부 및 호출 제한 확인 |
| M1 | 기간 기반 Discovery | 기간별 출원번호 누락 없는 탐색 |
| M2 | Raw Storage | 압축 저장 및 원본 추적 |
| M3 | Document Selection | 등록문헌 우선 정책 적용 |
| M4 | Specification Parser | Section 및 문단번호 보존 |
| M5 | Claim Parser | 전체 청구항 및 대표 독립항 |
| M6 | Canonical Storage | 30개 필드 표준 JSON |
| M7 | SQLite3 Writer | 국가별 30개 Column 적재 |
| M8 | DuckDB Writer | 24개 Hybrid Column 적재 |
| M9 | MongoDB Writer | 국가별 Nested Document 적재 |
| M10 | Image Pipeline | YES / NO / ASK 처리 |
| M11 | Control Database | 작업 및 실패 이력 관리 |
| M12 | Incremental Update | 신규·등록·변동 문헌 반영 |
| M13 | 10만 건 Pilot | 품질 및 성능 측정 |
| M14 | 100만 건 Scale Test | 대규모 안정성 검증 |
| M15 | Production Build | 1,000만 건 이상 구축 |
| M16 | 국가 확장 | JP, CN, EP, WO 지원 |
| M17 | Downstream Validation | RAG 및 Graph DB 활용 검증 |

---

# PART 16. Project Risk Register

현재까지 확인된 주요 기술적 Risk를 별도로 관리한다.

| Risk ID | 위험 요소 | 영향도 | 대응 방향 |
|---|---|---|---|
| R-001 | KIPRIS Plus 전문 XML 미제공 가능성 | 매우 높음 | XML 제공 여부 우선 확인 |
| R-002 | USPTO ODP 전문 확보 범위 불명확 | 매우 높음 | Endpoint 및 제공 서비스 검증 |
| R-003 | API 호출량 제한 | 매우 높음 | 호출량 측정 및 대량 제공 방식 협의 |
| R-004 | 수 TB 이상의 저장 공간 | 높음 | 압축 및 이미지 선택 처리 |
| R-005 | 공개·등록문헌 본문 혼합 | 높음 | Document Selection 및 Version 검증 |
| R-006 | 국가별 명세서 구조 차이 | 높음 | 국가별 Parser |
| R-007 | 대규모 PDF Parsing 및 OCR 비용 | 높음 | XML 우선, OCR 별도 정책 |
| R-008 | MongoDB Document 크기 제한 | 중간 | 크기 검증 및 예외 정책 |
| R-009 | SQLite3 대용량 백업 및 복구 | 높음 | 파일 분할 검토 |
| R-010 | 세 DB 간 데이터 불일치 | 높음 | Canonical 기반 재적재 |
| R-011 | 원본 파일 수 과다 | 높음 | Batch 압축 저장 |
| R-012 | 대표 독립항 판별 오류 | 중간 | 규칙 기반 판별 및 검증 |
| R-013 | 해외 특허 API 이용 범위 차이 | 높음 | 국가별 Capability Matrix |
| R-014 | API 이용약관 및 데이터 저장 제한 | 매우 높음 | 대량 저장 및 활용 권한 확인 |
| R-015 | 정정문헌 반영 기준 불명확 | 중간 | 문헌 우선순위 정책 확정 |

---

# PART 17. Interview Round 2 — 상세 데이터 및 수집 정책

이번 인터뷰에서는 전체 Architecture보다 실제 데이터 수집 및 저장 결과를 결정하는 세부 정책을 확정하고자 한다.

## Q16. 초기 수집 대상 기간

| 선택 | 수집 범위 |
|---|---|
| A | 2000년 이후 |
| B | 2010년 이후 |
| C | 2015년 이후 |
| D | 2020년 이후 |
| E | API가 제공하는 전체 기간 |
| F | 국가별로 상이한 기간 설정 |

**권장: F**

## Q17. 초기 수집 시 날짜 기준 ★

| 선택 | 기준 |
|---|---|
| A | 출원일 |
| B | 공개일 |
| C | 등록일 |
| D | 공개일과 등록일 모두 검색 후 중복 제거 |
| E | Argument로 선택 가능 |

**권장: E, 기본값은 D에 해당하는 통합 수집 모드**

출원일 기준으로 특정 출원 집단을 구축하려는 목적이라면 A가 더 적합하다.

## Q18. 공개문헌과 등록문헌의 본문 저장 범위 ★

| 선택 | 저장 방식 |
|---|---|
| A | 공개·등록 서지정보 통합, 본문은 등록문헌 우선 |
| B | 공개·등록 서지정보와 두 문헌의 본문 모두 하나의 Row에 저장 |
| C | 최종 DB는 등록문헌 우선, 원본 저장소에는 두 문헌 모두 보존 |

**권장: C**

현재 PRD는 C에 가까운 구조로 설계하였다.

## Q19. 등록문헌 전문 수집 실패 시 처리

등록번호는 존재하지만 등록명세서 전문을 확보하지 못한 경우의 처리 정책이다.

| 선택 | 처리 방식 |
|---|---|
| A | 등록문헌 확보까지 DB 적재 보류 |
| B | 공개문헌을 임시 저장하고 추후 등록문헌으로 교체 |
| C | 서지정보만 저장하고 명세서는 null |
| D | 기존 DB 데이터 유지 및 실패 기록 |

**권장: 신규 출원은 B, 기존 출원은 D**

이 경우 확장 Metadata에 실제 본문 출처가 공개문헌이라는 사실을 명확하게 표시한다.

## Q20. 정정공보 처리

| 선택 | 처리 방식 |
|---|---|
| A | 정정공보는 수집하지 않음 |
| B | 정정공보 원본만 보존 |
| C | 정정공보 내용을 최종 DB에 반영 |
| D | 정정공보 원본 및 변경 이력을 보존하고 최종 DB에 반영 |

**권장: D**

단, 정정공보가 전체 명세서가 아닌 일부 정정사항만 제공하는 경우 단순한 전체 본문 교체는 하지 않는다.

## Q21. KIPRIS Plus 전문 XML 제공 여부 ★

제공해 주신 API 서비스 목록에서는 전문 PDF가 확인되지만 명세서 전문 XML 제공 여부는 확인되지 않는다.

| 선택 | 현재 이용 가능 서비스 |
|---|---|
| A | 명세서 전문 XML 제공 |
| B | 전문 PDF만 제공 |
| C | XML 및 PDF 모두 제공 |
| D | 별도 Bulk Data 상품으로 XML 확보 가능 |
| E | 아직 확인하지 못함 |

가능하다면 서비스의 상세 명세서 또는 실제 응답 샘플을 제공해 주시면 좋겠다.

## Q22. PDF 전문 처리 정책 ★

XML 전문을 확보하지 못하는 경우 어떻게 처리할지 결정해야 한다.

| 선택 | 처리 방식 |
|---|---|
| A | XML 문헌만 수집 |
| B | XML 우선, Text PDF 처리 허용 |
| C | XML 우선, PDF 및 OCR 모두 허용 |
| D | 서지정보와 청구항만 저장하고 전문은 추후 처리 |
| E | PDF 및 OCR 처리 여부를 Argument로 선택 |

**권장: B 또는 E**

## Q23. 대표 독립항 선정 기준

| 선택 | 처리 방식 |
|---|---|
| A | 첫 번째 독립항 |
| B | API 지정 대표 독립항 |
| C | API 지정 대표 독립항 우선, 없으면 첫 번째 독립항 |
| D | 장치 독립항 우선 |
| E | 별도 선정 규칙 적용 |

**권장: C**

## Q24. exemplaryClaim 저장 형태

| 선택 | 저장 내용 |
|---|---|
| A | 대표 청구항 번호 |
| B | 대표 청구항 전문 |
| C | 번호와 전문을 포함한 JSON |
| D | API 원본 값을 그대로 저장 |

**권장: D**

API에서 제공하지 않는 경우에는 null로 처리하거나 내부 선정 결과를 저장하는 별도 정책이 필요하다.

## Q25. 생성 문단번호 Prefix

| 선택 | 예시 |
|---|---|
| A | `detailedDescription-0001` |
| B | `detailedDescription-G0001` |
| C | `detailedDescription-GEN0001` |
| D | 원본 번호와 생성 번호를 Metadata로만 구분 |

**권장: B**

## Q26. 이미지 Argument 동작 방식 ★

| 입력 | 제안 동작 |
|---|---|
| `--image YES` | 문의 없이 이미지 수집 |
| `--image NO` | 문의 없이 이미지 생략 |
| `--image ASK` | 사용자에게 Y/N 문의 |
| Argument 미입력 | 사용자에게 Y/N 문의 |

위와 같은 방식으로 진행하면 되는지 확인하고 싶다.

또한 자동 Batch 실행에서는 사용자 입력을 기다리면 작업이 중단될 수 있으므로 `YES` 또는 `NO`를 명시하도록 하는 정책을 제안한다.

## Q27. 이미지 저장 형식

| 선택 | 저장 방식 |
|---|---|
| A | API 원본 형식 그대로 |
| B | PNG로 통일 |
| C | 원본 및 PNG 모두 저장 |
| D | 원본 및 WebP 모두 저장 |
| E | 원본 저장 후 필요한 경우에만 변환 |

**권장: E**

전체 도면 페이지를 수집하되 FIG 단위 분리는 수행하지 않는다.

## Q28. Thumbnail 처리

| 선택 | 처리 방식 |
|---|---|
| A | API 대표도면만 사용 |
| B | API 대표도면 우선, 없으면 첫 번째 도면 사용 |
| C | 첫 번째 도면을 항상 사용 |
| D | Thumbnail 생성하지 않음 |

**권장: B**

## Q29. SQLite3 및 DuckDB 파일 분할 ★

| 선택 | 저장 방식 |
|---|---|
| A | DB 종류별 단일 파일 |
| B | 국가별 파일 |
| C | 국가 및 연도별 파일 |
| D | 설정을 통해 선택 가능 |

**권장: D, 초기 기본값은 A**

## Q30. 원본 압축 저장 방식

| 선택 | 저장 방식 |
|---|---|
| A | 출원별 ZIP |
| B | 파일별 GZIP |
| C | Batch 단위 ZIP |
| D | Batch 단위 TAR.ZST |
| E | 파일 유형별 최적 압축 방식 적용 |

**권장: E**

## Q31. Canonical JSON 물리적 저장 형식

| 선택 | 저장 방식 |
|---|---|
| A | 특허별 개별 JSON 파일 |
| B | Batch 단위 JSON 배열 |
| C | Batch 단위 JSONL |
| D | 압축 JSONL |
| E | Parquet |

**권장: D**

## Q32. 변경 이력 보존 정책

| 선택 | 저장 방식 |
|---|---|
| A | 최신 데이터만 유지 |
| B | 모든 변경 이력 유지 |
| C | 공개→등록 등 문헌 변경 이력만 유지 |
| D | 문헌 변경 이력과 주요 서지정보 변경 이력 유지 |

**권장: D**

## Q33. 증분 업데이트 실행 주기

| 선택 | 주기 |
|---|---|
| A | 수동 |
| B | 매일 |
| C | 매주 |
| D | 매월 |
| E | Configuration으로 설정 |

**권장: E**

## Q34. 특허 유형 수집 범위

현재 US는 Utility Patent로 지정되어 있지만 KIPRIS Plus 서비스에는 특허와 실용신안이 함께 포함되어 있다.

| 선택 | 수집 범위 |
|---|---|
| A | 모든 국가에서 특허만 수집 |
| B | 특허 및 실용신안 수집 |
| C | 국가별 수집 대상 유형 설정 |
| D | Argument로 특허 유형 선택 |

**권장: C 또는 D**

## Q35. 시스템 운영 환경 ★

| 선택 | 운영 환경 |
|---|---|
| A | Windows 개인 PC |
| B | Windows Server |
| C | Linux Server |
| D | Docker 기반 환경 |
| E | 사내 서버 또는 Private Cloud |
| F | 초기 PC 개발 후 서버 이전 |

추가로 확인이 필요한 인프라 정보는 CPU Core 수, RAM, SSD/HDD 용량, MongoDB 설치 환경, 사내 네트워크의 외부 API 접근 가능 여부이다.

---

# PART 18. Round 2 답변 양식

아래 양식을 이용하여 답변해 주시면 된다. 아직 결정되지 않은 항목은 `권장안 적용`으로 표시해도 된다.

```text
Q16. 초기 수집 대상 기간:
Q17. 날짜 검색 기준:
Q18. 공개/등록 본문 저장 범위:
Q19. 등록문헌 전문 수집 실패 시 처리:
Q20. 정정공보 처리:
Q21. KIPRIS Plus 전문 XML 제공 여부:
Q22. PDF 및 OCR 처리 정책:
Q23. 대표 독립항 선정 기준:
Q24. exemplaryClaim 저장 형태:
Q25. 생성 문단번호 Prefix:
Q26. 이미지 Argument 동작 방식:
Q27. 이미지 저장 형식:
Q28. Thumbnail 처리:
Q29. SQLite3 / DuckDB 파일 분할:
Q30. 원본 압축 저장 방식:
Q31. Canonical JSON 저장 형식:
Q32. 변경 이력 보존 정책:
Q33. 증분 업데이트 주기:
Q34. 특허 유형 수집 범위:
Q35. 시스템 운영 환경:

추가 요구사항:
```

---

# PART 19. 향후 PRD 작성 계획

| Version | 주요 내용 | 상태 |
|---|---|---|
| v0.1 | 초기 전체 Architecture | 완료 |
| v0.2 | Round 1 반영 및 대규모 Architecture | 현재 |
| v0.3 | Round 2 반영 및 데이터 수집 정책 확정 | 예정 |
| v0.4 | API Endpoint 및 Field Mapping 상세화 | 예정 |
| v0.5 | XML/PDF Parsing 상세 PRD | 예정 |
| v0.6 | DB Schema 및 Storage 상세 PRD | 예정 |
| v0.7 | CLI 및 Configuration 상세 PRD | 예정 |
| v0.8 | Batch, Update, Recovery 상세 PRD | 예정 |
| v0.9 | 테스트 및 인수 기준 통합 | 예정 |
| v1.0 | 최종 개발용 PRD | 예정 |

---

## 현재 단계에서 우선 확인할 사항

Round 2의 모든 질문이 중요하지만, 다음 사항은 실제 구현 가능성과 Architecture에 직접적인 영향을 미친다.

| 우선순위 | 확인 사항 | 관련 질문 |
|---:|---|---|
| 1 | KIPRIS Plus 전문 XML 제공 여부 | Q21 |
| 2 | PDF 및 OCR 허용 범위 | Q22 |
| 3 | 공개·등록문헌 본문 저장 정책 | Q18 |
| 4 | 초기 수집 날짜 기준 | Q17 |
| 5 | DB 파일 물리적 분할 | Q29 |
| 6 | 이미지 Argument 동작 | Q26 |
| 7 | 실제 시스템 운영 환경 | Q35 |

**현재 가장 큰 기술적 미확정 사항은 특허명세서 전문 XML의 확보 가능 여부와 API 호출 한도이다.** 제공해 주신 KIPRIS Plus 서비스 목록은 서지정보, 청구항, 전문 PDF, 변동정보를 확보하기 위한 좋은 출발점이지만, 1,000만 건 이상의 전문 데이터 구축이 가능한지는 상세 API 명세와 이용 조건을 확인해야 판단할 수 있다.

또한 이번 PRD에서 제안한 Control Database, Persistent Job Queue, Batch 압축 저장, Canonical JSONL, 문헌 Version 관리, 이미지 후속 수집 모드 및 파일 분할 방식은 대규모 데이터 처리를 고려하여 추가한 설계이며 아직 사용자 승인 전이다. 저장 용량과 API 처리 기간 역시 실제 측정값이 아닌 가정에 따른 시나리오이다.

Round 2 인터뷰를 통해 이러한 사항을 확정한 후에는 **API별 데이터 수집 명세, 30개 필드의 상세 Data Dictionary, XML/PDF Parsing 규칙 및 DB별 물리적 Schema**를 중심으로 PRD를 더욱 구체화하겠다.


Q16. 초기 수집 대상 기간: D
Q17. 날짜 검색 기준: B
Q18. 공개/등록 본문 저장 범위: C
Q19. 등록문헌 전문 수집 실패 시 처리: B
Q20. 정정공보 처리: D
Q21. KIPRIS Plus 전문 XML 제공 여부: C
PATENT_FULLTEXT_INFO_URL = "http://plus.kipris.or.kr/openapi/rest/patUtiModInfoSearchSevice/patentFullTextFileInfo"
Q22. PDF 및 OCR 처리 정책: D
Q23. 대표 독립항 선정 기준: C
Q24. exemplaryClaim 저장 형태: A
Q25. 생성 문단번호 Prefix: B
Q26. 이미지 Argument 동작 방식: 제안대로 진행
Q27. 이미지 저장 형식: C
Q28. Thumbnail 처리: B
Q29. SQLite3 / DuckDB 파일 분할: A
Q30. 원본 압축 저장 방식: E
Q31. Canonical JSON 저장 형식: D
Q32. 변경 이력 보존 정책: D
Q33. 증분 업데이트 주기: E
Q34. 특허 유형 수집 범위: A
Q35. 시스템 운영 환경: C

추가 요구사항: KIPRIS Plus는 ID기준으로 초당 50건 이상의 요청이 들어올 경우 이용제한이 걸립니다.


# ==========================================================================================

# Patent Document Database Project
## PRD v0.3 — 데이터 수집 정책 확정 및 API·Parsing·DB 상세 설계

Round 2 인터뷰 결과를 반영하여 데이터 수집 정책과 실제 데이터 처리 방식을 구체화하겠습니다.

이번 PRD v0.3에서는 이전 단계에서 정의한 Architecture를 기반으로, 향후 Python 구현 시 직접 참조할 수 있는 수준의 **Functional Requirements, Data Contract, API 처리 정책, Parsing 규칙, DB 적재 규칙 및 예외처리 정책**을 정의하겠습니다.

특히 이번에 확인된 KIPRIS Plus의 ID 기준 초당 50건 호출 제한을 반영하여, API Rate Limiter를 전체 수집 Architecture의 필수 구성요소로 추가하겠습니다.

아직 Python 코드는 구현하지 않습니다.

---

# PART 1. 프로젝트 요구사항 확정

## 1.1 Round 2 인터뷰 결과

| ID | 구분 | 확정 요구사항 |
|---|---|---|
| Q16 | 초기 수집 기간 | 2020년 이후 |
| Q17 | 날짜 검색 기준 | 공개일(publicationDate) |
| Q18 | 공개·등록 본문 | 최종 DB는 등록문헌 우선, 원본 저장소에는 두 문헌 모두 보존 |
| Q19 | 등록문헌 수집 실패 | 공개문헌 임시 저장 후 등록문헌으로 교체 |
| Q20 | 정정공보 | 원본 및 변경 이력 보존, 최종 DB 반영 |
| Q21 | KIPRIS Plus 전문 | XML 및 PDF 이용 |
| Q22 | PDF 및 OCR | 서지정보와 청구항 우선 저장, 전문은 추후 처리 |
| Q23 | 대표 독립항 | API 지정 대표 독립항 우선, 미제공 시 첫 번째 독립항 |
| Q24 | exemplaryClaim | 대표 청구항 번호 |
| Q25 | 생성 문단번호 | `G` Prefix 적용 |
| Q26 | 이미지 Argument | YES / NO / ASK |
| Q27 | 이미지 저장 | 원본 및 PNG 모두 저장 |
| Q28 | Thumbnail | API 대표도면 우선, 미제공 시 첫 번째 도면 |
| Q29 | DB 파일 | DB 종류별 단일 파일 |
| Q30 | 원본 압축 | 파일 유형별 최적 압축 방식 |
| Q31 | Canonical JSON | 압축 JSONL |
| Q32 | 변경 이력 | 문헌 변경 및 주요 서지정보 변경 이력 |
| Q33 | 증분 업데이트 | Configuration에서 설정 |
| Q34 | 특허 유형 | 특허만 수집, 실용신안 제외 |
| Q35 | 운영 환경 | Linux Server |
| Q36 | KIPRIS Plus 호출 제한 | 동일 ID 기준 초당 50건 미만 |

## 1.2 현재까지 확정된 프로젝트 사양

| 항목 | 최종 요구사항 |
|---|---|
| Project Name | PatentDB (가칭) |
| 목표 데이터 규모 | 1,000만 출원 이상 |
| 초기 수집 범위 | 2020-01-01 이후 공개 특허 |
| 수집 방식 | 기간 기반 전체 수집 |
| 수집 기준 | 공개일 |
| 기본 저장 단위 | Application |
| Primary Key | applicationNumber |
| 수집 대상 | 특허 |
| 초기 대상 국가 | US, KR |
| 확장 대상 | JP, CN, EP, WO 등 |
| US 데이터 소스 | USPTO ODP |
| US 외 데이터 소스 | KIPRIS Plus |
| 원문 언어 | 원문 유지, 번역하지 않음 |
| 전문 처리 | XML 우선 |
| PDF Text Extraction | 현재 범위에서 제외 |
| OCR | 현재 범위에서 제외 |
| 원본 데이터 | 압축 보존 |
| Canonical Data | 압축 JSONL |
| SQLite3 | 국가별 Table, 30개 Column |
| DuckDB | 국가별 Table, 24개 Column |
| MongoDB | 국가별 Collection, Nested Document |
| 이미지 처리 | 선택적 실행 |
| 이미지 형식 | 원본 + PNG |
| 운영 환경 | Linux Server |
| 인증정보 | dotenv |
| 데이터 업데이트 | Configuration 기반 증분 업데이트 |

---

# PART 2. 전체 시스템 Architecture v0.3

## 2.1 Logical Architecture

```text
┌──────────────────────────────────────────────────────┐
│                  CLI / Scheduler                     │
│                                                      │
│ country / start-date / end-date / image / database   │
└──────────────────────────┬───────────────────────────┘
                           ▼
┌──────────────────────────────────────────────────────┐
│                Configuration Manager                 │
│                                                      │
│ .env / settings.yaml / country_config.yaml           │
└──────────────────────────┬───────────────────────────┘
                           ▼
┌──────────────────────────────────────────────────────┐
│                  Collection Planner                  │
│                                                      │
│ Publication Date / Date Partition / Search Range     │
└──────────────────────────┬───────────────────────────┘
                           ▼
┌──────────────────────────────────────────────────────┐
│                  Discovery Pipeline                  │
│                                                      │
│ Patent Search / Pagination / Application Discovery   │
└──────────────────────────┬───────────────────────────┘
                           ▼
┌──────────────────────────────────────────────────────┐
│                 Persistent Job Queue                 │
│                                                      │
│ Job Status / Priority / Retry / Checkpoint            │
└──────────────────────────┬───────────────────────────┘
                           ▼
┌──────────────────────────────────────────────────────┐
│                 API Request Gateway                  │
│                                                      │
│ Rate Limiter / Retry / Timeout / Circuit Breaker     │
└─────────────┬──────────────────────────┬─────────────┘
              ▼                          ▼
┌─────────────────────────┐ ┌─────────────────────────┐
│       USPTO ODP          │ │       KIPRIS Plus       │
│          US              │ │       KR / Others       │
└─────────────┬───────────┘ └────────────┬────────────┘
              └────────────┬────────────┘
                           ▼
┌──────────────────────────────────────────────────────┐
│                 Raw Data Acquisition                 │
│                                                      │
│ Bibliographic / XML / PDF / Claims / Images           │
└──────────────────────────┬───────────────────────────┘
                           ▼
┌──────────────────────────────────────────────────────┐
│                 Raw Archive Storage                  │
│                                                      │
│ Compression / Manifest / Checksum / Version           │
└──────────────────────────┬───────────────────────────┘
                           ▼
┌──────────────────────────────────────────────────────┐
│               Document Selection Engine              │
│                                                      │
│ Corrected Grant → Grant → Publication                │
└──────────────────────────┬───────────────────────────┘
                           ▼
┌──────────────────────────────────────────────────────┐
│                 Processing Pipeline                  │
│                                                      │
│ XML Parser / Claim Parser / Normalizer                │
│ Paragraph ID / Image Processor / Validator             │
└──────────────────────────┬───────────────────────────┘
                           ▼
┌──────────────────────────────────────────────────────┐
│                 Canonical Data Layer                 │
│                                                      │
│ Patent JSONL.ZST + Extended Metadata                  │
└─────────────┬────────────┴─────────────┬──────────────┘
              ▼            ▼             ▼
       ┌───────────┐ ┌───────────┐ ┌───────────┐
       │ SQLite3   │ │ DuckDB    │ │ MongoDB   │
       │ Flat      │ │ Hybrid    │ │ Document  │
       └───────────┘ └───────────┘ └───────────┘
                           │
                           ▼
┌──────────────────────────────────────────────────────┐
│             Monitoring / Maintenance Layer           │
│                                                      │
│ Incremental Update / Recovery / Audit / Validation   │
└──────────────────────────────────────────────────────┘
```

## 2.2 신규 핵심 Module

Round 2 요구사항을 반영하여 다음 Module을 추가하거나 강화한다.

| Module | 역할 |
|---|---|
| API Request Gateway | 모든 API 요청의 중앙 통제 |
| Global Rate Limiter | API ID별 호출량 제어 |
| Circuit Breaker | 반복적인 API 장애 및 이용제한 대응 |
| Fulltext Resolver | 전문파일 정보 확인 및 다운로드 경로 확보 |
| Document Correction Manager | 정정공보 처리 |
| Deferred Processing Manager | XML 미확보 문헌의 후속 처리 |
| Archive Manager | 파일 유형별 압축 정책 적용 |
| Incremental Scheduler | 설정 기반 증분 업데이트 |
| Version Manager | 공개·등록·정정 및 서지정보 변경 이력 |

---

# PART 3. 데이터 수집 범위 및 기간 정책

## 3.1 초기 수집 범위

| Parameter | Value |
|---|---|
| startDate | 2020-01-01 |
| endDate | 실행 시 지정 |
| dateType | PUBLICATION |
| patentType | PATENT |
| utilityModel | EXCLUDE |
| countries | US, KR 우선 |
| documentSelection | GRANT_FIRST |

## 3.2 공개일 기준의 의미

공개일을 기준으로 수집 대상을 선정하되, 실제 저장하는 명세서는 등록문헌 우선 정책을 따른다.

| 출원일 | 공개일 | 등록일 | 초기 수집 대상 | 저장 본문 |
|---|---|---|---|---|
| 2018-10-01 | 2020-04-01 | 2022-05-01 | 포함 | 등록문헌 |
| 2019-10-01 | 2021-04-01 | 없음 | 포함 | 공개문헌 |
| 2017-01-01 | 2018-07-01 | 2021-03-01 | 제외 | 해당 없음 |
| 2022-01-01 | 2023-07-01 | 2025-01-01 | 포함 | 등록문헌 |

즉, **수집 대상 선정 기준과 최종 명세서 선택 기준을 분리한다.**

```text
수집 대상 선정
    publicationDate ≥ 2020-01-01

최종 본문 선정
    등록문헌 존재 → 등록문헌
    등록문헌 미존재 → 공개문헌
```

## 3.3 공개공보가 없는 등록특허 처리

**[협의 필요]**

미국 등 일부 국가에서는 사전 공개공보 없이 등록되는 특허가 존재할 수 있다.

엄격하게 공개일을 기준으로 검색하면 이러한 특허가 초기 수집 대상에서 제외될 수 있다.

| Option | 처리 방식 |
|---|---|
| A | 공개공보가 없는 등록특허 제외 |
| B | 공개공보가 없는 경우 등록일을 대체 기준으로 사용 |
| C | 등록일 검색을 보조적으로 수행하여 누락 문헌 추가 |

권장안은 B 또는 C이다.

다만 이는 공개일 기준이라는 기존 요구사항에 대한 예외이므로 사용자 승인 후 반영한다.

## 3.4 특허 유형 필터링

| 국가 | 포함 | 제외 |
|---|---|---|
| US | Utility Patent | Design, Plant, Provisional 등 |
| KR | 특허 | 실용신안, 디자인, 상표 |
| JP | 특허 | 실용신안 등 |
| CN | 발명특허 | 실용신안, 디자인 |
| EP | 유럽특허출원 및 등록특허 | 범위 외 문헌 |
| WO | PCT 특허 국제공개 | 범위 외 문헌 |

실제 유형 판별은 국가별 API의 공식 코드값을 확인하여 구현한다.

---

# PART 4. API Request Gateway 상세 PRD

이번 PRD에서 가장 중요하게 강화하는 부분이다.

## 4.1 API 호출 관리 원칙

모든 API 호출은 개별 Parser나 Worker에서 직접 수행하지 않고 중앙 API Request Gateway를 통과하도록 한다.

```text
Discovery Worker ───────┐
Bibliographic Worker ───┤
Fulltext Worker ────────┤
Claim Worker ───────────┼── API Request Gateway
Family Worker ──────────┤          │
Image Worker ───────────┤          ▼
Update Worker ──────────┘     Rate Limiter
                                   │
                                   ▼
                               API Server
```

## 4.2 KIPRIS Plus Rate Limit

사용자가 제공한 제한 조건을 적용한다.

| 항목 | 값 |
|---|---|
| 제한 기준 | KIPRIS Plus ID |
| 이용제한 발생 조건 | 초당 50건 이상 요청 |
| 시스템 권장 기본 제한 | 초당 40건 |
| 안전 여유 | 초당 10건 |
| 적용 범위 | 동일 ID를 사용하는 전체 API 요청 |
| 병렬 Worker | 전체 Worker 합산 |
| Retry 요청 | 호출량에 포함 |
| Discovery 요청 | 호출량에 포함 |
| 상세정보 요청 | 호출량에 포함 |

### 권장 호출량

| 운영 모드 | 초당 최대 요청 | 용도 |
|---|---:|---|
| SAFE | 20 | 초기 API 검증 |
| NORMAL | 40 | 일반 운영 |
| HIGH | 45 | 성능 검증 후 적용 |
| MAX | 49 | 제한에 매우 근접하므로 비권장 |

기본값은 **40 requests/sec**로 제안한다.

50건이 되는 순간 제한이 발생할 수 있으므로 50을 시스템 설정값으로 사용하지 않는다.

또한 평균 호출량만 40건 이하인 것으로는 충분하지 않다. 순간적으로 요청이 집중되는 Burst도 제어해야 한다.

## 4.3 Global Rate Limiter

다음과 같은 잘못된 구조를 방지해야 한다.

```text
Worker 1 : 20 requests/sec
Worker 2 : 20 requests/sec
Worker 3 : 20 requests/sec

Total    : 60 requests/sec
```

각 Worker가 개별적으로 제한을 준수하더라도 전체 요청은 제한을 초과할 수 있다.

따라서 다음과 같이 중앙 통제한다.

```text
Worker 1 ───┐
Worker 2 ───┤
Worker 3 ───┼── Global Rate Limiter
Worker 4 ───┤      40 requests/sec
Worker 5 ───┘
```

### Rate Limiter 요구사항

| ID | 요구사항 |
|---|---|
| API-RL-001 | 동일 KIPRIS Plus ID의 전체 요청을 합산한다. |
| API-RL-002 | 모든 Worker가 하나의 논리적 Rate Limiter를 공유한다. |
| API-RL-003 | Retry 요청도 호출량에 포함한다. |
| API-RL-004 | 1초 단위 순간 호출량을 제어한다. |
| API-RL-005 | Rate Limit 설정값을 Configuration에서 변경할 수 있어야 한다. |
| API-RL-006 | KIPRIS Plus 제한값은 50 미만이어야 한다. |
| API-RL-007 | Burst 요청을 제한한다. |
| API-RL-008 | API 이용제한 감지 시 전체 KIPRIS 요청을 일시 중단한다. |
| API-RL-009 | USPTO ODP 요청량은 별도로 관리한다. |
| API-RL-010 | 초당·분당·시간당·일일 호출량을 기록한다. |
| API-RL-011 | 동일 ID를 사용하는 복수 실행 프로세스의 호출량도 통합 관리한다. |

동일 ID를 다른 프로그램에서도 사용한다면 PatentDB 내부 Rate Limiter만으로는 전체 제한을 보장할 수 없다. 따라서 운영 시 해당 ID를 전용으로 사용하거나 외부 프로그램의 호출량까지 고려해야 한다.

## 4.4 Rate Limiting 알고리즘 비교

| 알고리즘 | 특징 | 적합성 |
|---|---|---|
| Fixed Window | 고정된 시간 구간별 요청 수 제한 | 경계 시점 Burst 위험 |
| Sliding Window | 최근 일정 시간 동안의 요청 수 제한 | 높음 |
| Token Bucket | 일정 속도로 Token 충전 | Burst 설정 주의 |
| Leaky Bucket | 일정 속도로 요청 배출 | 높음 |

**[설계 제안]**

KIPRIS Plus에는 요청 간격을 제어하는 방식과 Sliding Window 검증을 함께 적용하는 것을 권장한다.

초당 40건 기준으로 요청 시작 간격은 평균 25ms이며, 최근 1초 동안의 전체 요청 수 역시 설정값을 넘지 않도록 관리한다.

## 4.5 API 호출량 기반 예상 수집 기간

초당 40건을 24시간 지속적으로 호출한다고 가정하면 이론적인 최대 호출량은 다음과 같다.

| 시간 | 최대 호출량 |
|---|---:|
| 1초 | 40 |
| 1분 | 2,400 |
| 1시간 | 144,000 |
| 1일 | 3,456,000 |
| 30일 | 103,680,000 |

### 출원당 호출 횟수별 처리량

| 평균 API 호출 횟수 | 이론적 일일 처리 건수 | 1,000만 건 소요 기간 |
|---:|---:|---:|
| 3회 | 1,152,000 | 8.7일 |
| 5회 | 691,200 | 14.5일 |
| 8회 | 432,000 | 23.1일 |
| 10회 | 345,600 | 28.9일 |
| 15회 | 230,400 | 43.4일 |
| 20회 | 172,800 | 57.9일 |

위 계산은 전체 1,000만 건을 동일한 제한의 API로 수집한다고 가정한 이론값이다.

실제 프로젝트는 USPTO ODP와 KIPRIS Plus로 수집 대상이 분리되며, 다음 요소에 따라 소요 기간이 달라진다.

- API 일일 호출 한도 및 계약 조건
- API 응답 시간과 다운로드 속도
- 출원당 실제 API 호출 횟수
- XML 전문 크기
- 이미지 수집 여부
- 실패 및 재시도 비율
- Parsing 및 DB 쓰기 처리량
- 서버 가동 시간

초당 호출 제한 외에 일일 또는 월간 제한이 있는지는 추가 확인이 필요하다.

## 4.6 API 호출 우선순위

대규모 수집 과정에서 모든 요청을 동일한 우선순위로 처리하면 중요한 업데이트가 지연될 수 있다.

| Priority | 작업 | 우선순위 |
|---:|---|---|
| P0 | 시스템 복구 및 필수 재처리 | 최상 |
| P1 | 신규 등록문헌 및 정정공보 | 높음 |
| P2 | 신규 공개문헌 | 높음 |
| P3 | 기존 특허 서지정보 변경 | 중간 |
| P4 | 초기 과거 특허 구축 | 중간 |
| P5 | 이미지 후속 수집 | 낮음 |
| P6 | 선택적 확장 Metadata 수집 | 낮음 |

이는 초기 데이터 구축이 진행되는 동안에도 신규 특허 및 변경 문헌을 처리할 수 있도록 하기 위한 제안이다.

## 4.7 Circuit Breaker

API 서버 장애나 이용제한이 발생했을 때 계속 요청을 보내는 상황을 방지한다.

```text
NORMAL
   │
   ├── 정상 응답 → NORMAL 유지
   │
   └── 이용제한 또는 반복 장애 감지
                 │
                 ▼
                OPEN
           신규 요청 중단
                 │
                 ▼
             COOLDOWN
                 │
                 ▼
             HALF_OPEN
           소량 시험 요청
                 │
           ┌─────┴─────┐
           ▼           ▼
         정상          실패
           │           │
           ▼           ▼
         NORMAL       OPEN
```

| 상태 | 의미 |
|---|---|
| CLOSED | 정상 요청 허용 |
| OPEN | 신규 요청 차단 |
| HALF_OPEN | 제한된 시험 요청 허용 |

이용제한 해제 시간은 아직 확인되지 않았으므로 임의의 고정값을 확정하지 않는다. 공식 응답의 대기시간 정보가 있다면 우선 적용하고, 그렇지 않으면 설정된 대기 및 재시도 정책을 사용한다.

---

# PART 5. KIPRIS Plus API 상세 설계

## 5.1 API Endpoint Registry

API Endpoint를 Python 소스코드 곳곳에 분산하지 않고 중앙 Registry에서 관리한다.

사용자가 제공한 전문파일정보 Endpoint를 등록 대상으로 반영한다.

| 항목 | 값 |
|---|---|
| Service Name | Patent Fulltext File Information |
| Constant Name | `PATENT_FULLTEXT_INFO_URL` |
| Endpoint | `http://plus.kipris.or.kr/openapi/rest/patUtiModInfoSearchSevice/patentFullTextFileInfo` |
| Source | KIPRIS Plus |
| Purpose | 특허 전문파일정보 조회 |
| 검증 상태 | 사용자 제공, 실제 응답 검증 필요 |

Endpoint 경로에 포함된 `patUtiModInfoSearchSevice` 표기는 사용자 제공값을 그대로 유지한다.

또한 현재 제공된 URL은 HTTP 방식이다. API Key를 안전하게 전송할 수 있도록 공식 HTTPS Endpoint 지원 여부를 구현 전에 확인한다.

## 5.2 Fulltext Resolver

전문파일정보 조회 API와 실제 전문 다운로드를 분리한다.

```text
applicationNumber
        │
        ▼
Bibliographic Information
        │
        ▼
publicationNumber / patentNumber 확인
        │
        ▼
Patent Fulltext File Info API
        │
        ▼
전문파일 응답 분석
        │
        ├── XML 전문 확보 가능
        │         │
        │         ▼
        │    XML Download
        │
        ├── PDF 전문만 확보 가능
        │         │
        │         ▼
        │    PDF Archive
        │    전문 Parsing 보류
        │
        └── 전문 미제공
                  │
                  ▼
             Deferred Queue
```

전문파일정보 API가 XML 응답을 반환한다는 사실만으로 명세서 전문 XML 다운로드가 가능하다고 판단하지 않는다.

실제 응답에 포함된 파일 형식, 다운로드 URL, 문헌 종류 및 파일 유효성을 검증한다.

## 5.3 API Service Registry 구성

| Service ID | 서비스 | 주요 활용 필드 |
|---|---|---|
| KIPRIS_SEARCH_PUBLICATION | 공개일자 검색 | applicationNumber |
| KIPRIS_BIBLIO_DETAIL | 서지상세정보 | app, meta |
| KIPRIS_APPLICANT | 출원인 | applicantName, applicantCountry |
| KIPRIS_CLAIMS | 청구항 | allClaims |
| KIPRIS_ABSTRACT | 초록 | abstract |
| KIPRIS_CPC | CPC | class |
| KIPRIS_FAMILY | 패밀리정보 | familyInfo |
| KIPRIS_FULLTEXT_INFO | 전문파일정보 | 전문파일 위치 |
| KIPRIS_FULLTEXT_DOWNLOAD | 전문 다운로드 | specification |
| KIPRIS_REPRESENTATIVE_IMAGE | 대표도면 | thumbnailPath |
| KIPRIS_CORRECTION | 정정공보 | 문헌 변경 |
| KIPRIS_CHANGE_INFO | 변동정보 | 증분 업데이트 |
| KIPRIS_PRIORITY | 우선권정보 | 확장 Metadata |
| KIPRIS_CITATION | 선행기술조사문헌 | 확장 Metadata |

위 Service ID는 프로젝트 내부 관리 명칭이다. 실제 공식 Endpoint 명칭을 의미하지 않는다.

## 5.4 API 호출 최소화

1,000만 건 이상의 수집에서는 필드별로 API를 각각 호출하는 방식보다 하나의 응답에서 최대한 많은 필드를 확보하는 방식이 중요하다.

예를 들어 서지상세정보 응답에 초록과 출원인 정보가 이미 포함되어 있다면 해당 정보를 얻기 위한 추가 API 호출을 생략한다.

### 호출 정책

| 상황 | 처리 |
|---|---|
| 기존 응답에 필드 존재 | 추가 호출 생략 |
| 기존 응답에 필드 없음 | 보조 API 호출 |
| 해당 필드가 국가별 미지원 | 추가 호출 생략 |
| 이전 원본 응답 재사용 가능 | Cache 또는 Raw Storage 사용 |
| 이미지 옵션 NO | 이미지 전용 API 호출 생략 |
| XML 전문에서 청구항 확보 | 별도 청구항 API 필요성 검토 |
| 변경되지 않은 원본 문헌 | 재다운로드 생략 |

## 5.5 API Response Cache

API 응답을 다음 기준으로 재사용할 수 있도록 설계한다.

| Cache Key 구성 | 설명 |
|---|---|
| source | KIPRIS_PLUS |
| serviceId | 호출 서비스 |
| normalizedParameters | 정규화된 요청 Parameter |
| applicationNumber | 대상 출원번호 |
| documentId | 대상 문헌번호 |
| retrievedAt | 수집 시각 |
| responseHash | 응답 Hash |

고정된 공개·등록공보와 동적으로 변경되는 상태정보는 서로 다른 Cache 유효기간 정책을 적용한다.

---

# PART 6. USPTO ODP API 상세 설계

## 6.1 미국 특허 수집 정책

| 항목 | 정책 |
|---|---|
| 대상 | US Utility Patent |
| 수집 기준 | 공개일 |
| 초기 수집 기간 | 2020년 이후 |
| Primary Key | applicationNumber |
| 본문 우선순위 | 등록문헌 우선 |
| 원문 언어 | 영어 등 실제 원문 |
| API 인증 | dotenv |
| 전문 XML | 확보 가능 여부 검증 |
| 이미지 | YES / NO / ASK |

## 6.2 USPTO API Adapter 구성

```text
USPTO Adapter
│
├── Search Service
├── Application Metadata Service
├── Classification Service
├── Assignment Service
├── Continuity Service
├── Patent Term Adjustment Service
├── Document Service
├── Fulltext Resolver
└── Image Service
```

## 6.3 USPTO 특화 데이터

| Field | 처리 시 주의사항 |
|---|---|
| applicationNumber | 미국 출원번호 정규화 |
| applicationType | Utility 여부 판별 |
| ptaDays | PTA 일수 확인 |
| assigneeName | 권리 이전 정보의 의미 확인 |
| familyInfo | Continuation, CIP, Divisional 등 구분 |
| cpcMain | 주요 CPC의 제공 방식 확인 |
| cpcFurther | 추가 CPC의 제공 방식 확인 |
| cpcSearched | 검색 분류정보 제공 여부 확인 |
| serialNumber | applicationNumber와의 관계 확인 |
| currentStatus | 원본 상태 코드 및 표준 상태 매핑 |

## 6.4 USPTO API 검증 필요사항

현재 USPTO ODP의 구체적인 Endpoint 및 응답 샘플은 확보되지 않았다.

따라서 다음 항목은 M0 API Feasibility 단계에서 검증해야 한다.

| 검증 항목 | 상태 |
|---|---|
| 공개일 검색 가능 여부 | 미검증 |
| 검색 Pagination 제한 | 미검증 |
| API Rate Limit | 미검증 |
| 일일 호출 제한 | 미검증 |
| 등록문헌 전문 XML 확보 | 미검증 |
| 공개문헌 전문 XML 확보 | 미검증 |
| 전체 도면 확보 | 미검증 |
| Family 정보 범위 | 미검증 |
| serialNumber 제공 여부 | 미검증 |

---

# PART 7. Document Selection Engine 상세 PRD

## 7.1 문헌 선택 우선순위

```text
1. 유효하게 반영된 정정 등록문헌
2. 등록문헌
3. 유효하게 반영된 정정 공개문헌
4. 공개문헌
5. 서지정보 및 청구항만 확보된 상태
```

정정공보는 정정 대상 문헌과 정정 내용을 확인한 후 반영한다.

정정공보가 등록문헌 전체를 대체하는 문헌이라고 일률적으로 판단하지 않는다.

## 7.2 문헌 처리 상태

| Status | 설명 |
|---|---|
| GRANT_COMPLETE | 등록문헌 전문 확보 완료 |
| PUBLICATION_COMPLETE | 공개문헌 전문 확보 완료 |
| PUBLICATION_FALLBACK | 등록문헌 수집 실패로 공개문헌 임시 사용 |
| CORRECTED_GRANT_COMPLETE | 등록문헌 정정사항 반영 완료 |
| CORRECTED_PUBLICATION_COMPLETE | 공개문헌 정정사항 반영 완료 |
| BIBLIO_CLAIMS_ONLY | 서지정보 및 청구항만 확보 |
| FULLTEXT_PENDING | 전문 XML 확보 대기 |
| CORRECTION_PENDING | 정정공보 반영 대기 |
| DOCUMENT_NOT_AVAILABLE | 대상 문헌 미확보 |

## 7.3 문헌 선택 Decision Table

| 등록문헌 | 등록 XML | 공개 XML | 최종 저장 상태 |
|---|---|---|---|
| 있음 | 있음 | 있음 | GRANT_COMPLETE |
| 있음 | 있음 | 없음 | GRANT_COMPLETE |
| 있음 | 없음 | 있음 | PUBLICATION_FALLBACK |
| 있음 | 없음 | 없음 | BIBLIO_CLAIMS_ONLY |
| 없음 | 해당 없음 | 있음 | PUBLICATION_COMPLETE |
| 없음 | 해당 없음 | 없음 | BIBLIO_CLAIMS_ONLY |

## 7.4 PUBLICATION_FALLBACK 처리

예를 들어 등록특허의 등록번호는 확인되지만 등록 XML을 다운로드할 수 없는 경우이다.

최종 DB에는 다음과 같이 저장한다.

| Field | Value |
|---|---|
| applicationNumber | US18123456 |
| publicationNumber | US20240123456A1 |
| patentNumber | US12345678B2 |
| currentStatus | GRANTED |
| allClaims | 공개문헌 청구항 |
| detailedDescription | 공개문헌 본문 |
| drawingPath | 공개문헌 도면 경로 |

별도 Metadata에는 실제 본문 출처를 기록한다.

```json
{
  "applicationNumber": "US18123456",
  "activeDocumentId": "US20240123456A1",
  "activeDocumentType": "PUBLICATION",
  "preferredDocumentId": "US12345678B2",
  "preferredDocumentType": "GRANT",
  "documentStatus": "PUBLICATION_FALLBACK",
  "fallbackReason": "GRANT_XML_NOT_AVAILABLE",
  "retryRequired": true
}
```

이렇게 하면 등록특허임에도 실제 본문은 공개문헌이라는 사실을 후속 RAG 및 특허 분석 시스템에서 식별할 수 있다.

## 7.5 등록문헌 확보 후 교체

```text
PUBLICATION_FALLBACK
          │
          ▼
등록 XML 재수집 성공
          │
          ▼
등록문헌 전체 Parsing
          │
          ▼
등록문헌 검증
          │
          ▼
Canonical Version 증가
          │
          ▼
세 DB 독립 Upsert
          │
          ▼
GRANT_COMPLETE
```

등록문헌을 정상적으로 검증하기 전까지 기존 공개문헌 데이터는 유지한다.

## 7.6 정정공보 처리

정정공보는 다음 세 가지 유형으로 구분한다.

| 유형 | 설명 | 처리 |
|---|---|---|
| FULL_REPLACEMENT | 전체 문헌 교체 | 새로운 문헌 Version 생성 |
| PARTIAL_CORRECTION | 일부 문단·청구항 정정 | 대상 부분 검증 후 반영 |
| BIBLIO_CORRECTION | 서지정보 정정 | 해당 필드 갱신 |

자동으로 정정 대상을 확정할 수 없는 경우에는 원본을 보존하고 `CORRECTION_PENDING` 상태로 관리한다.

현재 PDF Parsing을 수행하지 않기로 하였으므로 정정사항이 PDF로만 제공되는 경우에도 자동 반영을 보류한다.

---

# PART 8. XML 우선 전문 처리 정책

## 8.1 전문 처리 원칙

사용자 요구사항에 따라 다음과 같이 정의한다.

| 데이터 형태 | 원본 저장 | Text Parsing | 이미지 처리 |
|---|---|---|---|
| XML 전문 | 수행 | 수행 | 옵션에 따라 수행 |
| Text PDF | 수행 | 수행하지 않음 | 옵션에 따라 도면 처리 검토 |
| Scanned PDF | 수행 | 수행하지 않음 | 옵션에 따라 도면 처리 검토 |
| OCR 결과 | 현재 범위 제외 | 수행하지 않음 | 해당 없음 |
| 청구항 API 응답 | 수행 | 수행 | 해당 없음 |
| 초록 API 응답 | 수행 | 수행 | 해당 없음 |

PDF의 본문 Text Extraction과 도면 페이지 추출은 별개의 기능으로 정의한다.

PDF에서 도면 페이지를 정확하게 식별할 수 없는 경우 이미지 처리 역시 보류할 수 있다.

## 8.2 XML 미확보 시 저장 정책

```json
{
  "specification": {
    "abstract": "API에서 확보한 초록",
    "allClaims": {
      "allClaims-0001": "API에서 확보한 청구항 1",
      "allClaims-0002": "API에서 확보한 청구항 2"
    },
    "rep_ind_Claim": {
      "rep_ind_Claim-0001": "대표 독립항 전문"
    },
    "briefSummary": null,
    "detailedDescription": null,
    "briefSummaryBackground": null,
    "briefSummarySummary": null
  }
}
```

전문 XML을 확보하지 못했다고 해서 서지정보와 청구항까지 적재하지 않는 것은 아니다.

## 8.3 Deferred Processing Queue

전문 XML을 확보하지 못한 문헌은 별도 후속 처리 대상으로 관리한다.

| Field | 설명 |
|---|---|
| applicationNumber | 대상 출원번호 |
| documentId | 대상 문헌번호 |
| deferredReason | 보류 사유 |
| availableFormats | 확보 가능한 원본 형식 |
| rawArchivePath | 원본 위치 |
| firstDeferredAt | 최초 보류 시각 |
| lastAttemptAt | 최근 시도 시각 |
| retryCount | 재시도 횟수 |
| nextRetryAt | 다음 재시도 예정 시각 |
| processingStatus | 처리 상태 |

### 보류 사유

| Code | 의미 |
|---|---|
| XML_NOT_AVAILABLE | XML 전문 미제공 |
| XML_DOWNLOAD_FAILED | XML 다운로드 실패 |
| XML_PARSE_FAILED | XML Parsing 실패 |
| PDF_ONLY | PDF 전문만 제공 |
| SCANNED_PDF_ONLY | 이미지 기반 PDF만 제공 |
| UNSUPPORTED_XML_SCHEMA | 지원하지 않는 XML 구조 |
| CORRECTION_PENDING | 정정사항 반영 보류 |

PDF 전문의 존재 여부와 실제 XML 확보 실패 여부를 구분하여 관리한다.

---

# PART 9. Standard Data Dictionary 상세 정의

## 9.1 데이터 타입 표준

Canonical JSON에서는 다음 논리적 데이터 타입을 사용한다.

| Type | 정의 |
|---|---|
| STRING | 문자열 |
| INTEGER | 정수 |
| DATE | YYYY-MM-DD 문자열 |
| ARRAY | 복수 값 |
| OBJECT | JSON Object |
| TEXT_MAP | 문단번호 또는 청구항번호 기반 Object |
| NULL | 값 미확보 또는 적용 불가 |

## 9.2 Application Group

| Field | Type | 필수 | 정의 및 처리 정책 |
|---|---|---|---|
| applicationNumber | STRING | Y | 정규화된 출원번호, Primary Key |
| applicationType | STRING | Y | 특허 유형 |
| applicationDate | DATE | N | 실제 출원일 |
| applicantName | ARRAY | N | 출원인 목록 |
| applicantCountry | ARRAY | N | 출원인 국가 코드 |
| currentStatus | STRING | N | 정규화된 현재 상태 |
| publicationNumber | STRING | N | 공개문헌번호 |
| publicationDate | DATE | N | 공개일 |
| patentNumber | STRING | N | 등록문헌번호 |
| grantDate | DATE | N | 등록일 |
| ptaDays | INTEGER | N | 특허기간 조정 일수 |
| assigneeName | ARRAY | N | 양수인 또는 권리자 정보 |
| familyInfo | ARRAY | N | Family 관계정보 |

## 9.3 Classification Group

| Field | Type | 정의 |
|---|---|---|
| cpcMain | ARRAY | 주요 CPC 분류 |
| cpcFurther | ARRAY | 추가 CPC 분류 |
| cpcSearched | ARRAY | 심사 검색 CPC |

CPC의 Main, Further, Searched 구분이 원본에서 제공되지 않는 경우 임의로 분류하지 않는다.

## 9.4 Metadata Group

| Field | Type | 정의 |
|---|---|---|
| numberOfClaims | INTEGER | 현재 선택 문헌의 청구항 수 |
| numberOfFigures | INTEGER | 현재 선택 문헌의 도면 수 |
| exemplaryClaim | STRING | 원본에서 지정한 대표 청구항 번호 |
| inventionTitle | STRING | 현재 선택 문헌의 발명의 명칭 |

## 9.5 Specification Group

| Field | Type | 정의 |
|---|---|---|
| abstract | TEXT_MAP | 초록 |
| allClaims | TEXT_MAP | 전체 청구항 |
| rep_ind_Claim | TEXT_MAP | 대표 독립항 하나 |
| briefSummary | TEXT_MAP | 발명의 개요 |
| detailedDescription | TEXT_MAP | 상세한 설명 |
| briefSummaryBackground | TEXT_MAP | 배경기술 |
| briefSummarySummary | TEXT_MAP | 발명의 요약 |

문단번호가 없는 경우에도 생성 번호를 부여하므로 Specification의 논리적 타입을 `TEXT_MAP`으로 통일하는 것을 제안한다.

이렇게 하면 후속 시스템에서 String과 Object를 매번 구분하여 처리할 필요가 없다.

## 9.6 Image Group

| Field | Type | 정의 |
|---|---|---|
| drawingPath | ARRAY | 전체 도면 페이지의 이미지 경로 |
| thumbnailPath | STRING | 대표도면 이미지 경로 |

## 9.7 Management Field

| Field | Type | 정의 |
|---|---|---|
| serialNumber | STRING | API가 제공하는 Serial Number |

API에서 serialNumber를 제공하지 않는 경우 `null`을 저장한다.

프로젝트 내부에서 임의의 일련번호를 생성하여 대체하지 않는다.

---

# PART 10. XML Parsing 상세 PRD

## 10.1 Parser Architecture

```text
XML Input
    │
    ▼
XML Security Validation
    │
    ▼
XML Schema Detection
    │
    ├── USPTO XML Parser
    ├── KIPRIS KR XML Parser
    ├── JP XML Parser
    ├── CN XML Parser
    ├── EP XML Parser
    └── WO XML Parser
              │
              ▼
      Intermediate Data Model
              │
              ▼
       Standard Field Mapping
              │
              ▼
         Canonical JSON
```

## 10.2 XML 보안 및 안정성

| ID | 요구사항 |
|---|---|
| XML-001 | 외부 Entity의 자동 로딩을 제한한다. |
| XML-002 | XML External Entity 공격을 방지한다. |
| XML-003 | XML 크기 및 압축 해제 크기를 검증한다. |
| XML-004 | 손상된 XML을 정상 문헌으로 적재하지 않는다. |
| XML-005 | Namespace를 처리할 수 있어야 한다. |
| XML-006 | 국가별·연도별 XML Schema 차이를 지원한다. |
| XML-007 | 지원하지 않는 XML 구조는 원본 보존 후 처리 보류한다. |
| XML-008 | 원본 XML Encoding을 확인하고 Unicode 손실을 방지한다. |

## 10.3 문단 Key 생성 규칙

### 원본 번호가 있는 경우

```xml
<p num="0001">First paragraph.</p>
<p num="0002">Second paragraph.</p>
```

변환 결과:

```json
{
  "detailedDescription": {
    "detailedDescription-0001": "First paragraph.",
    "detailedDescription-0002": "Second paragraph."
  }
}
```

### 원본 번호가 없는 경우

```xml
<p>First paragraph.</p>
<p>Second paragraph.</p>
```

변환 결과:

```json
{
  "detailedDescription": {
    "detailedDescription-G0001": "First paragraph.",
    "detailedDescription-G0002": "Second paragraph."
  }
}
```

### 원본 번호와 미지정 문단이 혼재하는 경우

```json
{
  "detailedDescription": {
    "detailedDescription-0001": "Original numbered paragraph.",
    "detailedDescription-G0001": "Unnumbered paragraph.",
    "detailedDescription-0003": "Original numbered paragraph."
  }
}
```

생성 번호는 원본 번호와 충돌하지 않으며, 별도 Metadata에서 원본 순서를 보존한다.

## 10.4 문단번호 예외처리

| 상황 | 처리 방식 |
|---|---|
| 원본 번호가 연속적이지 않음 | 원본 번호 유지 |
| 원본 번호에 선행 0 존재 | 선행 0 유지 |
| 문단번호 미존재 | G Prefix 생성 |
| 동일 번호가 반복됨 | 충돌 기록 및 별도 구분 Key 생성 |
| 하나의 문단에 여러 XML Node 존재 | 원본 문단 경계 유지 |
| 문단 내부 줄바꿈 | 의미 있는 줄바꿈 보존 |
| 빈 문단 | 원본 보존, Metadata에 기록 |
| Section Heading | 제목 정보 보존 |
| 문단번호가 비정상적임 | 원본 번호 및 검증 오류 기록 |

중복 번호에 대한 구분 Key 형식은 실제 XML 표본을 확인한 후 확정한다.

## 10.5 명세서 Section Mapping

| 원본 Section 의미 | Standard Field |
|---|---|
| Abstract | abstract |
| Claims | allClaims |
| Representative Independent Claim | rep_ind_Claim |
| Brief Summary | briefSummary |
| Detailed Description | detailedDescription |
| Background | briefSummaryBackground |
| Summary | briefSummarySummary |

다음 Section은 별도 확장 Metadata에 저장하는 것을 제안한다.

| 원본 Section | 확장 Metadata |
|---|---|
| Technical Field | technicalField |
| Brief Description of Drawings | figureDescription |
| Related Applications | relatedApplications |
| Priority Information | priorityInfo |
| Reference Numerals | referenceNumerals |
| Industrial Applicability | industrialApplicability |
| Technical Problem | technicalProblem |
| Technical Solution | technicalSolution |
| Advantageous Effects | advantageousEffects |

국가별 XML 구조에 존재하는 중요한 기술정보가 기존 7개 Specification 필드에 포함되지 않는 경우에도 손실되지 않도록 한다.

## 10.6 특허 기술정보 보존

특히 디스플레이 및 반도체 분야 특허 분석에 활용할 수 있도록 다음 정보를 보존한다.

| 원본 정보 | 처리 정책 |
|---|---|
| OLED, TFT, LTPS, Oxide 등 기술 용어 | 원문 유지 |
| 구성요소 참조번호 | 제거하지 않음 |
| 화학식 | 원문 및 구조 참조 보존 |
| 수학식 | 원문 또는 XML Fragment 참조 보존 |
| 위첨자·아래첨자 | 의미 손실 방지 |
| 단위 | 원문 유지 |
| 표 | 구조 및 원본 참조 보존 |
| 도면 참조 | FIG., 도, 图 등 원문 유지 |
| Greek Letter | Unicode 보존 |
| 특수기호 | 원문 유지 |

검색 편의를 위한 Text Normalization과 원본 기술정보 보존을 구분한다.

---

# PART 11. Claim Parsing 상세 PRD

## 11.1 전체 청구항 저장

```json
{
  "allClaims": {
    "allClaims-0001": "A display apparatus comprising...",
    "allClaims-0002": "The display apparatus of claim 1...",
    "allClaims-0003": "The display apparatus of claim 2...",
    "allClaims-0004": "A method of manufacturing..."
  }
}
```

## 11.2 청구항 구조 분석

확장 Metadata에는 다음 정보를 관리한다.

```json
{
  "claimMetadata": [
    {
      "claimNumber": "1",
      "claimType": "INDEPENDENT",
      "dependsOn": []
    },
    {
      "claimNumber": "2",
      "claimType": "DEPENDENT",
      "dependsOn": ["1"]
    },
    {
      "claimNumber": "3",
      "claimType": "DEPENDENT",
      "dependsOn": ["2"]
    },
    {
      "claimNumber": "4",
      "claimType": "INDEPENDENT",
      "dependsOn": []
    }
  ]
}
```

## 11.3 대표 독립항 선정 Algorithm

사용자가 확정한 정책을 적용한다.

```text
전체 청구항 확보
       │
       ▼
독립항 및 종속항 판별
       │
       ▼
API 대표 청구항 존재?
       │
  ┌────┴────┐
 YES        NO
  │          │
  ▼          ▼
대표항이     첫 번째
독립항인가?  독립항 선택
  │
┌─┴──────┐
YES      NO
 │        │
 ▼        ▼
선택     첫 번째 독립항 선택
```

### exemplaryClaim과 rep_ind_Claim의 관계

| 상황 | exemplaryClaim | rep_ind_Claim |
|---|---|---|
| API 대표항이 독립항 1 | `"1"` | 청구항 1 전문 |
| API 대표항이 독립항 4 | `"4"` | 청구항 4 전문 |
| API 대표항이 종속항 2 | `"2"` | 첫 번째 독립항 전문 |
| API 대표항 미제공 | null | 첫 번째 독립항 전문 |
| 독립항 판별 실패 | 원본 대표항 번호 또는 null | null |

`exemplaryClaim`은 원본 대표 청구항 번호를 저장하고, `rep_ind_Claim`은 프로젝트 규칙에 따라 선정된 대표 독립항 전문을 저장한다.

두 필드가 반드시 동일한 청구항을 가리킬 필요는 없다.

## 11.4 청구항 검증

| ID | 검증 항목 |
|---|---|
| CLM-001 | 청구항 번호 중복 여부 |
| CLM-002 | 청구항 순서 보존 |
| CLM-003 | 전체 청구항 수 일치 여부 |
| CLM-004 | 종속항의 참조 청구항 존재 여부 |
| CLM-005 | 대표 독립항이 allClaims에 존재하는지 확인 |
| CLM-006 | 대표 독립항 전문 일치 여부 |
| CLM-007 | API 대표 청구항 번호 유효성 |
| CLM-008 | 취소 또는 삭제 청구항의 처리 상태 확인 |
| CLM-009 | 다중종속항 참조관계 보존 |

---

# PART 12. Image Processing 상세 PRD

## 12.1 Argument 동작 확정

| Argument | 동작 |
|---|---|
| `--image YES` | 이미지 처리 수행 |
| `--image NO` | 이미지 관련 후속 절차 생략 |
| `--image ASK` | 사용자에게 Y/N 문의 |
| 미입력 | ASK |
| 자동 Batch 실행 | YES 또는 NO 명시 필수 |

## 12.2 Image Processing Pipeline

```text
Image Option = YES
        │
        ▼
도면 존재 여부 확인
        │
        ▼
전체 도면 원본 확보
        │
        ▼
원본 이미지 무결성 검증
        │
        ▼
원본 형식 보존
        │
        ▼
PNG 변환
        │
        ▼
대표도면 확보
        │
        ├── API 대표도면 존재 → 사용
        │
        └── API 대표도면 없음 → 첫 번째 도면
        │
        ▼
Image Manifest 생성
        │
        ▼
drawingPath / thumbnailPath 생성
```

## 12.3 이미지 저장 구조

```text
storage/images/
└── US/
    └── 2024/
        └── 01/
            └── US18123456/
                └── US12345678B2/
                    ├── original/
                    │   ├── page_0001.tif
                    │   ├── page_0002.tif
                    │   └── representative.jpg
                    │
                    ├── png/
                    │   ├── page_0001.png
                    │   └── page_0002.png
                    │
                    └── thumbnail.png
```

출원번호 하위에 문헌번호를 별도로 구성하여 공개·등록·정정문헌의 이미지가 혼합되지 않도록 한다.

## 12.4 drawingPath 저장 정책

**[설계 제안]** 기존 30개 필드를 유지하기 위해 `drawingPath`에는 후속 AI Application에서 바로 사용할 수 있는 PNG 이미지 경로를 저장한다.

```json
{
  "image": {
    "drawingPath": [
      "images/US/2024/01/US18123456/US12345678B2/png/page_0001.png",
      "images/US/2024/01/US18123456/US12345678B2/png/page_0002.png"
    ],
    "thumbnailPath": "images/US/2024/01/US18123456/US12345678B2/thumbnail.png"
  }
}
```

원본 이미지 경로는 확장 Metadata 또는 Image Manifest에 저장한다.

## 12.5 Image Manifest

| Field | 설명 |
|---|---|
| applicationNumber | 출원번호 |
| documentId | 문헌번호 |
| imageId | 이미지 식별자 |
| pageNumber | 도면 페이지 번호 |
| originalPath | 원본 이미지 경로 |
| originalFormat | 원본 형식 |
| pngPath | PNG 경로 |
| width | 이미지 너비 |
| height | 이미지 높이 |
| originalChecksum | 원본 Hash |
| pngChecksum | 변환 이미지 Hash |
| isRepresentative | 대표도면 여부 |
| processingStatus | 처리 상태 |

## 12.6 이미지 변환 원칙

| ID | 요구사항 |
|---|---|
| IMG-011 | 원본 이미지 파일을 유지한다. |
| IMG-012 | PNG 변환 시 불필요한 손실 압축을 수행하지 않는다. |
| IMG-013 | 도면의 가로세로 비율을 유지한다. |
| IMG-014 | 도면 참조번호가 식별 가능하도록 해상도를 유지한다. |
| IMG-015 | Multi-page TIFF 또는 PDF는 페이지 순서를 보존한다. |
| IMG-016 | 전체 도면 페이지를 수집한다. |
| IMG-017 | FIG 단위 분리는 이번 프로젝트 범위에서 제외한다. |
| IMG-018 | 대표도면 미제공 시 첫 번째 도면을 사용한다. |
| IMG-019 | 기존 이미지와 현재 선택 문헌의 일치 여부를 검증한다. |
| IMG-020 | 이미지 수집 실패가 Text 적재를 불필요하게 차단하지 않는다. |

---

# PART 13. Raw Archive 및 Canonical Storage 상세 설계

## 13.1 파일 유형별 압축 정책

사용자가 선택한 파일 유형별 최적 압축 방식을 적용한다.

| 원본 형식 | 압축 정책 제안 | 이유 |
|---|---|---|
| XML | Zstandard | 반복적인 Tag 구조 압축 |
| JSON | Zstandard | 구조화 Text 압축 |
| TXT | Zstandard | Text 압축 |
| PDF | 원본 유지 또는 Batch Archive | 이미 압축된 PDF가 많음 |
| PNG | 원본 유지 | 자체 압축 형식 |
| JPEG | 원본 유지 | 자체 압축 형식 |
| TIFF | 원본 압축 방식 확인 후 결정 | TIFF별 압축 방식 상이 |
| Manifest | 압축 JSONL | 대규모 순차 처리 |

모든 원본 파일을 무조건 추가 압축하기보다는 실제 압축 효과와 복구 비용을 측정하여 적용한다.

## 13.2 Canonical JSONL 저장 구조

```text
storage/canonical/
│
├── US/
│   ├── 2020/
│   │   ├── 01/
│   │   │   ├── batch_000001.jsonl.zst
│   │   │   ├── batch_000002.jsonl.zst
│   │   │   └── manifest.jsonl.zst
│   │   └── 02/
│   └── 2021/
│
└── KR/
    └── 2020/
```

Partition 기준은 초기 수집 기준과 일치하도록 `publicationDate`를 사용하는 것을 제안한다.

공개공보가 없는 문헌을 포함하기로 결정하는 경우 별도의 Partition 규칙이 필요하다.

## 13.3 Canonical Batch 관리

| 항목 | 초기 제안 |
|---|---|
| Batch 최대 Record 수 | 10,000건 |
| Batch 최대 비압축 크기 | 512 MiB |
| Encoding | UTF-8 |
| Compression | Zstandard |
| Batch ID | 고유 식별번호 |
| Checksum | SHA-256 |
| 완료 방식 | 임시 파일 생성 후 검증 및 확정 |
| 변경 방식 | Append-only Version 관리 |

Record 수 또는 파일 크기 중 먼저 한도에 도달하는 조건으로 Batch를 종료한다.

위 수치는 실제 문헌 크기 및 서버 성능을 측정하기 전의 초기 제안값이다.

## 13.4 Canonical Version 처리

압축 JSONL 파일을 개별 문헌 변경 때마다 직접 수정하지 않는다.

```text
batch_000001.jsonl.zst
    └── Application A / Version 1

batch_000057.jsonl.zst
    └── Application A / Version 2

batch_000103.jsonl.zst
    └── Application A / Version 3
```

별도 Latest Version Index를 이용하여 현재 유효한 Record를 식별한다.

| applicationNumber | latestVersion | canonicalBatch |
|---|---:|---|
| US18123456 | 3 | batch_000103 |
| US18123457 | 1 | batch_000001 |

이 구조는 기존 원본과 변경 이력을 유지하면서 대규모 업데이트를 수행하기에 적합하다.

---

# PART 14. Database Physical Schema 상세 설계

## 14.1 물리적 DB 구성 확정

```text
db/
├── patent.sqlite3
├── patent.duckdb
└── control.sqlite3

MongoDB
└── PatentDB
    ├── US
    ├── KR
    ├── JP
    ├── CN
    ├── EP
    └── WO
```

SQLite3와 DuckDB는 사용자 요구사항에 따라 DB 종류별 단일 파일을 사용한다.

`control.sqlite3`는 특허 데이터 저장용 DB와 별도의 운영 관리 DB로 제안한 것이다.

## 14.2 SQLite3 Physical Schema

| No. | Column | Type | Constraint / Format |
|---:|---|---|---|
| 1 | applicationNumber | TEXT | PRIMARY KEY, NOT NULL |
| 2 | applicationType | TEXT | NOT NULL |
| 3 | applicationDate | TEXT | YYYY-MM-DD |
| 4 | applicantName | TEXT | JSON Array |
| 5 | applicantCountry | TEXT | JSON Array |
| 6 | currentStatus | TEXT | String |
| 7 | publicationNumber | TEXT | String |
| 8 | publicationDate | TEXT | YYYY-MM-DD |
| 9 | patentNumber | TEXT | String |
| 10 | grantDate | TEXT | YYYY-MM-DD |
| 11 | ptaDays | INTEGER | Integer |
| 12 | assigneeName | TEXT | JSON Array |
| 13 | familyInfo | TEXT | JSON Array |
| 14 | cpcMain | TEXT | JSON Array |
| 15 | cpcFurther | TEXT | JSON Array |
| 16 | cpcSearched | TEXT | JSON Array |
| 17 | numberOfClaims | INTEGER | Integer |
| 18 | numberOfFigures | INTEGER | Integer |
| 19 | exemplaryClaim | TEXT | Claim Number |
| 20 | inventionTitle | TEXT | String |
| 21 | abstract | TEXT | JSON Object |
| 22 | allClaims | TEXT | JSON Object |
| 23 | rep_ind_Claim | TEXT | JSON Object |
| 24 | briefSummary | TEXT | JSON Object |
| 25 | detailedDescription | TEXT | JSON Object |
| 26 | briefSummaryBackground | TEXT | JSON Object |
| 27 | briefSummarySummary | TEXT | JSON Object |
| 28 | drawingPath | TEXT | JSON Array |
| 29 | thumbnailPath | TEXT | String |
| 30 | serialNumber | TEXT | String |

### SQLite3 Index 정책

| Index | 적용 |
|---|---|
| applicationNumber | 필수, Primary Key |
| publicationNumber | 필수 |
| patentNumber | 필수 |
| publicationDate | 필수 |
| applicationDate | 권장 |
| grantDate | 권장 |
| currentStatus | 선택 |
| serialNumber | 선택 |

1,000만 건 이상에서 모든 필드에 Index를 생성하면 저장 공간과 적재 시간이 증가하므로 초기에는 필수 Index를 중심으로 구성한다.

## 14.3 DuckDB Physical Schema

| No. | Column | Type |
|---:|---|---|
| 1 | applicationNumber | VARCHAR PRIMARY KEY |
| 2 | applicationType | VARCHAR |
| 3 | applicationDate | DATE |
| 4 | applicantName | VARCHAR[] |
| 5 | applicantCountry | VARCHAR[] |
| 6 | currentStatus | VARCHAR |
| 7 | publicationNumber | VARCHAR |
| 8 | publicationDate | DATE |
| 9 | patentNumber | VARCHAR |
| 10 | grantDate | DATE |
| 11 | ptaDays | INTEGER |
| 12 | assigneeName | VARCHAR[] |
| 13 | familyInfo | JSON |
| 14 | cpcMain | VARCHAR[] |
| 15 | cpcFurther | VARCHAR[] |
| 16 | cpcSearched | VARCHAR[] |
| 17 | numberOfClaims | INTEGER |
| 18 | numberOfFigures | INTEGER |
| 19 | exemplaryClaim | VARCHAR |
| 20 | inventionTitle | VARCHAR |
| 21 | specification | JSON |
| 22 | drawingPath | VARCHAR[] |
| 23 | thumbnailPath | VARCHAR |
| 24 | serialNumber | VARCHAR |

DuckDB는 대량 분석을 주요 활용 목적으로 하므로 개별 조회용 Index를 SQLite3와 동일하게 무조건 생성하지 않는다. 실제 조회 패턴과 메모리 사용량을 기준으로 결정한다.

## 14.4 MongoDB Physical Schema

```json
{
  "_id": "US18123456",
  "app": {
    "applicationNumber": "US18123456",
    "applicationType": "Utility",
    "applicationDate": "2023-03-15",
    "applicantName": ["Example Display Co., Ltd."],
    "applicantCountry": ["KR"],
    "currentStatus": "GRANTED",
    "publicationNumber": "US20240123456A1",
    "publicationDate": "2024-04-18",
    "patentNumber": "US12345678B2",
    "grantDate": "2025-05-20",
    "ptaDays": 120,
    "assigneeName": ["Example Display Co., Ltd."],
    "familyInfo": []
  },
  "class": {
    "cpcMain": ["H10K50/10"],
    "cpcFurther": [],
    "cpcSearched": null
  },
  "meta": {
    "numberOfClaims": 2,
    "numberOfFigures": 1,
    "exemplaryClaim": "1",
    "inventionTitle": "Display Apparatus"
  },
  "specification": {
    "abstract": {
      "abstract-G0001": "A display apparatus is disclosed."
    },
    "allClaims": {
      "allClaims-0001": "A display apparatus comprising...",
      "allClaims-0002": "The display apparatus of claim 1..."
    },
    "rep_ind_Claim": {
      "rep_ind_Claim-0001": "A display apparatus comprising..."
    },
    "briefSummary": null,
    "detailedDescription": {
      "detailedDescription-0001": "FIG. 1 illustrates..."
    },
    "briefSummaryBackground": null,
    "briefSummarySummary": null
  },
  "image": {
    "drawingPath": null,
    "thumbnailPath": null
  },
  "serialNumber": null
}
```

위 데이터는 Schema 설명을 위한 가상 예시이다.

## 14.5 세 DB 간 논리적 일관성

| Canonical Type | SQLite3 | DuckDB | MongoDB |
|---|---|---|---|
| STRING | TEXT | VARCHAR | String |
| INTEGER | INTEGER | INTEGER | Integer |
| DATE | TEXT | DATE | ISO Date String |
| ARRAY | JSON String | LIST 또는 JSON | Array |
| OBJECT | JSON String | JSON | BSON Object |
| TEXT_MAP | JSON String | JSON | BSON Object |
| NULL | SQL NULL | SQL NULL 또는 JSON null | BSON null |

세 DB에서 데이터를 다시 Canonical 구조로 변환했을 때 동일한 논리적 값을 가져야 한다.

---

# PART 15. Database 적재 및 Version 일관성

## 15.1 독립 적재 정책

Canonical JSON 생성이 완료되면 각 DB Writer가 독립적으로 데이터를 적재한다.

```text
Canonical Version 5
        │
        ├── SQLite3 → Version 5 완료
        ├── DuckDB  → Version 5 완료
        └── MongoDB → Version 5 실패
```

MongoDB 실패로 인해 이미 완료된 SQLite3 및 DuckDB 적재를 취소하지 않는다.

## 15.2 DB Load Status

| applicationNumber | Canonical Version | SQLite | DuckDB | MongoDB |
|---|---:|---:|---:|---:|
| US18123456 | 5 | 5 | 5 | 4 |
| KR1020200012345 | 2 | 2 | 2 | 2 |

첫 번째 출원은 MongoDB만 Version 5로 재적재하면 된다.

## 15.3 오래된 Version 덮어쓰기 방지

병렬 처리 및 재시도 과정에서 다음 문제가 발생할 수 있다.

```text
Version 5 적재 성공
        │
        ▼
이전에 실패했던 Version 4 재시도
        │
        ▼
최신 데이터가 과거 데이터로 덮어써짐
```

이를 방지하기 위해 DB별 현재 적재 Version을 확인하고, 이전 Version의 적재를 제한한다.

Version 정보는 기존 30개 특허 필드에 추가하지 않고 별도의 관리 Table 또는 Collection에서 관리한다.

각 DB의 데이터 변경과 해당 DB의 Version 기록은 가능한 한 동일한 원자적 작업으로 처리하도록 설계한다.

---

# PART 16. Linux Server 운영 설계

## 16.1 Directory 구조

```text
/opt/patentdb/
│
├── .env
├── .env.example
├── config/
│   ├── settings.yaml
│   ├── api_config.yaml
│   ├── country_config.yaml
│   ├── field_mapping.yaml
│   └── logging.yaml
│
├── src/
│   ├── api/
│   ├── discovery/
│   ├── acquisition/
│   ├── parsers/
│   ├── normalization/
│   ├── validation/
│   ├── storage/
│   ├── database/
│   ├── scheduler/
│   └── monitoring/
│
├── schemas/
├── tests/
├── docs/
└── scripts/

/data/patentdb/
│
├── raw/
├── canonical/
├── metadata/
├── images/
├── db/
├── staging/
├── failed/
├── logs/
├── backup/
└── export/
```

프로그램 설치 경로와 대용량 데이터 저장 경로를 분리한다.

## 16.2 환경변수

| Variable | 설명 |
|---|---|
| USPTO_ODP_API_KEY | USPTO API Key |
| KIPRIS_PLUS_API_KEY | KIPRIS Plus API Key |
| MONGODB_URI | MongoDB 접속정보 |
| MONGODB_DATABASE | MongoDB DB 명칭 |
| PATENTDB_DATA_ROOT | 전체 데이터 저장 경로 |
| SQLITE_DB_PATH | SQLite3 파일 |
| DUCKDB_DB_PATH | DuckDB 파일 |
| CONTROL_DB_PATH | 운영 DB 파일 |

API Key와 DB 인증정보는 `.env`로 관리하고, 일반 운영 설정은 YAML Configuration으로 분리하는 것을 제안한다.

## 16.3 Configuration 주요 항목

| Group | Parameter | 초기 설정 제안 |
|---|---|---|
| collection | start_date | 2020-01-01 |
| collection | date_type | publication |
| collection | patent_only | true |
| collection | countries | US, KR |
| kipris | requests_per_second | 40 |
| kipris | max_requests_per_second | 49 |
| kipris | max_retries | 5 |
| kipris | timeout_seconds | 60 |
| uspto | requests_per_second | API 검증 후 결정 |
| processing | xml_enabled | true |
| processing | pdf_text_enabled | false |
| processing | ocr_enabled | false |
| image | mode | ASK |
| image | preserve_original | true |
| image | output_format | PNG |
| storage | canonical_format | JSONL |
| storage | compression | ZSTD |
| storage | batch_max_records | 10000 |
| storage | batch_max_size_mib | 512 |
| database | sqlite_enabled | true |
| database | duckdb_enabled | true |
| database | mongodb_enabled | true |
| update | enabled | 설정 가능 |
| update | interval | 설정 가능 |
| monitoring | enabled | true |

Retry 횟수, Timeout, Batch 크기 등은 확정값이 아니라 Pilot Test를 위한 초기 제안값이다.

## 16.4 Scheduler

Linux 환경에서는 다음 운영 방식을 검토한다.

| 방식 | 특징 |
|---|---|
| Manual CLI | 사용자가 직접 실행 |
| Cron | 정기 Batch 실행 |
| systemd Timer | 서비스 및 실행 상태 관리 |
| Persistent Scheduler | 프로그램 내부에서 작업 일정 관리 |
| Workflow Orchestrator | 복잡한 대규모 Pipeline 관리 |

초기에는 CLI 및 systemd Timer를 기반으로 운영하고, 향후 분산 처리 필요성이 확인되면 별도의 Workflow Orchestrator를 검토하는 것을 제안한다.

---

# PART 17. CLI 상세 명세

## 17.1 최초 수집

```bash
patentdb collect \
    --country KR \
    --start-date 2020-01-01 \
    --end-date 2025-12-31 \
    --image NO \
    --database ALL
```

## 17.2 미국 특허 수집

```bash
patentdb collect \
    --country US \
    --start-date 2020-01-01 \
    --end-date 2025-12-31 \
    --image YES \
    --database ALL
```

## 17.3 이미지 선택 문의

```bash
patentdb collect \
    --country KR \
    --start-date 2024-01-01 \
    --end-date 2024-12-31 \
    --image ASK
```

## 17.4 증분 업데이트

```bash
patentdb update \
    --country ALL \
    --image NO
```

## 17.5 실패 작업 재처리

```bash
patentdb retry \
    --country KR \
    --stage FULLTEXT
```

## 17.6 이미지 후속 수집

```bash
patentdb image \
    --country KR \
    --start-date 2024-01-01 \
    --end-date 2024-12-31
```

## 17.7 Canonical 기반 DB 재구축

```bash
patentdb rebuild \
    --database DUCKDB \
    --country ALL
```

## 17.8 데이터 검증

```bash
patentdb validate \
    --country ALL \
    --database ALL
```

위 명령은 구현 예정인 CLI 인터페이스 명세이며, 현재 실행 가능한 프로그램이나 Python 코드가 아니다.

---

# PART 18. Test Case 및 인수 기준

## 18.1 신규 핵심 Test Case

| Test ID | 테스트 항목 | 기대 결과 |
|---|---|---|
| TC-023 | 공개일 기준 검색 | 2020년 이후 대상만 선정 |
| TC-024 | 실용신안 필터링 | 실용신안 제외 |
| TC-025 | KIPRIS Rate Limiter | 설정된 호출량 초과 방지 |
| TC-026 | 복수 Worker API 호출 | 전체 요청 합산 |
| TC-027 | Retry 호출량 관리 | Retry도 Rate Limit 적용 |
| TC-028 | 순간 Burst | 허용 범위 초과 방지 |
| TC-029 | 이용제한 감지 | 전체 KIPRIS 요청 중단 |
| TC-030 | Circuit Breaker 복구 | 정상 확인 후 요청 재개 |
| TC-031 | 등록 XML 수집 실패 | 공개문헌 임시 저장 |
| TC-032 | 등록 XML 재수집 성공 | 등록문헌으로 교체 |
| TC-033 | PDF만 제공 | 전문 Parsing 보류 |
| TC-034 | XML 미확보 | 서지정보 및 청구항 적재 |
| TC-035 | 정정공보 처리 | 원본 및 변경 이력 보존 |
| TC-036 | 대표항이 독립항 | API 지정 대표항 선택 |
| TC-037 | 대표항이 종속항 | 첫 번째 독립항 선택 |
| TC-038 | 대표항 미제공 | 첫 번째 독립항 선택 |
| TC-039 | 생성 문단번호 | G Prefix 적용 |
| TC-040 | 이미지 NO | 이미지 후속 절차 생략 |
| TC-041 | 이미지 YES | 원본 및 PNG 저장 |
| TC-042 | 대표도면 미제공 | 첫 번째 도면 사용 |
| TC-043 | Canonical 압축 저장 | JSONL 정상 복원 |
| TC-044 | 단일 DB 파일 | 국가별 Table 정상 구성 |
| TC-045 | 과거 Version 재시도 | 최신 Version 보호 |
| TC-046 | Linux 비정상 종료 | Checkpoint 기반 복구 |
| TC-047 | 저장 공간 부족 | 안전한 작업 중단 |
| TC-048 | XML 보안 검증 | 위험한 외부 Entity 처리 방지 |

## 18.2 핵심 인수 기준

| 항목 | 목표 |
|---|---|
| applicationNumber 중복 | 국가별 0건 |
| 실용신안 혼입 | 검증된 정상 데이터 기준 0건 |
| KIPRIS Rate Limit 위반 | 프로젝트 제어 범위 내 0건 |
| 원본 문단번호 보존 | 100% |
| 생성 문단번호 충돌 | 0건 |
| 등록·공개 본문 혼합 | 0건 |
| Canonical Schema 오류 | 정상 적재 데이터 기준 0건 |
| 세 DB 논리적 일치 | 동일 Version 적재 완료 문헌 기준 100% |
| 이미지 경로 오류 | 이미지 처리 완료 문헌 기준 0건 |
| 최신 Version 덮어쓰기 오류 | 0건 |
| 원본 추적 가능률 | 100% |
| API Key 노출 | 0건 |

---

# PART 19. 프로젝트 Risk Register 업데이트

| Risk ID | 위험 요소 | 영향도 | 현재 대응 |
|---|---|---|---|
| R-001 | KIPRIS 전문 XML 실제 다운로드 범위 | 매우 높음 | 전문파일정보 API 검증 |
| R-002 | USPTO 전문 XML 확보 범위 | 매우 높음 | API Capability Test |
| R-003 | KIPRIS 초당 50건 제한 | 매우 높음 | Global Rate Limiter |
| R-004 | 일일·월간 API 제한 | 높음 | 이용 조건 확인 |
| R-005 | 수 TB 단일 SQLite3 파일 | 높음 | 성능 및 복구 테스트 |
| R-006 | 수 TB 단일 DuckDB 파일 | 높음 | Batch 적재 및 메모리 검증 |
| R-007 | PDF 전문만 제공 | 중간 | Deferred Processing |
| R-008 | 공개공보 없는 등록특허 누락 | 높음 | 예외 수집 정책 협의 |
| R-009 | 정정공보 자동 반영 실패 | 높음 | CORRECTION_PENDING |
| R-010 | 등록문헌 확보 실패 | 중간 | PUBLICATION_FALLBACK |
| R-011 | 이미지 파일 수 과다 | 높음 | Partition 및 저장 구조 검증 |
| R-012 | 동일 ID의 외부 API 사용 | 높음 | 전용 ID 또는 통합 호출 관리 |
| R-013 | XML Schema 다양성 | 높음 | 국가별·버전별 Parser |
| R-014 | MongoDB 16 MiB 제한 | 중간 | 적재 전 크기 검증 |
| R-015 | HTTP API 인증정보 노출 | 높음 | HTTPS 지원 여부 확인 |
| R-016 | 2020년 이후 대상 건수 부족 가능성 | 중간 | 국가별 실제 수집 대상 건수 측정 |

1,000만 건은 시스템이 지원해야 하는 목표 규모이며, 현재 확정된 국가와 2020년 이후 공개일 조건에서 실제로 1,000만 건 이상의 고유 출원이 존재하는지는 Discovery 단계에서 확인해야 한다.

---

# PART 20. Interview Round 3 — 최종 상세 설계 및 운영 정책

Round 3에서는 남아 있는 데이터 계약과 운영 정책을 확정하고자 한다.

## Q36. KIPRIS Plus 기본 Rate Limit

| 선택 | 기본 호출 제한 |
|---|---:|
| A | 20 requests/sec |
| B | 30 requests/sec |
| C | 40 requests/sec |
| D | 45 requests/sec |
| E | Configuration으로 설정 |

**권장: E, 기본값 40**

최대 허용 설정값은 49 이하로 제한한다.

## Q37. KIPRIS Plus 일일 호출 제한

현재 이용 중인 서비스에 초당 제한 외에도 별도의 일일 또는 월간 호출 제한이 있는가?

| 선택 | 조건 |
|---|---|
| A | 일일 제한 없음 |
| B | 일일 제한 있음 |
| C | 월간 제한 있음 |
| D | 서비스 상품별 제한 상이 |
| E | 확인 필요 |

## Q38. KIPRIS Plus ID 사용 범위

| 선택 | 사용 방식 |
|---|---|
| A | PatentDB 전용 ID |
| B | 다른 프로그램과 동일 ID 공유 |
| C | 복수 서버에서 동일 ID 사용 |
| D | 아직 결정되지 않음 |

Rate Limiter의 적용 범위를 결정하기 위한 질문이다.

## Q39. 공개공보가 없는 등록특허 처리 ★

| 선택 | 처리 방식 |
|---|---|
| A | 수집 대상에서 제외 |
| B | 공개일이 없으면 등록일을 대체 기준으로 사용 |
| C | 등록일 검색을 보조적으로 수행하여 별도 추가 |

**권장: C**

## Q40. 전문 XML 미확보 시 PDF 원본 저장

PDF 본문 Parsing은 하지 않는 것으로 확정되었다. 다만 PDF 원본을 확보하는 범위는 추가로 결정해야 한다.

| 선택 | 저장 정책 |
|---|---|
| A | XML 확보 여부와 관계없이 PDF도 저장 |
| B | XML이 없는 경우에만 PDF 저장 |
| C | PDF를 저장하지 않음 |
| D | Argument 또는 Configuration으로 선택 |

**권장: D, 기본값 B**

1,000만 건 규모에서는 PDF까지 항상 저장하면 상당한 저장 공간과 다운로드 시간이 추가될 수 있다.

## Q41. Specification JSON 타입 통일

문단번호가 없는 초록에도 생성 번호를 적용할지 확인하고 싶다.

| 선택 | 저장 방식 |
|---|---|
| A | 초록은 String, 나머지는 JSON Object |
| B | 모든 Specification 필드를 JSON Object로 통일 |
| C | 원본 문단 구조에 따라 String 또는 Object 사용 |

**권장: B**

예시:

```json
{
  "abstract": {
    "abstract-G0001": "Abstract text..."
  }
}
```

## Q42. 복수 값 데이터 타입

`applicantName`, `applicantCountry`, `assigneeName`, `cpcMain`, `cpcFurther`, `cpcSearched`, `drawingPath` 등의 복수 값 처리 방식이다.

| 선택 | 저장 방식 |
|---|---|
| A | 구분자로 연결한 String |
| B | JSON Array |
| C | JSON Array 및 별도 관계정보 |

**권장: B**

출원인과 국가 간 대응관계는 별도 확장 Metadata로 관리한다.

## Q43. 출원번호 표준 형식

| 선택 | 예시 |
|---|---|
| A | API 원본 값 그대로 |
| B | 국가 코드 포함, 구분기호 제거 |
| C | 국가 코드 제외, 구분기호 제거 |
| D | 국가별 표준화 규칙 적용 |

**권장: B와 D의 결합**

```text
US18123456
KR1020240012345
```

API 호출 시 필요한 원본 번호 형식은 별도 보존한다.

## Q44. Family Information 구조

| 선택 | 저장 방식 |
|---|---|
| A | Family 출원번호 목록 |
| B | Family 문헌번호 목록 |
| C | 국가, 출원번호, 문헌번호, 관계 유형을 포함한 JSON |
| D | API 원본 Family 응답 그대로 |

**권장: C**

## Q45. 특허 상태 관리

| 선택 | 저장 방식 |
|---|---|
| A | API 원본 상태값 |
| B | 통합 표준 상태값 |
| C | 표준 상태값은 currentStatus에, 원본 상태는 Metadata에 저장 |

**권장: C**

## Q46. 확장 Metadata 저장 위치

| 선택 | 저장 방식 |
|---|---|
| A | 별도 압축 JSONL |
| B | 별도 SQLite3 DB |
| C | 별도 MongoDB Collection |
| D | 압축 JSONL 원본 및 조회용 Metadata DB |

**권장: D**

운영 상태를 관리하는 Control Database와 대규모 특허 확장 Metadata 저장소는 필요에 따라 분리할 수 있다.

## Q47. Graph DB용 추가 데이터 수집 범위

| 선택 | 수집 범위 |
|---|---|
| A | 기존 30개 필드만 수집 |
| B | 우선권 및 인용정보 추가 |
| C | 우선권, 인용정보, 발명자, IPC 추가 |
| D | API에서 확보 가능한 확장정보 전체 |
| E | Configuration에서 확장정보 수집 항목 선택 |

**권장: E**

API 호출량과 저장 비용을 고려하여 선택적으로 수집할 수 있도록 하는 것이 좋다.

## Q48. drawingPath 저장 대상

| 선택 | 저장 방식 |
|---|---|
| A | 원본 이미지 경로 |
| B | PNG 이미지 경로 |
| C | 원본과 PNG 경로를 포함한 JSON Object |

**권장: B**

원본 경로는 별도 Image Manifest에 보존한다.

## Q49. Thumbnail 크기 정책

| 선택 | 저장 방식 |
|---|---|
| A | 대표도면 원본 해상도 유지 |
| B | 최대 512px |
| C | 최대 1024px |
| D | 최대 2048px |
| E | Configuration으로 설정 |

**권장: E, 기본값 1024px**

전체 도면 PNG는 Thumbnail과 달리 원본 해상도를 최대한 유지한다.

## Q50. 초기 구축 완료 목표 기간

| 선택 | 목표 |
|---|---|
| A | 1개월 이내 |
| B | 3개월 이내 |
| C | 6개월 이내 |
| D | 1년 이내 |
| E | API 및 서버 성능 측정 후 결정 |

**권장: E**

## Q51. Linux Server Hardware 사양 ★

가능한 범위에서 다음 정보를 확인하고 싶다.

| 항목 | 확인 필요 |
|---|---|
| CPU | Core / Thread 수 |
| RAM | GB |
| SSD | 용량 및 종류 |
| HDD | 용량 |
| Network | 외부 API 다운로드 환경 |
| MongoDB | 동일 서버 또는 별도 서버 |
| Storage | Local Disk / NAS / SAN / Object Storage |
| Server 수 | 단일 또는 복수 |

아직 서버가 확정되지 않았다면 예상 구축 규모에 맞춰 권장 Hardware 사양을 별도로 설계할 수 있다.

## Q52. MongoDB 운영 방식

| 선택 | 운영 환경 |
|---|---|
| A | Linux Server에 단일 MongoDB 설치 |
| B | 별도 MongoDB Server |
| C | Replica Set |
| D | Sharded Cluster |
| E | 초기 단일 서버, 향후 확장 |

**권장: E**

## Q53. 초기 구축과 증분 업데이트 동시 수행

| 선택 | 운영 방식 |
|---|---|
| A | 초기 구축 완료 후 증분 업데이트 |
| B | 초기 구축 중에도 증분 업데이트 수행 |
| C | Configuration으로 선택 |

**권장: C**

## Q54. MongoDB Document 크기 제한 초과

16 MiB를 초과하는 특허문헌에 대한 예외처리 정책이다.

| 선택 | 처리 방식 |
|---|---|
| A | MongoDB 적재 실패 처리 |
| B | 초과 본문을 외부 파일에 저장하고 참조 |
| C | 별도 Overflow Collection에 분할 저장 |
| D | Configuration으로 선택 |

**권장: C**

단, 기존 Document 구조와 하나의 출원당 하나의 기본 Document라는 원칙을 유지하면서 예외 데이터만 별도 관리한다.

## Q55. API 명세서 및 응답 샘플 확보

실제 API Field Mapping을 확정하기 위해 다음 자료가 필요하다.

| 자료 | 필요성 |
|---|---|
| KIPRIS Plus 공개일자 검색 API 응답 | 필수 |
| KIPRIS Plus 서지상세정보 응답 | 필수 |
| KIPRIS Plus 전문파일정보 API 응답 | 필수 |
| KIPRIS Plus 실제 명세서 전문 XML | 필수 |
| KIPRIS Plus 청구항 API 응답 | 높음 |
| KIPRIS Plus CPC 응답 | 높음 |
| KIPRIS Plus Family 응답 | 높음 |
| USPTO ODP 검색 API 응답 | 필수 |
| USPTO ODP Application Metadata 응답 | 필수 |
| USPTO ODP 실제 명세서 전문 XML | 필수 |

API Key는 제거한 상태의 샘플을 제공하면 된다.

---

# PART 21. Round 3 답변 양식

```text
Q36. KIPRIS Plus 기본 Rate Limit:
Q37. 일일/월간 API 호출 제한:
Q38. KIPRIS Plus ID 사용 범위:
Q39. 공개공보 없는 등록특허 처리:
Q40. PDF 원본 저장 정책:
Q41. Specification JSON 타입:
Q42. 복수 값 데이터 타입:
Q43. 출원번호 표준 형식:
Q44. Family Information 구조:
Q45. 특허 상태 관리:
Q46. 확장 Metadata 저장 위치:
Q47. Graph DB용 추가 데이터 수집:
Q48. drawingPath 저장 대상:
Q49. Thumbnail 크기:
Q50. 초기 구축 목표 기간:
Q51. Linux Server Hardware:
Q52. MongoDB 운영 방식:
Q53. 초기 구축 및 증분 업데이트 동시 수행:
Q54. MongoDB 크기 제한 초과 처리:
Q55. API 명세서 및 응답 샘플:

추가 요구사항:
```

---

# PART 22. 향후 PRD 작성 Roadmap

| Version | 주요 산출물 | 상태 |
|---|---|---|
| v0.1 | 초기 요구사항 및 Architecture | 완료 |
| v0.2 | 대규모 데이터 Architecture | 완료 |
| v0.3 | 수집 정책, Rate Limit, Parsing, DB Schema | 현재 |
| v0.4 | 실제 API Endpoint 및 Parameter 명세 | 예정 |
| v0.5 | API 응답 Field Mapping 및 XML Tag Mapping | 예정 |
| v0.6 | 최종 Data Contract 및 DB Schema | 예정 |
| v0.7 | CLI, Configuration, Directory 상세 명세 | 예정 |
| v0.8 | Batch, Scheduler, Recovery 상세 명세 | 예정 |
| v0.9 | 통합 Test Plan 및 인수 기준 | 예정 |
| v1.0 | 최종 개발용 통합 PRD | 예정 |

## 현재 설계 확정도

| 영역 | 설계 상태 |
|---|---|
| 프로젝트 목적 및 범위 | 확정 |
| 데이터 수집 대상 | 대부분 확정 |
| Primary Key 및 저장 단위 | 확정 |
| 공개·등록문헌 선택 | 확정 |
| 이미지 처리 정책 | 대부분 확정 |
| 원본 및 Canonical 저장 | 대부분 확정 |
| DB별 기본 Schema | 확정 |
| API Rate Limit Architecture | 설계 완료, 설정값 협의 필요 |
| 실제 API Field Mapping | 검증 필요 |
| 실제 XML Tag Mapping | 검증 필요 |
| 서버 및 운영 환경 | 일부 확정 |
| 증분 업데이트 상세 정책 | 협의 필요 |
| 성능 목표 | 실측 필요 |

---

## 현재 단계에서의 핵심 권고사항

이번 PRD v0.3에서 특히 중요한 사항은 다음과 같다.

| 우선순위 | 설계 항목 | 이유 |
|---:|---|---|
| 1 | Global API Rate Limiter | 동일 ID의 초당 50건 제한 준수 |
| 2 | 실제 전문 XML 확보 검증 | 특허 본문 DB 구축의 핵심 |
| 3 | API 호출 최소화 | 1,000만 건 구축 기간 단축 |
| 4 | Canonical Version 관리 | 공개→등록→정정 데이터 일관성 |
| 5 | Deferred Processing | XML 미확보 문헌의 부분 적재 및 후속 처리 |
| 6 | 단일 DB 파일 성능 검증 | 대용량 SQLite3 및 DuckDB 운영 안정성 |
| 7 | 원본 및 PNG 이미지 분리 | Multimodal RAG 활용 및 원본 보존 |

**현재 가장 중요한 미검증 사항은 제공해 주신 KIPRIS Plus 전문파일정보 API의 실제 응답 구조이다.**

사용자께서 XML과 PDF 모두 이용 가능하다고 답변하셨으므로 이를 프로젝트 요구사항에 반영하였지만, 제공된 Endpoint가 실제로 어떤 XML 전문 다운로드 정보를 반환하는지, 등록·공개·정정문헌을 어떻게 구분하는지는 아직 확인하지 않았다. USPTO ODP 역시 실제 Endpoint와 응답 필드 검증이 남아 있다.

또한 초당 40건의 기본 호출량, Zstandard 압축, Batch 최대 10,000건, Control Database, Append-only Canonical Version 관리, Specification 전체 JSON Object 통일, PNG 중심 drawingPath 및 systemd Timer 운영 방식은 제가 추가로 제안한 설계이며 아직 최종 확정값은 아니다.

Round 3 인터뷰 이후에는 전체 Architecture를 반복해서 작성하기보다는, **실제 API Endpoint → 요청 Parameter → 응답 XML/JSON Path → 표준 30개 Field → 각 DB Column**으로 이어지는 상세 Field Mapping 명세를 중심으로 PRD를 발전시키는 것이 적절하다.



# ==========================================================================================

# Patent Document Database Project
## PRD v0.4 — API Interface, Field Mapping 및 데이터 처리 상세 명세

이번 Round 3 인터뷰를 통해 프로젝트의 주요 요구사항이 대부분 확정되었습니다. 특히 제공해 주신 KIPRIS Plus와 USPTO ODP의 실제 API 요청 및 응답 샘플을 바탕으로, 이전까지 개념적으로 정의했던 API Adapter와 Field Mapping을 구체적인 개발 명세 수준으로 발전시킬 수 있게 되었습니다.

이번 PRD에서는 기존 Architecture를 반복하기보다 다음 영역을 중점적으로 상세화하겠습니다.

- 실제 API Endpoint, Request Parameter, Response Path 정의
- 30개 표준 필드에 대한 API별 Field Mapping
- 공개·등록 XML 전문 식별 및 선택 정책
- 1개월 구축 목표와 현재 WSL2 Hardware 환경의 적합성
- SQLite3 및 DuckDB의 설정 기반 파일 분할
- Canonical Data Contract 및 데이터 일관성
- MongoDB 대용량 Document 예외처리
- 실제 구현 전 최종 확인이 필요한 요구사항

아직 Python 코드는 구현하지 않으며, JSON 및 CLI 예시는 데이터 계약과 실행 인터페이스를 설명하기 위한 명세로만 사용합니다.

---

# PART 1. 요구사항 변경 및 확정

## 1.1 Round 3 인터뷰 결과

| ID | 구분 | 확정 요구사항 |
|---|---|---|
| Q36 | KIPRIS Rate Limit | Configuration 기반, 기본값 40 requests/sec |
| Q37 | 일일·월간 호출 제한 | 없음 |
| Q38 | KIPRIS ID 사용 범위 | 미확정 |
| Q39 | 공개공보 없는 등록특허 | 등록일 보조 검색으로 추가 수집 |
| Q40 | PDF 원본 | 저장하지 않음 |
| Q41 | Specification 타입 | abstract는 String, 나머지는 JSON Object |
| Q42 | 복수 값 | JSON Array |
| Q43 | 출원번호 | 국가 코드 포함 및 국가별 정규화 |
| Q44 | Family 정보 | 국가·출원번호·문헌번호·관계 유형 포함 JSON |
| Q45 | 특허 상태 | 표준 상태는 currentStatus, 원본 상태는 Metadata |
| Q46 | 확장 Metadata | 압축 JSONL 및 조회용 Metadata DB |
| Q47 | Graph DB 확장정보 | Configuration에서 선택 |
| Q48 | drawingPath | PNG 이미지 경로 |
| Q49 | Thumbnail | 설정 가능, 기본 최대 1024px |
| Q50 | 초기 구축 목표 | 1개월 이내 |
| Q51 | 운영 환경 | WSL2 Ubuntu |
| Q52 | MongoDB | 초기 단일 서버, 향후 확장 |
| Q53 | 초기 구축·증분 업데이트 | 동시 수행 여부 설정 가능 |
| Q54 | MongoDB 크기 초과 | 별도 Overflow Collection |
| Q55 | API 명세 | 제공된 요청 및 응답 샘플 반영 |
| Q29 변경 | SQLite3·DuckDB 파일 분할 | Configuration을 통해 선택 가능 |

## 1.2 PRD v0.3 대비 변경사항

| 항목 | v0.3 | v0.4 |
|---|---|---|
| PDF 원본 | 저장 범위 미확정 | 저장하지 않음 |
| abstract | TEXT_MAP 제안 | STRING 확정 |
| 출원번호 | 국가별 정규화 제안 | 국가 코드 포함 확정 |
| DB 파일 | 단일 파일 | 설정 기반 분할 |
| 공개공보 없는 특허 | 협의 필요 | 등록일 보조 검색 |
| KIPRIS Rate Limit | 40 제안 | 40 기본값 확정 |
| 일일 호출 제한 | 미확정 | 없음으로 사용자 확인 |
| 구축 목표 기간 | 미확정 | 1개월 |
| 운영 환경 | Linux Server | WSL2 Ubuntu |
| API Field Mapping | 서비스 수준 | 실제 Response Path 수준 |
| MongoDB Overflow | 협의 필요 | 별도 Collection |

---

# PART 2. 제공된 API 샘플 분석 결과

제공해 주신 API 샘플을 분석한 결과, 실제 구현에서 반드시 고려해야 할 몇 가지 중요한 사항이 확인되었습니다.

## 2.1 주요 발견사항

| ID | 발견사항 | 설계 영향 |
|---|---|---|
| FIND-001 | KIPRIS 공개일 검색 결과에 실용신안 포함 | 특허 유형 필터링 필수 |
| FIND-002 | KIPRIS API별 인증 Parameter 상이 | Endpoint별 인증 방식 관리 |
| FIND-003 | KIPRIS 전문파일정보에서 동일 docName 반복 | 파일명만으로 공개·등록 구분 불가 |
| FIND-004 | KIPRIS openDate와 publicationDate 의미 상이 | 날짜 필드의 의미 기반 매핑 필요 |
| FIND-005 | KIPRIS claimCount와 claimInfo 개수 상이 가능 | 삭제 청구항 처리 필요 |
| FIND-006 | USPTO 공개일 검색 요청 필드 오탈자 가능성 | 실제 검색 필드 검증 필요 |
| FIND-007 | USPTO 공개·등록 XML 다운로드 URI 존재 | XML 직접 다운로드 Pipeline 구성 가능 |
| FIND-008 | USPTO 검색 결과에 상세정보 다수 포함 | 상세 API 중복 호출 최소화 가능 |
| FIND-009 | USPTO CPC 목록에 Main/Further 구분 없음 | XML 기반 분류 확인 필요 |
| FIND-010 | USPTO Continuity 정보에 다단계 관계 포함 | Family와 Continuity 구분 필요 |
| FIND-011 | USPTO Assignment에 복수 양도 이력 포함 가능 | 현재 권리자와 양수인 구분 필요 |
| FIND-012 | 검색 조건과 USPTO 샘플 결과의 공개일 불일치 | 검색 결과 날짜 재검증 필요 |

이러한 사항은 단순한 필드명 매핑만으로는 정확한 특허 DB를 구축하기 어렵다는 것을 보여준다.

따라서 API별 원본 데이터의 의미를 해석하는 **Semantic Normalization Layer**를 필수 구성요소로 정의한다.

---

# PART 3. API Endpoint Registry 상세 명세

## 3.1 API Registry 설계 원칙

모든 API Endpoint는 중앙 Configuration에서 관리한다.

Endpoint마다 다음 속성을 정의한다.

| 속성 | 설명 |
|---|---|
| serviceId | 프로젝트 내부 서비스 식별자 |
| provider | USPTO_ODP / KIPRIS_PLUS |
| country | 적용 국가 |
| endpoint | API URL |
| httpMethod | GET / POST |
| authenticationType | QUERY / HEADER |
| authenticationName | 인증 Parameter 또는 Header 이름 |
| responseFormat | XML / JSON / BINARY |
| paginationType | OFFSET / START_NUMBER / NONE |
| rateLimitGroup | 호출량 공유 그룹 |
| timeout | 응답 대기시간 |
| retryPolicy | 재시도 정책 |
| enabled | 서비스 사용 여부 |

## 3.2 KIPRIS Plus Endpoint Registry

| Service ID | Endpoint 마지막 경로 | Method | 인증 | 응답 |
|---|---|---|---|---|
| KIPRIS_KR_OPEN_DATE | openDateSearchInfo | GET | accessKey | XML |
| KIPRIS_KR_BIBLIO_DETAIL | getBibliographyDetailInfoSearch | GET | ServiceKey | XML |
| KIPRIS_KR_FULLTEXT_INFO | patentFullTextFileInfo | GET | accessKey | XML |
| KIPRIS_KR_FILE_DOWNLOAD | fileToss.jsp | GET | arg 기반 URL | Binary/XML |
| KIPRIS_KR_GRANT_DATE | 확인 필요 | GET | 확인 필요 | XML |
| KIPRIS_KR_CPC | 확인 필요 | 확인 필요 | 확인 필요 | XML |
| KIPRIS_KR_FAMILY | 확인 필요 | 확인 필요 | 확인 필요 | XML |
| KIPRIS_KR_CHANGE | 확인 필요 | 확인 필요 | 확인 필요 | XML |
| KIPRIS_KR_CORRECTION | 확인 필요 | 확인 필요 | 확인 필요 | XML |

현재 제공된 세 개의 조회 API는 구체적인 Endpoint 및 응답 구조를 확인한 상태이며, 나머지는 실제 공식 명세 확인 후 등록한다.

## 3.3 USPTO ODP Endpoint Registry

| Service ID | Endpoint | Method | 인증 | 응답 |
|---|---|---|---|---|
| USPTO_APPLICATION_SEARCH | `/api/v1/patent/applications/search` | POST | x-api-key | JSON |
| USPTO_GRANT_XML | grantDocumentMetaData.fileLocationURI | GET | 확인 필요 | XML |
| USPTO_PUBLICATION_XML | pgpubDocumentMetaData.fileLocationURI | GET | 확인 필요 | XML |
| USPTO_GRANT_SEARCH | 검색 API 재사용 검토 | POST | x-api-key | JSON |
| USPTO_INCREMENTAL_SEARCH | 검색 API 재사용 검토 | POST | x-api-key | JSON |
| USPTO_IMAGE_DOWNLOAD | 확인 필요 | 확인 필요 | 확인 필요 | Binary |
| USPTO_CORRECTION | 확인 필요 | 확인 필요 | 확인 필요 | 확인 필요 |

## 3.4 API 인증 정책

동일한 KIPRIS Plus API Key를 사용하더라도 Endpoint별 인증 Parameter 이름이 다르다.

| API | 인증 Parameter |
|---|---|
| KIPRIS 공개일 검색 | `accessKey` |
| KIPRIS 전문파일정보 | `accessKey` |
| KIPRIS 서지상세정보 | `ServiceKey` |
| USPTO ODP | HTTP Header `x-api-key` |

따라서 인증정보는 공통 환경변수에서 읽되, 실제 요청에 적용하는 방식은 Endpoint Registry에서 결정한다.

### 환경변수

| 환경변수 | 설명 |
|---|---|
| KIPRIS_PLUS_API_KEY | KIPRIS Plus 인증 Key |
| USPTO_ODP_API_KEY | USPTO ODP 인증 Key |
| MONGODB_URI | MongoDB 접속정보 |
| PATENTDB_DATA_ROOT | 데이터 저장소 위치 |
| SQLITE_DB_PATH | SQLite3 저장 경로 |
| DUCKDB_DB_PATH | DuckDB 저장 경로 |
| CONTROL_DB_PATH | 운영 관리 DB 경로 |

API Key, 인증 Parameter 및 임시 다운로드 URL의 `arg` 값은 일반 Log에 기록하지 않는다.

---

# PART 4. KIPRIS Plus Discovery API 상세 PRD

## 4.1 공개일자 검색 API

### Endpoint

```text
http://plus.kipris.or.kr/openapi/rest/
patUtiModInfoSearchSevice/openDateSearchInfo
```

### Request Parameter

| Parameter | 필수 | 설명 | 예시 |
|---|---|---|---|
| openDate | Y | 검색 대상 공개일 | 20210712 |
| docsStart | Y | 검색 시작 위치 | 1 |
| accessKey | Y | API 인증 Key | 환경변수 사용 |

### Response 구조

```text
response
├── header
│   ├── resultCode
│   └── resultMsg
└── body
    └── items
        ├── PatentUtilityInfo [0..N]
        ├── TotalSearchCount
        └── SearchStartNumber
```

## 4.2 Discovery API Field Mapping

| Response XML Path | 내부 Field | 처리 |
|---|---|---|
| PatentUtilityInfo/ApplicationNumber | applicationNumber | 국가별 정규화 |
| PatentUtilityInfo/ApplicationDate | applicationDate | 날짜 변환 |
| PatentUtilityInfo/Applicant | applicantName | 임시 서지정보 |
| PatentUtilityInfo/Abstract | abstract | 임시 초록 |
| PatentUtilityInfo/InventionName | inventionTitle | 임시 발명 명칭 |
| PatentUtilityInfo/OpeningNumber | publicationNumber | 공개번호 정규화 |
| PatentUtilityInfo/OpeningDate | publicationDate | 공개일 변환 |
| PatentUtilityInfo/PublicNumber | 공고번호 후보 | 확장 Metadata |
| PatentUtilityInfo/PublicDate | 공고일 후보 | 확장 Metadata |
| PatentUtilityInfo/RegistrationNumber | patentNumber | 등록번호 정규화 |
| PatentUtilityInfo/RegistrationDate | grantDate | 날짜 변환 |
| PatentUtilityInfo/RegistrationStatus | currentStatus | 상태 매핑 |
| PatentUtilityInfo/DrawingPath | sourceDrawingURI | 다운로드 후보 |
| PatentUtilityInfo/ThumbnailPath | sourceThumbnailURI | 다운로드 후보 |
| PatentUtilityInfo/SerialNumber | serialNumber | API 원본값 |
| PatentUtilityInfo/InternationalpatentclassificationNumber | ipcInfo | 구분자 기반 Array |
| TotalSearchCount | totalCount | Pagination 검증 |
| SearchStartNumber | startNumber | Pagination 검증 |

Discovery API에서 얻은 서지정보는 상세정보가 확보되기 전까지의 임시 데이터로 활용한다.

## 4.3 실용신안 제외 정책

제공된 공개일 검색 샘플의 출원번호는 다음과 같다.

```text
2020200004187
```

국내 출원번호 체계상 앞의 `20`은 실용신안에 해당하므로, 해당 샘플은 현재 프로젝트의 수집 대상에서 제외해야 한다.

| 출원번호 유형 Prefix | 분류 | 처리 |
|---|---|---|
| 10 | 특허 | 수집 |
| 20 | 실용신안 | 제외 |
| 기타 | 별도 유형 | 국가별 규칙 검증 |

### 예시

| 원본 출원번호 | 정규화 결과 | 처리 |
|---|---|---|
| 1020140022331 | KR1020140022331 | 수집 |
| 1020050050026 | KR1020050050026 | 수집 |
| 2020200004187 | KR2020200004187 | 제외 |

필터링은 가능한 한 Discovery 단계에서 수행하여 불필요한 상세 API 호출을 방지한다.

## 4.4 Pagination 정책

샘플에서는 다음 정보가 제공된다.

```xml
<TotalSearchCount>460</TotalSearchCount>
<SearchStartNumber>1</SearchStartNumber>
```

이를 이용하여 검색 대상 전체 건수와 현재 페이지의 시작 위치를 확인한다.

다만 제공된 샘플만으로 API의 고정 Page Size를 확정할 수는 없다.

### Pagination 처리 절차

```text
검색일 지정
    ↓
docsStart = 1
    ↓
첫 번째 응답 수집
    ↓
TotalSearchCount 확인
    ↓
실제 반환 Record 수 확인
    ↓
다음 docsStart 계산
    ↓
전체 결과 수집
    ↓
중복·누락 검증
    ↓
특허 유형 필터링
    ↓
Discovery 완료
```

### Pagination 검증 항목

| ID | 요구사항 |
|---|---|
| K-DISC-001 | 첫 번째 요청은 docsStart=1로 시작한다. |
| K-DISC-002 | 실제 반환 Record 수와 검색 시작 위치를 기록한다. |
| K-DISC-003 | 동일 Page가 반복 반환되는지 확인한다. |
| K-DISC-004 | 검색 결과 전체 건수와 수집 건수를 비교한다. |
| K-DISC-005 | 필터링 전 건수와 필터링 후 건수를 구분한다. |
| K-DISC-006 | 동일 출원번호의 중복 여부를 확인한다. |
| K-DISC-007 | 검색 도중 TotalSearchCount가 변경되면 재검증한다. |
| K-DISC-008 | 비정상적으로 빈 Page가 반환되면 검색 완료로 간주하지 않는다. |

## 4.5 SerialNumber 처리 시 주의사항

제공된 샘플에는 다음 값이 존재한다.

```xml
<SerialNumber>1</SerialNumber>
```

현재 샘플만으로는 이 값이 특허문헌에 고유하게 부여된 Serial Number인지, 검색 결과의 순번인지 확인할 수 없다.

따라서 다음과 같이 처리하는 것을 제안한다.

| 항목 | 정책 |
|---|---|
| serialNumber | API 원본값 저장 |
| Primary Key 사용 | 금지 |
| Unique Constraint | 적용하지 않음 |
| 원본 검색일 | Metadata에 기록 |
| 원본 검색 시작 위치 | Metadata에 기록 |
| 반복 검색 시 값 변경 | 허용 여부 추가 확인 |

---

# PART 5. KIPRIS Plus 서지상세정보 API

## 5.1 Endpoint 및 Request

```text
http://plus.kipris.or.kr/kipo-api/kipi/
patUtiModInfoSearchSevice/getBibliographyDetailInfoSearch
```

| Parameter | 설명 |
|---|---|
| applicationNumber | 국가 코드 및 구분기호를 제거한 API 요청용 출원번호 |
| ServiceKey | KIPRIS Plus API Key |

### 번호 변환 예시

| 용도 | 값 |
|---|---|
| Canonical Primary Key | KR1020050050026 |
| API Request Number | 1020050050026 |
| API Response Number | 10-2005-0050026 |

이 세 값은 동일 출원을 가리키지만 서로 다른 형식이므로 구분하여 관리한다.

## 5.2 Response 구조

```text
response
├── header
├── body
│   └── item
│       ├── biblioSummaryInfoArray
│       ├── ipcInfoArray
│       ├── familyInfoArray
│       ├── abstractInfoArray
│       ├── internationalInfoArray
│       ├── claimInfoArray
│       ├── applicantInfoArray
│       ├── inventorInfoArray
│       ├── agentInfoArray
│       ├── priorityInfoArray
│       ├── designatedStateInfoArray
│       ├── priorArtDocumentsInfoArray
│       ├── legalStatusInfoArray
│       ├── imagePathInfo
│       └── rndInfoArray
└── count
```

## 5.3 서지상세정보의 중요성

제공된 응답에는 기본 서지정보뿐 아니라 다음 데이터가 이미 포함되어 있다.

| 정보 | 추가 API 호출 필요성 |
|---|---|
| 기본 서지정보 | 불필요 |
| 출원인 | 불필요 |
| 출원인 국가 | 불필요 |
| 초록 | 불필요 |
| 전체 청구항 | 문헌 일치 확인 후 생략 가능 |
| IPC | 불필요 |
| 발명자 | 불필요 |
| 우선권 | 제공된 경우 불필요 |
| 인용정보 후보 | 제공된 경우 불필요 |
| 행정처리 이력 | 불필요 |
| 대표도면 URL | 제공된 경우 불필요 |
| Family | 제공 범위 확인 필요 |
| CPC | 별도 확보 필요 |
| 전문 XML | 별도 확보 필요 |

따라서 KIPRIS Plus의 기본 수집 단위를 다음과 같이 구성할 수 있다.

```text
공개일 검색
    ↓
출원번호 확보
    ↓
서지상세정보 API
    ↓
전문파일정보 API
    ↓
공개·등록 XML 다운로드
    ↓
필요한 경우에만 추가 API 호출
```

필드마다 별도의 API를 호출하는 방식은 기본 전략에서 제외한다.

---

# PART 6. KIPRIS Plus 30개 필드 상세 Mapping

다음 표에서 `B`는 서지상세정보의 `/response/body/item`을 의미하며, `D`는 Discovery API의 `PatentUtilityInfo`를 의미한다.

## 6.1 Application Group

| Standard Field | Source XML Path | 처리 정책 |
|---|---|---|
| applicationNumber | B/biblioSummaryInfoArray/biblioSummaryInfo/applicationNumber | KR Prefix 및 구분기호 제거 |
| applicationType | 출원번호 유형 및 공식 유형정보 | PATENT |
| applicationDate | B/biblioSummaryInfoArray/biblioSummaryInfo/applicationDate | ISO Date |
| applicantName | B/applicantInfoArray/applicantInfo/name | Array |
| applicantCountry | B/applicantInfoArray/applicantInfo/country | 국가 코드 Array |
| currentStatus | B/biblioSummaryInfoArray/biblioSummaryInfo/registerStatus | 표준 상태 매핑 |
| publicationNumber | B/biblioSummaryInfoArray/biblioSummaryInfo/openNumber | 공개번호 정규화 |
| publicationDate | B/biblioSummaryInfoArray/biblioSummaryInfo/openDate | ISO Date |
| patentNumber | B/biblioSummaryInfoArray/biblioSummaryInfo/registerNumber | 등록번호 정규화 |
| grantDate | B/biblioSummaryInfoArray/biblioSummaryInfo/registerDate | ISO Date |
| ptaDays | 해당 샘플 미제공 | null |
| assigneeName | 등록권자 관련 서비스 필요 | Array 또는 null |
| familyInfo | B/familyInfoArray/familyInfo | 관계정보 구조화 |

## 6.2 Classification Group

| Standard Field | Source | 처리 정책 |
|---|---|---|
| cpcMain | CPC API 또는 전문 XML | 공식 구분이 있는 경우 저장 |
| cpcFurther | CPC API 또는 전문 XML | 공식 구분이 있는 경우 저장 |
| cpcSearched | 심사 검색 분류정보 | 미제공 시 null |

제공된 서지상세정보에는 IPC가 포함되어 있지만 CPC는 포함되어 있지 않다.

IPC를 CPC로 간주하여 저장해서는 안 된다.

## 6.3 Metadata Group

| Standard Field | Source | 처리 정책 |
|---|---|---|
| numberOfClaims | claimCount 또는 선택 문헌 XML | 유효 청구항 수 검증 |
| numberOfFigures | 선택 문헌 XML 또는 도면 Metadata | 도면 수 검증 |
| exemplaryClaim | 선택 문헌의 대표 청구항 정보 | 번호만 저장 |
| inventionTitle | B/biblioSummaryInfoArray/biblioSummaryInfo/inventionTitle | 원문 |

## 6.4 Specification Group

| Standard Field | Source | 처리 정책 |
|---|---|---|
| abstract | B/abstractInfoArray/abstractInfo/astrtCont 또는 XML | String |
| allClaims | B/claimInfoArray/claimInfo/claim 또는 XML | 청구항별 Object |
| rep_ind_Claim | allClaims에서 선정 | 대표 독립항 Object |
| briefSummary | 전문 XML | Section Mapping |
| detailedDescription | 전문 XML | 문단별 Object |
| briefSummaryBackground | 전문 XML | 문단별 Object |
| briefSummarySummary | 전문 XML | 문단별 Object |

## 6.5 Image 및 SerialNumber

| Standard Field | Source | 처리 정책 |
|---|---|---|
| drawingPath | 전체 도면 확보 및 PNG 변환 | 로컬 상대경로 Array |
| thumbnailPath | B/imagePathInfo/path 또는 대표도면 | 로컬 PNG 상대경로 |
| serialNumber | D/SerialNumber | API 원본 String |

---

# PART 7. KIPRIS 날짜 및 번호 Semantic Mapping

## 7.1 날짜 필드 구분

제공된 서지상세정보 샘플은 다음 값을 포함한다.

| 원본 필드 | 원본 값 |
|---|---|
| applicationDate | 2005.06.10 |
| openDate | 2006.12.14 |
| publicationDate | 2012.01.06 |
| registerDate | 2012.01.02 |

여기서 KIPRIS 원본 `publicationDate`와 프로젝트의 표준 `publicationDate`는 이름이 동일하지만 의미가 다를 수 있다.

현재 프로젝트에서는 다음 의미 기반 매핑을 적용한다.

| KIPRIS 원본 필드 | 표준 필드 | 의미 |
|---|---|---|
| applicationDate | applicationDate | 출원일 |
| openDate | publicationDate | 공개일 |
| registerDate | grantDate | 등록일 |
| publicationDate | grantGazetteDate 후보 | 공고일, 확장 Metadata |

이 구분은 실제 API 공식 필드 정의를 확인하여 최종 확정한다.

## 7.2 번호 정규화

| 구분 | 원본 예시 | 정규화 예시 |
|---|---|---|
| 출원번호 | 10-2005-0050026 | KR1020050050026 |
| 공개번호 | 10-2006-0128519 | KR1020060128519 |
| 등록번호 | 10-1104063-0000 | 국가별 등록번호 규칙 적용 |

등록번호 끝의 `0000`이 어떤 의미인지 공식 번호 체계를 확인하기 전에는 임의로 삭제하지 않는다.

또한 공개번호나 등록번호에 Kind Code가 제공되지 않는 경우 이를 추측하여 붙이지 않는다.

---

# PART 8. 삭제 청구항 처리 상세 설계

제공해 주신 KIPRIS 서지상세정보 샘플은 청구항 처리 정책을 구체화하는 데 매우 유용하다.

## 8.1 실제 샘플 구조

| 청구항 번호 | 내용 | 분류 |
|---:|---|---|
| 1 | 휴대용 단말기 | 독립항 |
| 2 | 제1항에 있어서 | 종속항 |
| 3 | 삭제 | 삭제항 |
| 4 | 제1항에 있어서 | 종속항 |
| 5 | 음향분석방법 | 독립항 |
| 6 | 삭제 | 삭제항 |

원본 서지정보는 다음과 같다.

```xml
<claimCount>4</claimCount>
```

하지만 `claimInfo`는 총 6개이다.

이는 샘플에서 삭제 청구항 2개를 제외한 유효 청구항이 4개이기 때문으로 해석할 수 있다.

## 8.2 권장 저장 정책

**[설계 제안]** 삭제 청구항도 원본 청구항 번호 체계를 보존하기 위해 `allClaims`에 포함한다.

```json
{
  "allClaims": {
    "allClaims-0001": "음향기기에서 출력되는 오디오신호를 입력받는...",
    "allClaims-0002": "제1 항에 있어서...",
    "allClaims-0003": "삭제",
    "allClaims-0004": "제1 항에 있어서...",
    "allClaims-0005": "음향기기의 출력 오디오신호를 분석하는...",
    "allClaims-0006": "삭제"
  }
}
```

## 8.3 numberOfClaims 계산

| 구분 | 값 |
|---|---:|
| 원본 claimCount | 4 |
| 전체 청구항 Entry | 6 |
| 삭제 청구항 | 2 |
| 유효 청구항 | 4 |
| 독립항 | 2 |
| 종속항 | 2 |
| 최대 청구항 번호 | 6 |

표준 `numberOfClaims`에는 유효 청구항 수인 `4`를 저장하는 것을 권장한다.

나머지 정보는 확장 Metadata로 관리한다.

```json
{
  "claimStatistics": {
    "sourceClaimCount": 4,
    "totalClaimEntries": 6,
    "activeClaimCount": 4,
    "deletedClaimCount": 2,
    "independentClaimCount": 2,
    "dependentClaimCount": 2,
    "maxClaimNumber": 6
  }
}
```

## 8.4 대표 독립항 선정

API에서 대표 청구항을 제공하지 않는다면 첫 번째 유효 독립항인 청구항 1을 선택한다.

```json
{
  "meta": {
    "numberOfClaims": 4,
    "exemplaryClaim": null
  },
  "specification": {
    "rep_ind_Claim": {
      "rep_ind_Claim-0001": "음향기기에서 출력되는 오디오신호를 입력받는..."
    }
  }
}
```

삭제 청구항은 대표 독립항 선정 및 RAG 검색용 유효 청구항 추출 대상에서 제외한다.

---

# PART 9. KIPRIS Plus 전문파일정보 API

## 9.1 Endpoint

```text
http://plus.kipris.or.kr/openapi/rest/
patUtiModInfoSearchSevice/patentFullTextFileInfo
```

## 9.2 Request

| Parameter | 설명 |
|---|---|
| applicationNumber | API 요청용 출원번호 |
| accessKey | API 인증 Key |

## 9.3 Response

```xml
<items>
    <filePathInfo>
        <docName>1020140022331.xml</docName>
        <path>DOWNLOAD_URI_1</path>
    </filePathInfo>
    <filePathInfo>
        <docName>1020140022331.xml</docName>
        <path>DOWNLOAD_URI_2</path>
    </filePathInfo>
</items>
```

## 9.4 중요한 설계 사항

제공된 응답에서 두 개의 전문파일이 동일한 파일명을 사용한다.

```text
1020140022331.xml
1020140022331.xml
```

따라서 다음과 같은 방식은 사용할 수 없다.

```text
첫 번째 파일 = 공개문헌
두 번째 파일 = 등록문헌
```

응답 순서가 문헌 종류를 의미한다는 근거가 없기 때문이다.

## 9.5 Fulltext Document Identification Engine

```text
전문파일정보 API 호출
           │
           ▼
전체 filePathInfo 확보
           │
           ▼
각 XML 임시 다운로드
           │
           ▼
XML 파일 유효성 확인
           │
           ▼
XML 내부 서지정보 추출
           │
           ├── 출원번호
           ├── 공개번호
           ├── 등록번호
           ├── 문헌종류
           ├── Kind Code
           └── 문헌 발행일
           │
           ▼
서지상세정보와 비교
           │
           ▼
문헌 유형 확정
           │
           ├── PUBLICATION
           ├── GRANT
           ├── CORRECTION
           └── UNKNOWN
           │
           ▼
원본 압축 저장
```

## 9.6 원본 파일명 충돌 방지

다운로드 시에는 API에서 제공한 `docName`을 그대로 최종 파일명으로 사용하지 않는다.

### 임시 저장

```text
staging/
└── KR1020140022331/
    ├── candidate_0001.xml
    └── candidate_0002.xml
```

### 문헌 식별 완료 후 논리적 구조

```text
raw/
└── KR/
    └── KR1020140022331/
        ├── publication/
        │   └── publication.xml.zst
        ├── grant/
        │   └── grant.xml.zst
        └── correction/
```

실제 물리적 저장은 Batch 압축 Archive로 구성할 수 있다.

## 9.7 문헌 유형 판별 실패

| 상황 | 처리 |
|---|---|
| 공개번호 일치 | PUBLICATION |
| 등록번호 일치 | GRANT |
| 정정문헌 식별 성공 | CORRECTION |
| XML 내부 번호 불일치 | QUARANTINE |
| 문헌 유형 불명확 | UNKNOWN |
| 동일 파일 반복 | Hash 비교 후 중복 제거 |
| 다운로드 결과가 XML이 아님 | 파일 형식 오류 처리 |

문헌 유형이 `UNKNOWN`인 XML을 등록문헌이라고 임의로 선택하지 않는다.

## 9.8 PDF 정책

사용자 요구사항에 따라 다음 정책을 확정한다.

| 처리 항목 | 정책 |
|---|---|
| PDF 원본 영구 저장 | 하지 않음 |
| PDF 본문 Text Extraction | 하지 않음 |
| PDF OCR | 하지 않음 |
| XML 미확보 시 | 서지정보 및 청구항 우선 적재 |
| 전문 후속 처리 | Deferred Queue 등록 |
| 이미지 확보용 PDF 임시 사용 | 추가 확인 필요 |

마지막 항목은 전체 도면 수집 요구사항과 관련되어 있다.

이미지가 PDF 형태로만 제공되는 경우, PDF를 임시 다운로드하여 도면을 추출하고 PDF를 삭제할 수 있는지 확인이 필요하다.

---

# PART 10. USPTO ODP Discovery API 상세 명세

## 10.1 Endpoint

```text
https://api.uspto.gov/api/v1/patent/applications/search
```

| 항목 | 값 |
|---|---|
| HTTP Method | POST |
| Authentication | x-api-key |
| Content Type | application/json |
| Response | JSON |
| 대상 | Utility Patent |

## 10.2 Request Data Contract

제공된 Request 구조를 기반으로 다음 항목을 사용한다.

| Request Field | 역할 |
|---|---|
| q | 검색 Query |
| filters | 특허 유형 등 필터 |
| rangeFilters | 공개일 또는 등록일 범위 |
| pagination.offset | 검색 시작 위치 |
| pagination.limit | 요청 건수 |
| fields | 응답 필드 선택 |

## 10.3 공개일 검색 필드 검증

제공된 요청에는 다음 필드가 사용되었다.

```text
applicationMetaData.earlistPublicationDate
```

그러나 응답에는 다음 필드가 존재한다.

```text
applicationMetaData.earliestPublicationDate
```

두 필드명의 철자가 다르다.

| 구분 | Field |
|---|---|
| 요청 샘플 | earlistPublicationDate |
| 응답 샘플 | earliestPublicationDate |

또한 요청 샘플의 검색일은 `2023-10-30`이지만 응답 샘플의 최초 공개일은 `2023-11-16`이다.

서로 다른 실행에서 확보한 예시일 가능성도 있으므로, 현재 자료만으로 API 검색이 잘못 동작한다고 판단할 수는 없다.

다만 M0 API 검증 단계에서 다음 사항을 반드시 확인해야 한다.

| 검증 항목 | 기준 |
|---|---|
| 실제 검색 가능한 필드명 | 공식 API Schema 확인 |
| 공개일 필터 적용 | 요청 날짜와 결과 날짜 일치 |
| 잘못된 필드명 입력 | 오류 반환 또는 필터 무시 여부 |
| 범위 검색 | 시작일·종료일 포함 여부 |
| Utility 필터 | 다른 유형 혼입 여부 |

**응답에 존재하는 필드명이 반드시 검색 가능한 필드명과 동일하다고 가정하지 않는다.**

## 10.4 Response Field Projection

제공된 요청에서는 다음 두 개의 필드만 지정한다.

```json
{
  "fields": [
    "applicationNumberText",
    "applicationMetaData"
  ]
}
```

하지만 제공된 응답에는 다음 데이터도 포함되어 있다.

| 추가 Response Group | 활용 목적 |
|---|---|
| grantDocumentMetaData | 등록 XML 다운로드 |
| pgpubDocumentMetaData | 공개 XML 다운로드 |
| patentTermAdjustmentData | ptaDays |
| assignmentBag | 양수인 |
| parentContinuityBag | 상위 출원 관계 |
| childContinuityBag | 하위 출원 관계 |
| eventDataBag | 행정처리 이력 |
| lastIngestionDateTime | 증분 업데이트 후보 |

따라서 `fields` Parameter가 실제로 어떤 방식으로 동작하는지 검증해야 한다.

응답 필드 선택 기능이 정상적으로 적용된다면 프로젝트에 필요한 항목을 명시적으로 요청하여 불필요한 응답 크기를 줄인다.

---

# PART 11. USPTO ODP 30개 필드 상세 Mapping

다음 표에서 `R`은 `patentFileWrapperDataBag[]`의 개별 출원 Record이며, `A`는 `R.applicationMetaData`를 의미한다.

## 11.1 Application Group

| Standard Field | Response JSON Path | 처리 정책 |
|---|---|---|
| applicationNumber | R.applicationNumberText | US Prefix |
| applicationType | A.applicationTypeLabelName | Utility 확인 |
| applicationDate | A.filingDate | ISO Date |
| applicantName | A.applicantBag[].applicantNameText | Array |
| applicantCountry | A.applicantBag[].correspondenceAddressBag[].countryCode | 주소 의미 검증 필요 |
| currentStatus | A.applicationStatusDescriptionText | 표준 상태 매핑 |
| publicationNumber | A.earliestPublicationNumber | 최초 공개번호 |
| publicationDate | A.earliestPublicationDate | 최초 공개일 |
| patentNumber | A.patentNumber | US 등록번호 정규화 |
| grantDate | A.grantDate | ISO Date |
| ptaDays | R.patentTermAdjustmentData.adjustmentTotalQuantity | Integer |
| assigneeName | R.assignmentBag[].assigneeBag[].assigneeNameText | 양도 이력 처리 |
| familyInfo | R.parentContinuityBag / childContinuityBag | 관계정보 구조화 |

## 11.2 Classification Group

| Standard Field | Source | 처리 정책 |
|---|---|---|
| cpcMain | 전문 XML의 분류정보 후보 | Main 구분 확인 |
| cpcFurther | 전문 XML의 분류정보 후보 | Further 구분 확인 |
| cpcSearched | 심사 검색 분류정보 | 미제공 시 null |

`applicationMetaData.cpcClassificationBag`은 CPC 코드 목록을 제공하지만, 샘플에는 각 코드의 Main/Further 구분이 없다.

따라서 배열의 첫 번째 CPC를 무조건 `cpcMain`으로 간주하지 않는다.

전체 CPC 목록은 확장 Metadata의 `cpcAll`에 보존할 수 있다.

## 11.3 Metadata Group

| Standard Field | Source | 처리 정책 |
|---|---|---|
| numberOfClaims | 선택된 전문 XML | 유효 청구항 수 |
| numberOfFigures | 선택된 전문 XML | 실제 도면 수 |
| exemplaryClaim | 선택된 전문 XML의 대표항 정보 | 번호 |
| inventionTitle | A.inventionTitle 또는 선택 XML | 선택 문헌과 일치 우선 |

## 11.4 Specification Group

| Standard Field | Source |
|---|---|
| abstract | 공개 또는 등록 XML |
| allClaims | 공개 또는 등록 XML |
| rep_ind_Claim | 전체 청구항 분석 결과 |
| briefSummary | 전문 XML Section |
| detailedDescription | 전문 XML Section |
| briefSummaryBackground | 전문 XML Section |
| briefSummarySummary | 전문 XML Section |

## 11.5 Image 및 SerialNumber

| Standard Field | Source | 처리 |
|---|---|---|
| drawingPath | 도면 원본 다운로드 및 PNG 변환 | Array |
| thumbnailPath | 대표도면 또는 첫 번째 도면 | String |
| serialNumber | 제공된 응답에는 별도 값 없음 | null |

미국 출원번호의 일부를 Serial Number로 볼 수 있는 경우가 있더라도, API에서 제공하는 별도의 `serialNumber` 값을 저장한다는 요구사항에 따라 임의 생성하지 않는다.

---

# PART 12. USPTO XML 전문 다운로드

## 12.1 등록문헌 XML

제공된 응답에서 등록문헌의 다운로드 정보를 직접 확인할 수 있다.

```json
{
  "grantDocumentMetaData": {
    "productIdentifier": "PTGRXML",
    "zipFileName": "ipg240604.zip",
    "xmlFileName": "18045436_12000000.xml",
    "fileLocationURI": "GRANT_XML_DOWNLOAD_URI"
  }
}
```

## 12.2 공개문헌 XML

```json
{
  "pgpubDocumentMetaData": {
    "productIdentifier": "APPXML",
    "zipFileName": "ipa231116.zip",
    "xmlFileName": "18045436_20230366018.xml",
    "fileLocationURI": "PUBLICATION_XML_DOWNLOAD_URI"
  }
}
```

KIPRIS Plus와 달리 제공된 USPTO 응답에서는 공개문헌과 등록문헌의 다운로드 정보가 별도 Group으로 명확하게 구분된다.

## 12.3 XML Acquisition Flow

```text
USPTO Search Response
           │
           ├── grantDocumentMetaData
           │          │
           │          ▼
           │     Grant XML Download
           │
           └── pgpubDocumentMetaData
                      │
                      ▼
               Publication XML Download
                      │
                      ▼
              Raw Archive Storage
                      │
                      ▼
             Document Selection Engine
                      │
                      ▼
               Grant XML 우선 Parsing
```

## 12.4 다운로드 정책

| 상황 | 처리 |
|---|---|
| 공개·등록 URI 모두 존재 | 모두 다운로드 및 압축 보존 |
| 공개 URI만 존재 | 공개 XML 다운로드 |
| 등록 URI만 존재 | 등록 XML 다운로드 |
| 등록 다운로드 실패 | 공개 XML 임시 사용 |
| XML URI 미제공 | 전문 후속 처리 Queue |
| 기존 XML Hash 동일 | 중복 원본 저장 생략 |

공개·등록 XML을 모두 보존한다는 요구사항은 유지하되, 최종 DB에 저장하는 본문은 등록문헌 우선이다.

## 12.5 XML Metadata 검증

다운로드된 XML에서 다음 정보를 확인한다.

| 검증 항목 | 비교 대상 |
|---|---|
| applicationNumber | applicationNumberText |
| 공개번호 | earliestPublicationNumber 등 |
| 등록번호 | patentNumber |
| 문헌 유형 | grant / pgpub Metadata |
| 발행일 | publicationDate / grantDate |
| 파일 크기 | 다운로드 결과 |
| XML 형식 | XML Parser |
| Hash | 기존 원본 Manifest |

---

# PART 13. USPTO Family 및 Continuity 처리

## 13.1 제공된 샘플의 관계 구조

제공된 USPTO 응답에는 다음 Continuation 관계가 존재한다.

```text
US15357966
    │
    └── Continuation
            │
            ▼
       US17006669
            │
            └── Continuation
                    │
                    ▼
               US18045436
                    │
                    └── Continuation
                            │
                            ▼
                       US18675708
```

중요한 점은 `parentContinuityBag`의 모든 항목이 현재 출원의 직접 Parent를 의미하지 않는다는 것이다.

예를 들어 `US15357966`은 `US17006669`의 Parent이며, `US18045436`의 직접 Parent는 아니다.

## 13.2 familyInfo 권장 구조

```json
[
  {
    "countryCode": "US",
    "applicationNumber": "US17006669",
    "patentNumber": "US11466319",
    "relationshipType": "CONTINUATION",
    "parentApplicationNumber": "US17006669",
    "childApplicationNumber": "US18045436",
    "relationshipScope": "DIRECT"
  },
  {
    "countryCode": "US",
    "applicationNumber": "US15357966",
    "patentNumber": "US10781483",
    "relationshipType": "CONTINUATION",
    "parentApplicationNumber": "US15357966",
    "childApplicationNumber": "US17006669",
    "relationshipScope": "INDIRECT"
  },
  {
    "countryCode": "US",
    "applicationNumber": "US18675708",
    "patentNumber": null,
    "relationshipType": "CONTINUATION",
    "parentApplicationNumber": "US18045436",
    "childApplicationNumber": "US18675708",
    "relationshipScope": "DIRECT"
  }
]
```

## 13.3 Family 유형 구분

| 관계 유형 | 의미 |
|---|---|
| PRIORITY | 우선권 관계 |
| CONTINUATION | 계속출원 |
| CONTINUATION_IN_PART | 일부계속출원 |
| DIVISIONAL | 분할출원 |
| NATIONAL_PHASE | 국내단계 진입 |
| FAMILY_MEMBER | 제공기관이 정의한 Family 구성원 |
| UNKNOWN | 관계 유형 미확인 |

USPTO Continuity 정보만으로 국제 Patent Family 전체가 확보되었다고 간주하지 않는다.

확장 Metadata에 Family 정보의 범위를 기록한다.

```json
{
  "familyCoverage": "US_CONTINUITY",
  "familySource": "USPTO_ODP"
}
```

이 구분은 향후 Graph DB에서 잘못된 관계를 생성하지 않기 위해 필요하다.

---

# PART 14. Applicant 및 Assignee 처리

## 14.1 applicantCountry

KIPRIS Plus 샘플에서는 출원인별 `country` 필드가 명시적으로 제공된다.

```xml
<applicantInfo>
    <country>대한민국</country>
    <name>엘지전자 주식회사</name>
</applicantInfo>
```

따라서 다음과 같이 변환할 수 있다.

```json
{
  "applicantName": ["엘지전자 주식회사"],
  "applicantCountry": ["KR"]
}
```

반면 USPTO 샘플에서 확인되는 `countryCode`는 출원인의 Correspondence Address에 포함되어 있다.

```text
applicantBag
 └── correspondenceAddressBag
      └── countryCode
```

Correspondence Address의 국가가 출원인의 법적 국적이나 설립 국가와 반드시 동일한 것은 아니다.

따라서 Metadata에서 국가 정보의 출처를 구분하는 것이 필요하다.

| Country Source | 의미 |
|---|---|
| APPLICANT_COUNTRY | API의 명시적 출원인 국가 |
| APPLICANT_ADDRESS | 출원인 주소 기반 국가 |
| CORRESPONDENCE_ADDRESS | 연락 주소 기반 국가 |
| UNKNOWN | 확인 불가 |

## 14.2 assigneeName

USPTO의 `assignmentBag`에는 여러 시점의 권리 이전 기록이 존재할 수 있다.

단순히 모든 `assigneeNameText`를 합치면 과거 양수인과 현재 권리자가 혼합될 수 있다.

또한 Assignment 기록에는 담보권 설정이나 명칭 변경 등 실제 소유권 이전과 다른 유형의 기록이 포함될 수 있다.

### 권장 처리

| 데이터 | 저장 위치 |
|---|---|
| 확인 가능한 양수인 목록 | assigneeName |
| Assignment 전체 이력 | 확장 Metadata |
| 양도 기록일 | 확장 Metadata |
| 양도 유형 | 확장 Metadata |
| 현재 권리자 확정 여부 | 확장 Metadata |

현재 권리자를 확정할 수 없는 경우에는 `assigneeName`을 법적으로 확정된 현재 소유자 정보로 사용하지 않도록 후속 Application에 명시한다.

---

# PART 15. Canonical Data Contract 확정

## 15.1 최종 논리적 데이터 타입

| Group | Field | Canonical Type |
|---|---|---|
| app | applicationNumber | String |
| app | applicationType | String |
| app | applicationDate | Date String |
| app | applicantName | Array[String] |
| app | applicantCountry | Array[String / null] |
| app | currentStatus | String |
| app | publicationNumber | String |
| app | publicationDate | Date String |
| app | patentNumber | String |
| app | grantDate | Date String |
| app | ptaDays | Integer |
| app | assigneeName | Array[String] |
| app | familyInfo | Array[Object] |
| class | cpcMain | Array[String] |
| class | cpcFurther | Array[String] |
| class | cpcSearched | Array[String] |
| meta | numberOfClaims | Integer |
| meta | numberOfFigures | Integer |
| meta | exemplaryClaim | String |
| meta | inventionTitle | String |
| specification | abstract | String |
| specification | allClaims | Object |
| specification | rep_ind_Claim | Object |
| specification | briefSummary | Object |
| specification | detailedDescription | Object |
| specification | briefSummaryBackground | Object |
| specification | briefSummarySummary | Object |
| image | drawingPath | Array[String] |
| image | thumbnailPath | String |
| root | serialNumber | String |

미확보 필드는 `null`을 허용한다. `applicationNumber`는 필수이며, 수집 대상 특허 유형 역시 적재 전에 확인되어야 한다.

## 15.2 abstract 처리 변경

사용자가 확정한 요구사항에 따라 초록에는 생성 문단번호를 부여하지 않는다.

```json
{
  "abstract": "본 발명은 디스플레이 장치에 관한 것이다.",
  "detailedDescription": {
    "detailedDescription-0001": "본 발명의 실시예에 따른...",
    "detailedDescription-G0001": "이하 첨부된 도면을 참조하여..."
  }
}
```

원본 초록에 문단 구조가 존재하는 경우에는 의미 있는 줄바꿈을 유지하고, 필요한 원본 구조는 확장 Metadata에 보존한다.

## 15.3 Null 및 Empty 구분

| 저장값 | 의미 |
|---|---|
| null | 미확보, 미지원 또는 적용 불가 |
| [] | 확인 결과 실제 항목 없음 |
| {} | 확인 결과 저장할 Object Entry 없음 |
| 0 | 실제 수치가 0 |
| "" | 원칙적으로 사용하지 않음 |

예를 들어 제공된 USPTO 샘플의 `adjustmentTotalQuantity`는 `0`이다.

이 값은 PTA 정보가 누락된 것이 아니므로 반드시 정수 `0`으로 저장한다.

---

# PART 16. USPTO 샘플 기반 Canonical JSON 예시

다음은 제공된 USPTO 응답에서 직접 확보할 수 있는 값을 이용한 변환 예시이다.

전문 XML을 아직 다운로드하지 않았으므로 XML에서 확인해야 하는 필드는 임의로 생성하지 않고 `null`로 표시하였다.

```json
{
  "app": {
    "applicationNumber": "US18045436",
    "applicationType": "Utility",
    "applicationDate": "2022-10-10",
    "applicantName": [
      "Pacific Biosciences of California, Inc."
    ],
    "applicantCountry": [
      "US"
    ],
    "currentStatus": "GRANTED",
    "publicationNumber": "US20230366018A1",
    "publicationDate": "2023-11-16",
    "patentNumber": "US12000000",
    "grantDate": "2024-06-04",
    "ptaDays": 0,
    "assigneeName": [
      "PACIFIC BIOSCIENCES OF CALIFORNIA, INC."
    ],
    "familyInfo": [
      {
        "countryCode": "US",
        "applicationNumber": "US17006669",
        "patentNumber": "US11466319",
        "relationshipType": "CONTINUATION",
        "parentApplicationNumber": "US17006669",
        "childApplicationNumber": "US18045436"
      },
      {
        "countryCode": "US",
        "applicationNumber": "US15357966",
        "patentNumber": "US10781483",
        "relationshipType": "CONTINUATION",
        "parentApplicationNumber": "US15357966",
        "childApplicationNumber": "US17006669"
      },
      {
        "countryCode": "US",
        "applicationNumber": "US18675708",
        "patentNumber": null,
        "relationshipType": "CONTINUATION",
        "parentApplicationNumber": "US18045436",
        "childApplicationNumber": "US18675708"
      }
    ]
  },
  "class": {
    "cpcMain": null,
    "cpcFurther": null,
    "cpcSearched": null
  },
  "meta": {
    "numberOfClaims": null,
    "numberOfFigures": null,
    "exemplaryClaim": null,
    "inventionTitle": "LABELED NUCLEOTIDE ANALOGS, REACTION MIXTURES, AND METHODS AND SYSTEMS FOR SEQUENCING"
  },
  "specification": {
    "abstract": null,
    "allClaims": null,
    "rep_ind_Claim": null,
    "briefSummary": null,
    "detailedDescription": null,
    "briefSummaryBackground": null,
    "briefSummarySummary": null
  },
  "image": {
    "drawingPath": null,
    "thumbnailPath": null
  },
  "serialNumber": null
}
```

위 예시에서 `currentStatus`는 출원 처리 상태를 표준화한 것이며 현재 권리의 유효성을 별도로 검증한 결과는 아니다. `applicantCountry` 역시 제공된 연락 주소를 근거로 한 값이다.

## 16.1 별도 확장 Metadata 예시

```json
{
  "countryCode": "US",
  "applicationNumber": "US18045436",
  "source": "USPTO_ODP",
  "rawApplicationNumber": "18045436",
  "sourceStatus": {
    "code": 150,
    "description": "Patented Case",
    "statusDate": "2024-05-15"
  },
  "applicantCountrySource": "CORRESPONDENCE_ADDRESS",
  "familyCoverage": "US_CONTINUITY",
  "cpcAll": [
    "C07H19/207",
    "C12Q2563/107",
    "C07K19/00",
    "C12Q1/6869",
    "C12Q2525/113",
    "C09B69/105",
    "C07H19/10"
  ],
  "preferredDocument": {
    "documentType": "GRANT",
    "patentNumber": "US12000000",
    "sourceFileName": "18045436_12000000.xml"
  },
  "availableDocuments": [
    {
      "documentType": "PUBLICATION",
      "documentId": "US20230366018A1"
    },
    {
      "documentType": "GRANT",
      "documentId": "US12000000"
    }
  ],
  "lastIngestionDateTime": "2025-01-29T23:32:15",
  "documentStatus": "FULLTEXT_PENDING"
}
```

---

# PART 17. 특허 상태 정규화

## 17.1 상태 Mapping 초안

| Source | 원본 상태 | 표준 상태 후보 |
|---|---|---|
| KIPRIS | 공개 | PUBLISHED |
| KIPRIS | 등록 | GRANTED |
| KIPRIS | 소멸 | LAPSED |
| KIPRIS | 거절 | REJECTED |
| KIPRIS | 취하 | WITHDRAWN |
| USPTO | Patented Case | GRANTED |
| USPTO | Non Final Action Mailed | PENDING |
| USPTO | 기타 미확인 상태 | UNKNOWN |

위 표는 초기 매핑 후보이며, 공식 상태 코드 정의를 기반으로 확정한다.

## 17.2 출원 상태와 권리 상태의 분리

특허가 등록되었다는 사실과 현재 권리가 유효하다는 사실은 동일하지 않다.

확장 Metadata에는 다음 상태를 별도로 관리하는 것을 권장한다.

| Field | 의미 |
|---|---|
| prosecutionStatus | 출원·심사 진행 상태 |
| publicationStatus | 공개 여부 |
| grantStatus | 등록 여부 |
| legalRightStatus | 권리 유효 상태 |
| sourceStatusCode | API 원본 상태 코드 |
| sourceStatusDescription | API 원본 상태 설명 |
| statusAsOf | 상태 기준 시점 |

표준 `currentStatus`는 통합 상태값을 저장하되, 후속 특허 분석에서 법적 권리 상태를 판단할 때는 별도 Metadata를 사용하도록 한다.

---

# PART 18. 확장 Metadata 및 Graph DB 수집 설정

## 18.1 Configuration 기반 선택 수집

사용자 요구사항에 따라 확장정보 수집 항목을 선택할 수 있도록 한다.

| Configuration Field | 기본값 제안 | 수집 내용 |
|---|---|---|
| collect_priority | YES | 우선권 |
| collect_citations | YES | 인용정보 |
| collect_inventors | YES | 발명자 |
| collect_ipc | YES | IPC |
| collect_continuity | YES | 계속·분할출원 관계 |
| collect_assignment_history | YES | 양도 이력 |
| collect_legal_status_history | NO | 전체 행정처리 이력 |
| collect_agent_info | NO | 대리인 |
| collect_rnd_info | NO | 국가연구개발 사업정보 |
| collect_reference_numerals | NO | 구성요소 참조번호 분석 |
| collect_figure_references | NO | 본문·도면 관계 분석 |

## 18.2 추가 API 호출과 기존 응답 활용 구분

이미 서지상세정보 또는 USPTO 검색 응답에 포함된 데이터는 추가 API 호출 없이 확보할 수 있다.

따라서 확장정보 수집 설정은 다음 두 가지를 구분해야 한다.

| 설정 | 의미 |
|---|---|
| preserve_available_metadata | 이미 확보된 확장정보를 구조화하여 저장 |
| fetch_additional_metadata | 별도 API를 호출하여 확장정보 추가 수집 |

1개월 구축 목표를 고려하면 초기에는 기존 응답에서 확보 가능한 정보의 활용을 우선하고, 추가 API 호출이 필요한 항목은 선택적으로 처리하는 것이 유리하다.

## 18.3 개인정보 최소화

제공된 API 응답에는 발명자 주소, 대리인 주소 및 전화번호 등도 포함될 수 있다.

특허 분석과 Graph DB 구축에 필요하지 않은 개인 연락처는 표준 DB 및 조회용 확장 Metadata에 기본적으로 적재하지 않는 것을 권장한다.

원본 API 응답을 보존하는 저장소에는 접근 권한과 보존 정책을 별도로 적용한다.

---

# PART 19. SQLite3 및 DuckDB 파일 분할 설계

사용자의 변경 요구사항에 따라 기존 단일 파일 정책을 Configuration 기반 선택 방식으로 수정한다.

## 19.1 지원 모드

| Mode | 설명 |
|---|---|
| SINGLE | DB 종류별 단일 파일 |
| COUNTRY | 국가별 파일 |
| COUNTRY_YEAR | 국가 및 기준 연도별 파일 |

SQLite3와 DuckDB의 분할 모드는 독립적으로 설정할 수 있다.

## 19.2 SINGLE Mode

```text
db/
├── patent.sqlite3
└── patent.duckdb
```

각 파일 내부에 다음 Table을 생성한다.

```text
US
KR
JP
CN
EP
WO
```

## 19.3 COUNTRY Mode

```text
db/
├── sqlite/
│   ├── US.sqlite3
│   ├── KR.sqlite3
│   └── JP.sqlite3
└── duckdb/
    ├── US.duckdb
    ├── KR.duckdb
    └── JP.duckdb
```

각 파일의 Table 이름은 해당 국가 코드로 유지한다.

## 19.4 COUNTRY_YEAR Mode

```text
db/
├── sqlite/
│   ├── US/
│   │   ├── US_2020.sqlite3
│   │   ├── US_2021.sqlite3
│   │   └── US_2022.sqlite3
│   └── KR/
│       ├── KR_2020.sqlite3
│       └── KR_2021.sqlite3
└── duckdb/
    ├── US/
    │   ├── US_2020.duckdb
    │   └── US_2021.duckdb
    └── KR/
```

## 19.5 Partition 기준

**[설계 제안]** 파일 분할 시 연도 기준은 다음 우선순위로 결정한다.

```text
publicationDate의 연도
         ↓
공개공보가 없는 경우 grantDate의 연도
         ↓
두 날짜 모두 미확보 시 별도 예외 Partition
```

단, 한 번 결정된 출원의 물리적 Partition은 별도 Registry에 기록한다.

나중에 공개일 정보가 추가되거나 정정되더라도 동일 출원이 다른 파일에 중복 생성되지 않도록 해야 한다.

## 19.6 Application Location Registry

| countryCode | applicationNumber | sqlitePartition | duckdbPartition |
|---|---|---|---|
| US | US18045436 | US_2023.sqlite3 | US_2023.duckdb |
| KR | KR1020200012345 | KR_2021.sqlite3 | KR_2021.duckdb |

국가별 Table 내에서 `applicationNumber`가 Primary Key이더라도, 파일이 분할되면 파일 간 중복까지 자동으로 방지할 수는 없다.

따라서 Control Database의 Location Registry에서 전체 논리적 Unique Key를 관리한다.

```text
(countryCode, applicationNumber)
```

## 19.7 파일 분할 Configuration

| Parameter | 허용 값 |
|---|---|
| sqlite.partition_mode | SINGLE / COUNTRY / COUNTRY_YEAR |
| duckdb.partition_mode | SINGLE / COUNTRY / COUNTRY_YEAR |
| partition.year_basis | PUBLICATION_WITH_GRANT_FALLBACK |
| partition.registry_enabled | true |
| partition.auto_migration | false 권장 |

기존에 구축된 DB의 분할 모드를 변경하는 경우에는 단순히 설정값만 바꾸는 것이 아니라 Canonical JSON을 기준으로 새로운 DB를 재구축하고 검증한 후 전환한다.

## 19.8 현재 Hardware 기준 권장 모드

| Database | 초기 권장 |
|---|---|
| SQLite3 | COUNTRY_YEAR |
| DuckDB | COUNTRY_YEAR |
| MongoDB | 국가별 Collection |
| Control DB | 단일 파일 |
| Metadata DB | 국가별 또는 별도 단일 DB |

이는 사용자 확정값이 아니라 현재 WSL2 환경에서 대용량 파일 관리 및 복구 부담을 줄이기 위한 권장 설정이다.

---

# PART 20. MongoDB Overflow Collection 설계

## 20.1 기본 정책

MongoDB의 단일 BSON Document 크기 제한을 초과하는 특허문헌은 별도의 Overflow Collection에 저장한다.

```text
PatentDB
├── US
├── KR
├── JP
├── US_OVERFLOW
├── KR_OVERFLOW
└── JP_OVERFLOW
```

기본 Collection에는 출원번호 기준 하나의 Document를 유지한다.

## 20.2 Overflow 발생 기준

| 조건 | 처리 |
|---|---|
| BSON 크기 정상 | 일반 Document 저장 |
| BSON 크기가 제한에 근접 | Overflow 필요 여부 검토 |
| BSON 크기 제한 초과 | Overflow Collection 분할 |
| 단일 문단 자체가 지나치게 큼 | 추가 분할 및 원본 순서 보존 |

크기 검증은 JSON 문자열 길이가 아니라 실제 BSON Encoding 결과를 기준으로 한다.

## 20.3 Overflow Document 구조

```json
{
  "_id": "US18045436:v3:detailedDescription:0001",
  "applicationNumber": "US18045436",
  "contentVersion": 3,
  "section": "detailedDescription",
  "chunkSequence": 1,
  "content": {
    "detailedDescription-0001": "Paragraph content...",
    "detailedDescription-0002": "Paragraph content..."
  }
}
```

## 20.4 기본 Document와 Overflow 연결

기존 30개 표준 필드의 구조를 변경하지 않는다는 요구사항을 고려하여 Overflow 연결정보는 별도 Metadata에 저장한다.

```json
{
  "applicationNumber": "US18045436",
  "contentVersion": 3,
  "overflow": {
    "enabled": true,
    "collection": "US_OVERFLOW",
    "sections": [
      "detailedDescription"
    ],
    "chunkCount": 4
  }
}
```

기본 Document에서 외부화된 Section은 `null` 또는 부분 저장 상태로 표시할 수 있다.

다만 이 경우 MongoDB의 기본 Document만 직접 조회하면 전체 명세서를 얻을 수 없다. 따라서 **Overflow를 포함한 논리적 문헌 복원 기능**을 MongoDB Reader의 필수 기능으로 정의한다.

## 20.5 일관성 정책

| 요구사항 | 처리 |
|---|---|
| Overflow 순서 보존 | chunkSequence |
| 과거 Version 혼합 방지 | contentVersion |
| 동일 Chunk 중복 방지 | 고유 `_id` |
| 부분 적재 방지 | 모든 Chunk 검증 후 활성 Version 전환 |
| 고아 Chunk 관리 | 정기 검증 및 정리 |
| 세 DB 일치 검증 | Overflow 복원 후 Canonical 비교 |

초기 단일 MongoDB 운영에서도 다중 Document Transaction이 필요하다면 단일 노드 Replica Set 구성을 검토한다. Standalone MongoDB를 사용한다면 Version 기반 Staging 및 복구 절차로 처리해야 한다.

---

# PART 21. WSL2 Ubuntu 운영 환경 상세 설계

## 21.1 현재 Hardware

| 항목 | 사용자 환경 |
|---|---|
| Host OS | Windows |
| Linux 환경 | WSL2 Ubuntu |
| CPU | Intel Core Ultra 5 225H |
| Host RAM | 16 GB |
| SSD 용량 | 미확인 |
| SSD 여유 공간 | 미확인 |
| MongoDB | 초기 단일 서버 |
| 목표 규모 | 1,000만 건 이상 |
| 구축 목표 | 1개월 |

## 21.2 현재 환경의 적합성 평가

현재 환경은 다음 작업을 수행하기에 적합한 출발점이다.

| 작업 | 적합성 |
|---|---|
| API Adapter 개발 | 높음 |
| XML Parser 개발 | 높음 |
| US/KR 단건 테스트 | 높음 |
| 1,000~10,000건 Pilot | 높음 |
| 100,000건 Batch Test | 저장 공간 및 실제 성능에 따라 가능 |
| 1,000,000건 이상 | 자원 관리 및 실측 필요 |
| 1,000만 건 + 세 DB + 전체 이미지 | 상당한 저장 공간 및 운영 검증 필요 |

16GB RAM 자체가 1,000만 건 처리의 절대적인 장애물은 아니다. Streaming과 Batch 처리로 전체 데이터를 메모리에 올리지 않으면 대규모 처리도 가능하다.

그러나 Windows, WSL2, MongoDB, DuckDB, API Worker, XML Parser가 동시에 메모리를 사용하므로 자원 제한을 반드시 설정해야 한다.

## 21.3 WSL2 초기 자원 설정 제안

| 항목 | 초기 제안값 |
|---|---:|
| WSL2 RAM 상한 | 8~10 GB |
| DuckDB 메모리 제한 | 2 GB |
| MongoDB WiredTiger Cache | 1 GB 수준에서 검토 |
| API 동시 요청 수 | 32 |
| XML Parsing Worker | 2~4 |
| SQLite Writer | 1 |
| DuckDB Writer | 1 |
| MongoDB Bulk Writer | 1~2 |
| Canonical Batch | 1,000건 또는 64 MiB |
| Swap | 4 GB 수준에서 검토 |

위 값은 현재 Hardware를 기준으로 한 초기 Benchmark 설정이다. 실제로 동시에 사용되는 메모리, CPU 및 Disk I/O를 측정하여 조정해야 한다.

특히 기존 PRD에서 제안한 Canonical Batch 최대 10,000건·512 MiB는 현재 환경에서는 더 작은 Batch부터 검증하는 것이 적절하다.

## 21.4 WSL2 저장 위치

대량 DB 파일은 WSL2의 Linux 파일 시스템 내부에 저장하는 것을 우선 검토한다.

| 저장 위치 | 용도 |
|---|---|
| Linux ext4 파일 시스템 | 운영 DB 및 빈번한 파일 I/O |
| Windows `/mnt/c` | 소규모 입력·출력 및 파일 교환 |
| 별도 대용량 저장장치 | Raw Archive, 이미지, 백업 |

WSL2의 가상 디스크가 실제 Windows 저장 공간을 초과하지 않도록 여유 용량을 모니터링해야 한다.

---

# PART 22. 1개월 구축 목표 Feasibility 분석

## 22.1 필요 처리량

1,000만 건을 30일 동안 구축하려면 다음 처리량이 필요하다.

| 항목 | 필요 처리량 |
|---|---:|
| 총 출원 수 | 10,000,000 |
| 일일 처리량 | 333,333건 |
| 시간당 처리량 | 13,889건 |
| 분당 처리량 | 231.5건 |
| 초당 처리량 | 3.86건 |

이는 30일 동안 24시간 중단 없이 실행하는 경우의 최소 평균 처리량이다.

실제 운영에서는 실패 재시도, 장애, 백업 및 점검을 고려해야 한다.

| 유효 가동률 | 가동 중 필요한 처리량 |
|---|---:|
| 100% | 3.86건/sec |
| 90% | 4.29건/sec |
| 80% | 4.82건/sec |
| 70% | 5.51건/sec |
| 50% | 7.72건/sec |

따라서 Pilot Test의 초기 성능 목표를 **지속 처리량 5~6건/sec 이상**으로 설정하는 것을 제안한다.

## 22.2 KIPRIS API 호출량 분석

KIPRIS Plus의 기본 제한은 초당 40건이다.

30일간 이론적 최대 호출량은 다음과 같다.

```text
40 × 60 × 60 × 24 × 30
= 103,680,000 requests
```

전체 1,000만 건을 KIPRIS Plus로 처리한다고 가정하면 출원당 평균 약 10.37회의 호출까지 이론적으로 가능하다.

| 출원당 평균 요청 수 | 이론적 수집 기간 | 80% 유효 가동률 기준 |
|---:|---:|---:|
| 3회 | 8.7일 | 10.9일 |
| 4회 | 11.6일 | 14.5일 |
| 5회 | 14.5일 | 18.1일 |
| 6회 | 17.4일 | 21.7일 |
| 8회 | 23.1일 | 28.9일 |
| 10회 | 28.9일 | 36.2일 |
| 12회 | 34.7일 | 43.4일 |

실제 프로젝트는 US와 US 외 국가가 서로 다른 API를 사용하므로 위 표는 KIPRIS 호출량의 영향을 이해하기 위한 단순화된 시나리오이다.

## 22.3 KIPRIS 출원당 기본 요청 예상

| 작업 | 미등록 출원 | 등록 출원 |
|---|---:|---:|
| 공개일 Discovery | 여러 건 공유 | 여러 건 공유 |
| 서지상세정보 | 1 | 1 |
| 전문파일정보 | 1 | 1 |
| 공개 XML 다운로드 | 1 | 1 |
| 등록 XML 다운로드 | 0 | 1 |
| CPC 추가 조회 | 0~1 | 0~1 |
| Family 추가 조회 | 0~1 | 0~1 |
| 이미지 | 옵션 | 옵션 |
| 기본 합계 | 약 3~5회 | 약 4~6회 |

이 예상은 제공된 API 샘플을 바탕으로 한 요청 구조이며, 다운로드 요청이 KIPRIS ID의 초당 호출 제한에 어떻게 포함되는지 등은 검증이 필요하다.

## 22.4 예상 저장 공간

현재 프로젝트는 동일한 특허 데이터를 Raw Archive, Canonical JSONL 및 세 DB에 저장한다.

실제 데이터 크기가 확인되지 않았으므로 다음 세 가지 시나리오로 산정한다.

| 저장 항목 | 경량 시나리오 | 기준 시나리오 | 대형 시나리오 |
|---|---:|---:|---:|
| 압축 Raw Data / 출원 | 30 KB | 70 KB | 150 KB |
| 압축 Canonical / 출원 | 20 KB | 40 KB | 100 KB |
| SQLite3 / 출원 | 50 KB | 100 KB | 250 KB |
| DuckDB / 출원 | 20 KB | 50 KB | 120 KB |
| MongoDB / 출원 | 30 KB | 70 KB | 150 KB |
| Metadata / 출원 | 5 KB | 10 KB | 30 KB |
| 합계 / 출원 | 155 KB | 340 KB | 800 KB |
| **1,000만 건 총합** | **1.55 TB** | **3.4 TB** | **8 TB** |

이미지, 인덱스, 임시 파일, 백업 및 장기간 변경 이력은 제외한 추정치이다.

### 이미지 추가 시

| 출원당 평균 이미지 크기 | 1,000만 건 추가 용량 |
|---:|---:|
| 100 KB | 1 TB |
| 500 KB | 5 TB |
| 1 MB | 10 TB |
| 2 MB | 20 TB |

원본과 PNG를 모두 저장하므로 이미지 처리 여부는 전체 구축 규모에 큰 영향을 미친다.

## 22.5 1개월 구축 목표에 대한 판단

| 조건 | 현재 판단 |
|---|---|
| Text 중심 구축 | API 및 Disk 성능에 따라 가능성 검증 |
| Text + 전체 이미지 | 현재 환경에서 목표 달성 위험 높음 |
| 세 DB 동시 적재 | I/O 및 메모리 Benchmark 필요 |
| 1,000만 건 이상 | 실제 수집 대상 건수 확인 필요 |
| WSL2 16GB RAM | Streaming 기반 처리 필요 |
| 저장 공간 | 현재 가장 큰 미확정 인프라 요소 |
| USPTO 호출 제한 | 추가 확인 필요 |

**현재 Hardware에서 1개월 내 1,000만 건 구축을 보장할 수는 없다.** 다만 목표 처리량을 명확히 정의하고 Pilot Test를 통해 병목을 측정하면 달성 가능성을 판단할 수 있다.

---

# PART 23. 대규모 구축 실행 전략

## 23.1 Recommended Build Strategy

현재 환경과 1개월 목표를 고려하여 초기 구축을 다음과 같이 분리하는 것을 제안한다.

```text
Stage A. Discovery
    전체 대상 출원번호 확보
                ↓
Stage B. Text Acquisition
    서지정보 + XML 전문
    --image NO
                ↓
Stage C. Canonical Storage
    압축 JSONL + Metadata
                ↓
Stage D. Database Loading
    SQLite3 / DuckDB / MongoDB
                ↓
Stage E. Validation
    세 DB 데이터 일관성 검증
                ↓
Stage F. Image Backfill
    필요한 특허 도면 추가 수집
```

## 23.2 DB 적재 모드

| Mode | 설명 |
|---|---|
| PARALLEL | Canonical 생성 후 세 DB Writer가 독립 적재 |
| SEQUENTIAL | 한 DB씩 순차 적재 |
| DEFERRED | Canonical 구축 후 DB 적재 |
| SELECTIVE | 선택한 DB만 적재 |

현재 WSL2 환경에서는 `PARALLEL`과 `SEQUENTIAL`의 성능을 비교해야 한다.

세 DB에 독립적으로 적재한다는 요구사항이 반드시 세 DB에 동시에 쓰기를 수행해야 한다는 의미는 아니다.

Canonical JSON이 공통 원천으로 유지된다면 DB별 적재 시점을 분리할 수 있다.

## 23.3 1개월 구축 일정 초안

| 기간 | 작업 | 목표 |
|---|---|---|
| Day 1~3 | API Feasibility 및 실제 XML 확인 | Field Mapping 확정 |
| Day 4~7 | US/KR Pilot 및 Parser 검증 | 1,000~10,000건 |
| Day 8~10 | Scale Benchmark | 100,000건 수준 |
| Day 11~25 | Production Collection | 대량 수집 |
| Day 26~28 | 실패 및 전문 미확보 재처리 | 누락 감소 |
| Day 29~30 | Cross DB Validation | 구축 결과 검증 |

위 일정은 개발과 구축을 모두 포함한 경우 상당히 공격적인 계획이다.

특히 실제 Production Collection에 15일만 사용할 경우 1,000만 건을 처리하기 위해 약 7.72건/sec 이상의 평균 처리량이 필요하다.

따라서 1개월 목표가 **프로그램 개발 완료 후 데이터 구축 기간**인지, **개발 및 데이터 구축을 모두 포함한 기간**인지 추가 확인이 필요하다.

---

# PART 24. 최종 CLI Interface 업데이트

## 24.1 기본 수집

```bash
patentdb collect \
    --country US,KR \
    --start-date 2020-01-01 \
    --end-date 2026-12-20 \
    --date-type publication \
    --image NO \
    --database ALL
```

## 24.2 파일 분할 설정

```bash
patentdb collect \
    --country KR \
    --start-date 2020-01-01 \
    --end-date 2025-12-31 \
    --sqlite-partition COUNTRY_YEAR \
    --duckdb-partition COUNTRY_YEAR \
    --image NO
```

## 24.3 Canonical Data 우선 구축

```bash
patentdb collect \
    --country US \
    --start-date 2020-01-01 \
    --end-date 2025-12-31 \
    --image NO \
    --database NONE
```

## 24.4 독립 DB 적재

```bash
patentdb load \
    --country US \
    --database DUCKDB
```

## 24.5 이미지 후속 수집

```bash
patentdb image \
    --country KR \
    --start-date 2024-01-01 \
    --end-date 2024-12-31 \
    --thumbnail-size 1024
```

## 24.6 성능 Benchmark

```bash
patentdb benchmark \
    --country US,KR \
    --sample-size 10000 \
    --image NO \
    --database ALL
```

## 24.7 API 검증 전용 실행

```bash
patentdb api-test \
    --provider KIPRIS \
    --service ALL
```

위 명령은 향후 구현할 CLI 인터페이스 명세이며 현재 실행 가능한 코드가 아니다.

---

# PART 25. Benchmark 및 Monitoring 요구사항

## 25.1 Benchmark 측정 항목

| 측정 항목 | 단위 |
|---|---|
| Discovery 처리량 | applications/sec |
| API 호출량 | requests/sec |
| API 평균 응답시간 | ms |
| API P95 응답시간 | ms |
| 출원당 API 호출 수 | requests/application |
| XML 다운로드 크기 | KB/application |
| XML Parsing 처리량 | applications/sec |
| Raw 압축률 | % |
| Canonical 평균 크기 | KB/application |
| SQLite3 적재 처리량 | rows/sec |
| DuckDB 적재 처리량 | rows/sec |
| MongoDB 적재 처리량 | documents/sec |
| CPU 사용률 | % |
| Peak RAM | GB |
| Disk Write | MB/sec |
| 이미지 평균 크기 | KB/application |
| 실패율 | % |
| 전체 완료율 | % |

## 25.2 Pilot Test 단계

| 단계 | US | KR | 목적 |
|---|---:|---:|---|
| API Smoke Test | 10건 | 10건 | Endpoint 및 응답 확인 |
| Parser Test | 100건 | 100건 | XML 구조 검증 |
| Initial Benchmark | 1,000건 | 1,000건 | 처리량 및 크기 |
| Batch Test | 10,000건 | 10,000건 | 안정성 |
| Scale Test | 50,000건 | 50,000건 | 대량 처리 검증 |
| Production | 실제 대상 | 실제 대상 | 본 구축 |

## 25.3 Production 진입 기준

| 항목 | 초기 목표 |
|---|---|
| 지속 처리량 | 5~6건/sec 이상 |
| 메모리 사용량 | WSL2 설정 상한 이내 |
| KIPRIS 호출량 | 기본 40 requests/sec 이하 |
| API 제한 위반 | 프로젝트 제어 범위 내 0건 |
| 필수 식별정보 오류 | 정상 적재 기준 0건 |
| 문헌 유형 혼합 | 0건 |
| DB 간 논리적 일치 | 동일 Version 기준 100% |
| 재처리 가능성 | 실패 작업 기준 100% |
| 저장 공간 | 예상 총량 및 운영 여유 확보 |

---

# PART 26. 신규 Test Case

| Test ID | 테스트 내용 | 기대 결과 |
|---|---|---|
| TC-049 | KIPRIS 실용신안 출원번호 | Discovery 단계 제외 |
| TC-050 | accessKey / ServiceKey 구분 | Endpoint별 정상 인증 |
| TC-051 | 동일 docName XML 두 개 | 덮어쓰기 없이 모두 확보 |
| TC-052 | 공개·등록 XML 응답 순서 변경 | 올바른 문헌 선택 |
| TC-053 | KIPRIS openDate 매핑 | 표준 publicationDate 저장 |
| TC-054 | KIPRIS 공고일 | 공개일과 구분 |
| TC-055 | 삭제 청구항 포함 | 원본 번호 보존 |
| TC-056 | claimCount 4, Entry 6 | 유효 청구항 수 검증 |
| TC-057 | USPTO 공개일 필드 오탈자 | 오류 또는 검색 불일치 감지 |
| TC-058 | USPTO 검색 결과 날짜 불일치 | 검증 실패 기록 |
| TC-059 | PTA 값 0 | null로 변환하지 않음 |
| TC-060 | Continuity 다단계 관계 | 실제 Parent/Child 보존 |
| TC-061 | CPC 구분 미제공 | 임의 Main 분류 방지 |
| TC-062 | 출원인 국가 미확보 | Metadata 및 null 처리 |
| TC-063 | abstract 저장 | String 유지 |
| TC-064 | COUNTRY 분할 | 국가별 DB 생성 |
| TC-065 | COUNTRY_YEAR 분할 | 국가·연도별 DB 생성 |
| TC-066 | 파일 간 동일 출원 중복 | Location Registry로 방지 |
| TC-067 | 분할 모드 변경 | Canonical 기반 재구축 |
| TC-068 | MongoDB 16 MiB 초과 | Overflow 분할 |
| TC-069 | Overflow 부분 적재 실패 | 불완전 Version 활성화 방지 |
| TC-070 | Overflow 문헌 복원 | Canonical과 논리적 일치 |
| TC-071 | PDF 응답 | 영구 저장하지 않음 |
| TC-072 | 공개공보 없는 등록특허 | 보조 검색으로 수집 |
| TC-073 | Thumbnail 1024px | 비율 유지 및 최대 크기 적용 |
| TC-074 | WSL2 비정상 종료 | Checkpoint 기반 재개 |
| TC-075 | DB 적재 중 메모리 부족 | 안전 중단 및 재처리 |

---

# PART 27. 요구사항 확정도 및 개발 준비 상태

| 영역 | 상태 |
|---|---|
| 프로젝트 목적 | 확정 |
| 대상 국가 | 확정 |
| 수집 기간 | 확정 |
| 수집 기준 | 확정 |
| Primary Key | 확정 |
| 공개·등록 우선순위 | 확정 |
| 원본 보존 | 확정 |
| PDF 처리 | 대부분 확정 |
| KIPRIS 공개일 검색 | 샘플 기반 명세 완료 |
| KIPRIS 서지상세정보 | 샘플 기반 Mapping 완료 |
| KIPRIS 전문파일정보 | 샘플 기반 명세 완료 |
| USPTO 검색 API | 샘플 기반 명세 완료 |
| USPTO XML 다운로드 | URI 확보 방식 확인 |
| XML 내부 Tag Mapping | 실제 전문 샘플 필요 |
| 전체 도면 확보 방식 | 추가 검증 필요 |
| CPC Main/Further/Searched | 추가 검증 필요 |
| DB 논리적 Schema | 확정 |
| DB 파일 분할 | 확정 |
| MongoDB Overflow | 상세 설계 완료 |
| 확장 Metadata | 대부분 확정 |
| CLI | 상세 설계 완료 |
| Hardware | 일부 확인 |
| 1개월 구축 가능성 | Benchmark 필요 |

---

# PART 28. Interview Round 4 — 최종 기술적 확인사항

이제 전체 Architecture와 데이터 저장 방식에 관한 추가 인터뷰는 대부분 마무리되었다.

이번 Round 4에서는 실제 구현 시 데이터 정확도와 성능에 직접적인 영향을 미치는 사항만 확인하고자 한다.

## Q56. 실제 명세서 전문 XML 제공 ★

현재 제공된 자료는 전문 XML의 다운로드 위치를 제공하는 API 응답이다.

실제 XML 내부 구조에 대한 Parser PRD를 작성하기 위해 다음 자료가 필요하다.

| 필요 자료 | 우선순위 |
|---|---|
| KR 공개특허 전문 XML | 필수 |
| KR 등록특허 전문 XML | 필수 |
| US 공개특허 전문 XML | 필수 |
| US 등록특허 전문 XML | 필수 |
| KR 정정공보 XML | 권장 |
| 도면이 포함된 XML 및 관련 파일 | 권장 |

각각 한두 건의 실제 XML만 있어도 XML Tag Mapping과 Section Parsing 규칙을 상당 부분 구체화할 수 있다.

파일 형태로 첨부해 주셔도 된다.

## Q57. KIPRIS 전체 도면 확보 방식 ★

현재 제공된 API 응답에서는 `DrawingPath`, `ThumbnailPath`, `imagePathInfo`를 확인할 수 있지만 전체 도면 페이지를 확보하는 구체적인 방식은 확인되지 않았다.

| 선택 | 방식 |
|---|---|
| A | XML에 도면 데이터 또는 파일이 포함됨 |
| B | XML에 도면 다운로드 경로가 포함됨 |
| C | 별도의 전체 도면 API 사용 |
| D | 전문 PDF에서 도면 페이지 추출 |
| E | 확인 필요 |

## Q58. USPTO 전체 도면 확보 방식 ★

| 선택 | 방식 |
|---|---|
| A | 전문 XML에 이미지 다운로드 경로 포함 |
| B | 별도 이미지 데이터 서비스 이용 |
| C | 특허 PDF에서 도면 페이지 추출 |
| D | 별도 Bulk Data 상품 이용 |
| E | 확인 필요 |

## Q59. PDF 임시 다운로드 허용 여부

PDF 원본은 영구 저장하지 않기로 확정하였다.

다만 도면 확보에 PDF가 필요한 경우 다음 중 어떤 방식으로 처리할지 확인하고 싶다.

| 선택 | 정책 |
|---|---|
| A | PDF 다운로드 자체를 금지 |
| B | 이미지 추출 목적으로만 임시 다운로드 후 삭제 |
| C | Configuration에서 선택 |

**권장: C, 기본값 B**

PDF 본문 Text Extraction 및 OCR은 계속 제외한다.

## Q60. 삭제 청구항 처리

| 선택 | 정책 |
|---|---|
| A | 삭제 청구항을 allClaims에 포함 |
| B | 삭제 청구항을 allClaims에서 제외 |
| C | allClaims에서는 제외하고 Metadata에 보존 |

**권장: A**

그리고 `numberOfClaims`는 삭제항을 제외한 유효 청구항 수로 저장하는 것을 제안한다.

## Q61. CPC 구분 미제공 시 처리

USPTO 응답처럼 CPC 전체 목록만 존재하는 경우이다.

| 선택 | 정책 |
|---|---|
| A | 첫 번째 CPC를 cpcMain으로 저장 |
| B | 전체 목록을 cpcFurther에 저장 |
| C | 구분 필드는 null, 전체 목록은 확장 Metadata에 저장 |
| D | 전문 XML에서 구분을 확인한 후 저장 |

**권장: D 우선, 확인 불가능하면 C**

## Q62. applicantCountry 의미

| 선택 | 정책 |
|---|---|
| A | API에 명시된 출원인 국가만 저장 |
| B | 출원인 주소 국가도 허용 |
| C | Correspondence Address 국가까지 허용하되 출처 기록 |

**권장: C**

단, 법적 국적이나 설립 국가와 구분한다.

## Q63. assigneeName 의미

| 선택 | 정책 |
|---|---|
| A | API에 포함된 모든 양수인 |
| B | 가장 최근 Assignment의 양수인 |
| C | 확인 가능한 현재 권리자 |
| D | 원본 문헌의 Assignee 정보 |

**권장: D 또는 C**

Assignment 전체 이력은 확장 Metadata에 별도로 보존한다.

## Q64. briefSummary Section 정의 ★

다음 세 필드의 관계를 명확하게 하고 싶다.

```text
briefSummary
briefSummaryBackground
briefSummarySummary
```

| 선택 | 정책 |
|---|---|
| A | briefSummary는 Background와 Summary를 합친 전체 |
| B | 각 Section을 원본 XML Tag에 따라 독립 저장 |
| C | briefSummary는 별도 개요, Background와 Summary는 각각 저장 |
| D | 국가별 XML 구조에 따라 Mapping 규칙 설정 |

**권장: D**

원본 Section이 없는 경우에는 AI를 이용하여 새로 요약문을 생성하지 않고 `null`을 저장한다.

## Q65. 1개월 목표 범위 ★

| 선택 | 목표 |
|---|---|
| A | 프로그램 개발 및 전체 데이터 구축을 포함한 1개월 |
| B | 프로그램 개발 완료 후 데이터 구축만 1개월 |
| C | US/KR 초기 구축 1개월, 전체 국가 확장은 별도 |
| D | Text DB 구축 1개월, 이미지 구축은 별도 |

복수 선택이 가능하다.

## Q66. 저장장치 사양 ★

현재 PC의 저장 공간을 확인하고 싶다.

| 항목 | 답변 필요 |
|---|---|
| SSD 전체 용량 | GB 또는 TB |
| SSD 현재 여유 공간 | GB 또는 TB |
| 추가 HDD/SSD 사용 가능 여부 | YES / NO |
| 외장 SSD 사용 가능 여부 | YES / NO |
| NAS 사용 가능 여부 | YES / NO |
| MongoDB 별도 서버 사용 가능 여부 | YES / NO |

현재 프로젝트의 전체 데이터 구축 가능성을 판단하는 데 매우 중요한 정보이다.

## Q67. DB 기본 분할 모드

파일 분할 기능 자체는 설정 가능하도록 확정하였다. 기본값만 결정하면 된다.

| DB | 선택 가능 |
|---|---|
| SQLite3 | SINGLE / COUNTRY / COUNTRY_YEAR |
| DuckDB | SINGLE / COUNTRY / COUNTRY_YEAR |

**현재 Hardware 기준 권장: 두 DB 모두 COUNTRY_YEAR**

## Q68. 초기 Production 이미지 설정

| 선택 | 정책 |
|---|---|
| A | 전체 특허에 대해 이미지 수집 |
| B | Text DB 먼저 구축하고 이미지는 후속 수집 |
| C | 특정 국가·기간만 이미지 수집 |
| D | 실행 시 선택 |

기능은 D로 확정되어 있지만, 1개월 목표의 실제 운영 전략을 확인하고자 한다.

**권장: B**

## Q69. DB 적재 시점

| 선택 | 정책 |
|---|---|
| A | Canonical 생성 즉시 세 DB 동시 적재 |
| B | Canonical 생성 후 세 DB 순차 적재 |
| C | Canonical 전체 구축 후 DB 적재 |
| D | Configuration으로 선택 |

**권장: D**

## Q70. 해외 국가별 KIPRIS API 명세

현재 제공된 KIPRIS API 샘플은 국내 특허·실용신안 검색 서비스에 해당한다.

JP, CN, EP, WO 등 해외 특허에 대해서도 별도의 API Endpoint와 응답 구조가 필요하다.

| 선택 | 상태 |
|---|---|
| A | 해외 특허 API 명세 보유 |
| B | 해외 특허 API 이용 가능하나 명세 미확보 |
| C | 해외 특허 API 신청 필요 |
| D | US/KR 구축 이후 검토 |

**권장: 초기 US/KR을 완료한 후 국가별 Adapter를 순차 확장**

## Q71. USPTO ODP Rate Limit

| 선택 | 정책 |
|---|---|
| A | 공식 호출 제한 확인 완료 |
| B | 기존 프로그램에서 사용하는 제한값 존재 |
| C | 실제 API 테스트를 통해 결정 |
| D | 아직 확인하지 않음 |

KIPRIS Plus와 별도로 USPTO의 API 검색 및 파일 다운로드 제한을 관리해야 한다.

## Q72. KIPRIS SerialNumber 의미

| 선택 | 정책 |
|---|---|
| A | 검색 결과 순번이더라도 원본값 저장 |
| B | 문헌 고유 Serial Number인 경우에만 저장 |
| C | 의미 확인 전까지 null 저장 |

**권장: B**

---

# PART 29. Round 4 답변 양식

```text
Q56. 실제 명세서 전문 XML:
Q57. KIPRIS 전체 도면 확보 방식:
Q58. USPTO 전체 도면 확보 방식:
Q59. PDF 임시 다운로드 허용:
Q60. 삭제 청구항 처리:
Q61. CPC 구분 미제공 시 처리:
Q62. applicantCountry 의미:
Q63. assigneeName 의미:
Q64. briefSummary Section 정의:
Q65. 1개월 목표 범위:
Q66. 저장장치 사양:
Q67. SQLite3 / DuckDB 기본 분할 모드:
Q68. 초기 Production 이미지 설정:
Q69. DB 적재 시점:
Q70. 해외 국가별 KIPRIS API 명세:
Q71. USPTO ODP Rate Limit:
Q72. KIPRIS SerialNumber 의미:

추가 요구사항:
```

---

# PART 30. 향후 PRD 작성 계획

| Version | 주요 내용 | 상태 |
|---|---|---|
| v0.1 | 초기 요구사항 및 Architecture | 완료 |
| v0.2 | 대규모 데이터 처리 설계 | 완료 |
| v0.3 | 수집 정책 및 Rate Limit | 완료 |
| v0.4 | API Interface 및 실제 Field Mapping | 현재 |
| v0.5 | 국가별 XML Tag Mapping 및 Parsing Algorithm | 예정 |
| v0.6 | 최종 Data Contract 및 DB Schema | 예정 |
| v0.7 | Module별 Interface 및 Configuration | 예정 |
| v0.8 | Batch·Recovery·Scheduler 상세 설계 | 예정 |
| v0.9 | 통합 Test Plan 및 Acceptance Criteria | 예정 |
| v1.0 | 최종 통합 개발용 PRD | 예정 |

## 최종 PRD 산출물 구성 제안

최종적으로는 하나의 긴 PRD뿐 아니라 개발 단계에서 참조하기 쉽도록 다음과 같이 문서를 분리하는 것을 권장한다.

| 문서명 | 주요 내용 |
|---|---|
| PRD-00-Master | 프로젝트 전체 요구사항 |
| PRD-01-Architecture | 전체 시스템 Architecture |
| PRD-02-API | API Endpoint 및 Request/Response |
| PRD-03-FieldMapping | 국가별 30개 필드 Mapping |
| PRD-04-XMLParser | XML Tag 및 Section Parsing |
| PRD-05-DataContract | Canonical JSON Schema |
| PRD-06-Database | SQLite3, DuckDB, MongoDB |
| PRD-07-Image | 도면 및 Thumbnail 처리 |
| PRD-08-Storage | Raw Archive 및 Canonical Storage |
| PRD-09-Pipeline | Batch 및 증분 업데이트 |
| PRD-10-CLI | Argument 및 Configuration |
| PRD-11-Operations | WSL2 운영 및 Monitoring |
| PRD-12-TestPlan | 테스트 및 인수 기준 |
| PRD-13-RiskRegister | 위험 요소 및 대응 정책 |

---

## 현재 단계에서의 핵심 판단

이번에 제공해 주신 API 응답 샘플을 통해 특히 다음 사항을 구체화할 수 있었다.

첫째, **USPTO ODP의 경우 공개·등록 XML 다운로드 URI가 검색 응답에 포함되어 있으므로, 별도의 특허 전문 검색 과정을 줄일 수 있는 구조**를 설계할 수 있다.

둘째, **KIPRIS Plus 서지상세정보 API에는 다수의 필수 필드와 확장정보가 이미 포함되어 있으므로**, 불필요한 추가 API 호출을 최소화할 수 있다.

셋째, 현재 프로젝트의 가장 큰 기술적 과제는 API 호출 자체보다 다음 영역으로 좁혀지고 있다.

| 우선순위 | 과제 |
|---:|---|
| 1 | 실제 공개·등록 XML 내부 구조 및 문헌 식별 |
| 2 | 1,000만 건 이상을 위한 저장 공간 확보 |
| 3 | 1개월 목표를 위한 지속 처리량 검증 |
| 4 | CPC 및 전체 도면 확보 방식 |
| 5 | 국가별 특허 상태와 번호 정규화 |
| 6 | WSL2에서 세 DB의 효율적인 적재 |
| 7 | 해외 특허 API의 국가별 확장 |

**현재 남아 있는 가장 중요한 자료는 실제 특허명세서 전문 XML 파일이다.** 이를 확보하면 다음 PRD v0.5에서 XML Tag별 추출 규칙, 문단번호 생성, Section Mapping, 청구항 종속관계 분석, 이미지 참조 처리까지 구체적인 Parser 명세를 작성할 수 있다.

이번 PRD는 사용자께서 제공한 API 샘플을 기반으로 작성했으며, 실제 API 호출이나 최신 공식 명세 검증은 수행하지 않았다. 따라서 검색 필드명, 다운로드 인증 방식, Pagination 한도, CPC 구분 및 해외 API 지원 범위는 아직 검증이 필요하다.

또한 삭제 청구항 보존 방식, Family 관계 구조의 세부 속성, WSL2 메모리 배분, 국가·연도별 기본 분할, Batch 크기 및 Text 우선 구축 전략은 제가 추가로 제안한 사항이다. 저장 용량과 1개월 구축 가능성 역시 실측 전의 추정이므로 최종 개발 요구사항으로 확정하기 전에 Pilot Test를 거쳐야 한다.





# ==========================================================================================

Q56의 **KIPRIS Plus 실제 명세서 전문 XML 예시**를 확인했습니다.

말씀하신 순서대로 자료를 나누어 입력해 주시면 됩니다. USPTO XML 예시와 Q57~Q72 답변까지 모두 받은 후, 통합하여 **PRD v0.5 — 국가별 XML Tag Mapping 및 Parsing 상세 설계**를 작성하겠습니다. 그전까지는 Python 코드 구현이나 전체 PRD 재작성을 진행하지 않겠습니다.

다만 이번 KIPRIS XML에서 확인된 중요한 구조적 특징을 중간 정리해 두겠습니다.

## 1. KIPRIS XML 기본 구조 확인

| 구분 | 확인된 값 |
|---|---|
| XML Encoding | EUC-KR |
| Root Element | `KR_OpenPatent` |
| 문헌 종류 | 공개특허 |
| Bibliographic Version | 2.0 |
| 명세서 Container | `PatentCAFDOC` |
| 출원번호 | `10-2014-0022331` |
| 정규화 출원번호 | `KR1020140022331` |
| 공개번호 | `10-2015-0101093` |
| 출원일 | 2014-02-26 |
| 공개일 | 2015-09-03 |
| 청구항 수 | 2 |
| 도면 수 | 7 |
| 대표도면 형식 | TIFF |
| 전체 도면 형식 | TIFF |
| 본문 문단번호 | `0001`~`0048` |
| 초록 문단번호 | `0001a` |
| 대표도면 문단번호 | `0002a` |

해당 문헌은 2020년 이전 공개문헌이므로 실제 초기 구축 대상에는 포함되지 않지만, XML Parser 개발 및 테스트용 Fixture로 활용할 수 있습니다.

## 2. KIPRIS XML Tag Mapping 후보

이번 샘플에서 다음과 같은 구체적인 XML Path를 확인할 수 있습니다.

| 표준 Field 또는 Metadata | XML Path |
|---|---|
| applicationNumber | `KR_Bibliographic/KR_ApplicationInformation/KR_ApplicationNumber` |
| applicationDate | `KR_Bibliographic/KR_ApplicationInformation/KR_ApplicationDate` |
| publicationNumber | `KR_Bibliographic/KR_OpenNumber` |
| publicationDate | `KR_Bibliographic/KR_OpenDate` |
| applicantName | `KR_Bibliographic/KR_Applicant/KR_ApplicantInformation/KR_ORGName` |
| applicantCountry | `KR_Bibliographic/KR_Applicant/KR_ApplicantInformation/KR_Country` |
| numberOfClaims | `KR_Bibliographic/KR_RequestInformation/KR_ClaimCount` |
| inventionTitle | `PatentCAFDOC/description/invention-title` |
| abstract | `PatentCAFDOC/abstract/summary` |
| allClaims | `PatentCAFDOC/claims/claim` |
| briefSummaryBackground | `PatentCAFDOC/description/background-art` |
| briefSummarySummary | `PatentCAFDOC/description/summary-of-invention` |
| detailedDescription | `PatentCAFDOC/description/description-of-embodiments` |
| technicalField | `PatentCAFDOC/description/technical-field` |
| citationInfo | `PatentCAFDOC/description/citation-list` |
| figureDescription | `PatentCAFDOC/description/description-of-drawings` |
| referenceNumerals | `PatentCAFDOC/description/reference-signs-list` |
| drawingPath 원천정보 | `PatentCAFDOC/drawings/figure/img` |
| thumbnailPath 원천정보 | `PatentCAFDOC/abstract/abstract-figure/p/img` |

`briefSummary`의 최종 Mapping은 Q64 답변을 받은 후 확정하겠습니다.

## 3. 명세서 Section별 문단 구조

이번 XML에서는 명세서가 다음과 같이 명확하게 구조화되어 있습니다.

| XML Section | 문단번호 | 문단 수 | 저장 위치 후보 |
|---|---|---:|---|
| technical-field | 0001 | 1 | 확장 Metadata |
| background-art | 0002~0005 | 4 | briefSummaryBackground |
| citation-list | 0006 | 1 | 확장 Metadata |
| tech-problem | 0007 | 1 | briefSummarySummary |
| tech-solution | 0008~0019 | 12 | briefSummarySummary |
| advantageous-effects | 0020 | 1 | briefSummarySummary |
| description-of-drawings | 0021 | 1 | 확장 Metadata |
| description-of-embodiments | 0022~0047 | 26 | detailedDescription |
| reference-signs-list | 0048 | 1 | 확장 Metadata |
| **합계** | **0001~0048** | **48** | |

특히 `summary-of-invention` 내부에는 다음 세 개의 하위 Section이 존재합니다.

```text
summary-of-invention
├── tech-problem
├── tech-solution
└── advantageous-effects
```

따라서 `briefSummarySummary`에 문단별 Text를 저장하면서, 별도 Metadata를 통해 각 문단의 원본 하위 Section을 보존하는 방식도 검토하겠습니다.

## 4. 이미지 처리 관련 확인사항

이번 XML을 통해 도면번호, 이미지 ID, 파일명, 이미지 형식 및 크기 관련 속성을 확보할 수 있다는 사실을 확인했습니다.

| 도면번호 | Image ID | 원본 파일명 | 형식 |
|---|---|---|---|
| FIG. 1 | i0001 | pat00001.tif | TIFF |
| FIG. 2 | i0002 | pat00002.tif | TIFF |
| FIG. 3 | i0003 | pat00003.tif | TIFF |
| FIG. 4 | i0004 | pat00004.tif | TIFF |
| FIG. 5 | i0005 | pat00005.tif | TIFF |
| FIG. 6 | i0006 | pat00006.tif | TIFF |
| FIG. 7 | i0007 | pat00007.tif | TIFF |
| 대표도면 | i0008 | P1020140022331.tif | TIFF |

이를 기반으로 Image Manifest에 다음 속성을 추가할 수 있습니다.

```json
{
  "figureNumber": "1",
  "sourceImageId": "i0001",
  "sourceFileName": "pat00001.tif",
  "sourceFormat": "tif",
  "sourceHeight": 199,
  "sourceWidth": 66,
  "isRepresentative": false
}
```

단, `he`, `wi` 속성의 실제 단위는 확인이 필요하므로 픽셀 크기로 단정하지 않겠습니다.

또한 XML에는 이미지의 상대 파일명만 존재하며 실제 이미지 Binary나 다운로드 URL은 포함되어 있지 않습니다. 따라서 전체 도면 파일을 어떻게 확보하는지는 Q57 답변과 함께 검토하겠습니다.

## 5. XML Parser 설계에 반영할 추가 사항

| ID | 확인 사항 | 향후 처리 정책 |
|---|---|---|
| KR-XML-001 | EUC-KR Encoding | 원본 Byte 기반 Encoding 검증 |
| KR-XML-002 | XML Stylesheet 선언 | 외부 Stylesheet 자동 로딩 금지 |
| KR-XML-003 | XML Comment 내부 임시 Tag | 실제 XML Element와 구분 |
| KR-XML-004 | `<br/>` Tag | 의미 있는 줄바꿈으로 변환 |
| KR-XML-005 | 문단번호 `num` 속성 | 원본 번호 보존 |
| KR-XML-006 | 청구항번호 `num` 속성 | 청구항 Key 생성에 활용 |
| KR-XML-007 | 영문 병기 발명의 명칭 | 원문 보존 및 언어별 분리 검토 |
| KR-XML-008 | 초록과 대표도면 분리 | abstract에 이미지 정보 혼입 방지 |
| KR-XML-009 | 하위 Section 구조 | 원본 Section 정보 보존 |
| KR-XML-010 | 인용문헌 `patcit` | Graph DB용 관계정보 추출 |
| KR-XML-011 | 구성요소 부호 설명 | 확장 Metadata 활용 |
| KR-XML-012 | 도면 파일명 참조 | Image Manifest 생성 |
| KR-XML-013 | 공개특허 Root Element | 문헌 종류 식별에 활용 |
| KR-XML-014 | IPC Main/Sub 구분 | IPC 정보로 보존, CPC와 혼동 금지 |

## 6. 중요한 확인사항: 한글 Encoding 깨짐

제공된 XML의 구조와 Tag는 정상적으로 식별할 수 있지만, 한글 본문은 상당 부분 깨져 있습니다.

```xml
<?xml version="1.0" encoding="EUC-KR"?>
```

원본 파일을 읽거나 복사하는 과정에서 문자 Encoding이 잘못 적용되었을 가능성이 있습니다.

실제 프로젝트에서는 다음 사항을 필수 요구사항으로 반영하겠습니다.

- HTTP 응답의 원본 Byte 보존
- XML 선언 및 실제 Encoding 검증
- EUC-KR, CP949, UTF-8 등 Encoding 처리
- 문자 손실을 유발하는 강제 변환 방지
- 한글 깨짐 감지 및 오류 상태 기록
- 원본 Byte를 이용한 재처리 지원
- 정상적으로 검증된 Text만 Canonical JSON에 적재

현재 입력된 샘플만으로도 **XML 구조 및 Tag Mapping 설계는 가능**하지만, 한글 본문의 정확한 복원이나 독립항·종속항 판별 정확도까지 검증할 수는 없습니다. 이를 위해서는 추후 원본 XML 파일이 필요합니다.

---

## 7. 현재 자료 수신 현황

| 인터뷰 항목 | 상태 |
|---|---|
| Q56 — KIPRIS XML 예시 | 수신 완료 |
| Q56 — USPTO XML 예시 | 입력 대기 |
| Q57~Q72 | 입력 대기 |
| PRD v0.5 통합 작성 | 전체 자료 수신 후 진행 |
| Python 구현 | 미착수 |

위에서 정리한 XML Mapping은 중간 분석 결과이며, 아직 최종 확정된 Parser 명세는 아닙니다.

**이어서 USPTO XML 예시를 입력해 주세요.** 이후 Q57~Q72 답변까지 모두 입력하시면 기존 PRD v0.1~v0.4의 확정 요구사항을 유지하면서 PRD v0.5에 통합 반영하겠습니다.

**Q56 — USPTO ODP XML 파일 예시의 첫 번째 부분을 정상적으로 수신했습니다.**

현재 입력된 내용은 `<us-patent-grant>`부터 `<description>` 내부의 문단번호 `0043`까지입니다.

이번 샘플에서 PRD v0.5에 반영할 중요한 특징들이 확인되었습니다.

| 구분 | 확인된 내용 |
|---|---|
| XML Root | `us-patent-grant` |
| DTD Version | `v4.7 2022-02-17` |
| 문헌 종류 | 등록특허(B2) |
| applicationNumber | US18338878 |
| publicationNumber | US20240117071A1 |
| publicationDate | 2024-04-11 |
| patentNumber | US12674003B2 |
| applicationDate | 2023-06-21 |
| grantDate | 2026-07-07 |
| 특허기간 연장 관련 값 | `us-term-extension`: 25 (PTA 의미 검증 필요) |
| cpcMain | `main-cpc` Tag로 명확하게 구분 |
| cpcFurther | `further-cpc` Tag로 명확하게 구분 |
| numberOfClaims | 27 |
| exemplaryClaim | 1 |
| numberOfFigures | 114 |
| numberOfDrawingSheets | 82 |
| 도면 이미지 참조 | D00000~D00082 |
| 명세서 구분 | Processing Instruction 및 `heading` Tag |
| 문단번호 | `p` 및 `li`의 `num` 속성 |
| 본문 내 화학구조식 | `chemistry/img` Tag |
| 아래첨자 | `sub` Tag |
| Family 관계 | `us-related-documents` |
| 특허 인용문헌 | `patcit` |
| 비특허 인용문헌 | `nplcit` |

특히 다음 사항은 기존 PRD를 보완하는 데 중요합니다.

- **CPC 분류:** `main-cpc`와 `further-cpc`가 명시적으로 구분되어 있으므로 XML 기반 추출이 가능합니다.
- **명세서 Section 구분:** KIPRIS와 달리 `<?BRFSUM ...?>` 등의 Processing Instruction과 `heading`을 함께 분석해야 합니다.
- **문단번호 처리:** `<p>`뿐 아니라 중첩된 `<li>`에도 독립적인 문단번호가 존재하므로, 중복 추출을 방지하는 Parsing 규칙이 필요합니다.
- **도면 수와 이미지 파일 수 구분:** 실제 도면 수 114개, 도면 Sheet 수 82개, XML 이미지 참조 83개가 서로 다릅니다. 이를 각각 구분하여 관리해야 합니다.
- **본문 내 이미지:** 일반 특허 도면뿐 아니라 화학구조식 등 본문의 의미를 구성하는 이미지도 존재합니다. `--image NO`인 경우에도 이러한 이미지의 참조정보를 보존하는 방안을 검토하겠습니다.
- **불완전 날짜:** 인용문헌의 `19970200`과 같이 일자가 없는 날짜는 임의로 보완하지 않고 원본 및 날짜 정밀도를 보존해야 합니다.
- **XML 유효성:** 일부 인용문헌에 이스케이프되지 않은 `<`, `&` 문자가 보입니다. 실제 원본 XML의 문제인지 복사 과정에서 발생한 것인지 구분하여 검증해야 합니다.

### 현재 자료 수신 현황

| 항목 | 상태 |
|---|---|
| Q56 — KIPRIS Plus XML | ✅ 수신 완료 |
| Q56 — USPTO ODP XML 첫 번째 부분 | ✅ 수신 완료 |
| Q56 — USPTO ODP XML 나머지 부분 | ⏳ 입력 대기 |
| Q57~Q72 인터뷰 답변 | ⏳ 입력 대기 |
| PRD v0.5 통합 작성 | 대기 |
| Python 코드 구현 | 미착수 |

현재 분석은 입력된 XML 일부에 대한 중간 확인이며, 실제 Parser 실행이나 전체 XML 유효성 검증은 수행하지 않았습니다.

**이어서 USPTO XML의 나머지 부분을 입력해 주세요.** 필요하다면 두 부분 이상으로 더 나누어 입력하셔도 됩니다. Q57~Q72 답변까지 모두 받은 후 통합 분석 및 PRD 작성을 진행하겠습니다.

제공하신 미국 특허 **US 12,674,003**의 명세서 및 청구항 1~27을 확인했습니다.

이 특허의 핵심은 항체 등의 당쇄(Glycan)를 산화한 후 PEG를 위치 특이적으로 접합하는 제조 방법이며, 특히 **구리 이온(Cu ion)을 포함하는 염의 존재하에서 당쇄를 산화하는 공정**이 독립청구항 1 및 16의 핵심 한정 요소입니다.

어떤 형태로 분석해 드릴까요?

- **특허 요약:** 기술적 과제, 해결 수단, 발명의 효과
- **청구항 분석:** 독립항 및 종속항별 필수 구성요소와 권리범위
- **핵심 기술 분석:** SAM, GAM, PEGylation, 당쇄 엔지니어링
- **실시예 분석:** 실시예 1~29의 실험 내용 및 정량적 결과
- **특허 회피 설계:** 필수 구성요소 및 대체 기술 검토
- **XML 데이터 정제:** 태그 제거, 본문·청구항·표·화학구조 참조 정보 분리
- **한글 번역:** 명세서 또는 청구항 번역

참고로, 현재 제공된 XML에는 화학구조식의 TIF·CDX·MOL 파일명만 포함되어 있고 실제 이미지 및 구조 데이터는 포함되어 있지 않습니다. 따라서 화학구조식 자체에 대한 정밀 분석에는 해당 원본 파일이 필요합니다.



# ==========================================================================================

현 단계까지의 요구사항을 **PRD Phase 1 확정본(Baseline)**으로 정리하고, 다음 단계인 **PRD Phase 2 — 상세 구현 및 운영 설계**를 진행하겠습니다.

다음 단계에서는 기존에 확정한 요구사항을 불필요하게 다시 질문하지 않고, 실제 개발에 필요한 미확정 사항을 중심으로 Q73부터 이어가겠습니다.

다만 기존 PRD 문서와 Q1~Q56의 전체 질문·답변 원문은 현재 조회되지 않았습니다. 따라서 확인 가능한 요구사항은 확정하고, 확인할 수 없는 기존 선택지의 의미는 임의로 해석하지 않겠습니다.

# Part 1. 현 단계 PRD 마무리

## 1. PRD 진행 상태

| 구분 | 상태 |
|---|---|
| 프로젝트 | 특허 데이터 수집·정규화·저장 시스템 |
| PRD 단계 | Phase 1 — 기본 요구사항 정의 |
| 요구사항 질의 | Q1~Q72 |
| 신규 요구사항 질의 | Q73부터 진행 |
| Phase 1 상태 | 부분 확정 및 기존 원문 대조 필요 |
| Phase 2 상태 | 상세 설계 진행 |
| 개발 착수 | 상세 설계 확정 후 |

## 2. 데이터 수집 및 처리 요구사항

현재 확인 가능한 내용을 기준으로 정리했습니다.

| 구분 | 요구사항 | 상태 |
|---|---|---|
| 국내 특허 데이터 | KIPRIS Plus API 활용 | 확정 |
| 미국 특허 데이터 | USPTO ODP API 활용 | 확정 |
| 미국 특허 명세서 | USPTO XML 구조 기반 파싱 | 검토 자료 확보 |
| 해외 특허 데이터 | 국가별 KIPRIS API 명세 적용 | Q70-D |
| 국내 CPC | `patentCpcInfo` API 추가 | 확정 |
| CPC 주·부분류 처리 | Q61-D 정책 적용 | 선택지 원문 확인 필요 |
| 국내 전체 도면 | Q57-B 정책 적용 | 선택지 원문 확인 필요 |
| 미국 전체 도면 | Q58-A 정책 적용 | 선택지 원문 확인 필요 |
| 임시 PDF 다운로드 | Q59-C 정책 적용 | 선택지 원문 확인 필요 |
| 삭제 청구항 | Q60-A 정책 적용 | 선택지 원문 확인 필요 |
| DB 적재 시점 | Q69-D 정책 적용 | 선택지 원문 확인 필요 |
| Production 이미지 설정 | Q68-B 정책 적용 | 선택지 원문 확인 필요 |

## 3. API 명세 확정 사항

### 3.1 USPTO ODP

검색 필드명을 다음과 같이 확정합니다.

```json
{
  "field": "applicationMetaData.earliestPublicationDate"
}
```

기존 `earlistPublicationDate` 표기는 오타로 처리합니다.

### 3.2 USPTO ODP Rate Limit

| 항목 | 확정값 |
|---|---|
| 적용 API 그룹 | Patent File Wrapper Documents API |
| 주간 호출 한도 | 1,200,000회 |
| 집계 범위 | 해당 그룹의 전체 하위 API |
| 초당 공식 호출 제한 | 미확인 |
| 주간 한도 초기화 기준 | 미확인 |

주간 호출 한도를 초당 제한으로 간주하지 않으며, 별도의 운영 정책을 Phase 2에서 정의합니다.

### 3.3 KIPRIS Plus CPC

```text
Method: GET

Base URL:
http://plus.kipris.or.kr/openapi/rest/

Service:
patUtiModInfoSearchSevice

Operation:
patentCpcInfo
```

입력 파라미터:

| 파라미터 | Type | Required |
|---|---|---|
| applicationNumber | String | Yes |
| accessKey | String | Yes |

응답 데이터:

| 원본 XML 태그 | 의미 |
|---|---|
| `resultCode` | API 결과 코드 |
| `resultMsg` | API 결과 메시지 |
| `patentCpcInfo` | 개별 CPC 정보 |
| `CooperativepatentclassificationNumber` | CPC 분류번호 |
| `CooperativepatentclassificationDate` | CPC 분류일자 |

CPC는 복수 분류를 지원하며, 원본 응답 순서를 보존하는 방향으로 설계합니다.

## 4. 저장장치 및 데이터베이스

| 항목 | 확정값 |
|---|---|
| 저장장치 | SSD |
| 현재 여유 공간 | 50GB |
| SQLite3 분할 모드 | `COUNTRY_YEAR` |
| DuckDB 분할 모드 | `COUNTRY_YEAR` |
| 초기 개발 목표 기간 | 1개월 |
| 초기 개발 목표 범위 | Q65-A |

50GB의 저장공간 제약은 단순 참고사항이 아니라, 다운로드·압축 해제·이미지 처리·DB 적재 과정에서 고려해야 할 시스템 제약조건으로 반영합니다.

## 5. 데이터 필드 의미 확정 관리

| 필드 | 적용 정책 |
|---|---|
| `applicantCountry` | Q62-A |
| `assigneeName` | Q63-C |
| `briefSummary` | Q64-D |
| `SerialNumber` | Q72-B |

기존 답변을 유지하며 Phase 2에서 데이터 스키마를 정의할 때 원래 선택지와 대조해야 합니다.

## 6. USPTO XML 파서 요구사항

제공된 미국 특허 XML 샘플을 기준으로 다음 구조를 상세 설계 대상에 포함합니다.

| XML 요소 | 처리 대상 |
|---|---|
| `description` | 발명의 상세한 설명 |
| `heading` | Section 제목 및 계층 |
| `p` | 문단 |
| `description-of-drawings` | 도면의 간단한 설명 |
| `figref` | 도면 참조 |
| `tables` | 표 |
| `chemistry` | 화학 구조식 |
| `img` | 이미지 및 화학식 파일 참조 |
| `sub`, `sup` | 아래첨자 및 위첨자 |
| `ul`, `li` | 계층형 목록 |
| `claims` | 전체 청구항 |
| `claim` | 개별 청구항 |
| `claim-text` | 청구항 본문 및 하위 구성 |
| `claim-ref` | 종속 청구항 참조 |
| `us-sequence-list-doc` | 서열 목록 파일 참조 |
| `us-chemistry` | CDX 및 MOL 파일 참조 |

특히 제공된 `US12674003` XML에는 일반 텍스트뿐 아니라 중첩 청구항, 화학 구조식, 표, 아미노산 서열, 도면 참조가 포함되어 있습니다.

따라서 단순 XML 태그 제거 방식이 아닌 **문서 구조와 원본 콘텐츠를 보존하는 파서**를 상세 설계 대상으로 설정합니다.

---

# Part 2. 다음 단계 PRD 작업 계획

Phase 2에서는 요구사항 정의를 실제 구현 가능한 수준으로 구체화합니다.

| 단계 | 상세 설계 영역 | 주요 산출물 |
|---|---|---|
| Phase 2.1 | 시스템 실행 및 수집 아키텍처 | 모듈 구조, 실행 방식 |
| Phase 2.2 | 데이터 수집 및 증분 업데이트 | 수집 정책, 체크포인트 |
| Phase 2.3 | 오류 처리 및 복구 | Retry, Resume, 오류 분류 |
| Phase 2.4 | 데이터 정규화 및 XML 파싱 | 필드 매핑, 파싱 규칙 |
| Phase 2.5 | 데이터베이스 상세 설계 | DDL, PK, Index, Partition |
| Phase 2.6 | 파일 및 이미지 관리 | 파일 경로, 압축, 용량 관리 |
| Phase 2.7 | 성능 및 병렬 처리 | Worker, Queue, Rate Limiter |
| Phase 2.8 | 설정 및 보안 | Config, API Key 관리 |
| Phase 2.9 | 테스트 및 데이터 검증 | 테스트 시나리오, 검증 기준 |
| Phase 2.10 | 배포 및 운영 | Production 전환, 운영 절차 |

---

# Part 3. PRD Phase 2.1~2.3 요구사항 질의

아래는 신규 설계 질의입니다. 각 질문에 권장 선택지를 표시했습니다. 기존 PRD에 이미 동일한 정책이 확정되어 있다면 기존 정책을 우선합니다.

## Q73. 특허 수집 작업의 실행 단위

특허 데이터 수집 작업을 어떤 단위로 관리할 것인가?

| 선택 | 내용 |
|---|---|
| A | 국가 단위 |
| B | 국가 + 연도 단위 |
| C | 국가 + 날짜 범위 단위 |
| D | 국가 + 날짜 범위 + 데이터 종류 단위 |

**권장: D**

DB의 `COUNTRY_YEAR` 분할 정책과 별개로 수집 작업을 세분화하면 부분 재수집 및 오류 복구에 유리합니다.

## Q74. 수집 실행 모드

| 선택 | 내용 |
|---|---|
| A | 최초 전체 수집만 지원 |
| B | 증분 수집만 지원 |
| C | 전체 수집 + 증분 수집 |
| D | 전체 수집 + 증분 수집 + 지정 범위 재수집 + 개별 특허 재수집 |

**권장: D**

## Q75. 수집 진행 상태 저장 방식

| 선택 | 내용 |
|---|---|
| A | 메모리에만 저장 |
| B | JSON 파일 |
| C | 국가별·연도별 특허 DB에 저장 |
| D | 별도의 관리용 SQLite3 DB에 저장 |

**권장: D**

특허 데이터 DB와 작업 관리 DB를 분리하면 전체 수집 작업의 상태를 통합 관리할 수 있습니다.

## Q76. 프로그램 비정상 종료 후 재실행

| 선택 | 내용 |
|---|---|
| A | 처음부터 재수집 |
| B | 마지막 수집 날짜부터 재시작 |
| C | 마지막 API 페이지부터 재시작 |
| D | 체크포인트와 개별 특허 처리 상태를 기준으로 미완료 작업만 재시작 |

**권장: D**

## Q77. API 오류 발생 시 재시도 정책

| 선택 | 내용 |
|---|---|
| A | 재시도하지 않음 |
| B | 고정 간격으로 3회 재시도 |
| C | Exponential Backoff 방식으로 재시도 |
| D | 오류 유형별 재시도 + Exponential Backoff + Jitter + Retry-After 적용 |

**권장: D**

인증 오류, 요청 파라미터 오류, 서버 오류, 네트워크 오류, 호출량 초과를 구분하여 처리합니다.

## Q78. 최대 API 재시도 횟수

| 선택 | 내용 |
|---|---|
| A | 3회 |
| B | 5회 |
| C | 10회 |
| D | API 및 오류 유형별 설정 가능, 기본값 5회 |

**권장: D**

## Q79. 최종 수집 실패 특허 처리

| 선택 | 내용 |
|---|---|
| A | 로그 기록 후 제외 |
| B | 전체 수집 작업 중단 |
| C | 실패 목록에 기록하고 나머지 작업 계속 |
| D | 실패 전용 Queue에 등록하고 별도 재처리 기능 제공 |

**권장: D**

## Q80. USPTO 주간 Rate Limit 운영 기준

공식 주간 한도 1,200,000회 대비 프로그램의 기본 호출량 상한을 설정합니다.

| 선택 | 비율 | 주간 호출 상한 |
|---|---:|---:|
| A | 100% | 1,200,000 |
| B | 95% | 1,140,000 |
| C | 90% | 1,080,000 |
| D | 80% | 960,000 |
| E | 설정 가능, 기본값 90% | 1,080,000 |

**권장: E**

실제 공식 한도 초기화 시점 및 별도 단기 호출 제한은 추가 확인이 필요합니다.

## Q81. API 호출 한도 도달 시 처리

| 선택 | 내용 |
|---|---|
| A | 프로그램 종료 |
| B | 사용자에게 경고 후 수집 중단 |
| C | 해당 API 작업만 일시 중지 |
| D | 해당 API 작업 일시 중지 + 다른 작업 계속 + 한도 복구 후 자동 재개 |

**권장: D**

## Q82. 중복 특허 수집 방지 방식

| 선택 | 내용 |
|---|---|
| A | 출원번호 기준 |
| B | 공개번호 기준 |
| C | 등록번호 기준 |
| D | 국가코드 + 문헌번호 + Kind Code 기준 |
| E | 출원 단위와 개별 특허 문헌 단위를 분리하여 각각 중복 관리 |

**권장: E**

동일 출원에 대한 공개공보, 등록공보, 정정공보 등을 구분하여 관리할 수 있습니다.

## Q83. 기존 특허 데이터 변경 시 처리

| 선택 | 내용 |
|---|---|
| A | 기존 데이터 유지 |
| B | 신규 데이터로 전체 덮어쓰기 |
| C | 변경된 필드만 업데이트 |
| D | 최신 데이터 업데이트 + 변경 이력 별도 저장 |
| E | 설정에 따라 C 또는 D 선택, 기본값 C |

**권장: E**

현재 SSD 여유 공간이 50GB라는 점을 고려했습니다.

## Q84. 원본 API 응답 보존 정책

| 선택 | 내용 |
|---|---|
| A | 파싱 후 즉시 삭제 |
| B | 모든 원본 응답 영구 보존 |
| C | 파싱 실패 응답만 보존 |
| D | 압축 보존 후 설정된 기간이 지나면 삭제 |
| E | 데이터 종류별 보존 정책 설정 가능 |

**권장: E**

원본 특허 XML, 검색 API 응답, 서지정보, CPC 응답 등에 서로 다른 보존 정책을 적용할 수 있도록 합니다.

## Q85. 데이터 저장공간 부족 시 처리

| 선택 | 내용 |
|---|---|
| A | 운영체제의 저장 오류 발생 시 중단 |
| B | 여유 공간 1GB 미만 시 중단 |
| C | 여유 공간 5GB 미만 시 중단 |
| D | 경고·수집 중단 임계값을 각각 설정 가능 |

**권장: D**

초기 기본값 제안:

| 구분 | 여유 공간 |
|---|---:|
| 정상 | 10GB 초과 |
| 경고 | 10GB 이하 |
| 신규 다운로드 중단 | 5GB 이하 |
| 안전 종료 검토 | 2GB 이하 |

## Q86. 저장공간 부족 시 자동 정리 범위

| 선택 | 내용 |
|---|---|
| A | 자동 삭제 금지 |
| B | 임시 다운로드 파일만 삭제 |
| C | 임시 파일 및 만료된 캐시 삭제 |
| D | 임시 파일·캐시·보존기간 만료 원본 삭제, DB 및 최종 산출물은 보호 |

**권장: D**

## Q87. 작업별 상태 관리 수준

| 선택 | 내용 |
|---|---|
| A | 성공 / 실패 |
| B | 대기 / 실행 / 성공 / 실패 |
| C | 수집·파싱·적재 상태 개별 관리 |
| D | 수집·파싱·검증·적재·이미지 처리 상태 개별 관리 |

**권장: D**

이미지 처리 실패로 인해 정상 수집된 특허 텍스트 전체를 다시 다운로드하는 문제를 방지할 수 있습니다.

## Q88. API 요청 및 작업 로그 관리

| 선택 | 내용 |
|---|---|
| A | 콘솔 출력만 |
| B | 텍스트 로그 파일 |
| C | 구조화된 JSON 로그 |
| D | 구조화된 JSON 로그 + 관리 DB에 작업 요약 저장 |

**권장: D**

## Q89. 로그 보존 기간

| 선택 | 내용 |
|---|---|
| A | 7일 |
| B | 30일 |
| C | 90일 |
| D | 설정 가능, 기본값 30일 |

**권장: D**

## Q90. 개별 특허 재처리 기능

| 선택 | 내용 |
|---|---|
| A | 미지원 |
| B | 개별 특허 전체 재수집 |
| C | 개별 특허의 특정 데이터만 재수집 |
| D | 재다운로드·재파싱·재검증·재적재·이미지 재처리를 개별 선택 가능 |

**권장: D**

---

# Part 4. 답변 양식

아래 양식을 복사하여 답변해 주시면 됩니다. 권장안은 미리 입력해 두었습니다.

Q73. 특허 수집 작업 실행 단위: D

Q74. 수집 실행 모드: D

Q75. 수집 진행 상태 저장 방식: D

Q76. 비정상 종료 후 재실행: D

Q77. API 오류 재시도 정책: D

Q78. 최대 API 재시도 횟수: D

Q79. 최종 수집 실패 특허 처리: D

Q80. USPTO 주간 Rate Limit 운영 기준: E

Q81. API 호출 한도 도달 시 처리: D

Q82. 중복 특허 수집 방지 방식: E

Q83. 기존 특허 데이터 변경 시 처리: E

Q84. 원본 API 응답 보존 정책: E

Q85. 데이터 저장공간 부족 시 처리: D

Q86. 저장공간 부족 시 자동 정리 범위: D

Q87. 작업별 상태 관리 수준: D

Q88. API 요청 및 작업 로그 관리: D

Q89. 로그 보존 기간: D

Q90. 개별 특허 재처리 기능: D

추가 요구사항:

모든 권장안에 동의한다면 **“Q73~Q90 모두 권장안 적용”**이라고 답변하셔도 됩니다.

# Part 5. 이후 진행 예정

Q73~Q90 확정 후에는 **Phase 2.4 — 데이터 정규화 및 XML 파서 상세 설계**를 Q91부터 진행하겠습니다.

특히 다음 설계에서는 실제 특허 데이터의 정확성을 좌우하는 항목을 중점적으로 다룰 예정입니다.

- 국가별 특허번호 정규화 및 Kind Code 관리
- 출원·공개·등록 문헌 간 관계 정의
- KIPRIS와 USPTO의 공통 데이터 스키마
- 명세서 Section 분리 및 문단번호 보존
- 독립·종속·삭제 청구항 처리
- 화학 구조식, 수학식, 표, 서열 목록 처리
- XML 내 이미지 참조와 실제 이미지 파일 연결
- HTML 및 Plain Text 변환 정책
- 원본 데이터와 정규화 데이터의 추적성 확보
- SQLite3 및 DuckDB의 테이블별 자료형 정의

**현재 작업의 제한사항:** 기존 PRD 전체 원문을 확보하지 못했으므로 Phase 1은 완전한 최종본이 아닌 부분 확정본입니다. Q73~Q90의 권장안, 저장공간 임계값, 상세 설계 단계 구분 역시 신규 제안이며 아직 확정 요구사항으로 간주하지 않습니다. 기존 PRD 파일 및 소스 코드는 변경하지 않았습니다.

# ==========================================================================================

Q73~Q90의 모든 권장안을 **확정 요구사항(Confirmed)**으로 반영합니다. 이제 **Phase 2.4 — 데이터 정규화 및 XML 파서 상세 설계**를 진행하겠습니다.

# 1. PRD 진행 현황

| 단계 | 설계 영역 | 상태 |
|---|---|---|
| Phase 1 | 기본 요구사항 정의(Q1~Q72) | 기존 원문 대조 필요 |
| Phase 2.1 | 시스템 실행 및 수집 아키텍처 | 확정 |
| Phase 2.2 | 데이터 수집 및 증분 업데이트 | 확정 |
| Phase 2.3 | 오류 처리 및 복구 | 확정 |
| Phase 2.4 | 데이터 정규화 및 XML 파싱 | **진행 중** |
| Phase 2.5 | 데이터베이스 상세 설계 | 예정 |
| Phase 2.6 | 파일 및 이미지 관리 | 예정 |
| Phase 2.7 | 성능 및 병렬 처리 | 예정 |
| Phase 2.8 | 설정 및 보안 | 예정 |
| Phase 2.9 | 테스트 및 데이터 검증 | 예정 |
| Phase 2.10 | 배포 및 운영 | 예정 |

## 1.1 Q73~Q90 확정 요구사항

| ID | 항목 | 확정 정책 |
|---|---|---|
| Q73 | 작업 실행 단위 | 국가 + 날짜 범위 + 데이터 종류 |
| Q74 | 실행 모드 | 전체·증분·범위 지정·개별 특허 수집 |
| Q75 | 진행 상태 저장 | 별도의 관리용 SQLite3 DB |
| Q76 | 비정상 종료 복구 | 체크포인트 기반 미완료 작업 재개 |
| Q77 | API 재시도 | 오류 유형별 Backoff + Jitter + Retry-After |
| Q78 | 재시도 횟수 | 설정 가능, 기본 5회 |
| Q79 | 최종 실패 처리 | 실패 전용 Queue 및 재처리 |
| Q80 | USPTO 주간 호출 상한 | 설정 가능, 기본 1,080,000회 |
| Q81 | 호출 한도 도달 | 해당 API 일시 중지 및 자동 재개 |
| Q82 | 중복 관리 | 출원 단위와 문헌 단위 분리 |
| Q83 | 데이터 업데이트 | 설정 가능, 기본 변경 필드만 업데이트 |
| Q84 | 원본 응답 보존 | 데이터 종류별 설정 |
| Q85 | 저장공간 관리 | 단계별 임계값 설정 |
| Q86 | 자동 정리 | 임시 파일·캐시·보존기간 만료 원본 |
| Q87 | 작업 상태 | 수집·파싱·검증·적재·이미지 처리 분리 |
| Q88 | 로그 | JSON 로그 + 관리 DB 작업 요약 |
| Q89 | 로그 보존 | 설정 가능, 기본 30일 |
| Q90 | 개별 특허 재처리 | 처리 단계별 선택 실행 |

## 1.2 초기 운영 기본값

| 설정 항목 | 기본값 |
|---|---:|
| SSD 현재 여유 공간 | 50GB |
| SQLite3 Partition Mode | `COUNTRY_YEAR` |
| DuckDB Partition Mode | `COUNTRY_YEAR` |
| API 최대 재시도 횟수 | 5회 |
| USPTO 공식 주간 호출 한도 | 1,200,000회 |
| USPTO 운영 주간 호출 상한 | 1,080,000회 |
| USPTO 호출 여유분 | 120,000회 |
| 로그 보존 기간 | 30일 |
| 저장공간 경고 | 10GB 이하 |
| 신규 다운로드 중단 | 5GB 이하 |
| 안전 종료 검토 | 2GB 이하 |

---

# 2. Phase 2.4 — 데이터 정규화 및 XML 파서 상세 설계

이번 단계에서는 KIPRIS Plus와 USPTO ODP에서 제공하는 서로 다른 형식의 특허 데이터를 공통 구조로 변환하는 정책을 정의합니다.

특히 앞서 제공한 `US12674003` XML 샘플을 주요 파서 설계 및 테스트 사례로 활용합니다.

## 2.1 데이터 처리 아키텍처

다음과 같은 처리 구조를 제안합니다.

```text
KIPRIS Plus API                 USPTO ODP API
       │                              │
       ▼                              ▼
KIPRIS Data Adapter             USPTO Data Adapter
       │                              │
       └──────────────┬───────────────┘
                      ▼
              Raw Data Handler
                      │
                      ▼
              Country-specific Parser
                      │
                      ▼
               Data Normalizer
                      │
                      ▼
               Common Data Model
                      │
                      ▼
               Data Validator
                      │
                      ▼
                 DB Writer
                ┌─────┴─────┐
                ▼           ▼
             SQLite3      DuckDB
```

국가별 API 호출 및 파싱 로직은 분리하고, 정규화 이후의 데이터 검증과 DB 적재 로직은 공통화하는 구조입니다.

# 3. Phase 2.4 요구사항 질의(Q91~Q120)

## A. 특허 식별자 및 데이터 정규화

### Q91. 특허번호 원본 보존 방식

| 선택 | 내용 |
|---|---|
| A | API 원본 특허번호만 저장 |
| B | 정규화된 특허번호만 저장 |
| C | 원본 특허번호와 정규화된 특허번호 모두 저장 |

**권장: C**

검색 및 중복 확인에는 정규화된 번호를 사용하고, 원본 API와의 데이터 대조에는 원본 번호를 사용합니다.

### Q92. 특허 문헌 고유 식별자 생성 방식

| 선택 | 내용 |
|---|---|
| A | 출원번호 |
| B | 공개번호 또는 등록번호 |
| C | UUID |
| D | 국가코드 + 문헌번호 + Kind Code |
| E | D 방식의 업무 식별자와 내부 DB용 ID를 함께 사용 |

**권장: E**

예시:

```text
documentKey = US:12674003:B2
documentId  = 내부 DB 식별자
```

### Q93. 출원 단위와 문헌 단위의 관계

| 선택 | 내용 |
|---|---|
| A | 하나의 테이블에서 모두 관리 |
| B | 출원 테이블과 문헌 테이블 분리 |
| C | 출원·문헌 테이블 분리 및 관계 테이블 추가 |

**권장: C**

공개공보, 등록공보, 정정공보 및 관련 출원 관계를 관리할 수 있도록 합니다.

### Q94. Kind Code 처리

| 선택 | 내용 |
|---|---|
| A | 저장하지 않음 |
| B | 원본 Kind Code만 저장 |
| C | 원본 Kind Code와 정규화된 문헌 유형 저장 |

**권장: C**

| Kind Code 예시 | 정규화 문헌 유형 예시 |
|---|---|
| US A1 | APPLICATION_PUBLICATION |
| US B1 | GRANT |
| US B2 | GRANT |
| KR A | APPLICATION_PUBLICATION |
| KR B1 | GRANT |

국가별 Kind Code 매핑은 별도로 관리합니다.

### Q95. 날짜 데이터 정규화

| 선택 | 내용 |
|---|---|
| A | API 원본 문자열 |
| B | `YYYYMMDD` |
| C | `YYYY-MM-DD` |
| D | 논리적 표준은 `YYYY-MM-DD`, DB별 적합한 자료형 사용 |

**권장: D**

SQLite3에서는 ISO 날짜 문자열, DuckDB에서는 `DATE` 자료형을 기본으로 검토합니다.

### Q96. 누락 데이터 처리

| 선택 | 내용 |
|---|---|
| A | 빈 문자열 |
| B | `NULL` |
| C | 기본값으로 치환 |
| D | `NULL` 저장 및 필요 시 누락 원인 별도 기록 |

**권장: D**

데이터가 없는 경우와 API 호출 실패로 데이터를 확보하지 못한 경우를 구분합니다.

### Q97. 원본에 없는 신규 필드 발견 시 처리

| 선택 | 내용 |
|---|---|
| A | 무시 |
| B | 로그만 기록 |
| C | 별도의 JSON 필드에 저장 |
| D | JSON 필드에 저장하고 스키마 변경 검토 대상으로 등록 |

**권장: D**

---

## B. 특허 명세서 구조 및 XML 파싱

### Q98. 명세서 저장 형식

| 선택 | 내용 |
|---|---|
| A | Plain Text |
| B | HTML |
| C | XML |
| D | Plain Text + HTML |
| E | Plain Text + HTML + 원본 XML 보존 정책 연동 |

**권장: E**

Plain Text는 검색 및 분석에 사용하고, HTML은 표·수식·이미지가 포함된 명세서 재현에 사용합니다.

### Q99. 명세서 Section 분리 방식

| 선택 | 내용 |
|---|---|
| A | 전체 명세서를 하나의 문자열로 저장 |
| B | 주요 Section만 분리 |
| C | 모든 Section을 개별 레코드로 저장 |
| D | 모든 Section과 하위 Section을 계층형으로 저장 |

**권장: D**

제공된 USPTO XML의 경우 다음과 같은 계층 구조를 처리할 수 있습니다.

```text
DETAILED DESCRIPTION
 ├─ I. Definitions
 ├─ II. Binding Polypeptides
 ├─ III. N-Linked Glycans
 ├─ IV. Immunological Effector Functions
 ├─ V. Effector Moieties
 │   ├─ a) Therapeutic Effector Moieties
 │   ├─ b) Diagnostic Effector Moieties
 │   └─ ...
 └─ EXAMPLES
     ├─ Example 1
     ├─ Example 2
     └─ ...
```

### Q100. 국가별 Section 명칭 정규화

| 선택 | 내용 |
|---|---|
| A | 원본 Section 명칭만 저장 |
| B | 공통 Section 명칭으로 변환 |
| C | 원본 명칭과 공통 Section 유형 모두 저장 |

**권장: C**

공통 Section 유형 예시:

| 공통 유형 | 설명 |
|---|---|
| TECHNICAL_FIELD | 기술분야 |
| BACKGROUND | 배경기술 |
| SUMMARY | 발명의 개요 |
| BRIEF_DESCRIPTION_OF_DRAWINGS | 도면의 간단한 설명 |
| DETAILED_DESCRIPTION | 발명의 상세한 설명 |
| EXAMPLES | 실시예 |
| OTHER | 기타 Section |

기존 Q64에서 확정한 `briefSummary` 정의는 원문 대조 후 우선 적용합니다.

### Q101. 명세서 문단번호 보존

| 선택 | 내용 |
|---|---|
| A | 문단번호 제거 |
| B | 문단번호를 본문에 포함 |
| C | 문단번호를 별도 필드로 저장 |
| D | 원본 문단 ID, 문단번호, 문단 순서를 모두 저장 |

**권장: D**

제공된 XML:

```xml
<p id="p-0038" num="0044">
    In an embodiment, ...
</p>
```

정규화 예시:

```json
{
  "paragraphId": "p-0038",
  "paragraphNumber": "0044",
  "paragraphOrder": 1,
  "text": "In an embodiment, ..."
}
```

`paragraphOrder`는 예시 값이며 실제 문서 내 순서로 계산합니다.

### Q102. 명세서 내 위첨자·아래첨자 처리

| 선택 | 내용 |
|---|---|
| A | 태그 및 서식 제거 |
| B | Unicode 문자로 변환 |
| C | HTML 태그 유지 |
| D | HTML 태그 유지 및 Plain Text용 변환 별도 수행 |

**권장: D**

| 원본 XML | HTML | Plain Text 예시 |
|---|---|---|
| `NH<sub>2</sub>` | NH₂ | NH2 |
| `10<sup>−6</sup>` | 10⁻⁶ | 10^-6 |
| `C<sub>16</sub>H<sub>32</sub>` | C₁₆H₃₂ | C16H32 |

### Q103. 명세서 내 목록 처리

| 선택 | 내용 |
|---|---|
| A | 일반 텍스트로 변환 |
| B | 목록 기호만 유지 |
| C | 목록의 계층 구조 유지 |
| D | HTML 계층 구조와 Plain Text 목록 표현 모두 유지 |

**권장: D**

### Q104. 명세서 내 도면 참조 처리

| 선택 | 내용 |
|---|---|
| A | 일반 텍스트로만 저장 |
| B | 도면번호 추출 |
| C | 도면번호 추출 및 실제 도면 데이터와 연결 |
| D | 원본 표현 보존 + 도면번호 추출 + 실제 도면 연결 |

**권장: D**

`FIGS. 1A-1C`와 같은 복수 도면 및 범위 표현도 처리 대상으로 포함합니다.

### Q105. XML에 정의되지 않은 태그 처리

| 선택 | 내용 |
|---|---|
| A | 태그와 내용 모두 제거 |
| B | 내부 텍스트만 추출 |
| C | 원본 XML을 유지 |
| D | 내부 텍스트 추출 + 원본 구조 보존 + 미지원 태그 로그 기록 |

**권장: D**

---

## C. 청구항 상세 파싱

### Q106. 청구항 저장 단위

| 선택 | 내용 |
|---|---|
| A | 전체 청구항을 하나의 문자열로 저장 |
| B | 개별 청구항 단위 저장 |
| C | 개별 청구항 및 전체 청구항 텍스트 저장 |
| D | 개별 청구항 + 전체 텍스트 조회 지원 + 청구항 관계 관리 |

**권장: D**

전체 청구항 텍스트는 개별 청구항으로부터 재구성하여 불필요한 중복 저장을 최소화합니다.

### Q107. 독립항·종속항 판별

| 선택 | 내용 |
|---|---|
| A | 구분하지 않음 |
| B | API 제공 정보만 활용 |
| C | 청구항 텍스트 분석 |
| D | API 및 XML 구조 우선, 텍스트 분석 보완 |

**권장: D**

### Q108. 청구항 종속 관계 저장

| 선택 | 내용 |
|---|---|
| A | 종속 여부만 저장 |
| B | 참조 청구항 번호를 문자열로 저장 |
| C | 참조 청구항 번호를 JSON 배열로 저장 |
| D | 별도 청구항 관계 테이블로 저장 |

**권장: D**

제공된 USPTO XML에서는 다음과 같은 종속 관계가 확인됩니다.

| 청구항 | 직접 참조 청구항 | 유형 |
|---:|---:|---|
| 1 | 없음 | 독립항 |
| 2 | 1 | 종속항 |
| 11 | 1 | 종속항 |
| 12 | 11 | 종속항 |
| 16 | 없음 | 독립항 |
| 17 | 16 | 종속항 |
| 18 | 17 | 종속항 |
| 19 | 18 | 종속항 |
| 20 | 19 | 종속항 |

청구항 20과 같은 다단계 종속 관계도 추적할 수 있도록 합니다.

### Q109. 복수 종속 청구항 처리

| 선택 | 내용 |
|---|---|
| A | 첫 번째 참조 청구항만 저장 |
| B | 모든 참조 청구항 저장 |
| C | 모든 참조 청구항 및 AND/OR 관계 보존 |

**권장: C**

관계가 명확하게 판별되지 않는 경우 원문을 유지하고 미확정 상태로 처리합니다.

### Q110. 중첩된 `claim-text` 처리

| 선택 | 내용 |
|---|---|
| A | 최상위 텍스트만 추출 |
| B | 모든 하위 텍스트를 단순 연결 |
| C | 계층과 순서를 보존하여 변환 |
| D | 계층·순서·줄바꿈·수식·이미지 참조 모두 보존 |

**권장: D**

제공된 XML의 청구항 1, 15, 16처럼 `claim-text`가 중첩되는 경우에 대응합니다. 상위 노드와 하위 노드를 중복 추출하지 않도록 해야 합니다.

### Q111. 청구항 분석용 파생 데이터

| 선택 | 내용 |
|---|---|
| A | 청구항 본문만 저장 |
| B | 독립항 및 종속항 개수 추가 |
| C | 청구항별 길이 및 종속 깊이 추가 |
| D | 독립항 수·종속항 수·전체 청구항 수·종속 깊이 등 계산 지원 |

**권장: D**

삭제 청구항의 집계 여부는 기존 Q60-A 정책과 일치하도록 정의합니다.

---

## D. 화학식·수학식·표·이미지 처리

### Q112. 화학 구조식 처리

| 선택 | 내용 |
|---|---|
| A | 화학식 이미지 무시 |
| B | 이미지 파일명만 저장 |
| C | 이미지 확보 및 본문 위치 연결 |
| D | 이미지·본문 위치·화학식 ID·CDX/MOL 참조정보 보존 |

**권장: D**

제공된 `US12674003`에는 `CHEM-US-00001`부터 `CHEM-US-00107`까지 화학식 파일 참조가 존재합니다.

```xml
<us-chemistry
    idref="CHEM-US-00098"
    cdx-file="US12674003-20260707-C00098.CDX"
    mol-file="US12674003-20260707-C00098.MOL"/>
```

실제 CDX/MOL 파일 확보 여부와 참조정보 보존 여부는 구분합니다.

### Q113. 수학식 처리

| 선택 | 내용 |
|---|---|
| A | 일반 텍스트로 변환 |
| B | 이미지로 저장 |
| C | 원본 MathML 또는 수식 구조 보존 |
| D | 원본 구조·텍스트·이미지 중 제공되는 형식을 보존 |

**권장: D**

### Q114. 특허 명세서 내 표 처리

| 선택 | 내용 |
|---|---|
| A | 일반 텍스트로 변환 |
| B | HTML Table로 변환 |
| C | 구조화된 JSON으로 변환 |
| D | HTML Table + 구조화된 JSON 변환 지원 |

**권장: D**

다음 요소를 처리 대상으로 포함합니다.

- 행 및 열 병합
- 다중 헤더
- 표 제목과 번호
- 표 내부 화학식 및 이미지
- 각주
- 하나의 표에 여러 `tgroup`이 존재하는 구조

### Q115. 서열 목록(Sequence Listing) 처리

| 선택 | 내용 |
|---|---|
| A | 무시 |
| B | 파일명 및 참조정보만 저장 |
| C | 서열 목록 파일 다운로드 |
| D | 참조정보 저장 + 파일 다운로드 및 상세 파싱 여부 설정 가능 |

**권장: D**

초기 1개월 개발 범위에서는 참조정보 보존을 기본으로 하고, ST.25/ST.26 상세 파싱은 선택 기능으로 제안합니다.

### Q116. 본문 내 이미지 참조 처리

| 선택 | 내용 |
|---|---|
| A | 이미지 파일명만 유지 |
| B | HTML 이미지 태그 생성 |
| C | 이미지 관리 데이터와 연결 |
| D | 이미지 관리 데이터 연결 + HTML 렌더링 + 누락 상태 관리 |

**권장: D**

실제 이미지 다운로드 여부는 기존 Q57~Q59 및 Q68의 정책을 따릅니다.

### Q117. 이미지 파일 미확보 시 처리

| 선택 | 내용 |
|---|---|
| A | 해당 특허 전체를 실패 처리 |
| B | 이미지 참조 삭제 |
| C | 이미지 누락 표시 후 텍스트 저장 |
| D | 이미지 누락 표시 + 텍스트 저장 + 이미지 별도 재처리 Queue 등록 |

**권장: D**

---

## E. 데이터 검증 및 추적성

### Q118. 파서 버전 관리

| 선택 | 내용 |
|---|---|
| A | 버전 관리하지 않음 |
| B | 프로그램 전체 버전만 저장 |
| C | 국가별 파서 버전 저장 |
| D | 국가별 파서 버전 + 정규화 스키마 버전 저장 |

**권장: D**

파서가 개선된 이후 과거 특허 데이터의 재처리 필요 여부를 판단할 수 있도록 합니다.

### Q119. 데이터 무결성 검증

| 선택 | 내용 |
|---|---|
| A | 필수 필드 존재 여부만 확인 |
| B | 필수 필드 및 자료형 검증 |
| C | 필드·자료형·데이터 관계 검증 |
| D | C + 청구항·도면·화학식 참조 무결성 검증 |

**권장: D**

검증 결과는 오류와 경고로 구분하고, 이미지 누락 등 복구 가능한 문제는 특허 전체의 적재 실패와 구분합니다.

### Q120. 데이터 원본 추적성

| 선택 | 내용 |
|---|---|
| A | 수집일시만 저장 |
| B | 수집일시 및 API 이름 저장 |
| C | 수집일시·API 이름·원본 식별자 저장 |
| D | C + 원본 해시·파서 버전·정규화 버전·처리 작업 ID 저장 |

**권장: D**

API Key와 인증정보는 원본 요청 정보 및 로그에 기록하지 않습니다.

---

# 4. Phase 2.4 파서 테스트 기준

제공된 `US12674003` XML을 초기 복합 문서 테스트 사례로 활용하는 것을 제안합니다.

| 테스트 항목 | 예상 검증 대상 |
|---|---|
| 청구항 수 | 27개 |
| 독립 청구항 | 1번, 16번 |
| 종속 청구항 | 25개 |
| 화학식 참조 ID | 107개 |
| 도면 설명 | FIG. 1~81 및 하위 도면 |
| 실시예 | Example 1~29 |
| 서열 목록 | ST.26 XML 참조 |
| 중첩 청구항 | 지원 |
| 위첨자 및 아래첨자 | 지원 |
| 복합 표 구조 | 지원 |
| CDX/MOL 참조 | 지원 |
| 다단계 청구항 종속 관계 | 지원 |
| 명세서 Section 계층 | 지원 |
| 이미지와 본문 연결 | 지원 |

위 수치는 제공된 XML 텍스트에 근거한 예상 테스트 기준입니다. 실제 파서 실행 결과나 이미지 파일 확보 결과는 아닙니다.

# 5. 답변 양식

아래 권장안을 기본값으로 제시합니다.

Q91. 특허번호 원본 보존 방식: C
Q92. 특허 문헌 고유 식별자 생성 방식: E
Q93. 출원 단위와 문헌 단위의 관계: C
Q94. Kind Code 처리: C
Q95. 날짜 데이터 정규화: D
Q96. 누락 데이터 처리: D
Q97. 원본에 없는 신규 필드 발견 시 처리: D
Q98. 명세서 저장 형식: E
Q99. 명세서 Section 분리 방식: D
Q100. 국가별 Section 명칭 정규화: C
Q101. 명세서 문단번호 보존: D
Q102. 명세서 내 위첨자·아래첨자 처리: D
Q103. 명세서 내 목록 처리: D
Q104. 명세서 내 도면 참조 처리: D
Q105. XML에 정의되지 않은 태그 처리: D
Q106. 청구항 저장 단위: D
Q107. 독립항·종속항 판별: D
Q108. 청구항 종속 관계 저장: D
Q109. 복수 종속 청구항 처리: C
Q110. 중첩된 claim-text 처리: D
Q111. 청구항 분석용 파생 데이터: D
Q112. 화학 구조식 처리: D
Q113. 수학식 처리: D
Q114. 특허 명세서 내 표 처리: D
Q115. 서열 목록 처리: D
Q116. 본문 내 이미지 참조 처리: D
Q117. 이미지 파일 미확보 시 처리: D
Q118. 파서 버전 관리: D
Q119. 데이터 무결성 검증: D
Q120. 데이터 원본 추적성: D

추가 요구사항:

모든 권장안에 동의한다면 이전과 동일하게 **“Q91~Q120 모두 권장안 적용”**이라고 답변하시면 됩니다.

---

# 6. 다음 단계 예고

Q91~Q120 확정 이후에는 **Phase 2.5 — 데이터베이스 상세 설계(Q121~)**를 진행합니다.

다음 단계의 주요 설계 대상은 다음과 같습니다.

| 설계 대상 | 주요 내용 |
|---|---|
| Common Data Model | 전체 공통 데이터 모델 |
| ERD | 테이블 간 관계 정의 |
| Data Dictionary | 필드명·자료형·정의·원본 매핑 |
| SQLite3 DDL | 테이블·인덱스·제약조건 |
| DuckDB DDL | 분석용 테이블·자료형·제약조건 |
| Partition | `COUNTRY_YEAR` 상세 기준 |
| Primary Key | 고유 식별자 및 중복 방지 |
| Upsert | 증분 수집 및 업데이트 |
| Transaction | 적재 원자성 및 복구 |
| DB Synchronization | SQLite3와 DuckDB 간 정합성 |
| Storage Optimization | 50GB 저장공간 제약 대응 |
| Schema Migration | 스키마 변경 및 버전 관리 |

**현재 확정 범위는 Q90까지입니다.** Q91~Q120과 신규 데이터 모델은 설계 제안이며, 기존 Q1~Q72 원문 대조는 여전히 필요합니다. 또한 실제 PRD 파일이나 소스 코드는 아직 변경하지 않았습니다.

# ==========================================================================================

Q91~Q120의 권장안을 모두 **확정 요구사항(Confirmed)**으로 반영하고, Phase 2.4 설계를 마무리합니다.

이어서 **Phase 2.5 — 데이터베이스 상세 설계(Database Detailed Design)**를 진행하겠습니다.

# 1. PRD 진행 현황

| 단계 | 설계 영역 | 상태 |
|---|---|---|
| Phase 1 | 기본 요구사항 정의(Q1~Q72) | 기존 확정 원문 대조 필요 |
| Phase 2.1 | 시스템 실행 및 수집 아키텍처 | 확정 |
| Phase 2.2 | 데이터 수집 및 증분 업데이트 | 확정 |
| Phase 2.3 | 오류 처리 및 복구 | 확정 |
| Phase 2.4 | 데이터 정규화 및 XML 파싱 | **확정 완료** |
| Phase 2.5 | 데이터베이스 상세 설계 | **진행 중** |
| Phase 2.6 | 파일 및 이미지 관리 | 예정 |
| Phase 2.7 | 성능 및 병렬 처리 | 예정 |
| Phase 2.8 | 설정 및 보안 | 예정 |
| Phase 2.9 | 테스트 및 데이터 검증 | 예정 |
| Phase 2.10 | 배포 및 운영 | 예정 |

## 1.1 Phase 2.4 확정 요구사항

| ID | 항목 | 확정 정책 |
|---|---|---|
| Q91 | 특허번호 | 원본 및 정규화 번호 모두 저장 |
| Q92 | 문헌 식별자 | 업무 식별자와 내부 DB 식별자 병행 |
| Q93 | 출원·문헌 관계 | 개별 테이블 및 관계 테이블 |
| Q94 | Kind Code | 원본 및 정규화 유형 저장 |
| Q95 | 날짜 | ISO 8601 기반, DB별 자료형 적용 |
| Q96 | 누락 데이터 | NULL 및 누락 원인 관리 |
| Q97 | 신규 필드 | JSON 보존 및 스키마 변경 검토 |
| Q98 | 명세서 | Plain Text + HTML + 원본 XML 보존 정책 연동 |
| Q99 | Section | 계층형 구조 |
| Q100 | Section 명칭 | 원본 명칭 및 공통 유형 |
| Q101 | 문단번호 | 원본 ID·번호·순서 보존 |
| Q102 | 위첨자·아래첨자 | HTML 및 Plain Text 개별 처리 |
| Q103 | 목록 | HTML 계층 구조 및 텍스트 표현 유지 |
| Q104 | 도면 참조 | 원본 표현·도면번호·실제 도면 연결 |
| Q105 | 미지원 XML 태그 | 텍스트 추출·원본 구조 보존·로그 |
| Q106 | 청구항 | 개별 저장·전체 조회·관계 관리 |
| Q107 | 독립항·종속항 | XML 구조 우선, 텍스트 분석 보완 |
| Q108 | 청구항 종속 관계 | 별도 관계 테이블 |
| Q109 | 복수 종속항 | 전체 참조 및 AND/OR 관계 |
| Q110 | 중첩 청구항 | 계층·순서·줄바꿈·수식·이미지 보존 |
| Q111 | 청구항 파생 데이터 | 개수·길이·종속 깊이 등 계산 |
| Q112 | 화학 구조식 | 이미지·위치·ID·CDX/MOL 참조 |
| Q113 | 수학식 | 제공되는 원본 구조·텍스트·이미지 보존 |
| Q114 | 표 | HTML Table + 구조화 JSON |
| Q115 | 서열 목록 | 참조 보존 및 다운로드·파싱 설정 |
| Q116 | 본문 이미지 | 데이터 연결·HTML 렌더링·누락 관리 |
| Q117 | 이미지 미확보 | 텍스트 적재 및 별도 재처리 Queue |
| Q118 | 파서 버전 | 국가별 파서 및 정규화 스키마 버전 |
| Q119 | 무결성 검증 | 필드·자료형·관계·참조 검증 |
| Q120 | 원본 추적성 | 수집 정보·해시·버전·작업 ID |

---

# 2. Phase 2.5 — 데이터베이스 상세 설계

## 2.1 설계 목표

현재까지 확정된 요구사항을 기준으로 다음 목표를 설정합니다.

- SQLite3와 DuckDB 동시 지원
- 두 DB 모두 `COUNTRY_YEAR` 분할 방식 기본 적용
- 국가별 특허 데이터의 공통 스키마 적용
- 출원·공개·등록 문헌의 독립적인 관리
- 특허 전문 검색 및 대규모 통계 분석 지원
- 증분 업데이트 및 장애 발생 시 복구
- SSD 여유 공간 50GB 제약 대응
- 향후 신규 국가 및 데이터 항목 확장
- 원본 데이터 추적 및 재처리 지원
- 수집 시스템과 향후 특허 분석 시스템의 분리

## 2.2 권장 데이터베이스 아키텍처

SQLite3는 개별 특허 조회 및 데이터 관리에, DuckDB는 대량 특허 분석에 최적화하는 구조를 제안합니다.

```text
                  KIPRIS Plus / USPTO ODP
                            │
                            ▼
                     Data Collector
                            │
                            ▼
                       XML Parser
                            │
                            ▼
                   Common Data Model
                            │
                            ▼
                     Data Validator
                            │
                            ▼
                     Storage Manager
                            │
                 ┌──────────┴──────────┐
                 ▼                     ▼
              SQLite3                DuckDB
          Operational Store      Analytical Store
                 │                     │
                 ▼                     ▼
          개별 특허 조회           대량 특허 분석
          전문 검색               통계 분석
          데이터 수정             기술 동향 분석
          관계 조회               집계 및 Export

        ┌──────────────────────────────────┐
        │ Management SQLite3               │
        │                                  │
        │ Job / Queue / Checkpoint         │
        │ API Usage / Partition Registry   │
        │ Synchronization / Error History  │
        └──────────────────────────────────┘
```

| 구분 | SQLite3 | DuckDB |
|---|---|---|
| 주요 목적 | 데이터 관리 및 조회 | 대규모 분석 |
| 개별 특허 조회 | 적합 | 지원 |
| 대량 집계 | 지원 | 최적화 |
| 전문 검색 | FTS5 | 선택적 전문 검색 |
| 데이터 저장 | 행 기반 | 열 기반 |
| 기본 분할 | COUNTRY_YEAR | COUNTRY_YEAR |
| 증분 업데이트 | 지원 | 지원 |
| 트랜잭션 | 지원 | 지원 |
| CSV Export | 지원 | 지원 |
| Parquet Export | 별도 변환 | 직접 지원 |
| 운영 관리 DB | 사용 | 미사용 |

---

# 3. Common Data Model 초안

## 3.1 데이터베이스 테이블 구성

테이블을 기능별로 구분하여 설계합니다. 아래 테이블명은 논리 모델 기준이며, 최종 물리 스키마는 이번 단계의 요구사항 확정 후 정의합니다.

### A. 특허 기본정보

| 테이블명 | 역할 |
|---|---|
| `patent_application` | 특허 출원 단위 기본정보 |
| `patent_document` | 공개·등록·정정 등 문헌 단위 정보 |
| `patent_document_relation` | 문헌 간 관계 |
| `patent_application_relation` | 출원 간 관계 |
| `patent_title` | 발명의 명칭 |
| `patent_abstract` | 요약 |
| `patent_priority` | 우선권 정보 |
| `patent_family` | 특허 패밀리 정보 |
| `patent_family_member` | 패밀리 구성원 |

### B. 출원인 및 권리자 정보

| 테이블명 | 역할 |
|---|---|
| `patent_applicant` | 출원인 |
| `patent_assignee` | 양수인 및 권리자 관련 정보 |
| `patent_inventor` | 발명자 |
| `patent_agent` | 대리인 |
| `patent_examiner` | 심사관 |
| `party_master` | 정규화된 개인 및 기관 정보 |
| `party_alias` | 개인·기관 명칭 변형 정보 |

### C. 특허 분류정보

| 테이블명 | 역할 |
|---|---|
| `patent_ipc` | IPC 분류 |
| `patent_cpc` | CPC 분류 |
| `patent_uspc` | 미국 특허 분류 |
| `patent_other_classification` | 기타 국가별 분류 |
| `classification_master` | 분류코드 기준정보 |

### D. 명세서 및 청구항

| 테이블명 | 역할 |
|---|---|
| `patent_description` | 명세서 전체 조회용 정보 |
| `patent_section` | 명세서 Section 계층 |
| `patent_paragraph` | 명세서 문단 |
| `patent_claim` | 개별 청구항 |
| `patent_claim_relation` | 청구항 종속 관계 |
| `patent_claim_metrics` | 청구항 분석 지표 |
| `patent_table` | 명세서 및 청구항 내 표 |
| `patent_formula` | 화학식 및 수학식 |
| `patent_sequence_listing` | 서열 목록 참조정보 |

### E. 도면 및 파일

| 테이블명 | 역할 |
|---|---|
| `patent_drawing` | 도면 단위 정보 |
| `patent_drawing_reference` | 본문과 도면의 연결 |
| `patent_image` | 이미지 파일 메타데이터 |
| `patent_image_reference` | 본문과 이미지의 연결 |
| `patent_file` | XML·PDF·CDX·MOL 등 파일정보 |
| `patent_file_reference` | 파일과 문헌 구성요소 연결 |

### F. 인용 및 법적 상태

| 테이블명 | 역할 |
|---|---|
| `patent_citation` | 특허 인용 |
| `patent_non_patent_citation` | 비특허 문헌 인용 |
| `patent_legal_event` | 법적 상태 이벤트 |
| `patent_legal_status` | 현재 법적 상태 |
| `patent_transaction` | 출원 및 심사 관련 이력 |

### G. 데이터 추적 및 품질

| 테이블명 | 역할 |
|---|---|
| `patent_source` | 데이터 출처 |
| `patent_source_mapping` | 원본 필드 매핑 |
| `patent_data_version` | 데이터 버전 |
| `patent_validation_result` | 데이터 검증 결과 |
| `patent_extra_data` | 미정의 확장 필드 |

### H. 운영 관리 DB

| 테이블명 | 역할 |
|---|---|
| `job_master` | 수집 및 처리 작업 |
| `job_task` | 작업별 세부 처리 단위 |
| `job_checkpoint` | 작업 재개 지점 |
| `job_error` | 오류 이력 |
| `retry_queue` | 재처리 대상 |
| `api_usage` | API 호출량 |
| `api_rate_limit` | API 제한 정책 |
| `partition_registry` | 분할 DB 위치 및 상태 |
| `db_sync_queue` | DB 동기화 대상 |
| `db_sync_history` | DB 동기화 이력 |
| `schema_version` | DB 스키마 버전 |
| `migration_history` | 스키마 변경 이력 |
| `storage_usage` | 저장공간 사용량 |
| `system_config` | 운영 설정 |
| `parser_registry` | 파서 버전 및 지원 형식 |

모든 테이블을 초기 1개월 개발 범위에 구현하는 것은 아니며, 핵심 테이블과 확장 테이블을 구분할 예정입니다.

## 3.2 핵심 ERD

```text
patent_application
    │
    ├── patent_applicant
    ├── patent_inventor
    ├── patent_priority
    ├── patent_application_relation
    │
    └── patent_document
            │
            ├── patent_title
            ├── patent_abstract
            ├── patent_ipc
            ├── patent_cpc
            ├── patent_citation
            ├── patent_description
            │       │
            │       └── patent_section
            │               │
            │               └── patent_paragraph
            │
            ├── patent_claim
            │       │
            │       └── patent_claim_relation
            │
            ├── patent_drawing
            ├── patent_image
            ├── patent_formula
            ├── patent_table
            ├── patent_file
            └── patent_source
```

---

# 4. Phase 2.5 요구사항 질의(Q121~Q150)

## A. 데이터베이스 역할 및 동기화

### Q121. SQLite3와 DuckDB의 역할 구분

| 선택 | 내용 |
|---|---|
| A | 두 DB의 역할을 완전히 동일하게 구성 |
| B | SQLite3 중심으로 구성 |
| C | DuckDB 중심으로 구성 |
| D | SQLite3는 운영·조회용, DuckDB는 분석용으로 구분 |

**권장: D**

### Q122. 기준 데이터베이스(Source of Truth)

| 선택 | 내용 |
|---|---|
| A | SQLite3 |
| B | DuckDB |
| C | 두 DB를 각각 독립적인 기준으로 사용 |
| D | 원본 XML 및 JSON 파일 |

**권장: A**

SQLite3를 정규화된 데이터의 기준 DB로 지정하고, DuckDB는 SQLite3의 데이터를 기반으로 재구성할 수 있도록 합니다. 원본 XML 및 JSON은 별도의 출처 자료로 관리합니다.

### Q123. SQLite3와 DuckDB 적재 방식

| 선택 | 내용 |
|---|---|
| A | 두 DB에 개별적으로 직접 적재 |
| B | SQLite3 적재 후 DuckDB 동기화 |
| C | DuckDB 적재 후 SQLite3 동기화 |
| D | 실행 시 선택 |

**권장: B**

### Q124. DuckDB 동기화 시점

| 선택 | 내용 |
|---|---|
| A | 특허 1건 적재 직후 |
| B | 일정 건수 적재 후 |
| C | 수집 작업 완료 후 |
| D | 건수·시간·작업 완료 기준을 설정 가능하도록 구성 |

**권장: D**

초기 권장값은 1,000건 또는 5분 경과 시점이며, 작업 종료 시 잔여 데이터를 동기화합니다.

### Q125. DuckDB 적재 실패 처리

| 선택 | 내용 |
|---|---|
| A | SQLite3 데이터도 롤백 |
| B | 오류 로그만 기록 |
| C | SQLite3 데이터 유지 및 DuckDB 재처리 |
| D | SQLite3 데이터 유지·동기화 Queue 등록·정합성 검증 |

**권장: D**

두 DB 사이의 분산 트랜잭션을 가정하지 않고, 재실행 가능한 동기화 구조를 적용합니다.

### Q126. 데이터베이스 재구성 기능

| 선택 | 내용 |
|---|---|
| A | 재구성 기능 미지원 |
| B | DuckDB 전체 재구성 |
| C | 국가별 재구성 |
| D | 전체·국가·연도·테이블 단위 재구성 |

**권장: D**

---

## B. 데이터베이스 분할 및 파일 관리

### Q127. COUNTRY_YEAR의 연도 기준

| 선택 | 내용 |
|---|---|
| A | 출원연도 |
| B | 공개연도 |
| C | 등록연도 |
| D | 문헌 발행연도 |
| E | 데이터 수집연도 |

**권장: D**

공개공보는 공개연도, 등록공보는 등록공보 발행연도를 적용합니다.

예를 들어 2022년에 출원하여 2024년에 공개되고 2026년에 등록된 특허는 다음과 같이 분할됩니다.

```text
US_2024.db
  └─ 공개공보 A1

US_2026.db
  └─ 등록공보 B2
```

출원 단위의 통합 정보는 별도의 전역 식별자 관리가 필요합니다.

### Q128. 데이터베이스 파일명 규칙

| 선택 | 내용 |
|---|---|
| A | 국가코드_연도 |
| B | 연도_국가코드 |
| C | 국가코드_연도_버전 |
| D | 국가코드_연도 + 별도 스키마 버전 관리 |

**권장: D**

```text
data/
├── sqlite/
│   ├── KR/
│   │   ├── KR_2025.sqlite3
│   │   └── KR_2026.sqlite3
│   └── US/
│       ├── US_2025.sqlite3
│       └── US_2026.sqlite3
├── duckdb/
│   ├── KR/
│   │   ├── KR_2025.duckdb
│   │   └── KR_2026.duckdb
│   └── US/
│       ├── US_2025.duckdb
│       └── US_2026.duckdb
└── management/
    └── management.sqlite3
```

### Q129. 데이터베이스 생성 시점

| 선택 | 내용 |
|---|---|
| A | 프로그램 설치 시 모든 DB 생성 |
| B | 프로그램 시작 시 생성 |
| C | 해당 국가·연도 데이터 최초 적재 시 생성 |

**권장: C**

### Q130. 분할 DB 관리 방식

| 선택 | 내용 |
|---|---|
| A | 파일명으로만 관리 |
| B | 설정 파일에 등록 |
| C | 관리 DB의 Partition Registry로 관리 |
| D | Partition Registry 및 파일시스템 정합성 검증 |

**권장: D**

### Q131. 연도가 확인되지 않는 특허 문헌

| 선택 | 내용 |
|---|---|
| A | 수집 실패 처리 |
| B | 현재 연도 DB에 저장 |
| C | 출원연도를 대신 적용 |
| D | UNKNOWN 분할에 임시 저장 후 재분류 |

**권장: D**

```text
US_UNKNOWN.sqlite3
KR_UNKNOWN.sqlite3
```

### Q132. 분할 DB 간 통합 조회

| 선택 | 내용 |
|---|---|
| A | 개별 DB 조회만 지원 |
| B | 국가별 통합 조회 |
| C | 전체 국가 통합 조회 |
| D | 국가·연도 선택 및 전체 통합 조회 지원 |

**권장: D**

통합 조회를 위해 모든 데이터를 별도 DB에 다시 복제하지 않고, 필요한 분할 DB를 선택적으로 연결하는 방식을 우선 적용합니다.

### Q133. 분할 방식 변경 지원

| 선택 | 내용 |
|---|---|
| A | 최초 설정 후 변경 불가 |
| B | 신규 데이터에만 변경 적용 |
| C | 기존 DB 전체 재분할 |
| D | 분할 모드 변경 및 검증 가능한 Migration 지원 |

**권장: D**

초기 지원 대상은 다음과 같습니다.

| 모드 | 설명 |
|---|---|
| `SINGLE` | 전체 국가 및 연도 통합 |
| `COUNTRY` | 국가별 분할 |
| `YEAR` | 연도별 분할 |
| `COUNTRY_YEAR` | 국가 및 연도별 분할 |

기본값은 기존 Q67에 따라 두 DB 모두 `COUNTRY_YEAR`입니다.

---

## C. 식별자 및 데이터 관계

### Q134. 내부 Primary Key 자료형

| 선택 | 내용 |
|---|---|
| A | 자동 증가 INTEGER |
| B | UUID v4 |
| C | UUID v7 |
| D | 결정론적 UUID 또는 해시 기반 ID |
| E | 전역 업무 식별자와 로컬 INTEGER 병행 |

**권장: E**

분할 DB 내 조인 성능과 전체 데이터의 고유 식별을 동시에 확보합니다.

### Q135. 출원 고유 식별자(Application Key)

| 선택 | 내용 |
|---|---|
| A | 출원번호 |
| B | 국가코드 + 출원번호 |
| C | 국가코드 + 출원연도 + 출원번호 |
| D | 국가별 번호 정규화 규칙을 적용한 국가코드 + 출원번호 |

**권장: D**

```text
applicationKey = US:{normalizedApplicationNumber}
applicationKey = KR:{normalizedApplicationNumber}
```

### Q136. 문헌 고유 식별자(Document Key)

| 선택 | 내용 |
|---|---|
| A | 문헌번호 |
| B | 국가코드 + 문헌번호 |
| C | 국가코드 + 문헌번호 + Kind Code |
| D | 국가코드 + 정규화 문헌번호 + Kind Code 및 예외 처리 |

**권장: D**

```text
US:12674003:B2
KR:1020060118886:A
```

위 KR 값은 식별자 형식을 설명하기 위한 예시이며, 실제 공개번호와 Kind Code 조합은 원본 API 응답으로 검증해야 합니다.

### Q137. 분할 DB 간 출원·문헌 관계

| 선택 | 내용 |
|---|---|
| A | 각 분할 DB 내부 관계만 지원 |
| B | 동일 출원 정보를 모든 관련 DB에 복제 |
| C | 전역 출원 식별자만 사용 |
| D | 전역 식별자 및 관리 DB의 경량 문헌 위치 인덱스 사용 |

**권장: D**

관리 DB에 전체 명세서를 저장하지 않고, 출원과 문헌을 찾기 위한 최소한의 위치 정보만 유지합니다.

### Q138. Foreign Key 정책

| 선택 | 내용 |
|---|---|
| A | 모든 Foreign Key 미사용 |
| B | 모든 관계에 Foreign Key 적용 |
| C | DB 내부 Foreign Key 적용 |
| D | DB 내부 제약조건 적용 및 분할 DB 간 논리적 무결성 검증 |

**권장: D**

### Q139. 데이터 중복 방지

| 선택 | 내용 |
|---|---|
| A | Primary Key만 사용 |
| B | 업무 식별자 UNIQUE 적용 |
| C | 원본 데이터 해시 비교 |
| D | 업무 식별자 UNIQUE + 원본 해시 + 변경 감지 |

**권장: D**

### Q140. 복수 언어 데이터 저장

| 선택 | 내용 |
|---|---|
| A | 원문 언어만 저장 |
| B | 한국어와 영어 필드 별도 구성 |
| C | 언어코드 기반 다국어 레코드 |
| D | 언어코드·원문 여부·번역 출처를 포함한 다국어 레코드 |

**권장: D**

자동 번역 기능 자체는 별도 확장 기능으로 분리합니다.

---

## D. 데이터 변경 및 트랜잭션

### Q141. 데이터 업데이트 방식

| 선택 | 내용 |
|---|---|
| A | 기존 데이터 삭제 후 신규 적재 |
| B | 전체 필드 덮어쓰기 |
| C | 변경된 필드만 업데이트 |
| D | 변경 필드 업데이트 및 하위 레코드 관계 정합성 유지 |

**권장: D**

기존 Q83의 변경 필드 업데이트 정책을 구체화합니다.

### Q142. 데이터 변경 이력

| 선택 | 내용 |
|---|---|
| A | 변경 이력 미저장 |
| B | 마지막 수정일만 저장 |
| C | 변경된 필드와 이전 값 저장 |
| D | 변경 이력 보존 수준을 설정 가능하도록 구성 |

**권장: D**

| 모드 | 설명 |
|---|---|
| `NONE` | 변경 이력 미저장 |
| `METADATA` | 변경일·필드명·해시 저장 |
| `DIFF` | 변경 전후 값 저장 |
| `FULL` | 이전 데이터 전체 저장 |

50GB 저장공간 제약을 고려하여 초기 기본값은 `METADATA`로 권장합니다.

### Q143. 데이터 삭제 방식

| 선택 | 내용 |
|---|---|
| A | 즉시 물리 삭제 |
| B | 논리 삭제만 지원 |
| C | 논리 삭제 후 일정 기간 뒤 물리 삭제 |
| D | 논리 삭제 기본, 명시적 물리 삭제 및 보존 정책 지원 |

**권장: D**

특허의 취하·포기·권리 소멸과 시스템 내부 데이터 삭제는 서로 다른 상태로 관리합니다.

### Q144. SQLite3 트랜잭션 단위

| 선택 | 내용 |
|---|---|
| A | 필드 단위 |
| B | 테이블 단위 |
| C | 특허 문헌 단위 |
| D | 문헌 단위 원자성을 보장하는 Batch 트랜잭션 |

**권장: D**

Batch 내에서 개별 문헌 오류를 격리하고, 실패한 문헌의 일부 데이터만 저장되는 상황을 방지합니다.

### Q145. Batch 적재 크기

| 선택 | 내용 |
|---|---|
| A | 1건 |
| B | 100건 고정 |
| C | 1,000건 고정 |
| D | 설정 가능한 Batch 크기 및 메모리 제한 |

**권장: D**

초기 권장값:

| 항목 | 기본값 |
|---|---:|
| SQLite3 Batch Size | 100건 |
| DuckDB Batch Size | 1,000건 |
| Batch 최대 메모리 | 128MB |
| Batch Flush Timeout | 30초 |

실제 최적값은 성능 테스트 후 조정합니다.

---

## E. 검색 및 저장공간 최적화

### Q146. 데이터베이스 인덱스 정책

| 선택 | 내용 |
|---|---|
| A | Primary Key만 적용 |
| B | 모든 검색 필드에 인덱스 적용 |
| C | 주요 검색 필드만 인덱스 적용 |
| D | 필수 인덱스 및 선택적 분석 인덱스 구분 |

**권장: D**

필수 인덱스 대상은 문헌번호, 출원번호, 출원일, 공개일, 등록일, IPC, CPC, 출원인, 문헌 관계 및 청구항 관계입니다.

DuckDB에는 SQLite3와 동일한 인덱스를 일괄 적용하지 않고 실제 분석 쿼리 특성에 맞춰 구성합니다.

### Q147. 특허 전문 검색

| 선택 | 내용 |
|---|---|
| A | SQL LIKE 검색 |
| B | SQLite3 FTS5 |
| C | 외부 검색엔진 |
| D | SQLite3 FTS5 기본 및 검색 모듈 확장 구조 |

**권장: D**

초기 검색 대상:

| 검색 필드 | 초기 지원 |
|---|---|
| 발명의 명칭 | O |
| 요약 | O |
| 청구항 | O |
| 발명의 상세한 설명 | O |
| 출원인 | O |
| 발명자 | O |
| IPC/CPC | O |
| 이미지 OCR 텍스트 | 확장 기능 |
| 화학 구조식 검색 | 확장 기능 |
| 의미 기반 검색 | 확장 기능 |

한국어·일본어·중국어 검색은 FTS5 기본 토크나이저만으로 충분하지 않을 수 있으므로 별도의 검색 품질 검증을 포함합니다.

### Q148. 명세서 중복 저장 최적화

| 선택 | 내용 |
|---|---|
| A | 전체 명세서·Section·문단을 각각 완전 저장 |
| B | 전체 명세서만 저장 |
| C | 문단만 저장하고 나머지는 동적으로 생성 |
| D | 문단·Section 기반 저장 및 전체 명세서 캐시 설정 |

**권장: D**

기존 Q98의 Plain Text 및 HTML 제공 요구사항을 유지하면서 불필요한 물리적 중복 저장을 최소화합니다.

### Q149. 데이터베이스 내 바이너리 파일 저장

| 선택 | 내용 |
|---|---|
| A | 모든 이미지를 BLOB으로 저장 |
| B | 모든 파일을 외부 파일시스템에 저장 |
| C | 파일 크기에 따라 BLOB 또는 외부 저장 |
| D | 외부 파일시스템 기본 및 선택적 BLOB 저장 지원 |

**권장: D**

기본 Production 환경에서는 이미지와 PDF 등의 바이너리 데이터를 DB 외부에 저장하고, DB에는 파일 경로·해시·크기·형식·상태를 저장합니다.

### Q150. 데이터베이스 스키마 변경 및 Migration

| 선택 | 내용 |
|---|---|
| A | 수동 변경 |
| B | 프로그램 시작 시 자동 변경 |
| C | 버전별 Migration Script |
| D | 버전별 Migration·사전 검증·복구 정책·변경 이력 |

**권장: D**

SQLite3와 DuckDB 각각의 SQL 문법 및 지원 기능 차이를 고려하여 DB별 Migration Script를 관리합니다.

---

# 5. 초기 데이터베이스 운영 설정 권장값

다음은 Q121~Q150의 권장안을 적용할 경우의 설정 예시입니다. 기존 확정 설정과 신규 제안 설정을 함께 표시했습니다.

```yaml
database:
  sqlite:
    enabled: true
    partition_mode: COUNTRY_YEAR
    partition_year_basis: DOCUMENT_PUBLICATION_YEAR
    journal_mode: WAL
    synchronous: NORMAL
    foreign_keys: true
    busy_timeout_ms: 10000
    batch_size: 100
    full_text_search: true

  duckdb:
    enabled: true
    partition_mode: COUNTRY_YEAR
    partition_year_basis: DOCUMENT_PUBLICATION_YEAR
    batch_size: 1000
    memory_limit: auto
    threads: auto

  source_of_truth: SQLITE

  synchronization:
    enabled: true
    direction: SQLITE_TO_DUCKDB
    batch_size: 1000
    interval_seconds: 300
    flush_on_job_completion: true
    retry_enabled: true
    verify_consistency: true

  partition:
    create_on_demand: true
    unknown_year_partition: true
    registry_enabled: true
    cross_partition_query: true

  history:
    mode: METADATA
    soft_delete: true

  storage:
    binary_storage: FILESYSTEM
    full_description_cache: false
    max_batch_memory_mb: 128

  migration:
    enabled: true
    pre_validation: true
    recovery_enabled: true
    history_enabled: true
```

`WAL`, `synchronous: NORMAL`, 메모리 제한 및 스레드 수 등의 세부 실행 설정은 아직 확정하지 않고 Phase 2.7 성능 설계에서 검토합니다.

---

# 6. SSD 50GB 저장공간 대응 설계

현재 가장 중요한 물리적 제약은 SQLite3와 DuckDB를 동시에 유지하면서 명세서 전문과 도면까지 관리해야 한다는 점입니다.

## 6.1 초기 저장공간 예산안

| 구분 | 권장 예산 | 비율 |
|---|---:|---:|
| SQLite3 특허 데이터 | 12GB | 24% |
| DuckDB 특허 데이터 | 8GB | 16% |
| 도면 및 이미지 | 8GB | 16% |
| 원본 XML 및 JSON | 4GB | 8% |
| 전문 검색 인덱스 | 3GB | 6% |
| 관리 DB 및 로그 | 1GB | 2% |
| 임시 파일 및 작업공간 | 4GB | 8% |
| 안전 여유 공간 | 10GB | 20% |
| **합계** | **50GB** | **100%** |

이는 실제 특허 데이터의 크기를 측정한 결과가 아니라 초기 운영을 위한 예산 배분안입니다.

## 6.2 저장공간 절감 정책

| 정책 | 적용 방향 |
|---|---|
| 명세서 중복 최소화 | 문단 기반 재구성 |
| 원본 XML | 압축 보존 정책 적용 |
| PDF | 기존 Q59 정책 적용 |
| 도면 | 기존 Q57·Q58·Q68 정책 적용 |
| 이미지 중복 | 해시 기반 중복 검출 |
| DuckDB | 열 기반 압축 활용 |
| 전문 검색 | 필요한 인덱스만 생성 |
| 변경 이력 | METADATA 기본 |
| 임시 파일 | 처리 완료 후 정리 |
| DB 재구성 | 여유 공간 사전 검증 |

---

# 7. 초기 1개월 개발 범위 제안

전체 논리 데이터 모델을 정의하되, 초기 Production 개발에서는 핵심 기능을 우선 구현하는 것을 권장합니다.

| 우선순위 | 구현 범위 |
|---|---|
| P0 | 출원 및 문헌 기본정보 |
| P0 | 발명의 명칭 및 요약 |
| P0 | 출원인·발명자·권리자 |
| P0 | IPC 및 CPC |
| P0 | 명세서 Section 및 문단 |
| P0 | 청구항 및 종속 관계 |
| P0 | SQLite3·DuckDB 적재 |
| P0 | COUNTRY_YEAR 분할 |
| P0 | 작업 관리 및 체크포인트 |
| P0 | 중복 방지 및 증분 업데이트 |
| P0 | API 호출량 관리 |
| P0 | 데이터 출처 및 버전 관리 |
| P1 | 도면 및 이미지 참조 관리 |
| P1 | 전문 검색 |
| P1 | DB 정합성 검증 및 재구성 |
| P1 | 기본 통계 및 데이터 Export |
| P2 | 출원인 명칭 고도화 및 통합 |
| P2 | 특허 패밀리 확장 분석 |
| P2 | 법적 상태 고도화 |
| P2 | 서열 목록 상세 파싱 |
| P2 | 화학 구조식 상세 분석 |
| P2 | 다국어 번역 |
| P2 | 의미 기반 검색 |
| P2 | 외부 검색엔진 연동 |

P0는 필수 구현, P1은 우선 구현 대상, P2는 후속 확장 대상으로 제안합니다. 기존 Q65에서 확정한 1개월 목표 범위와 충돌하는 항목이 있는지는 최종 통합 PRD에서 대조해야 합니다.

---

# 8. 답변 양식

Q121. SQLite3와 DuckDB 역할 구분: D
Q122. 기준 데이터베이스: A
Q123. SQLite3와 DuckDB 적재 방식: B
Q124. DuckDB 동기화 시점: D
Q125. DuckDB 적재 실패 처리: D
Q126. 데이터베이스 재구성 기능: D
Q127. COUNTRY_YEAR 연도 기준: D
Q128. 데이터베이스 파일명 규칙: D
Q129. 데이터베이스 생성 시점: C
Q130. 분할 DB 관리 방식: D
Q131. 연도 미확인 특허 문헌 처리: D
Q132. 분할 DB 간 통합 조회: D
Q133. 분할 방식 변경 지원: D
Q134. 내부 Primary Key 자료형: E
Q135. 출원 고유 식별자: D
Q136. 문헌 고유 식별자: D
Q137. 분할 DB 간 출원·문헌 관계: D
Q138. Foreign Key 정책: D
Q139. 데이터 중복 방지: D
Q140. 복수 언어 데이터 저장: D
Q141. 데이터 업데이트 방식: D
Q142. 데이터 변경 이력: D
Q143. 데이터 삭제 방식: D
Q144. SQLite3 트랜잭션 단위: D
Q145. Batch 적재 크기: D
Q146. 데이터베이스 인덱스 정책: D
Q147. 특허 전문 검색: D
Q148. 명세서 중복 저장 최적화: D
Q149. 데이터베이스 내 바이너리 파일 저장: D
Q150. 데이터베이스 스키마 변경 및 Migration: D

추가 요구사항:

모든 권장안에 동의한다면 **“Q121~Q150 모두 권장안 적용”**이라고 답변하시면 됩니다.

---

# 9. 다음 단계 예고

Q121~Q150 확정 이후에는 **Phase 2.6 — 파일 및 이미지 관리 상세 설계(Q151~)**를 진행하겠습니다.

| 설계 영역 | 주요 검토 사항 |
|---|---|
| 파일시스템 | 국가·연도·문헌별 디렉터리 구조 |
| KIPRIS 도면 | 전체 도면 확보 및 저장 |
| USPTO 도면 | 전체 도면 확보 및 저장 |
| PDF | 임시 다운로드·추출·삭제 |
| XML | 원본 파일 압축 및 보존 |
| 이미지 | TIFF·PNG·JPEG 처리 |
| 화학 구조식 | CDX·MOL·TIF 관리 |
| 수학식 | MathML 및 이미지 관리 |
| 서열 목록 | ST.25·ST.26 파일 관리 |
| 파일 무결성 | SHA-256 해시 검증 |
| 중복 제거 | 동일 파일 중복 저장 방지 |
| 이미지 재처리 | 다운로드 실패 복구 |
| 저장공간 | 자동 정리 및 임계값 관리 |
| HTML 렌더링 | 명세서·청구항 내 이미지 연결 |
| Production 설정 | 이미지 수집 활성화 및 비활성화 |

**현재 확정 범위는 Q120까지입니다.** 이번에 제시한 테이블 구성, SQLite3 기준 DB 정책, 문헌 발행연도 기준 분할, 저장공간 예산 및 개발 우선순위는 신규 설계 제안입니다. 실제 DDL 작성, DB 생성, 성능 검증 및 PRD 파일 수정은 아직 수행하지 않았으며, Q1~Q72의 기존 확정 원문 대조도 최종 통합 과정에서 필요합니다.


# ==========================================================================================

Q121~Q150의 권장안을 모두 **확정 요구사항(Confirmed)**으로 반영합니다. 이로써 Phase 2.5 — 데이터베이스 상세 설계를 마무리하고, **Phase 2.6 — 파일 및 이미지 관리 상세 설계(Q151~Q180)**를 진행합니다.

# 1. PRD 진행 현황

| 단계 | 설계 영역 | 상태 |
|---|---|---|
| Phase 1 | 기본 요구사항 정의(Q1~Q72) | 확정 원문 대조 필요 |
| Phase 2.1 | 시스템 실행 및 수집 아키텍처 | 확정 |
| Phase 2.2 | 데이터 수집 및 증분 업데이트 | 확정 |
| Phase 2.3 | 오류 처리 및 복구 | 확정 |
| Phase 2.4 | 데이터 정규화 및 XML 파싱 | 확정 |
| Phase 2.5 | 데이터베이스 상세 설계 | **확정 완료** |
| Phase 2.6 | 파일 및 이미지 관리 | **진행 중** |
| Phase 2.7 | 성능 및 병렬 처리 | 예정 |
| Phase 2.8 | 설정 및 보안 | 예정 |
| Phase 2.9 | 테스트 및 데이터 검증 | 예정 |
| Phase 2.10 | 배포 및 운영 | 예정 |

**현재 확정 요구사항: Q150까지**

## 1.1 Phase 2.5 확정 요구사항

| ID | 항목 | 확정 정책 |
|---|---|---|
| Q121 | DB 역할 | SQLite3 운영·조회, DuckDB 분석 |
| Q122 | 기준 DB | SQLite3 |
| Q123 | 적재 방식 | SQLite3 → DuckDB |
| Q124 | 동기화 시점 | 건수·시간·작업 완료 기준 설정 |
| Q125 | 동기화 실패 | SQLite3 유지·Queue·정합성 검증 |
| Q126 | DB 재구성 | 전체·국가·연도·테이블 단위 |
| Q127 | 분할 연도 | 문헌 발행연도 |
| Q128 | DB 파일명 | 국가코드_연도 및 별도 버전 관리 |
| Q129 | DB 생성 | 최초 데이터 적재 시 |
| Q130 | 분할 DB 관리 | Registry 및 파일시스템 정합성 검증 |
| Q131 | 연도 미확인 | UNKNOWN 분할 후 재분류 |
| Q132 | 통합 조회 | 국가·연도 선택 및 전체 조회 |
| Q133 | 분할 방식 변경 | Migration 지원 |
| Q134 | Primary Key | 전역 업무 식별자 + 로컬 INTEGER |
| Q135 | 출원 식별자 | 국가코드 + 정규화 출원번호 |
| Q136 | 문헌 식별자 | 국가코드 + 정규화 문헌번호 + Kind Code |
| Q137 | 분할 DB 관계 | 전역 식별자 + 경량 위치 인덱스 |
| Q138 | Foreign Key | 내부 제약조건 + 분할 간 논리 검증 |
| Q139 | 중복 방지 | UNIQUE + 해시 + 변경 감지 |
| Q140 | 다국어 | 언어코드·원문 여부·번역 출처 |
| Q141 | 업데이트 | 변경 필드 및 하위 관계 정합성 유지 |
| Q142 | 변경 이력 | 보존 수준 설정, METADATA 기본 |
| Q143 | 삭제 | 논리 삭제 기본, 명시적 물리 삭제 |
| Q144 | 트랜잭션 | 문헌 단위 원자성을 보장하는 Batch |
| Q145 | Batch | 건수 및 메모리 제한 설정 |
| Q146 | 인덱스 | 필수·선택적 인덱스 구분 |
| Q147 | 전문 검색 | SQLite3 FTS5 및 확장 구조 |
| Q148 | 명세서 저장 | Section·문단 기반, 전체 캐시 선택 |
| Q149 | 바이너리 저장 | 외부 파일시스템 기본, BLOB 선택 |
| Q150 | Migration | 버전별 변경·검증·복구·이력 |

---

# 2. Phase 2.6 — 파일 및 이미지 관리 상세 설계

## 2.1 설계 목표

이번 단계에서는 KIPRIS Plus 및 USPTO ODP를 통해 수집되는 특허 문헌의 부속 파일을 체계적으로 관리하기 위한 요구사항을 정의합니다.

특히 앞서 제공된 USPTO 특허 XML `US12674003` 사례에는 일반 도면뿐 아니라 화학 구조식, 표 내부 이미지, CDX, MOL, 서열 목록 등 다양한 파일이 존재합니다.

따라서 단순한 도면 다운로드 기능이 아닌, **특허 문헌의 모든 부속 파일과 본문 내 참조 관계를 관리하는 공통 파일 관리 시스템**으로 설계하는 것을 권장합니다.

| 설계 목표 | 설명 |
|---|---|
| 원본 보존 | 원본 파일명·형식·출처·해시 유지 |
| 참조 무결성 | 명세서 및 청구항과 이미지 연결 |
| 국가별 확장 | 국가별 파일 수집 방식 분리 |
| 저장공간 최적화 | SSD 여유 공간 50GB 대응 |
| 중복 제거 | 동일 바이너리 중복 저장 방지 |
| 선택적 수집 | 파일 유형별 다운로드 설정 |
| 장애 복구 | 실패 파일만 독립적으로 재처리 |
| 이식성 | 데이터 폴더 이동 및 백업 지원 |
| 렌더링 | 명세서 HTML에서 이미지 표시 |
| 보안 | 비정상 파일 및 압축파일 검증 |

## 2.2 파일 관리 아키텍처

```text
KIPRIS Plus / USPTO ODP / 기타 데이터 소스
                    │
                    ▼
           Source File Adapter
                    │
                    ▼
             File Discovery
                    │
                    ▼
          Download Task Queue
                    │
                    ▼
              File Downloader
                    │
                    ▼
             Temporary Storage
                    │
                    ▼
              File Validator
        ┌───────────┼───────────┐
        │           │           │
      Format       Hash       Security
      Check        Check       Check
        │           │           │
        └───────────┼───────────┘
                    ▼
              File Processor
        ┌───────────┼───────────┐
        │           │           │
     PDF 추출    이미지 변환    압축 처리
        │           │           │
        └───────────┼───────────┘
                    ▼
              Storage Manager
              ┌─────┴─────┐
              ▼           ▼
         File System    SQLite3
         실제 파일       메타데이터
                          │
                          ▼
                       DuckDB
                     분석용 정보
```

파일 다운로드 실패가 특허 기본정보 및 명세서 적재 실패로 이어지지 않도록, 파일 처리와 텍스트 처리의 상태를 독립적으로 관리합니다.

---

# 3. 관리 대상 파일 유형

## 3.1 공통 파일 분류

| 파일 유형 코드 | 설명 | 주요 확장자 |
|---|---|---|
| `SOURCE_XML` | 원본 특허 XML | xml |
| `SOURCE_JSON` | 원본 API 응답 | json |
| `DOCUMENT_PDF` | 특허 공보 PDF | pdf |
| `DRAWING` | 특허 도면 | tif, png, jpg |
| `REPRESENTATIVE_IMAGE` | 대표 도면 | tif, png, jpg |
| `DESCRIPTION_IMAGE` | 명세서 내부 이미지 | tif, png, jpg |
| `CLAIM_IMAGE` | 청구항 내부 이미지 | tif, png, jpg |
| `CHEMICAL_STRUCTURE` | 화학 구조식 이미지 | tif, png |
| `CHEMICAL_CDX` | ChemDraw 구조 데이터 | cdx |
| `CHEMICAL_MOL` | 분자 구조 데이터 | mol |
| `MATHEMATICAL_FORMULA` | 수학식 | tif, png, xml |
| `TABLE_IMAGE` | 표 내부 이미지 | tif, png |
| `SEQUENCE_LISTING` | 서열 목록 | xml, txt |
| `THUMBNAIL` | 미리보기 이미지 | png, jpg, webp |
| `SOURCE_ARCHIVE` | 원본 압축 패키지 | zip, gz |
| `OTHER` | 기타 파일 | 가변 |

파일 유형과 실제 사용 위치는 구분합니다. 예를 들어 화학 구조식 이미지 하나가 청구항에 포함되어 있다면, 파일 유형은 `CHEMICAL_STRUCTURE`, 사용 위치는 `CLAIM`으로 관리할 수 있습니다.

## 3.2 USPTO XML 기반 파일 참조 사례

앞서 제공된 `US12674003` XML을 기준으로 확인할 수 있는 파일 참조는 다음과 같습니다.

| 원본 XML 요소 | 관리 대상 | 처리 방향 |
|---|---|---|
| `<chemistry>` | 화학 구조식 | 구조식 ID 관리 |
| `<img>` | 이미지 | 파일명·크기·형식 추출 |
| `<figref>` | 도면 참조 | 도면 번호 연결 |
| `<tables>` | 표 | 표 및 내부 이미지 연결 |
| `<us-chemistry>` | CDX·MOL | 화학 구조식과 연결 |
| `<sequence-list>` | 서열 목록 | ST.26 XML 연결 |
| `<claim-text>` | 청구항 | 내부 이미지 위치 보존 |

예를 들어 다음 파일은 모두 하나의 화학 구조식에 연결될 수 있습니다.

```text
CHEM-US-00098
    ├── US12674003-20260707-C00098.TIF
    ├── US12674003-20260707-C00098.CDX
    └── US12674003-20260707-C00098.MOL
```

해당 구조식은 청구항 1의 Formula IV에 포함됩니다.

XML에 파일명이 존재한다는 사실과 실제 파일을 다운로드할 수 있다는 사실은 구분해야 합니다. 파일별 확보 여부는 별도 상태로 기록합니다.

---

# 4. 파일시스템 상세 구조

## 4.1 권장 디렉터리 구조

```text
data/
├── sqlite/
├── duckdb/
├── management/
│
├── files/
│   ├── objects/
│   │   └── sha256/
│   │       ├── 00/
│   │       ├── 01/
│   │       └── ff/
│   │
│   ├── manifests/
│   │   ├── KR/
│   │   │   └── 2026/
│   │   └── US/
│   │       └── 2026/
│   │           └── US_12674003_B2/
│   │               └── manifest.json
│   │
│   └── cache/
│       ├── rendered/
│       └── thumbnails/
│
├── temp/
│   ├── downloads/
│   ├── archives/
│   ├── pdf/
│   ├── conversion/
│   └── staging/
│
├── quarantine/
├── exports/
├── backups/
└── logs/
```

## 4.2 콘텐츠 기반 저장(Content-Addressable Storage)

동일한 이미지나 파일을 여러 특허 문헌에서 참조할 경우 실제 바이너리는 한 번만 저장하고, 문헌별 참조 정보를 별도로 관리합니다.

```text
특허 문헌 A ──┐
              │
특허 문헌 B ──┼── SHA-256 Hash ── 실제 이미지 파일
              │
특허 문헌 C ──┘
```

물리적 저장 경로 예시:

```text
files/objects/sha256/ab/abcdef...1234.tif
```

원본 파일명은 DB에 유지하며, 실제 파일의 물리적 경로는 해시 기반으로 관리합니다.

이 방식은 동일한 파일의 중복 저장을 줄이고 파일명 충돌을 방지할 수 있습니다.

## 4.3 파일 관리 데이터 모델

기존 Phase 2.5의 논리 데이터 모델을 다음과 같이 구체화합니다.

| 테이블 | 역할 |
|---|---|
| `patent_file` | 문헌별 파일 정보 |
| `patent_file_reference` | 파일과 문헌 구성요소 연결 |
| `patent_image` | 이미지 크기·형식 등 |
| `patent_image_reference` | 이미지 사용 위치 |
| `patent_drawing` | 도면 번호 및 순서 |
| `patent_drawing_reference` | 본문 도면 참조 |
| `patent_formula` | 화학식·수학식 정보 |
| `patent_sequence_listing` | 서열 목록 |
| `file_object` | 해시 기반 실제 파일 관리 |
| `file_download_task` | 다운로드 작업 상태 |
| `file_conversion_task` | 파일 변환 작업 상태 |
| `file_integrity_history` | 파일 무결성 검사 이력 |
| `file_cleanup_history` | 파일 정리 및 삭제 이력 |

`file_object` 및 파일 작업 관리 테이블은 관리 SQLite3에 배치하는 것을 권장합니다.

---

# 5. Phase 2.6 요구사항 질의(Q151~Q180)

## A. 파일 저장 및 식별

### Q151. 물리적 파일 저장 구조

| 선택 | 내용 |
|---|---|
| A | 국가·연도·문헌별 파일 저장 |
| B | 파일 유형별 저장 |
| C | SHA-256 기반 저장 |
| D | SHA-256 기반 실제 파일 저장 + 문헌별 논리적 Manifest |

**권장: D**

실제 파일은 중복 제거하고, 문헌별 파일 목록은 DB 및 Manifest로 관리합니다.

### Q152. 원본 파일명 관리

| 선택 | 내용 |
|---|---|
| A | 정규화 파일명만 유지 |
| B | 원본 파일명만 유지 |
| C | 원본 및 정규화 파일명 유지 |
| D | 원본 파일명·정규화 파일명·물리적 저장 경로 모두 관리 |

**권장: D**

### Q153. 파일 경로 저장 방식

| 선택 | 내용 |
|---|---|
| A | 절대 경로 |
| B | 상대 경로 |
| C | 절대 경로와 상대 경로 모두 저장 |
| D | Storage Root 기준 상대 경로 및 경로 해석 모듈 |

**권장: D**

SSD 교체 또는 데이터 폴더 이동 시 전체 DB의 파일 경로를 수정하지 않아도 됩니다.

### Q154. 파일 무결성 해시

| 선택 | 내용 |
|---|---|
| A | MD5 |
| B | SHA-1 |
| C | SHA-256 |
| D | SHA-256 기본 및 제공되는 원본 체크섬 추가 검증 |

**권장: D**

### Q155. 동일 파일 중복 제거 범위

| 선택 | 내용 |
|---|---|
| A | 중복 제거 미지원 |
| B | 동일 문헌 내 중복 제거 |
| C | 동일 국가 내 중복 제거 |
| D | 전체 국가·연도·문헌 간 바이너리 중복 제거 |

**권장: D**

해시가 동일한 파일은 하나의 물리적 객체로 저장하되, 출처와 참조 관계는 각각 유지합니다.

### Q156. 문헌별 파일 Manifest

| 선택 | 내용 |
|---|---|
| A | Manifest 미생성 |
| B | JSON Manifest만 생성 |
| C | DB 메타데이터만 관리 |
| D | DB 기준 관리 및 JSON Manifest 생성·재생성 지원 |

**권장: D**

Manifest는 기준 데이터가 아닌 DB에서 재생성 가능한 파생 데이터로 관리합니다.

---

## B. 원본 파일 및 PDF 관리

### Q157. 원본 XML 및 JSON 저장 방식

| 선택 | 내용 |
|---|---|
| A | 비압축 원본 저장 |
| B | GZIP 압축 저장 |
| C | Zstandard 압축 저장 |
| D | 압축 방식 설정 및 원본 데이터 복원 지원 |

**권장: D**

초기 기본값은 호환성이 높은 `GZIP`으로 설정하고, Zstandard를 선택적으로 지원합니다.

| 항목 | 초기 권장값 |
|---|---|
| 압축 방식 | GZIP |
| 압축 레벨 | 6 |
| 원본 해시 | SHA-256 |
| 압축 파일 해시 | SHA-256 |
| 원본 복원 | 지원 |

### Q158. 원본 API 응답 보존 범위

| 선택 | 내용 |
|---|---|
| A | 정규화된 데이터만 보존 |
| B | 성공 응답만 보존 |
| C | 모든 응답 보존 |
| D | 성공 응답 보존 및 실패 응답 선택적 보존 |

**권장: D**

API 인증키 등 민감한 정보는 저장 전에 제거합니다. 원본 응답 본문과 요청 로그는 구분합니다.

### Q159. PDF 파일 처리

| 선택 | 내용 |
|---|---|
| A | PDF 영구 보존 |
| B | PDF 다운로드 미지원 |
| C | 임시 다운로드 후 필요한 데이터 추출 및 삭제 |
| D | 기존 Q59 정책을 유지하며 임시 처리·검증·예외 보존 설정 지원 |

**권장: D**

기존 Q59에서 확정한 C 정책을 변경하지 않고 상세 처리 절차를 추가합니다.

```text
PDF 임시 다운로드
       ↓
PDF 형식 및 무결성 검증
       ↓
필요한 도면 및 데이터 추출
       ↓
추출 결과 검증
       ↓
DB 및 파일시스템 저장
       ↓
임시 PDF 삭제
```

### Q160. PDF 추출 실패 시 처리

| 선택 | 내용 |
|---|---|
| A | PDF 즉시 삭제 |
| B | PDF 영구 보존 |
| C | 실패 로그 및 재다운로드 |
| D | 임시 보존·재처리 Queue·보존 기간 설정 |

**권장: D**

초기 임시 보존 기간은 72시간으로 제안합니다. 저장공간이 부족한 경우 재다운로드 가능 여부를 확인하여 정리합니다.

### Q161. 압축 패키지 처리

| 선택 | 내용 |
|---|---|
| A | 압축 패키지 영구 저장 |
| B | 압축 해제 후 원본 삭제 |
| C | 필요한 파일만 선택 추출 |
| D | 선택 추출·무결성 검증·원본 보존 정책 설정 |

**권장: D**

압축파일 내부의 경로 조작, 비정상적인 압축 해제 크기, 손상된 파일 등을 검증합니다.

### Q162. 원본 파일 변경 감지

| 선택 | 내용 |
|---|---|
| A | 파일명 비교 |
| B | 파일 크기 비교 |
| C | SHA-256 비교 |
| D | 제공되는 ETag·수정일·파일 크기·SHA-256 종합 비교 |

**권장: D**

서버에서 ETag나 수정일을 제공하지 않는 경우 해시 비교를 최종 기준으로 사용합니다.

---

## C. 특허 도면 및 이미지 관리

### Q163. 전체 도면 수집 방식

| 선택 | 내용 |
|---|---|
| A | 모든 국가에 동일한 수집 방식 적용 |
| B | 대표 도면만 수집 |
| C | 국가별 수집 모듈 |
| D | 기존 Q57·Q58 정책 유지 및 국가별 Drawing Adapter 구성 |

**권장: D**

기존 확정사항을 유지합니다.

| 데이터 소스 | 적용 정책 |
|---|---|
| KIPRIS Plus | Q57의 B 정책 |
| USPTO | Q58의 A 정책 |
| 기타 국가 | 국가별 API 및 파일 제공 방식 검증 후 구현 |

Q57·Q58의 선택지 상세 원문은 최종 통합 PRD에서 대조합니다.

### Q164. 도면 번호 및 순서 관리

| 선택 | 내용 |
|---|---|
| A | 파일명 순서 |
| B | 다운로드 순서 |
| C | 원본 도면 번호 |
| D | 원본 도면 번호·표시 순서·정규화 번호·하위 도면 관리 |

**권장: D**

다음과 같은 도면 번호를 구분하여 처리합니다.

```text
FIG. 1
FIG. 1A
FIG. 1B
FIG. 1C
FIGS. 12A-12C
도 1
도 2a
도 2b
```

### Q165. 이미지 원본 형식 보존

| 선택 | 내용 |
|---|---|
| A | 모든 이미지를 JPEG로 변환 |
| B | 모든 이미지를 PNG로 변환 |
| C | 원본 형식만 보존 |
| D | 원본 보존 및 필요 시 표시용 이미지 생성 |

**권장: D**

특허 도면의 선, 문자, 화학 결합 표시 등이 손실되지 않도록 원본 파일을 유지합니다.

### Q166. TIFF 이미지 처리

| 선택 | 내용 |
|---|---|
| A | TIFF 직접 표시 |
| B | TIFF를 JPEG로 변환 |
| C | TIFF를 PNG로 변환 |
| D | 원본 TIFF 보존·페이지별 PNG 변환·캐시 관리 |

**권장: D**

다중 페이지 TIFF를 지원하고, 변환된 각 페이지의 원본 페이지 번호를 관리합니다.

### Q167. 이미지 해상도 및 압축 정책

| 선택 | 내용 |
|---|---|
| A | 고정 해상도로 축소 |
| B | 모든 이미지 무손실 변환 |
| C | 모든 이미지 손실 압축 |
| D | 원본 유지 및 용도별 해상도·압축 설정 |

**권장: D**

| 이미지 용도 | 권장 정책 |
|---|---|
| 원본 | 변경하지 않음 |
| 특허 도면 | 무손실 PNG |
| 화학 구조식 | 무손실 PNG |
| 수학식 | 무손실 PNG |
| 사진형 이미지 | JPEG 또는 WebP 선택 가능 |
| 미리보기 | 축소 이미지 |

### Q168. 썸네일 생성 방식

| 선택 | 내용 |
|---|---|
| A | 미생성 |
| B | 다운로드 즉시 생성 |
| C | 조회 시 생성 |
| D | 생성 방식 설정 및 캐시 관리 |

**권장: D**

SSD 용량을 고려하여 초기 기본값은 조회 시 생성하는 `ON_DEMAND`로 설정합니다.

### Q169. 대표 도면 선정 방식

| 선택 | 내용 |
|---|---|
| A | 첫 번째 도면 |
| B | API 제공 대표 도면 |
| C | 사용자 지정 |
| D | API 제공 대표 도면 우선·대체 규칙·사용자 지정 지원 |

**권장: D**

대표 도면 정보가 없는 경우 첫 번째 유효 도면을 임시 대표 도면으로 사용하며, 선정 출처를 기록합니다.

### Q170. 이미지 수집 실패 처리

| 선택 | 내용 |
|---|---|
| A | 특허 전체 수집 실패 |
| B | 이미지 참조 삭제 |
| C | 텍스트 적재 후 오류 로그 |
| D | 텍스트 적재·이미지 참조 유지·재처리 Queue 등록 |

**권장: D**

기존 Q117의 이미지 미확보 처리 정책을 유지합니다.

---

## D. 화학식·수학식·서열 목록 및 HTML

### Q171. 화학 구조식 파일 관리

| 선택 | 내용 |
|---|---|
| A | 화학 구조식 이미지 미수집 |
| B | 이미지 파일만 수집 |
| C | CDX·MOL 파일만 수집 |
| D | 이미지·CDX·MOL 참조 및 확보 가능한 원본 파일 관리 |

**권장: D**

USPTO XML에 다음 정보가 존재하는 경우 상호 연결합니다.

```xml
<chemistry id="CHEM-US-00098">
    <img file="US12674003-20260707-C00098.TIF"/>
</chemistry>

<us-chemistry
    idref="CHEM-US-00098"
    cdx-file="US12674003-20260707-C00098.CDX"
    mol-file="US12674003-20260707-C00098.MOL"/>
```

화학 구조식의 자동 분자 분석 및 구조 유사도 검색은 후속 확장 기능으로 구분합니다.

### Q172. 수학식 파일 관리

| 선택 | 내용 |
|---|---|
| A | 수학식 제외 |
| B | 이미지로만 저장 |
| C | 텍스트 또는 MathML만 저장 |
| D | 제공되는 원본 표현·MathML·이미지·참조 모두 관리 |

**권장: D**

원본에 없는 MathML이나 LaTeX를 임의로 생성하여 원본 데이터로 취급하지 않습니다.

### Q173. 표 내부 이미지 처리

| 선택 | 내용 |
|---|---|
| A | 표 내부 이미지 제외 |
| B | 이미지 별도 저장 |
| C | HTML 표에 이미지 연결 |
| D | HTML Table·구조화 JSON·셀 위치·이미지 참조 연결 |

**권장: D**

기존 Q114의 표 구조화 정책을 구체화합니다.

```text
TABLE-US-00002
    ├── Row 1
    │   ├── Cell 1: Text
    │   └── Cell 2: Image Reference
    └── Row 2
        ├── Cell 1: Image Reference
        └── Cell 2: Image Reference
```

### Q174. 서열 목록 파일 관리

| 선택 | 내용 |
|---|---|
| A | 서열 목록 제외 |
| B | 파일명만 저장 |
| C | 원본 파일 다운로드 |
| D | ST.25·ST.26 구분·원본 참조·선택적 다운로드 및 파싱 |

**권장: D**

| 항목 | 초기 구현 방향 |
|---|---|
| 서열 목록 존재 여부 | 필수 |
| 파일명 및 형식 | 필수 |
| ST.25/ST.26 구분 | 필수 |
| 원본 파일 다운로드 | 설정 가능 |
| SEQ ID별 상세 파싱 | 후속 확장 |
| 생물학적 서열 분석 | 후속 확장 |

### Q175. HTML 내 이미지 연결 방식

| 선택 | 내용 |
|---|---|
| A | 절대 파일 경로 삽입 |
| B | 상대 파일 경로 삽입 |
| C | Base64 이미지 삽입 |
| D | 논리적 파일 참조 및 렌더링 시 실제 경로 해석 |

**권장: D**

저장된 HTML에는 다음과 같은 논리적 참조를 유지합니다.

```html
<img
    src="patent-file://file-object-id"
    data-source-id="EMI-C00098"
    data-original-filename="US12674003-20260707-C00098.TIF"
    alt="Chemical structure"
/>
```

실제 HTML 조회 또는 Export 시에는 렌더링 모듈에서 유효한 이미지 경로로 변환합니다.

`patent-file://`은 시스템 내부 참조 형식이며 일반 브라우저에서 직접 지원되는 프로토콜은 아닙니다.

### Q176. OCR 지원 범위

| 선택 | 내용 |
|---|---|
| A | OCR 미지원 |
| B | 모든 이미지 자동 OCR |
| C | 사용자가 선택한 이미지 OCR |
| D | OCR 확장 인터페이스 및 선택적 실행 |

**권장: D**

초기 Production에서는 OCR 자동 실행을 비활성화하고, 원본 이미지 및 파일 참조 확보를 우선합니다.

---

## E. 저장공간 및 파일 운영 관리

### Q177. 저장공간 임계값

| 선택 | 내용 |
|---|---|
| A | 임계값 미관리 |
| B | 사용량 경고만 제공 |
| C | 임계값 도달 시 수집 중지 |
| D | 단계별 경고·자동 정리·수집 제한·안전 중지 |

**권장: D**

현재 SSD 여유 공간 50GB를 기준으로 다음 초기값을 제안합니다.

| 남은 디스크 공간 | 상태 | 동작 |
|---:|---|---|
| 15GB 초과 | NORMAL | 정상 수집 |
| 10~15GB | WARNING | 경고 및 캐시 정리 |
| 5~10GB | CRITICAL | 선택적 파일 수집 제한 |
| 5GB 미만 | STOP | 신규 수집 안전 중지 |

DB 트랜잭션, 체크포인트 저장, 임시 파일 정리 등 안전 종료에 필요한 공간은 확보해야 합니다.

### Q178. 자동 파일 정리 정책

| 선택 | 내용 |
|---|---|
| A | 자동 정리 미지원 |
| B | 임시 파일만 정리 |
| C | 오래된 파일부터 삭제 |
| D | 파일 유형·참조 여부·보존 기간·재생성 가능 여부 기반 정리 |

**권장: D**

자동 정리 우선순위는 다음과 같습니다.

| 순위 | 정리 대상 |
|---:|---|
| 1 | 정상 처리 완료된 임시 파일 |
| 2 | 재생성 가능한 썸네일 |
| 3 | 표시용 변환 이미지 캐시 |
| 4 | 만료된 실패 다운로드 임시 파일 |
| 5 | 보존 기간이 만료된 로그 |
| 6 | 참조가 없는 파일 객체 |
| 보호 | 유효한 문헌에서 참조 중인 원본 파일 |

유효한 참조가 존재하는 원본 파일은 저장공간 부족만을 이유로 자동 삭제하지 않습니다.

### Q179. 파일 무결성 및 정합성 검증

| 선택 | 내용 |
|---|---|
| A | 다운로드 시에만 검사 |
| B | 프로그램 시작 시 검사 |
| C | 정기적으로 전체 검사 |
| D | 다운로드 시 검증·선택적 정기 검사·복구 Queue |

**권장: D**

| 검증 항목 | 검사 내용 |
|---|---|
| 파일 존재 여부 | DB 참조와 실제 파일 비교 |
| 파일 크기 | 기록된 크기와 비교 |
| SHA-256 | 데이터 손상 여부 |
| 파일 형식 | 확장자 및 실제 형식 비교 |
| 참조 무결성 | 문헌·청구항·표·화학식 연결 |
| 고아 파일 | 참조가 없는 실제 파일 |
| 누락 파일 | 참조는 있으나 실제 파일 없음 |
| Manifest | DB와 Manifest 일치 여부 |

### Q180. 파일 수집 및 처리 설정

| 선택 | 내용 |
|---|---|
| A | 모든 파일 수집 활성화 |
| B | 모든 파일 수집 비활성화 |
| C | 파일 유형별 설정 |
| D | 환경·국가·파일 유형별 설정 및 실행 시 Override |

**권장: D**

기존 Q68의 Production 이미지 설정을 유지하면서 국가별 및 파일 유형별 설정이 가능하도록 확장합니다.

---

# 6. 파일 처리 상태 관리

파일의 발견, 다운로드, 검증, 변환, 보존 여부를 추적할 수 있도록 상태 모델을 정의합니다.

| 상태 코드 | 의미 |
|---|---|
| `DISCOVERED` | 원본에서 파일 참조 발견 |
| `QUEUED` | 다운로드 대기 |
| `DOWNLOADING` | 다운로드 중 |
| `DOWNLOADED` | 다운로드 완료 |
| `VALIDATING` | 무결성 검증 중 |
| `VALIDATED` | 검증 완료 |
| `PROCESSING` | 추출 또는 변환 중 |
| `STORED` | 영구 저장 완료 |
| `TEMPORARY` | 임시 보존 중 |
| `SKIPPED_BY_CONFIG` | 설정에 따라 미수집 |
| `NOT_PROVIDED` | 데이터 소스에서 파일 미제공 |
| `RETRY_PENDING` | 재처리 대기 |
| `FAILED` | 처리 실패 |
| `CORRUPTED` | 파일 손상 |
| `QUARANTINED` | 검증 실패로 격리 |
| `MISSING` | 실제 파일 누락 |
| `DELETED` | 정책에 따라 삭제 |

정상적인 파일 처리 흐름은 다음과 같습니다.

```text
DISCOVERED
    ↓
QUEUED
    ↓
DOWNLOADING
    ↓
DOWNLOADED
    ↓
VALIDATING
    ↓
VALIDATED
    ↓
PROCESSING
    ↓
STORED
```

실제 구현에서는 다운로드 상태, 무결성 상태, 보존 상태를 별도 필드로 구분하여 하나의 파일이 여러 상태를 동시에 가질 수 있도록 설계하는 것을 권장합니다.

---

# 7. 파일 메타데이터 상세 설계

## 7.1 `file_object` 테이블

| 필드명 | 자료형 | 설명 |
|---|---|---|
| `object_id` | TEXT | 실제 파일 객체 식별자 |
| `sha256` | TEXT | SHA-256 해시 |
| `relative_path` | TEXT | Storage Root 기준 경로 |
| `file_size_bytes` | INTEGER | 파일 크기 |
| `mime_type` | TEXT | 실제 MIME Type |
| `file_extension` | TEXT | 파일 확장자 |
| `compression_type` | TEXT | 압축 방식 |
| `original_sha256` | TEXT | 압축 전 원본 해시 |
| `original_size_bytes` | INTEGER | 압축 전 파일 크기 |
| `reference_count` | INTEGER | 참조 수 캐시 |
| `integrity_status` | TEXT | 무결성 상태 |
| `created_at` | DATETIME | 생성일시 |
| `last_verified_at` | DATETIME | 마지막 검증일시 |
| `last_accessed_at` | DATETIME | 마지막 접근일시 |

`reference_count`는 실제 참조 관계로부터 재계산할 수 있어야 하며, 해당 값만을 기준으로 원본 파일을 삭제하지 않습니다.

## 7.2 `patent_file` 테이블

| 필드명 | 자료형 | 설명 |
|---|---|---|
| `file_id` | INTEGER | 로컬 PK |
| `file_key` | TEXT | 전역 파일 식별자 |
| `document_key` | TEXT | 문헌 식별자 |
| `object_id` | TEXT | 실제 파일 객체 |
| `file_type` | TEXT | 파일 유형 |
| `original_filename` | TEXT | 원본 파일명 |
| `normalized_filename` | TEXT | 정규화 파일명 |
| `source_system` | TEXT | 수집 출처 |
| `source_url` | TEXT | 민감정보 제거된 원본 URL |
| `source_element_id` | TEXT | XML 요소 ID |
| `download_status` | TEXT | 다운로드 상태 |
| `retention_status` | TEXT | 보존 상태 |
| `downloaded_at` | DATETIME | 다운로드 일시 |
| `source_hash` | TEXT | 출처 제공 해시 |
| `job_id` | TEXT | 수집 작업 ID |
| `created_at` | DATETIME | 최초 등록일 |
| `updated_at` | DATETIME | 최종 변경일 |

## 7.3 `patent_file_reference` 테이블

| 필드명 | 자료형 | 설명 |
|---|---|---|
| `reference_id` | INTEGER | 참조 PK |
| `file_key` | TEXT | 파일 식별자 |
| `document_key` | TEXT | 문헌 식별자 |
| `reference_type` | TEXT | 참조 대상 유형 |
| `reference_key` | TEXT | 참조 대상 식별자 |
| `source_element_id` | TEXT | 원본 XML ID |
| `display_order` | INTEGER | 표시 순서 |
| `page_number` | INTEGER | 페이지 번호 |
| `row_number` | INTEGER | 표 행 번호 |
| `column_number` | INTEGER | 표 열 번호 |
| `source_xpath` | TEXT | 원본 XML 내 위치 |
| `created_at` | DATETIME | 등록일시 |

참조 대상 유형은 다음과 같이 구분합니다.

| 코드 | 대상 |
|---|---|
| `DOCUMENT` | 특허 문헌 전체 |
| `ABSTRACT` | 요약 |
| `SECTION` | 명세서 Section |
| `PARAGRAPH` | 문단 |
| `CLAIM` | 청구항 |
| `DRAWING` | 도면 |
| `TABLE` | 표 |
| `TABLE_CELL` | 표 내부 셀 |
| `FORMULA` | 화학식 및 수학식 |
| `SEQUENCE` | 서열 목록 |

---

# 8. 초기 파일 관리 설정 권장값

Q151~Q180의 권장안을 적용할 경우 다음과 같은 설정 구조를 사용합니다.

```yaml
file_management:
  enabled: true

  storage:
    mode: CONTENT_ADDRESSED
    root_path: ./data/files
    path_type: RELATIVE
    hash_algorithm: SHA256
    deduplication_scope: GLOBAL
    manifest_enabled: true
    manifest_regeneratable: true

  source:
    preserve_xml: true
    preserve_json: true
    compression: GZIP
    compression_level: 6
    preserve_failed_response: configurable
    redact_credentials: true

  pdf:
    mode: TEMPORARY
    delete_after_success: true
    preserve_on_failure: true
    failed_retention_hours: 72

  archive:
    selective_extraction: true
    validate_before_extraction: true
    prevent_path_traversal: true
    preserve_original: configurable

  drawing:
    acquisition_mode: SOURCE_SPECIFIC
    preserve_original: true
    preserve_original_number: true
    representative_image:
      mode: SOURCE_FIRST
      fallback: FIRST_VALID_DRAWING

  image:
    preserve_original: true
    tiff_conversion:
      enabled: true
      output_format: PNG
      mode: ON_DEMAND
      multipage_support: true

    thumbnail:
      enabled: true
      mode: ON_DEMAND
      max_width: 512
      max_height: 512

  chemistry:
    preserve_references: true
    image_download: configurable
    cdx_download: configurable
    mol_download: configurable
    molecular_analysis: false

  mathematics:
    preserve_original: true
    preserve_mathml: true
    preserve_image_reference: true

  sequence_listing:
    preserve_reference: true
    support_st25: true
    support_st26: true
    download_enabled: configurable
    detailed_parsing: false

  html:
    image_reference_mode: LOGICAL_REFERENCE
    resolve_on_render: true
    embed_base64: false

  ocr:
    enabled: false
    extensible: true

  disk_space:
    warning_free_gb: 15
    critical_free_gb: 10
    stop_free_gb: 5

  cleanup:
    enabled: true
    delete_completed_temp: true
    delete_expired_cache: true
    protect_referenced_originals: true
    orphan_cleanup:
      enabled: true
      grace_period_hours: 168
      verify_references_before_delete: true

  integrity:
    verify_on_download: true
    periodic_verification: true
    repair_queue_enabled: true
```

위 YAML은 논리적 설정 구조 초안입니다. `configurable`로 표시된 항목은 실제 실행 설정에서 허용된 열거형 또는 Boolean 값으로 구체화해야 합니다.

---

# 9. SSD 50GB 저장공간 대응

## 9.1 파일 저장공간 최적화 정책

| 대상 | 최적화 정책 |
|---|---|
| 원본 XML | GZIP 압축 |
| 원본 JSON | GZIP 압축 |
| PDF | 임시 다운로드 및 삭제 |
| TIFF | 원본 유지, PNG 필요 시 생성 |
| 썸네일 | 조회 시 생성 |
| 동일 파일 | SHA-256 중복 제거 |
| CDX·MOL | 파일 유형별 선택 수집 |
| 서열 목록 | 선택적 다운로드 |
| 변환 이미지 | 캐시 관리 |
| 실패 파일 | 보존 기간 제한 |
| DuckDB | 바이너리 미복제 |
| SQLite3 | 바이너리 미저장 기본 |

## 9.2 저장공간 기반 수집량 산정

현재 특허 1건당 실제 평균 저장 용량이 측정되지 않았으므로 아래는 가정에 따른 산정 예시입니다.

50GB 중 10GB를 안전 여유 공간으로 유지하고 나머지 40GB를 사용한다고 가정합니다.

| 특허 문헌 1건당 전체 저장 용량 | 예상 저장 가능 문헌 수 |
|---:|---:|
| 50KB | 약 800,000건 |
| 100KB | 약 400,000건 |
| 250KB | 약 160,000건 |
| 500KB | 약 80,000건 |
| 1MB | 약 40,000건 |
| 2MB | 약 20,000건 |
| 5MB | 약 8,000건 |

여기서 문헌당 저장 용량은 SQLite3, DuckDB, 검색 인덱스, 원본 데이터, 이미지 등을 합산한 실효 용량입니다.

실제 수집 가능량은 Phase 2.7에서 표본 데이터를 사용하여 측정하도록 합니다.

## 9.3 저장공간 측정용 Benchmark 제안

| 측정 항목 | 표본 규모 제안 |
|---|---:|
| KR 공개특허 | 1,000건 |
| KR 등록특허 | 1,000건 |
| US 공개특허 | 1,000건 |
| US 등록특허 | 1,000건 |
| 화학·바이오 특허 | 100건 |
| 다수 도면 포함 특허 | 100건 |

측정 대상은 평균 용량뿐 아니라 중앙값, P95, 최대 용량, 이미지 개수, 압축률, DB별 저장 용량 및 전문 검색 인덱스 증가량을 포함합니다.

---

# 10. 초기 개발 범위 제안

| 우선순위 | 구현 기능 |
|---|---|
| P0 | 파일 참조 추출 |
| P0 | 파일 메타데이터 관리 |
| P0 | SHA-256 무결성 검증 |
| P0 | 해시 기반 중복 제거 |
| P0 | 상대 경로 저장 |
| P0 | 원본 XML·JSON 압축 |
| P0 | PDF 임시 다운로드 및 정리 |
| P0 | 다운로드 실패 재처리 |
| P0 | 저장공간 임계값 관리 |
| P0 | 국가별 파일 수집 Adapter |
| P0 | 화학식·수학식·서열 목록 참조 보존 |
| P1 | 문헌별 JSON Manifest |
| P1 | TIFF → PNG 변환 |
| P1 | 다중 페이지 TIFF 처리 |
| P1 | 대표 도면 및 썸네일 |
| P1 | HTML 이미지 렌더링 |
| P1 | 파일 정합성 검사 |
| P1 | 고아 파일 정리 |
| P2 | 화학 구조식 상세 분석 |
| P2 | 서열 목록 상세 파싱 |
| P2 | 이미지 OCR |
| P2 | 이미지 유사도 검색 |
| P2 | 화학 구조식 검색 |
| P2 | 외부 Object Storage 연동 |

P0·P1·P2는 이번 단계에서 제안하는 구현 우선순위입니다. 기존 Q57~Q59, Q65, Q68의 확정 요구사항을 축소하거나 대체하지 않습니다.

---

# 11. 답변 양식

Q151. 물리적 파일 저장 구조: D
Q152. 원본 파일명 관리: D
Q153. 파일 경로 저장 방식: D
Q154. 파일 무결성 해시: D
Q155. 동일 파일 중복 제거 범위: D
Q156. 문헌별 파일 Manifest: D
Q157. 원본 XML 및 JSON 저장 방식: D
Q158. 원본 API 응답 보존 범위: D
Q159. PDF 파일 처리: D
Q160. PDF 추출 실패 시 처리: D
Q161. 압축 패키지 처리: D
Q162. 원본 파일 변경 감지: D
Q163. 전체 도면 수집 방식: D
Q164. 도면 번호 및 순서 관리: D
Q165. 이미지 원본 형식 보존: D
Q166. TIFF 이미지 처리: D
Q167. 이미지 해상도 및 압축 정책: D
Q168. 썸네일 생성 방식: D
Q169. 대표 도면 선정 방식: D
Q170. 이미지 수집 실패 처리: D
Q171. 화학 구조식 파일 관리: D
Q172. 수학식 파일 관리: D
Q173. 표 내부 이미지 처리: D
Q174. 서열 목록 파일 관리: D
Q175. HTML 내 이미지 연결 방식: D
Q176. OCR 지원 범위: D
Q177. 저장공간 임계값: D
Q178. 자동 파일 정리 정책: D
Q179. 파일 무결성 및 정합성 검증: D
Q180. 파일 수집 및 처리 설정: D

추가 요구사항:

모든 권장안에 동의한다면 **“Q151~Q180 모두 권장안 적용”**이라고 답변하시면 됩니다.

---

# 12. 다음 단계 예고

Q151~Q180 확정 이후에는 **Phase 2.7 — 성능 및 병렬 처리 상세 설계(Q181~Q210)**를 진행합니다.

| 설계 영역 | 주요 검토 사항 |
|---|---|
| 실행 모델 | 동기·비동기·멀티프로세싱 |
| API 병렬 호출 | 국가별 동시 요청 수 |
| Rate Limit | KIPRIS 및 USPTO 호출 제한 |
| USPTO ODP | Q71의 주간 1,200,000회 제한 반영 |
| 작업 스케줄링 | 수집·파싱·다운로드·DB 적재 |
| SQLite3 | Single Writer 및 WAL |
| DuckDB | Batch 적재 및 병렬 분석 |
| Queue | 최대 크기 및 Backpressure |
| 메모리 | Worker별 메모리 제한 |
| CPU | 코어 수 기반 자동 설정 |
| SSD | 디스크 I/O 및 임시 파일 관리 |
| 네트워크 | 연결 재사용 및 Timeout |
| 이미지 | 병렬 다운로드 및 변환 |
| Benchmark | 처리량 및 저장 용량 실측 |
| 성능 지표 | TPS·처리시간·실패율·자원 사용률 |
| Graceful Shutdown | 안전 종료 및 작업 재개 |

---

**현재 확정 범위는 Q150까지입니다.** 이번 단계의 해시 기반 파일 저장 구조, GZIP 압축 기본값, 72시간 임시 보존, 512px 썸네일, 저장공간 임계값 및 파일 관리 테이블은 신규 설계 제안입니다.

아직 실제 API 호출, 파일 다운로드, 저장공간 Benchmark, DDL 작성 및 프로그램 구현은 수행하지 않았습니다. 또한 기존 PRD 파일 자체를 수정한 것은 아니며, 현재 대화에서 확정 요구사항을 누적 관리하고 있습니다. 최종 통합 PRD 작성 시 Q1~Q72의 상세 원문 및 기존 확정 정책과의 정합성을 검증해야 합니다.



# ==========================================================================================

Q151~Q180의 권장안을 모두 **확정 요구사항(Confirmed)**으로 반영합니다.

이로써 **Phase 2.6 — 파일 및 이미지 관리 상세 설계**를 마무리하고, **Phase 2.7 — 성능 및 병렬 처리 상세 설계(Q181~Q210)**를 진행합니다.

# 1. PRD 진행 현황

| 단계 | 설계 영역 | 상태 |
|---|---|---|
| Phase 1 | 기본 요구사항 정의(Q1~Q72) | 확정 원문 대조 필요 |
| Phase 2.1 | 시스템 실행 및 수집 아키텍처 | 확정 |
| Phase 2.2 | 데이터 수집 및 증분 업데이트 | 확정 |
| Phase 2.3 | 오류 처리 및 복구 | 확정 |
| Phase 2.4 | 데이터 정규화 및 XML 파싱 | 확정 |
| Phase 2.5 | 데이터베이스 상세 설계 | 확정 |
| Phase 2.6 | 파일 및 이미지 관리 | **확정 완료** |
| Phase 2.7 | 성능 및 병렬 처리 | **진행 중** |
| Phase 2.8 | 설정 및 보안 | 예정 |
| Phase 2.9 | 테스트 및 데이터 검증 | 예정 |
| Phase 2.10 | 배포 및 운영 | 예정 |

**현재 확정 요구사항: Q180까지**

## 1.1 Phase 2.6 확정 요구사항

| ID | 항목 | 확정 정책 |
|---|---|---|
| Q151 | 물리적 파일 저장 | SHA-256 기반 저장 + 문헌별 Manifest |
| Q152 | 파일명 | 원본·정규화 파일명·물리적 경로 관리 |
| Q153 | 파일 경로 | Storage Root 기준 상대 경로 |
| Q154 | 무결성 | SHA-256 및 원본 체크섬 |
| Q155 | 중복 제거 | 전체 국가·연도·문헌 범위 |
| Q156 | Manifest | DB 기준 생성 및 재생성 |
| Q157 | 원본 압축 | GZIP 기본, 압축 방식 설정 |
| Q158 | API 응답 | 성공 응답 보존·실패 응답 선택 보존 |
| Q159 | PDF | 임시 다운로드·추출·검증·삭제 |
| Q160 | PDF 실패 | 72시간 임시 보존 및 재처리 |
| Q161 | 압축 패키지 | 선택 추출 및 검증 |
| Q162 | 파일 변경 | ETag·수정일·크기·해시 비교 |
| Q163 | 전체 도면 | 국가별 Drawing Adapter |
| Q164 | 도면 번호 | 원본 번호·순서·하위 도면 |
| Q165 | 이미지 형식 | 원본 보존 및 표시용 이미지 생성 |
| Q166 | TIFF | 다중 페이지 지원 및 PNG 변환 |
| Q167 | 이미지 압축 | 원본 유지·용도별 변환 |
| Q168 | 썸네일 | ON_DEMAND 기본 |
| Q169 | 대표 도면 | API 우선·대체 규칙·사용자 지정 |
| Q170 | 이미지 실패 | 텍스트 적재·참조 유지·재처리 |
| Q171 | 화학 구조식 | 이미지·CDX·MOL 연결 |
| Q172 | 수학식 | 원본·MathML·이미지 관리 |
| Q173 | 표 이미지 | HTML·JSON·셀 위치 연결 |
| Q174 | 서열 목록 | ST.25·ST.26 구분 및 선택 수집 |
| Q175 | HTML 이미지 | 논리적 참조 및 렌더링 시 해석 |
| Q176 | OCR | 확장 인터페이스·초기 비활성화 |
| Q177 | 저장공간 | 15GB 경고·10GB 제한·5GB 중지 |
| Q178 | 파일 정리 | 참조·보존 기간·재생성 가능 여부 |
| Q179 | 무결성 검사 | 다운로드·정기 검사·복구 Queue |
| Q180 | 파일 설정 | 환경·국가·유형별 설정 및 Override |

---

# 2. Phase 2.7 — 성능 및 병렬 처리 상세 설계

## 2.1 설계 목표

이번 단계에서는 대량의 특허 데이터를 안정적으로 수집하고, 제한된 하드웨어 환경에서도 장기간 연속 실행할 수 있는 처리 아키텍처를 정의합니다.

현재까지 확인된 주요 제약조건은 다음과 같습니다.

| 항목 | 조건 |
|---|---|
| 초기 개발 목표 기간 | 1개월 |
| 저장장치 | SSD |
| 현재 SSD 여유 공간 | 50GB |
| 운영 데이터베이스 | SQLite3 |
| 분석 데이터베이스 | DuckDB |
| 기본 DB 분할 | 두 DB 모두 COUNTRY_YEAR |
| 주요 데이터 소스 | KIPRIS Plus, USPTO ODP |
| USPTO ODP API 제한 | Patent File Wrapper Documents API 그룹 주간 1,200,000회 |
| PDF 보존 | 임시 다운로드 후 삭제 |
| 파일 중복 제거 | SHA-256 기반 |
| 이미지 수집 | 환경·국가·유형별 설정 |
| CPU 사양 | 미확정 |
| RAM 사양 | 미확정 |
| 네트워크 대역폭 | 미확정 |

CPU 및 RAM 사양이 확정되지 않았으므로, 특정 하드웨어에 종속되지 않는 **자동 자원 감지 및 설정 기반 실행 구조**를 권장합니다.

## 2.2 핵심 성능 설계 원칙

| 원칙 | 설계 방향 |
|---|---|
| 처리량 | API 호출과 데이터 처리 병렬화 |
| 안정성 | 무제한 병렬 처리 금지 |
| 데이터 정합성 | 문헌 단위 트랜잭션 보장 |
| 메모리 효율 | Streaming 및 제한된 Queue |
| 디스크 효율 | Batch Write 및 임시 공간 제한 |
| API 제한 준수 | 중앙 집중형 Rate Limiter |
| 확장성 | Worker 수 및 실행 모델 설정 |
| 장애 복구 | Checkpoint 및 작업 재개 |
| 관측 가능성 | 처리량·병목·자원 사용률 측정 |
| 데이터 보호 | 성능보다 데이터 무결성 우선 |

---

# 3. 병렬 처리 아키텍처

## 3.1 전체 Pipeline

```text
                    Job Scheduler
                          │
                          ▼
                  Task Dispatcher
                          │
              ┌───────────┴───────────┐
              ▼                       ▼
       KIPRIS Adapter            USPTO Adapter
              │                       │
              └───────────┬───────────┘
                          ▼
                   Rate Limiter
                          │
                          ▼
                 Async HTTP Workers
                          │
                          ▼
                 Raw Response Queue
                          │
                          ▼
                   Parser Workers
                          │
                          ▼
                Normalization Workers
                          │
               ┌──────────┴──────────┐
               ▼                     ▼
          DB Write Queue        File Task Queue
               │                     │
               ▼                     ▼
        SQLite Single Writer    File Downloader
               │                     │
               ▼                     ▼
         Change Event Queue     File Processor
               │                     │
               ▼                     ▼
         DuckDB Sync Worker     File Storage
               │                     │
               └──────────┬──────────┘
                          ▼
                  Integrity Validator
                          │
                          ▼
                 Metrics / Checkpoint
```

## 3.2 작업 유형별 실행 모델

모든 작업에 동일한 병렬 처리 방식을 적용하기보다는 I/O 중심 작업과 CPU 중심 작업을 구분합니다.

| 작업 | 특성 | 권장 실행 모델 |
|---|---|---|
| API 호출 | Network I/O | Async I/O |
| XML 다운로드 | Network I/O | Async I/O |
| JSON 다운로드 | Network I/O | Async I/O |
| PDF 다운로드 | Network I/O | Async I/O |
| 이미지 다운로드 | Network I/O | Async I/O |
| XML 파싱 | CPU·Memory | Process Pool 또는 제한된 Worker |
| JSON 파싱 | CPU | Worker Pool |
| 데이터 정규화 | CPU | Worker Pool |
| SHA-256 계산 | CPU·Disk I/O | 제한된 Thread Pool |
| GZIP 압축 | CPU·Disk I/O | Worker Pool |
| TIFF 변환 | CPU·Memory | Process Pool |
| PDF 추출 | CPU·Memory | Process Pool |
| SQLite3 적재 | Disk I/O | Single Writer |
| DuckDB 적재 | CPU·Disk I/O | Batch Sync Worker |
| DuckDB 분석 | CPU·Memory | DuckDB 내부 병렬 처리 |
| 파일 정합성 검사 | Disk I/O | 제한된 Worker |

---

# 4. Phase 2.7 요구사항 질의(Q181~Q210)

## A. 실행 모델 및 Worker 관리

### Q181. 기본 병렬 처리 모델

| 선택 | 내용 |
|---|---|
| A | 모든 작업 순차 처리 |
| B | 멀티스레딩 중심 |
| C | 멀티프로세싱 중심 |
| D | Async I/O + Thread Pool + Process Pool 혼합 |

**권장: D**

네트워크 요청은 비동기 처리하고, 대용량 XML 파싱 및 이미지 변환은 필요에 따라 별도 프로세스로 처리합니다.

### Q182. CPU 및 RAM 자동 감지

| 선택 | 내용 |
|---|---|
| A | 하드웨어 사양 수동 입력 |
| B | CPU 코어 수만 감지 |
| C | CPU 및 RAM 자동 감지 |
| D | CPU·RAM·디스크 자동 감지 및 수동 Override |

**권장: D**

프로그램 시작 시 다음 정보를 수집합니다.

| 감지 항목 | 활용 목적 |
|---|---|
| Logical CPU | Worker 수 산정 |
| Physical CPU | CPU 작업 병렬도 참고 |
| Total RAM | 메모리 예산 산정 |
| Available RAM | 실행 시 Worker 제한 |
| Disk Free Space | 저장공간 제한 |
| Disk Usage | I/O 및 저장공간 관리 |
| OS | 실행 방식 결정 |

### Q183. Worker 수 결정 방식

| 선택 | 내용 |
|---|---|
| A | 고정 Worker 수 |
| B | CPU 코어 수와 동일 |
| C | 사용자 설정 |
| D | 자동 산정·최대값 제한·수동 설정 |

**권장: D**

초기 Worker 수 산정 규칙은 다음과 같이 제안합니다.

| Worker | 초기 권장값 |
|---|---|
| HTTP Worker | 4 |
| XML Parser Worker | CPU 코어 수 및 RAM 기반, 최대 4 |
| JSON Parser Worker | 2 |
| File Download Worker | 2 |
| Image Conversion Worker | 1 |
| PDF Processing Worker | 1 |
| SQLite Writer | DB 분할당 최대 1 |
| DuckDB Sync Worker | 1 |

이는 성능 실측 전 보수적인 초기 설정입니다.

### Q184. Worker 동적 조절

| 선택 | 내용 |
|---|---|
| A | 실행 중 조절하지 않음 |
| B | 사용자 수동 조절 |
| C | CPU 사용률 기반 조절 |
| D | CPU·RAM·Queue·API 응답·디스크 상태 기반 조절 |

**권장: D**

초기 Production에서는 동시 HTTP 요청 수와 작업 제출량 조절을 우선 구현합니다. Process Pool 자체의 동적 재구성은 후속 확장 대상으로 둡니다.

### Q185. 작업 우선순위

| 선택 | 내용 |
|---|---|
| A | FIFO |
| B | 국가별 고정 우선순위 |
| C | 작업 유형별 고정 우선순위 |
| D | 우선순위 Queue 및 대기시간 기반 보정 |

**권장: D**

| 작업 | 우선순위 |
|---|---:|
| 안전 종료 및 Checkpoint | 0 |
| DB 트랜잭션 완료 | 1 |
| 실패 작업 복구 | 2 |
| 증분 업데이트 | 3 |
| 기본정보 수집 | 4 |
| 명세서 및 청구항 | 5 |
| 원본 파일 수집 | 6 |
| 도면 및 부속 파일 | 7 |
| DuckDB 동기화 | 8 |
| 썸네일 생성 | 9 |
| 정기 무결성 검사 | 10 |

숫자가 작을수록 높은 우선순위입니다. 낮은 우선순위 작업이 계속 지연되지 않도록 대기시간에 따른 우선순위 보정 및 DuckDB 최대 동기화 지연시간을 적용합니다.

### Q186. 국가별 병렬 수집

| 선택 | 내용 |
|---|---|
| A | 한 국가씩 순차 수집 |
| B | 모든 국가 동시 수집 |
| C | 사용자 지정 국가 동시 수집 |
| D | 국가별 독립 Queue 및 전체 자원 제한 |

**권장: D**

국가별 API 장애가 다른 국가의 수집 작업에 영향을 주지 않도록 격리합니다.

---

## B. API 호출 및 네트워크 관리

### Q187. HTTP Client 관리

| 선택 | 내용 |
|---|---|
| A | 요청마다 연결 생성 |
| B | 국가별 연결 재사용 |
| C | 전체 공통 HTTP Client |
| D | 데이터 소스별 Connection Pool 및 Keep-Alive |

**권장: D**

HTTP 연결 재사용을 통해 TCP 및 TLS 연결 비용을 줄입니다.

### Q188. API 동시 요청 제한

| 선택 | 내용 |
|---|---|
| A | 제한 없음 |
| B | 전체 공통 제한 |
| C | 국가별 제한 |
| D | 전체·국가·API 그룹·Endpoint별 제한 |

**권장: D**

| 제한 계층 | 설명 |
|---|---|
| Global | 프로그램 전체 동시 요청 |
| Source | KIPRIS Plus, USPTO ODP |
| API Group | 동일 호출 한도를 공유하는 API 그룹 |
| Endpoint | 개별 API |
| Credential Scope | 인증키 또는 계정 단위 제한 |

초기 동시 요청 수는 공식 API 제한과 실측 결과에 따라 조정합니다.

### Q189. Rate Limiter 구현

| 선택 | 내용 |
|---|---|
| A | 요청 간 고정 Sleep |
| B | 초당 요청 수 제한 |
| C | Token Bucket |
| D | Token Bucket 및 기간별 호출량 제한 |

**권장: D**

다음과 같은 제한을 동시에 지원합니다.

| 제한 유형 | 지원 |
|---|---|
| 초당 호출량 | 지원 |
| 분당 호출량 | 지원 |
| 시간당 호출량 | 지원 |
| 일간 호출량 | 지원 |
| 주간 호출량 | 지원 |
| 월간 호출량 | 지원 |
| 동시 요청 수 | 지원 |

### Q190. USPTO ODP 주간 호출 제한

| 선택 | 내용 |
|---|---|
| A | 제한 관리 미지원 |
| B | 실행 세션 내 호출량 관리 |
| C | 주간 호출량 DB 기록 |
| D | 영구 호출량 기록·공유 API 그룹·안전 예산 관리 |

**권장: D**

Q71에서 제공한 주간 1,200,000회 제한을 Patent File Wrapper Documents API 그룹에 적용합니다.

| 항목 | 권장 설정 |
|---|---:|
| 제공된 주간 한도 | 1,200,000회 |
| 경고 기준 | 960,000회(80%) |
| 제한 강화 | 1,080,000회(90%) |
| 신규 일반 요청 중지 | 1,140,000회(95%) |
| 안전 예비 호출량 | 60,000회(5%) |

균등 사용으로 환산하면 다음과 같습니다.

| 기간 | 평균 호출량 |
|---|---:|
| 1주 | 1,200,000 |
| 1일 | 약 171,429 |
| 1시간 | 약 7,143 |
| 1분 | 약 119 |
| 1초 | 약 1.98 |

위 환산값은 장기 호출 예산이며, USPTO가 초당 1.98회 호출을 공식적으로 제한한다는 의미는 아닙니다.

주간 한도의 정확한 초기화 시각, 시간대, 실패 요청의 차감 여부 및 계정별 공유 범위는 공식 명세 확인 후 설정합니다.

### Q191. KIPRIS Plus 호출 제한

| 선택 | 내용 |
|---|---|
| A | 제한 없음 |
| B | 모든 API 동일 제한 |
| C | API별 제한 설정 |
| D | 서비스·API·인증키별 제한 및 사용량 기록 |

**권장: D**

KIPRIS Plus 상품별 계약 조건과 API 제공 정책이 다를 수 있으므로 호출량을 코드에 고정하지 않습니다.

Q55에 추가한 CPC 조회 API도 독립 Endpoint로 등록합니다.

```text
Source: KIPRIS_PLUS

Endpoint: patentCpcInfo

Request Parameter:
    applicationNumber
    accessKey

Response Mapping:
    CooperativepatentclassificationNumber
    CooperativepatentclassificationDate
```

### Q192. API 호출량 집계 기준

| 선택 | 내용 |
|---|---|
| A | 성공 요청만 집계 |
| B | 실패 요청만 별도 집계 |
| C | 전체 HTTP 요청 집계 |
| D | 전체 시도·성공·실패·재시도·차감 추정량 구분 |

**권장: D**

| 집계 필드 | 의미 |
|---|---|
| `attempted_count` | 전송 시도 |
| `successful_count` | 성공 |
| `failed_count` | 실패 |
| `retry_count` | 재시도 |
| `rate_limited_count` | 호출 제한 응답 |
| `estimated_quota_count` | API 한도 차감 추정 |
| `provider_quota_count` | 제공자가 반환한 실제 사용량 |
| `remaining_quota` | 확인 또는 추정된 잔여량 |

공식 차감 기준을 확인하기 전에는 외부 전송을 시도한 요청을 보수적으로 예산에 포함합니다.

### Q193. HTTP Timeout 설정

| 선택 | 내용 |
|---|---|
| A | 모든 요청 동일 Timeout |
| B | Timeout 미설정 |
| C | API별 Timeout |
| D | 연결·읽기·전체 요청·파일 다운로드별 Timeout |

**권장: D**

| 항목 | 초기 권장값 |
|---|---:|
| Connect Timeout | 10초 |
| Metadata Read Timeout | 30초 |
| Metadata Total Timeout | 60초 |
| File Read Timeout | 60초 |
| File Total Timeout | 300초 |
| Connection Pool Timeout | 30초 |

대용량 파일은 별도의 최대 다운로드 시간 및 진행률 감시 정책을 적용합니다.

### Q194. API 응답 속도 저하 대응

| 선택 | 내용 |
|---|---|
| A | 기존 호출 속도 유지 |
| B | 즉시 수집 중지 |
| C | 고정 대기시간 적용 |
| D | 응답 지연·429·503·Retry-After 기반 호출량 조절 |

**권장: D**

API 제공자가 반환하는 `Retry-After` 값을 우선 적용하고, 기존 Phase 2.3에서 확정한 재시도 및 오류 복구 정책과 연계합니다.

---

## C. Queue 및 데이터 처리

### Q195. Queue 저장 방식

| 선택 | 내용 |
|---|---|
| A | 메모리 Queue만 사용 |
| B | SQLite Queue만 사용 |
| C | 파일 기반 Queue |
| D | 영구 작업 Queue + 제한된 메모리 Queue |

**권장: D**

```text
Persistent Task Queue
         │
         ▼
Bounded In-Memory Queue
         │
         ▼
       Worker
         │
         ▼
    Result Commit
```

프로그램이 비정상 종료되더라도 영구 Queue에서 작업을 복구할 수 있어야 합니다.

### Q196. Queue 최대 크기

| 선택 | 내용 |
|---|---|
| A | 무제한 |
| B | 전체 공통 최대 크기 |
| C | 작업 유형별 최대 건수 |
| D | 작업 유형별 건수 및 메모리 사용량 제한 |

**권장: D**

| Queue | 초기 최대 건수 | 초기 메모리 예산 |
|---|---:|---:|
| HTTP Task Queue | 1,000 | 32MB |
| Raw Response Queue | 100 | 128MB |
| Parsing Queue | 100 | 128MB |
| Normalization Queue | 100 | 128MB |
| DB Write Queue | 500 | 128MB |
| File Download Queue | 500 | 32MB |
| Image Conversion Queue | 20 | 32MB |
| DuckDB Sync Queue | 1,000 | 64MB |

메모리 예산은 초기 상한이며, 실제 가용 RAM에 따라 축소합니다. 대용량 파일은 Queue에 바이너리 전체를 넣지 않고 파일 경로와 메타데이터만 전달합니다.

### Q197. Backpressure 정책

| 선택 | 내용 |
|---|---|
| A | Queue가 가득 차도 수집 지속 |
| B | Queue 초과 작업 폐기 |
| C | Queue가 가득 차면 일시 정지 |
| D | 단계별 생산량 조절 및 상위 Pipeline 일시 정지 |

**권장: D**

```text
Queue 사용률 70% → 경고
Queue 사용률 85% → 신규 작업 제출량 감소
Queue 사용률 95% → 상위 Pipeline 일시 정지
Queue 사용률 50% 이하 → 정상 처리 재개
```

수집한 특허 데이터를 Queue 초과를 이유로 폐기하지 않습니다.

### Q198. 대용량 XML 처리

| 선택 | 내용 |
|---|---|
| A | XML 전체 메모리 적재 |
| B | 파일 단위 DOM 파싱 |
| C | Streaming Parsing |
| D | 파일 크기 기반 DOM·Streaming 자동 선택 |

**권장: D**

| XML 크기 | 초기 처리 방식 |
|---|---|
| 5MB 이하 | 일반 구조 파싱 가능 |
| 5MB 초과 | Streaming 우선 |
| 50MB 초과 | 별도 대용량 작업으로 분리 |
| 비정상 크기 | 제한 및 검증 |

USPTO XML에 다수의 화학식, 표, 청구항 및 서열 참조가 포함된 경우에도 원본 순서와 계층 구조를 보존해야 합니다.

### Q199. 대용량 파일 다운로드

| 선택 | 내용 |
|---|---|
| A | 전체 파일 메모리 적재 |
| B | 전체 다운로드 후 저장 |
| C | Chunk 단위 저장 |
| D | Streaming Download·임시 파일·재개 가능 여부 확인 |

**권장: D**

초기 다운로드 Chunk 크기는 256KiB로 제안합니다.

서버가 HTTP Range 요청을 지원하는 경우에만 부분 다운로드 재개를 사용하며, 원본 변경 여부를 검증할 수 없는 경우 처음부터 다시 다운로드합니다.

### Q200. 작업 간 데이터 전달

| 선택 | 내용 |
|---|---|
| A | 모든 원본 데이터 복사 전달 |
| B | Python 객체 전달 |
| C | 파일 경로 전달 |
| D | 크기·유형 기반 객체 및 파일 참조 혼합 |

**권장: D**

| 데이터 | 전달 방식 |
|---|---|
| 작업 ID | 객체 |
| 기본 서지정보 | 객체 |
| 소형 JSON | 객체 |
| 소형 XML | 객체 또는 파일 참조 |
| 대용량 XML | 파일 참조 |
| PDF | 파일 참조 |
| 이미지 | 파일 참조 |
| 압축 패키지 | 파일 참조 |

---

## D. 데이터베이스 및 디스크 성능

### Q201. SQLite3 Writer 구조

| 선택 | 내용 |
|---|---|
| A | 모든 Worker가 직접 DB Write |
| B | 전체 DB 단일 Writer |
| C | 분할 DB별 Writer |
| D | 분할 DB별 Single Writer 및 전체 Writer 수 제한 |

**권장: D**

COUNTRY_YEAR 분할 정책에 따라 각 분할 DB에 동시에 하나의 Writer만 접근하도록 합니다.

```text
SQLite Write Dispatcher
          │
          ├── KR_2025.db → Single Writer
          ├── KR_2026.db → Single Writer
          ├── US_2025.db → Single Writer
          └── US_2026.db → Single Writer
```

초기 전체 동시 Writer 수는 2개로 제한하고, SSD 성능 실측 후 변경합니다.

### Q202. SQLite3 Journal 설정

| 선택 | 내용 |
|---|---|
| A | DELETE Journal |
| B | WAL |
| C | 환경별 Journal 설정 |
| D | WAL 기본·Checkpoint 관리·환경별 설정 |

**권장: D**

| PRAGMA | 초기 권장값 |
|---|---|
| `journal_mode` | WAL |
| `synchronous` | FULL |
| `foreign_keys` | ON |
| `busy_timeout` | 5000 |
| `wal_autocheckpoint` | 1000 pages |
| `temp_store` | DEFAULT |

Production에서는 데이터 내구성을 우선하여 `synchronous=FULL`을 기본으로 제안합니다. 성능 측정 결과에 따라 `NORMAL`을 선택할 수 있도록 설정을 분리합니다.

### Q203. SQLite3 Batch 적재

| 선택 | 내용 |
|---|---|
| A | 필드 단위 Commit |
| B | 문헌 단위 Commit |
| C | 고정 건수 Batch |
| D | 문헌 원자성 유지·건수·용량·시간 기반 Batch |

**권장: D**

| 항목 | 초기 권장값 |
|---|---:|
| 최대 문헌 수 | 100건 |
| 최대 Batch 데이터 | 16MB |
| 최대 Batch 대기시간 | 2초 |
| 문헌 단위 원자성 | 필수 |

대용량 단일 문헌은 일반 Batch에서 분리할 수 있습니다. 문헌 처리 중 오류가 발생한 경우 부분 적재 상태가 외부 조회에 노출되지 않아야 합니다.

### Q204. DuckDB 동기화 성능

| 선택 | 내용 |
|---|---|
| A | SQLite3 변경 즉시 동기화 |
| B | 전체 DB 재적재 |
| C | 고정 주기 Batch 동기화 |
| D | 변경 이벤트 기반 증분 Batch 동기화 |

**권장: D**

| 동기화 조건 | 초기 권장값 |
|---|---:|
| 누적 변경 문헌 | 1,000건 |
| 누적 변경 데이터 | 64MB |
| 최대 동기화 지연 | 300초 |
| 수집 Job 종료 | 동기화 수행 |
| 정상 종료 | 제한시간 내 동기화 시도 |

동기화 실패 시 SQLite3의 확정 데이터는 유지하며, 미처리 이벤트를 다음 실행에서 복구합니다.

### Q205. DuckDB 메모리 및 Thread 설정

| 선택 | 내용 |
|---|---|
| A | DuckDB 기본값 사용 |
| B | 고정 메모리 및 Thread |
| C | RAM 기반 설정 |
| D | RAM·CPU 기반 자동 설정 및 수동 Override |

**권장: D**

| 항목 | 초기 권장 정책 |
|---|---|
| `memory_limit` | 가용 RAM 및 전체 메모리 예산 기반 |
| `threads` | CPU 코어 기반, 초기 최대 4 |
| `temp_directory` | 지정된 임시 폴더 |
| `max_temp_directory_size` | 저장공간 예산 기반 |
| 동시 Sync Writer | 최대 1 |
| 분석 작업 | 수집 자원과 충돌 시 제한 |

DuckDB의 `memory_limit`이 프로세스 전체 메모리 사용량을 완전히 제한하지는 않으므로 별도 프로세스 메모리 감시를 병행합니다.

### Q206. SSD I/O 관리

| 선택 | 내용 |
|---|---|
| A | I/O 제한 없음 |
| B | 파일 다운로드만 제한 |
| C | DB Write만 제한 |
| D | DB·다운로드·압축·변환·분석 통합 I/O 관리 |

**권장: D**

| 작업 | 디스크 우선순위 |
|---|---|
| SQLite3 Commit | 최우선 |
| Checkpoint | 최우선 |
| 원본 데이터 저장 | 높음 |
| 파일 다운로드 | 보통 |
| DuckDB Sync | 보통 |
| 이미지 변환 | 낮음 |
| 썸네일 생성 | 낮음 |
| 전체 무결성 검사 | 낮음 |
| DB 재구성 | 유지보수 작업 |

대용량 DB 재구성, VACUUM, 전체 백업 및 이미지 일괄 변환은 가능하면 대량 수집 작업과 동시에 실행하지 않습니다.

---

## E. 자원 제한·성능 측정·안전 종료

### Q207. 메모리 사용량 제한

| 선택 | 내용 |
|---|---|
| A | 메모리 제한 없음 |
| B | Worker별 고정 제한 |
| C | 전체 프로세스 제한 |
| D | 시스템·프로세스·Worker·Queue별 메모리 관리 |

**권장: D**

| 시스템 RAM 사용률 | 상태 | 동작 |
|---:|---|---|
| 70% 미만 | NORMAL | 정상 실행 |
| 70~80% | WARNING | 신규 작업 제출량 감소 |
| 80~90% | CRITICAL | CPU 작업 및 대용량 작업 제한 |
| 90% 이상 | STOP | 신규 작업 일시 정지 |

시스템 가용 메모리 절대량도 함께 확인하여 저용량 RAM 환경에서 비율만으로 판단하지 않도록 합니다.

### Q208. 성능 지표 수집

| 선택 | 내용 |
|---|---|
| A | 전체 실행시간만 기록 |
| B | 처리 건수 및 실행시간 |
| C | 작업별 성능 기록 |
| D | Pipeline·API·DB·자원·오류 통합 Metrics |

**권장: D**

| 분류 | 주요 지표 |
|---|---|
| API | 요청 수, 성공률, P50/P95/P99 응답시간 |
| 수집 | 문헌 수/분, 문헌 수/시간 |
| XML | 파싱 시간, 처리량, 오류율 |
| 정규화 | 문헌당 처리시간 |
| SQLite3 | Insert TPS, Commit 시간, Lock 대기 |
| DuckDB | Sync 처리량, Sync 지연 |
| Queue | 대기 건수, 대기시간, 최대 사용률 |
| 파일 | 다운로드 속도, 파일 크기 |
| 이미지 | 변환 시간, 실패율 |
| CPU | 전체 및 Worker별 사용률 |
| RAM | RSS, 최대 메모리 |
| SSD | 사용량, 여유 공간, I/O |
| 오류 | 재시도율, 영구 실패율 |
| 정합성 | 누락·중복·불일치 건수 |

### Q209. Benchmark 및 성능 합격 기준

| 선택 | 내용 |
|---|---|
| A | Benchmark 미수행 |
| B | 전체 실행시간 측정 |
| C | 국가별 Benchmark |
| D | 국가·문헌·파일·작업 유형별 Benchmark 및 회귀 테스트 |

**권장: D**

고정 처리량 목표는 하드웨어와 API의 실제 성능을 확인한 후 확정합니다.

초기에는 데이터 정합성과 안정성에 대한 합격 기준을 우선 설정합니다.

| 평가 항목 | 초기 합격 기준 |
|---|---|
| 문헌 유실 | 0건 |
| 중복 적재 | 0건 |
| DB 무결성 오류 | 0건 |
| 미기록 작업 실패 | 0건 |
| API 호출 한도 초과 | 0건 |
| 재시작 시 확정 데이터 유실 | 0건 |
| SQLite3/DuckDB 불일치 | 동기화 완료 후 0건 |
| 원본 파일 해시 불일치 | 정상 저장 파일 기준 0건 |
| 메모리 부족에 의한 비정상 종료 | 시험 시나리오 내 0건 |
| SSD 부족에 의한 비정상 종료 | 시험 시나리오 내 0건 |

### Q210. Graceful Shutdown

| 선택 | 내용 |
|---|---|
| A | 즉시 종료 |
| B | 현재 요청 완료 후 종료 |
| C | 전체 Queue 처리 후 종료 |
| D | 단계별 안전 종료·제한시간·Checkpoint·재개 지원 |

**권장: D**

```text
종료 요청 수신
       ↓
신규 Job 생성 중지
       ↓
신규 API 요청 중지
       ↓
진행 중 작업 완료 또는 안전 취소
       ↓
SQLite3 트랜잭션 Commit / Rollback
       ↓
DuckDB 동기화 시도
       ↓
미완료 작업 영구 Queue 기록
       ↓
Checkpoint 저장
       ↓
임시 파일 정리
       ↓
최종 실행 결과 기록
       ↓
프로그램 종료
```

| 항목 | 초기 권장값 |
|---|---:|
| 정상 종료 제한시간 | 120초 |
| HTTP 요청 종료 대기 | 30초 |
| DB Write 완료 대기 | 30초 |
| DuckDB Sync 대기 | 30초 |
| Checkpoint 및 정리 | 30초 |
| 강제 종료 후 작업 복구 | 지원 |

---

# 5. API 호출량 관리 상세 설계

## 5.1 관리 데이터베이스 테이블

기존 관리 SQLite3에 다음 테이블을 추가하는 것을 권장합니다.

| 테이블 | 역할 |
|---|---|
| `api_endpoint_registry` | API Endpoint 등록 |
| `api_rate_limit_policy` | 호출 제한 정책 |
| `api_quota_window` | 기간별 호출 예산 |
| `api_request_history` | 개별 호출 이력 |
| `api_usage_aggregate` | 기간별 호출량 집계 |
| `api_throttle_history` | 호출량 제한 이력 |
| `worker_registry` | Worker 상태 |
| `worker_execution_history` | Worker 실행 이력 |
| `queue_metrics` | Queue 상태 |
| `performance_metrics` | 성능 측정값 |
| `resource_usage_history` | CPU·RAM·SSD 사용량 |
| `benchmark_run` | Benchmark 실행 정보 |
| `benchmark_result` | Benchmark 결과 |

## 5.2 `api_rate_limit_policy`

| 필드명 | 자료형 | 설명 |
|---|---|---|
| `policy_id` | TEXT | 정책 식별자 |
| `source_system` | TEXT | 데이터 소스 |
| `api_group` | TEXT | API 그룹 |
| `endpoint_key` | TEXT | 개별 Endpoint |
| `credential_scope_id` | TEXT | 인증 범위 식별자 |
| `window_type` | TEXT | SECOND·MINUTE·DAY·WEEK 등 |
| `window_seconds` | INTEGER | 기간 길이 |
| `window_mode` | TEXT | FIXED·ROLLING·PROVIDER_DEFINED |
| `reset_timezone` | TEXT | 초기화 시간대 |
| `max_requests` | INTEGER | 최대 호출량 |
| `warning_ratio` | REAL | 경고 비율 |
| `throttle_ratio` | REAL | 제한 강화 비율 |
| `stop_ratio` | REAL | 신규 요청 중지 비율 |
| `max_concurrency` | INTEGER | 동시 호출 제한 |
| `enabled` | INTEGER | 활성화 여부 |
| `policy_source` | TEXT | 정책 확인 출처 |
| `verified_at` | DATETIME | 마지막 확인 일시 |
| `updated_at` | DATETIME | 변경일시 |

인증키 원문은 이 테이블에 저장하지 않습니다.

## 5.3 호출 예산 계산 예시

USPTO ODP의 주간 한도 내에서 확보 가능한 문헌 수는 문헌당 API 호출 횟수에 따라 달라집니다.

95%인 1,140,000회를 일반 호출 예산으로 가정합니다.

| 문헌당 평균 API 호출 | 주간 최대 문헌 수(이론값) |
|---:|---:|
| 1회 | 1,140,000건 |
| 2회 | 570,000건 |
| 3회 | 380,000건 |
| 5회 | 228,000건 |
| 10회 | 114,000건 |
| 20회 | 57,000건 |

검색 페이지 호출, 실패 및 재시도, 부속 파일 목록 조회 등 추가 호출을 포함하면 실제 처리량은 감소합니다. 또한 동일 API 그룹에 속하지 않는 요청은 별도의 호출 예산으로 관리해야 합니다.

---

# 6. 저장공간 및 처리량 Benchmark 설계

## 6.1 Benchmark 데이터 구성

| Test ID | 대상 | 표본 수 |
|---|---|---:|
| BM-001 | KR 공개특허 | 1,000 |
| BM-002 | KR 등록특허 | 1,000 |
| BM-003 | US 공개특허 | 1,000 |
| BM-004 | US 등록특허 | 1,000 |
| BM-005 | 화학·바이오 특허 | 100 |
| BM-006 | 다수 도면 포함 특허 | 100 |
| BM-007 | 대용량 XML 특허 | 50 |
| BM-008 | 복잡한 표 포함 특허 | 50 |
| BM-009 | 서열 목록 포함 특허 | 50 |
| BM-010 | 삭제 청구항 포함 특허 | 50 |

총 4,400개의 시험 표본 슬롯을 구성합니다. 특수 문헌 유형은 기본 표본과 중복될 수 있으므로 실제 고유 문헌 수는 이보다 적을 수 있습니다.

## 6.2 Benchmark 실행 프로파일

| 프로파일 | 기본정보 | 전문 | 원본 | 도면 | 부속 파일 |
|---|---|---|---|---|---|
| METADATA_ONLY | O | X | X | X | X |
| TEXT_ONLY | O | O | X | X | X |
| TEXT_RAW | O | O | O | X | X |
| TEXT_DRAWING | O | O | O | O | X |
| FULL | O | O | O | O | O |

위 프로파일은 성능 비교를 위한 시험 구성입니다. 기존 Production 데이터 수집 범위 및 원본 보존 정책을 변경하지 않습니다.

## 6.3 Benchmark 결과 기록 항목

| 측정 항목 | 단위 |
|---|---|
| 총 문헌 수 | 건 |
| 총 API 호출 수 | 회 |
| 총 실행시간 | 초 |
| 문헌당 평균 처리시간 | 초 |
| P50 처리시간 | 초 |
| P95 처리시간 | 초 |
| P99 처리시간 | 초 |
| 시간당 처리 문헌 수 | 건/h |
| SQLite3 증가량 | MB |
| DuckDB 증가량 | MB |
| FTS5 인덱스 증가량 | MB |
| 원본 압축 파일 증가량 | MB |
| 이미지 증가량 | MB |
| 임시 파일 최대 사용량 | MB |
| 문헌당 실효 저장 용량 | KB |
| 최대 RAM 사용량 | MB |
| 평균 CPU 사용률 | % |
| API 재시도율 | % |
| 중복 제거 절감량 | MB |
| 데이터 검증 실패 | 건 |

## 6.4 예상 저장공간 산정 공식

```text
문헌당 실효 저장 용량
    = 전체 영구 저장공간 증가량 / 고유 문헌 수

수집 가능 문헌 수
    = 사용 가능 저장공간 / 문헌당 실효 저장 용량

예상 수집시간
    = 목표 문헌 수 / 실측 시간당 처리량
```

현재 SSD 여유 공간 50GB 중 15GB를 정상 운영 여유 공간으로 남긴다면 초기 정상 수집 예산은 약 35GB입니다.

| 문헌당 실효 용량 | 정상 수집 예산 35GB 기준 |
|---:|---:|
| 50KB | 700,000건 |
| 100KB | 350,000건 |
| 250KB | 140,000건 |
| 500KB | 70,000건 |
| 1MB | 35,000건 |
| 2MB | 17,500건 |
| 5MB | 7,000건 |

위 수치는 실제 측정값이 아닌 용량별 시뮬레이션입니다. WAL, DuckDB 임시 파일, 백업 및 작업 중 최대 디스크 사용량을 고려하면 실제 수집 가능량은 더 적을 수 있습니다.

---

# 7. 초기 성능 관리 설정 권장값

Q181~Q210의 권장안을 적용할 경우 다음과 같은 설정 구조를 사용합니다.

```yaml
performance:
  enabled: true

  execution:
    mode: HYBRID
    auto_detect_hardware: true
    adaptive_concurrency: true

  workers:
    http: 4
    xml_parser:
      mode: AUTO
      max_workers: 4
    json_parser: 2
    file_download: 2
    image_conversion: 1
    pdf_processing: 1
    sqlite_writer:
      max_per_partition: 1
      max_total: 2
    duckdb_sync: 1

  http:
    connection_pool: true
    keep_alive: true
    connect_timeout_seconds: 10
    read_timeout_seconds: 30
    total_timeout_seconds: 60
    file_read_timeout_seconds: 60
    file_total_timeout_seconds: 300
    respect_retry_after: true

  rate_limit:
    enabled: true
    persistent_counter: true
    algorithm: TOKEN_BUCKET

    uspto_odp:
      patent_file_wrapper_documents:
        weekly_limit: 1200000
        warning_ratio: 0.80
        throttle_ratio: 0.90
        stop_ratio: 0.95
        window_mode: PROVIDER_DEFINED
        reset_policy_verified: false

    kipris_plus:
      policy_mode: CONFIGURED
      endpoint_specific: true
      credential_specific: true

  queue:
    persistent: true
    bounded: true

    backpressure:
      warning_ratio: 0.70
      throttle_ratio: 0.85
      pause_ratio: 0.95
      resume_ratio: 0.50

  parsing:
    xml:
      mode: AUTO
      streaming_threshold_mb: 5
      large_document_threshold_mb: 50

  download:
    streaming: true
    chunk_size_bytes: 262144
    resume_if_supported: true
    validate_before_resume: true

  sqlite:
    journal_mode: WAL
    synchronous: FULL
    foreign_keys: true
    busy_timeout_ms: 5000
    wal_autocheckpoint_pages: 1000

    batch:
      max_documents: 100
      max_size_mb: 16
      max_wait_seconds: 2

  duckdb:
    incremental_sync: true
    memory_limit_mode: AUTO
    max_threads: 4

    sync:
      max_documents: 1000
      max_size_mb: 64
      max_delay_seconds: 300
      sync_on_job_completion: true

  memory:
    monitoring_enabled: true
    warning_percent: 70
    critical_percent: 80
    pause_percent: 90

  disk:
    monitoring_enabled: true
    warning_free_gb: 15
    critical_free_gb: 10
    stop_free_gb: 5

  metrics:
    enabled: true
    collection_interval_seconds: 10
    aggregate_interval_seconds: 60
    percentiles: [50, 95, 99]

  benchmark:
    enabled: true
    separate_environment: true

  shutdown:
    graceful: true
    timeout_seconds: 120
    persist_pending_tasks: true
    save_checkpoint: true
    resume_on_restart: true
```

실제 실행 설정에서는 API 정책이 미검증된 상태에서 호출량을 무제한으로 허용하지 않도록 시작 전 설정 검증을 추가합니다.

---

# 8. 초기 1개월 개발 범위와 우선순위

성능 최적화 기능을 처음부터 모두 구현하면 1개월 목표에 부담이 될 수 있으므로 필수 안정성 기능과 고급 최적화 기능을 구분합니다.

| 우선순위 | 기능 |
|---|---|
| P0 | Async HTTP Client |
| P0 | Connection Pool |
| P0 | API Rate Limiter |
| P0 | 주간 호출량 영구 기록 |
| P0 | 국가별 Queue |
| P0 | 영구 작업 Queue |
| P0 | 제한된 메모리 Queue |
| P0 | Backpressure |
| P0 | XML Streaming Parsing |
| P0 | 파일 Streaming Download |
| P0 | SQLite3 Single Writer |
| P0 | SQLite3 WAL |
| P0 | Batch Transaction |
| P0 | DuckDB 증분 동기화 |
| P0 | SSD 임계값 관리 |
| P0 | Graceful Shutdown |
| P0 | Checkpoint 복구 |
| P0 | 기본 성능 Metrics |
| P1 | CPU·RAM 자동 감지 |
| P1 | 자원 기반 동시 요청량 조절 |
| P1 | 다운로드 부분 재개 |
| P1 | 작업 우선순위 보정 |
| P1 | 상세 Benchmark 자동화 |
| P1 | 성능 회귀 테스트 |
| P1 | Worker별 자원 사용량 분석 |
| P2 | 동적 Process Pool 재구성 |
| P2 | 자동 성능 튜닝 |
| P2 | 실시간 성능 Dashboard |
| P2 | 분산 Worker |
| P2 | 다중 서버 수집 |
| P2 | 외부 메시지 Queue 연동 |

기존 확정 요구사항을 축소하지 않는 범위에서 구현 순서를 제안한 것입니다.

---

# 9. Phase 2.7 답변 양식

Q181. 기본 병렬 처리 모델: D
Q182. CPU 및 RAM 자동 감지: D
Q183. Worker 수 결정 방식: D
Q184. Worker 동적 조절: D
Q185. 작업 우선순위: D
Q186. 국가별 병렬 수집: D
Q187. HTTP Client 관리: D
Q188. API 동시 요청 제한: D
Q189. Rate Limiter 구현: D
Q190. USPTO ODP 주간 호출 제한: D
Q191. KIPRIS Plus 호출 제한: D
Q192. API 호출량 집계 기준: D
Q193. HTTP Timeout 설정: D
Q194. API 응답 속도 저하 대응: D
Q195. Queue 저장 방식: D
Q196. Queue 최대 크기: D
Q197. Backpressure 정책: D
Q198. 대용량 XML 처리: D
Q199. 대용량 파일 다운로드: D
Q200. 작업 간 데이터 전달: D
Q201. SQLite3 Writer 구조: D
Q202. SQLite3 Journal 설정: D
Q203. SQLite3 Batch 적재: D
Q204. DuckDB 동기화 성능: D
Q205. DuckDB 메모리 및 Thread 설정: D
Q206. SSD I/O 관리: D
Q207. 메모리 사용량 제한: D
Q208. 성능 지표 수집: D
Q209. Benchmark 및 성능 합격 기준: D
Q210. Graceful Shutdown: D

추가 요구사항:

모든 권장안에 동의한다면 **“Q181~Q210 모두 권장안 적용”**이라고 답변하시면 됩니다.

CPU 및 RAM 사양은 알고 계신 경우 추가로 제공해 주시면 됩니다. 사양을 모르더라도 자동 감지 방식으로 설계를 진행할 수 있습니다.

---

# 10. 다음 단계 예고

Q181~Q210 확정 이후에는 **Phase 2.8 — 설정 및 보안 상세 설계(Q211~Q240)**를 진행합니다.

| 설계 영역 | 주요 검토 사항 |
|---|---|
| 설정 파일 | YAML·TOML·JSON |
| 설정 계층 | Default·Development·Test·Production |
| 환경변수 | 환경별 Override |
| API 인증키 | KIPRIS Plus 및 USPTO ODP |
| Secret 관리 | 암호화·OS Credential Store |
| 설정 검증 | Schema 및 시작 전 검증 |
| 설정 버전 | 변경 이력 및 Migration |
| 로그 보안 | 인증키 및 민감정보 마스킹 |
| HTTP 보안 | TLS 및 인증서 검증 |
| XML 보안 | XXE·Entity Expansion 방지 |
| 압축파일 보안 | Zip Bomb·Path Traversal 방지 |
| 파일 보안 | 파일 형식·크기·실행 방지 |
| HTML 보안 | XSS 및 외부 리소스 제한 |
| SQL 보안 | Parameterized Query |
| 데이터 접근 | 로컬 DB 및 파일 접근 제어 |
| Dependency | 패키지 버전 고정 및 취약점 관리 |
| 운영 보안 | 감사 로그·설정 변경 기록 |

---

# 11. 최종 PRD 완성 로드맵

| 단계 | 질문 범위 | 상태 |
|---|---|---|
| 기본 요구사항 | Q1~Q72 | 확정 |
| 상세 설계 전반부 | Q73~Q150 | 확정 |
| 파일 및 이미지 관리 | Q151~Q180 | 확정 |
| 성능 및 병렬 처리 | Q181~Q210 | 진행 중 |
| 설정 및 보안 | Q211~Q240 | 예정 |
| 테스트 및 데이터 검증 | Q241~Q270 | 예정 |
| 배포 및 운영 | Q271~Q300 | 예정 |
| 최종 통합 PRD | Q1~Q300 | 예정 |

최종 통합 단계에서는 다음 산출물 구성을 권장합니다.

| 산출물 | 권장 파일명 |
|---|---|
| 통합 PRD | `PRD.md` |
| 확정 요구사항 추적표 | `REQUIREMENTS_TRACEABILITY.md` |
| 시스템 아키텍처 | `ARCHITECTURE.md` |
| DB 상세 설계 | `DATABASE_DESIGN.md` |
| 데이터 사전 | `DATA_DICTIONARY.md` |
| API 연동 명세 | `API_SPECIFICATION.md` |
| XML 매핑 명세 | `XML_MAPPING_SPECIFICATION.md` |
| 파일 관리 명세 | `FILE_MANAGEMENT.md` |
| 성능 관리 명세 | `PERFORMANCE_SPECIFICATION.md` |
| 설정 및 보안 명세 | `CONFIGURATION_SECURITY.md` |
| 테스트 명세 | `TEST_SPECIFICATION.md` |
| 배포 및 운영 매뉴얼 | `OPERATIONS_GUIDE.md` |
| 개발 일정 | `IMPLEMENTATION_PLAN.md` |
| 기본 설정 | `config.default.yaml` |
| Production 설정 | `config.production.yaml` |
| SQLite3 DDL | `schema.sqlite.sql` |
| DuckDB DDL | `schema.duckdb.sql` |
| 설계 결정 이력 | `DECISION_LOG.md` |

**현재 확정 범위는 Q180까지입니다.** Q181~Q210의 Worker 수, Timeout, Queue 크기, API 안전 예산, Batch 크기, 메모리 임계값 등은 신규 권장안입니다.

USPTO 주간 호출 한도는 사용자가 제공한 Q71의 값을 반영했으며, 공식 명세를 별도로 검증하지 않았습니다. CPU·RAM 사양 확인, 실제 API 호출, 성능 Benchmark 및 프로그램 구현도 아직 수행하지 않았습니다. 현재는 대화에서 PRD 요구사항을 누적 관리하는 단계이며, 최종 통합 PRD 파일 생성 시 기존 Q1~Q72의 상세 원문과 전체 요구사항 간 정합성을 검증해야 합니다.



# ==========================================================================================

Q181~Q210의 권장안을 모두 **확정 요구사항(Confirmed)**으로 반영합니다.

이로써 **Phase 2.7 — 성능 및 병렬 처리 상세 설계**를 마무리하고, **Phase 2.8 — 설정 및 보안 상세 설계(Q211~Q240)**를 진행합니다.

# 1. PRD 진행 현황

| 단계 | 설계 영역 | 질문 범위 | 상태 |
|---|---|---|---|
| Phase 1 | 기본 요구사항 정의 | Q1~Q72 | 확정 |
| Phase 2.1 | 시스템 실행 및 수집 아키텍처 | Q73~Q90 | 확정 |
| Phase 2.2~2.3 | 데이터 수집·증분 업데이트·오류 복구 | Q91~Q120 | 확정 |
| Phase 2.4~2.5 | 데이터 정규화·XML 파싱·DB 설계 | Q121~Q150 | 확정 |
| Phase 2.6 | 파일 및 이미지 관리 | Q151~Q180 | 확정 |
| Phase 2.7 | 성능 및 병렬 처리 | Q181~Q210 | **확정 완료** |
| Phase 2.8 | 설정 및 보안 | Q211~Q240 | **진행 중** |
| Phase 2.9 | 테스트 및 데이터 검증 | Q241~Q270 | 예정 |
| Phase 2.10 | 배포 및 운영 | Q271~Q300 | 예정 |
| Phase 3 | 최종 통합 PRD 및 개발 명세 | Q1~Q300 | 예정 |

**현재 확정 요구사항: 210/300개 (70%)**

## 1.1 Phase 2.7 확정 요구사항

| ID | 항목 | 확정 정책 |
|---|---|---|
| Q181 | 병렬 처리 모델 | Async I/O + Thread Pool + Process Pool |
| Q182 | 하드웨어 감지 | CPU·RAM·SSD 자동 감지 및 Override |
| Q183 | Worker 수 | 자동 산정·최대값 제한·수동 설정 |
| Q184 | 동적 조절 | 자원 및 Pipeline 상태 기반 |
| Q185 | 작업 우선순위 | Priority Queue 및 대기시간 보정 |
| Q186 | 국가별 병렬 수집 | 독립 Queue 및 전체 자원 제한 |
| Q187 | HTTP Client | 데이터 소스별 Connection Pool |
| Q188 | 동시 요청 제한 | Global·Source·API Group·Endpoint별 |
| Q189 | Rate Limiter | Token Bucket 및 기간별 제한 |
| Q190 | USPTO 호출량 | 주간 120만 회·영구 기록·안전 예산 |
| Q191 | KIPRIS 호출량 | 서비스·API·인증키별 관리 |
| Q192 | 호출량 집계 | 전체 시도·성공·실패·재시도 구분 |
| Q193 | Timeout | 연결·읽기·전체·파일별 설정 |
| Q194 | API 속도 저하 | 응답 지연·429·503 기반 조절 |
| Q195 | Queue | 영구 Queue + 제한된 메모리 Queue |
| Q196 | Queue 크기 | 건수 및 메모리 상한 |
| Q197 | Backpressure | 단계별 제한 및 상위 Pipeline 정지 |
| Q198 | XML 처리 | 크기 기반 DOM·Streaming 선택 |
| Q199 | 파일 다운로드 | Streaming·임시 파일·조건부 재개 |
| Q200 | 데이터 전달 | 객체 및 파일 참조 혼합 |
| Q201 | SQLite Writer | 분할 DB별 Single Writer |
| Q202 | SQLite Journal | WAL·FULL 기본 |
| Q203 | SQLite Batch | 문헌 원자성·건수·용량·시간 기반 |
| Q204 | DuckDB 동기화 | 변경 이벤트 기반 증분 Batch |
| Q205 | DuckDB 자원 | CPU·RAM 기반 자동 설정 |
| Q206 | SSD I/O | 통합 I/O 우선순위 관리 |
| Q207 | 메모리 제한 | 시스템·프로세스·Worker·Queue별 |
| Q208 | 성능 지표 | Pipeline 통합 Metrics |
| Q209 | Benchmark | 유형별 측정 및 회귀 테스트 |
| Q210 | 안전 종료 | Graceful Shutdown·Checkpoint·재개 |

---

# 2. Phase 2.8 — 설정 및 보안 상세 설계

## 2.1 설계 목표

특허 데이터 수집 시스템의 설정값을 소스코드와 분리하고, API 인증정보를 안전하게 관리하며, 외부에서 수집하는 XML·JSON·PDF·이미지·압축파일에 대한 보안 위험을 최소화합니다.

특히 장기간 무인 실행되는 데이터 수집 프로그램이라는 점을 고려하여 다음 원칙을 적용합니다.

| 설계 원칙 | 적용 방향 |
|---|---|
| Configuration as Code | 설정 파일 기반 운영 |
| Secure by Default | 기본 설정부터 안전한 상태 유지 |
| Secret Separation | 인증정보와 일반 설정 분리 |
| Fail Closed | 보안 설정 오류 시 안전하게 중지 |
| Least Privilege | 필요한 최소 권한만 사용 |
| Input Validation | 모든 외부 입력 검증 |
| Reproducibility | 실행 당시 설정 재현 가능 |
| Auditability | 설정 변경 및 보안 이벤트 추적 |
| Portability | Windows·Linux 환경 대응 |
| Extensibility | 신규 국가 및 API 추가 용이 |
| Local First | 초기 로컬 실행 환경 중심 |
| Resource Protection | CPU·RAM·SSD 고갈 공격 방지 |

## 2.2 설정 및 보안 아키텍처

```text
                  CLI / Application
                          │
                          ▼
                  Configuration Manager
                          │
          ┌───────────────┼───────────────┐
          ▼               ▼               ▼
    Default Config   Environment      User Override
                       Config
          └───────────────┼───────────────┘
                          ▼
                  Configuration Merge
                          │
                          ▼
                  Schema Validation
                          │
                          ▼
                    Secret Resolver
                          │
          ┌───────────────┼───────────────┐
          ▼               ▼               ▼
    OS Keyring      Environment       Secret File
                     Variables
          └───────────────┼───────────────┘
                          ▼
                  Runtime Configuration
                          │
                          ▼
                    Security Policy
                          │
       ┌──────────┬───────┼────────┬──────────┐
       ▼          ▼       ▼        ▼          ▼
      HTTP       XML     File     SQL        HTML
     Security  Security Security Security  Security
       └──────────┴───────┼────────┴──────────┘
                          ▼
                  Audit / Security Log
```

---

# 3. Phase 2.8 요구사항 질의(Q211~Q240)

## A. 설정 파일 및 설정 관리

### Q211. 기본 설정 파일 형식

| 선택 | 내용 |
|---|---|
| A | JSON |
| B | TOML |
| C | INI |
| D | YAML 기본 및 내부 Typed Configuration |

**권장: D**

YAML은 국가별 API 설정, 데이터베이스 분할 정책, 이미지 수집 정책 등 계층형 설정을 관리하기에 적합합니다.

Python 내부에서는 Pydantic 기반의 타입 검증 모델로 변환하는 구조를 권장합니다.

YAML 로딩 시 임의 객체 생성을 허용하지 않는 Safe Loader를 사용합니다.

### Q212. 설정 파일 분리 구조

| 선택 | 내용 |
|---|---|
| A | 단일 설정 파일 |
| B | 환경별 설정 파일 |
| C | 기능별 설정 파일 |
| D | 기본·환경·기능·국가별 설정 분리 |

**권장: D**

```text
config/
├── config.default.yaml
├── config.development.yaml
├── config.test.yaml
├── config.production.yaml
├── config.local.yaml
│
├── sources/
│   ├── kipris_plus.yaml
│   └── uspto_odp.yaml
│
├── countries/
│   ├── KR.yaml
│   ├── US.yaml
│   ├── JP.yaml
│   ├── CN.yaml
│   ├── EP.yaml
│   └── WO.yaml
│
├── database/
│   ├── sqlite.yaml
│   └── duckdb.yaml
│
├── mappings/
│   ├── kipris/
│   └── uspto/
│
├── security.yaml
├── performance.yaml
├── logging.yaml
└── secrets.example.env
```

해외 국가별 설정은 확장 구조를 의미하며, API 명세가 확보되지 않은 국가는 기본적으로 비활성화합니다.

### Q213. 설정값 적용 우선순위

| 선택 | 내용 |
|---|---|
| A | 기본 설정만 사용 |
| B | 환경별 설정 우선 |
| C | 환경변수 우선 |
| D | 다단계 설정 병합 및 명시적 우선순위 |

**권장: D**

| 우선순위 | 설정 출처 |
|---:|---|
| 1 | CLI Argument |
| 2 | Environment Variable |
| 3 | Job-specific Override |
| 4 | Local Configuration |
| 5 | Country Configuration |
| 6 | Source Configuration |
| 7 | Environment Configuration |
| 8 | Feature Configuration |
| 9 | Default Configuration |

숫자가 작을수록 높은 우선순위를 의미합니다.

보안상 필수인 제한 정책은 일반적인 Override를 통해 임의로 해제할 수 없도록 별도로 검증합니다.

### Q214. 설정 병합 방식

| 선택 | 내용 |
|---|---|
| A | 파일 전체 덮어쓰기 |
| B | 최상위 Key만 병합 |
| C | Recursive Deep Merge |
| D | Deep Merge 및 자료형별 병합 규칙 |

**권장: D**

| 자료형 | 병합 정책 |
|---|---|
| Dictionary | Recursive Deep Merge |
| List | 기본적으로 전체 교체 |
| String | 상위 우선순위 값 적용 |
| Integer | 상위 우선순위 값 적용 |
| Boolean | 상위 우선순위 값 적용 |
| Null | Schema에서 허용하는 경우에만 적용 |
| Secret Reference | 별도 Resolver 처리 |

리스트의 추가·삭제 병합은 명시적인 설정 지시가 있을 때만 허용합니다.

### Q215. 실행 환경 구분

| 선택 | 내용 |
|---|---|
| A | 단일 실행 환경 |
| B | Development·Production |
| C | Development·Test·Production |
| D | Development·Test·Benchmark·Production |

**권장: D**

| 환경 | 목적 | 주요 특징 |
|---|---|---|
| DEVELOPMENT | 개발 및 디버깅 | 소량 데이터·상세 로그 |
| TEST | 자동화 테스트 | Mock API·격리 DB |
| BENCHMARK | 성능 측정 | 별도 DB·별도 저장소 |
| PRODUCTION | 실제 데이터 수집 | 안전성·정합성 우선 |

환경별 데이터베이스와 파일 저장 경로를 분리하여 테스트가 실제 수집 데이터를 변경하지 않도록 합니다.

### Q216. 설정값 검증

| 선택 | 내용 |
|---|---|
| A | 검증하지 않음 |
| B | 필수값 존재 여부만 확인 |
| C | 자료형 및 범위 검증 |
| D | Schema·자료형·범위·상호 의존성 검증 |

**권장: D**

| 검증 대상 | 검증 내용 |
|---|---|
| API | URL·Endpoint·인증 방식 |
| Database | 분할 모드·저장 경로 |
| Worker | 양수 여부·최대값 |
| Rate Limit | 호출량·기간·임계값 |
| Storage | 경로·쓰기 권한·여유 공간 |
| Security | 필수 보안 정책 활성화 |
| Country | Adapter 및 Mapping 지원 여부 |
| Image | 지원 형식 및 변환 정책 |
| Secret | 필수 인증정보 존재 여부 |

잘못된 필수 설정이 발견되면 API 호출이나 DB 변경을 시작하기 전에 종료합니다.

### Q217. 설정 변경 적용 시점

| 선택 | 내용 |
|---|---|
| A | 모든 변경 즉시 반영 |
| B | 재시작 시에만 반영 |
| C | Job 종료 후 반영 |
| D | 설정 유형별 적용 시점 구분 |

**권장: D**

| 설정 유형 | 적용 시점 |
|---|---|
| 로그 수준 | 안전한 실행 중 변경 |
| HTTP 동시 요청 수 | 안전한 실행 중 변경 |
| API Rate Limit | 검증 후 즉시 반영 |
| Queue 제한 | 안전한 실행 중 변경 |
| 이미지 수집 정책 | 신규 작업부터 적용 |
| API Endpoint | 다음 Job 또는 재시작 |
| 인증정보 | Client 재생성 시 |
| DB 분할 방식 | 재시작 및 필요 시 Migration |
| Storage Root | 재시작 및 파일 검증 |
| DB Schema | Migration 이후 |
| 보안 핵심 정책 | 검증 및 재시작 |

초기 1개월 개발 범위에서는 재시작 기반 적용을 기본으로 하고, Hot Reload는 필요한 항목부터 단계적으로 구현합니다.

### Q218. 설정 버전 및 Migration

| 선택 | 내용 |
|---|---|
| A | 설정 버전 미관리 |
| B | 프로그램 버전과 동일 |
| C | 설정 파일 자체 버전 관리 |
| D | 독립 Schema Version·Migration·백업 |

**권장: D**

```yaml
config_schema_version: 1

application:
  name: patent_data_collector
  environment: PRODUCTION
```

설정 구조가 변경될 경우 기존 설정을 백업하고, Migration 결과를 검증한 후 적용합니다.

지원하지 않는 미래 버전의 설정 파일은 자동으로 실행하지 않습니다.

---

## B. API 인증정보 및 Secret 관리

### Q219. API 인증정보 저장 방식

| 선택 | 내용 |
|---|---|
| A | 소스코드에 직접 입력 |
| B | 일반 YAML 설정 파일에 저장 |
| C | 환경변수 또는 `.env` 파일 |
| D | OS Credential Store·환경변수·보호된 Secret 파일 |

**권장: D**

| 실행 환경 | 권장 저장 방식 |
|---|---|
| Windows | Windows Credential Manager |
| Linux Desktop | Secret Service 또는 지원 Keyring |
| Linux Server | 환경변수 또는 권한 제한 Secret 파일 |
| Development | Git 제외 `.env` 파일 |
| Test | 가상 인증키 |
| Production | OS Credential Store 우선 |

KIPRIS Plus Access Key와 USPTO ODP API Key는 일반 설정 파일, 소스코드, DB 및 실행 로그에 평문으로 저장하지 않습니다.

### Q220. Secret Reference 표현 방식

| 선택 | 내용 |
|---|---|
| A | 실제 인증키 입력 |
| B | 환경변수 이름 입력 |
| C | 별도 Secret ID |
| D | Provider별 Secret Reference |

**권장: D**

```yaml
sources:
  kipris_plus:
    authentication:
      type: QUERY_PARAMETER
      parameter_name: accessKey
      secret_ref: "keyring://patent_collector/kipris_plus"

  uspto_odp:
    authentication:
      type: HEADER
      header_name: X-API-KEY
      secret_ref: "env://USPTO_ODP_API_KEY"
```

지원할 Secret Reference 유형은 다음과 같습니다.

| 유형 | 예시 |
|---|---|
| ENV | `env://KIPRIS_PLUS_ACCESS_KEY` |
| KEYRING | `keyring://patent_collector/kipris_plus` |
| FILE | `file://secrets/kipris.key` |

USPTO 인증 헤더명은 실제 연동 명세 확인 후 최종 검증합니다.

### Q221. 인증정보 암호화 및 파일 보호

| 선택 | 내용 |
|---|---|
| A | 평문 저장 |
| B | Base64 인코딩 |
| C | 자체 암호화 파일 |
| D | OS 보안 저장소 우선·필요 시 표준 암호화 |

**권장: D**

Base64는 암호화가 아니므로 인증정보 보호 방식으로 사용하지 않습니다.

별도 암호화 파일이 필요한 경우 검증된 암호화 라이브러리를 사용하고, 암호화 키는 암호화된 데이터와 분리하여 관리합니다.

### Q222. 다중 API Key 관리

| 선택 | 내용 |
|---|---|
| A | 데이터 소스별 단일 Key |
| B | 국가별 단일 Key |
| C | 여러 Key 등록 |
| D | Credential Registry 및 인증 범위별 호출량 관리 |

**권장: D**

| 관리 항목 | 설명 |
|---|---|
| `credential_id` | 내부 식별자 |
| `source_system` | 데이터 소스 |
| `secret_ref` | 인증정보 참조 |
| `quota_scope_id` | 공유 호출량 범위 |
| `status` | 활성·비활성·만료 |
| `expires_at` | 만료일 |
| `last_verified_at` | 마지막 검증일 |
| `allowed_endpoints` | 허용 API 범위 |

다중 인증키는 정상적인 계정 및 서비스 구분을 지원하기 위한 기능이며, API 제공자의 호출 제한을 우회하기 위한 자동 Key Rotation은 허용하지 않습니다.

### Q223. 인증정보 오류 및 만료 대응

| 선택 | 내용 |
|---|---|
| A | 무한 재시도 |
| B | 전체 프로그램 종료 |
| C | 해당 API만 중지 |
| D | 인증 범위별 작업 중지·알림·재개 |

**권장: D**

| 상황 | 처리 정책 |
|---|---|
| 인증키 누락 | 해당 Source 시작 금지 |
| HTTP 401 | 인증 범위 중지 및 확인 |
| HTTP 403 | 권한·서비스 계약·제한 여부 확인 |
| 인증키 만료 | 해당 Credential 비활성화 |
| 인증정보 변경 | 재검증 후 작업 재개 |
| Secret Store 접근 실패 | 관련 작업 안전 중지 |

KIPRIS 인증 오류가 발생하더라도 정상적인 USPTO 수집 작업은 계속 진행할 수 있도록 격리합니다.

### Q224. 로그 및 데이터 내 인증정보 마스킹

| 선택 | 내용 |
|---|---|
| A | 마스킹하지 않음 |
| B | API Key만 마스킹 |
| C | 인증 헤더 및 URL 마스킹 |
| D | 로그·오류·DB·Manifest·설정 Snapshot 통합 마스킹 |

**권장: D**

| 민감정보 | 처리 방식 |
|---|---|
| `accessKey` | 전체 마스킹 |
| `X-API-KEY` | 전체 마스킹 |
| `Authorization` | 전체 마스킹 |
| `Cookie` | 전체 마스킹 |
| `Set-Cookie` | 전체 마스킹 |
| `password` | 전체 마스킹 |
| `secret` | 전체 마스킹 |
| `token` | 전체 마스킹 |
| 서명된 다운로드 URL | 민감 Query Parameter 제거 |

KIPRIS Plus는 URL Query Parameter에 인증키를 포함하므로 특별히 주의해야 합니다.

```text
저장 금지:
...?applicationNumber=1020060118886&accessKey=실제인증키

저장 허용:
...?applicationNumber=1020060118886&accessKey=[REDACTED]
```

원본 API 응답 자체에 인증정보가 포함된 경우에도 민감정보를 제거한 보존본과 그 처리 이력을 관리합니다.

---

## C. 네트워크 및 외부 데이터 보안

### Q225. HTTP 및 TLS 보안

| 선택 | 내용 |
|---|---|
| A | HTTP·HTTPS 제한 없음 |
| B | HTTPS 우선 |
| C | HTTPS 및 인증서 검증 |
| D | HTTPS 기본·인증서 검증·예외 정책 관리 |

**권장: D**

| 항목 | 기본 정책 |
|---|---|
| HTTPS | 필수 원칙 |
| TLS 인증서 검증 | 활성화 |
| Hostname 검증 | 활성화 |
| TLS 최소 버전 | TLS 1.2 |
| 인증서 오류 무시 | 금지 |
| HTTP Redirect | 제한적 허용 |
| HTTPS → HTTP Redirect | 기본 금지 |
| 사용자 지정 CA | 명시적 설정 시 허용 |

사용자가 제공한 KIPRIS Plus CPC API 샘플은 HTTP 주소입니다. HTTPS 지원 여부를 확인하고, 지원하지 않는 경우에만 해당 Endpoint에 대한 명시적 예외 정책을 검토합니다.

HTTP를 사용할 경우 인증키가 전송 구간에서 노출될 수 있다는 점을 운영자가 인지해야 합니다.

### Q226. API Endpoint 및 외부 URL 제한

| 선택 | 내용 |
|---|---|
| A | 모든 URL 허용 |
| B | 등록된 API URL만 허용 |
| C | Domain Allowlist |
| D | Domain·Scheme·Port·Redirect·IP 검증 |

**권장: D**

외부 XML이나 JSON에 포함된 이미지·PDF 다운로드 주소를 무조건 신뢰하지 않습니다.

| 검증 대상 | 기본 정책 |
|---|---|
| URL Scheme | HTTPS 우선 |
| Host | 등록된 Domain Allowlist |
| Port | 승인된 Port |
| Redirect | 이동할 때마다 재검증 |
| Loopback IP | 차단 |
| Private IP | 기본 차단 |
| Link-local IP | 차단 |
| `file://` | 외부 URL에서 차단 |
| `javascript:` | 차단 |

이를 통해 SSRF(Server-Side Request Forgery) 및 의도하지 않은 내부 네트워크 접근을 방지합니다.

### Q227. 외부 XML 보안

| 선택 | 내용 |
|---|---|
| A | 기본 XML Parser 사용 |
| B | XML 문법 검증 |
| C | XXE 차단 |
| D | XXE·Entity Expansion·외부 리소스·크기 제한 |

**권장: D**

USPTO 특허 XML은 복잡한 계층 구조와 외부 파일 참조를 포함할 수 있으므로 다음 보안 정책을 적용합니다.

| 보안 항목 | 정책 |
|---|---|
| External Entity | 차단 |
| 외부 DTD 다운로드 | 차단 |
| 외부 Schema 다운로드 | 차단 |
| Entity Expansion | 제한 또는 차단 |
| XML 최대 크기 | 설정 기반 제한 |
| 최대 중첩 깊이 | 설정 기반 제한 |
| XInclude 자동 처리 | 비활성화 |
| Network Access | 비활성화 |
| Processing Instruction | 실행하지 않고 데이터로 처리 |
| 이미지 참조 | 별도 File Adapter에서 검증 |

사용자가 제공한 US12674003 XML의 다음 구조는 정상적으로 보존해야 합니다.

```xml
<chemistry id="CHEM-US-00098">
    <img file="US12674003-20260707-C00098.TIF"/>
</chemistry>

<us-chemistry
    idref="CHEM-US-00098"
    cdx-file="US12674003-20260707-C00098.CDX"
    mol-file="US12674003-20260707-C00098.MOL"/>
```

외부 DTD가 선언된 정상 USPTO XML도 처리할 수 있도록, 필요한 경우 검증된 로컬 DTD Catalog를 사용하는 방식을 지원합니다. 외부 네트워크를 통한 자동 DTD 조회는 허용하지 않습니다.

### Q228. JSON 및 API 응답 검증

| 선택 | 내용 |
|---|---|
| A | 검증 없이 파싱 |
| B | JSON 문법 검증 |
| C | 필수 필드 검증 |
| D | 응답 크기·Schema·자료형·오류 응답 통합 검증 |

**권장: D**

| 검증 항목 | 정책 |
|---|---|
| HTTP Status | 확인 |
| Content-Type | 예상 형식과 비교 |
| 응답 크기 | 상한 적용 |
| JSON 중첩 깊이 | 제한 |
| 필수 필드 | 검증 |
| 자료형 | 검증 |
| 오류 메시지 | 별도 처리 |
| 알 수 없는 필드 | 원본 보존 및 변경 감지 |
| 중복 JSON Key | 감지 및 오류 처리 |
| HTML 오류 페이지 | 정상 JSON/XML과 구분 |

API 제공자가 신규 필드를 추가하더라도 기존 데이터 파싱이 불필요하게 중단되지 않도록 필수 필드와 선택 필드를 구분합니다.

### Q229. 압축파일 보안

| 선택 | 내용 |
|---|---|
| A | 전체 압축 자동 해제 |
| B | 확장자 검사 후 해제 |
| C | 압축 크기 및 파일 수 검사 |
| D | Zip Bomb·Path Traversal·Symlink·용량 통합 검증 |

**권장: D**

| 검증 항목 | 초기 권장값 |
|---|---:|
| 압축파일 최대 크기 | 2GB |
| 압축 해제 총량 | 5GB |
| 최대 압축 비율 | 100:1 |
| 최대 파일 수 | 50,000개 |
| 중첩 압축 깊이 | 2 |
| 절대 경로 | 차단 |
| 상위 경로 `../` | 차단 |
| Symbolic Link | 기본 차단 |
| Hard Link | 기본 차단 |

실제 압축 해제 과정에서도 누적 해제 용량을 확인하며, SSD 여유 공간 정책을 우선 적용합니다.

USPTO 대용량 Bulk 패키지처럼 정상적으로 초기 상한을 초과하는 파일은 별도 승인된 수집 프로파일에서 처리합니다.

### Q230. PDF·이미지·화학 구조식 파일 보안

| 선택 | 내용 |
|---|---|
| A | 모든 파일 신뢰 |
| B | 확장자 검증 |
| C | MIME Type 및 파일 크기 검증 |
| D | Magic Bytes·형식·크기·처리 격리·실행 방지 |

**권장: D**

| 파일 유형 | 처리 정책 |
|---|---|
| PDF | JavaScript 및 첨부 실행 금지 |
| TIFF | 페이지 수·해상도·메모리 제한 |
| PNG | 이미지 구조 및 크기 검증 |
| JPEG | 이미지 구조 및 크기 검증 |
| SVG | Script·외부 리소스 제거 또는 격리 |
| CDX | 데이터 파일로만 보존 |
| MOL | 구조 검증 및 데이터 처리 |
| XML | 보안 Parser 적용 |
| ZIP | 안전한 선택 추출 |
| EXE·DLL·BAT | 실행 금지 및 격리 |

PDF 및 이미지 변환은 별도 제한된 Worker에서 처리하고, 비정상적인 파일로 인해 전체 수집 프로세스가 종료되지 않도록 설계합니다.

---

## D. 데이터베이스·HTML·파일 접근 보안

### Q231. SQL Injection 방지

| 선택 | 내용 |
|---|---|
| A | 문자열 조합 SQL |
| B | 입력값 Escape |
| C | Parameterized Query |
| D | Parameterized Query 및 동적 식별자 Allowlist |

**권장: D**

SQLite3 및 DuckDB 모두 데이터값에 대해서는 Parameterized Query를 사용합니다.

```python
cursor.execute(
    """
    SELECT *
    FROM patent_document
    WHERE publication_number = ?
    """,
    (publication_number,),
)
```

테이블명, 컬럼명, DB 파일명 등 일반적인 SQL Parameter로 전달할 수 없는 식별자는 사전에 검증된 목록을 통해서만 사용합니다.

### Q232. SQLite3 및 DuckDB 접근 권한

| 선택 | 내용 |
|---|---|
| A | 모든 모듈 Read/Write |
| B | 조회 및 적재 권한 구분 |
| C | Writer 모듈만 변경 가능 |
| D | 모듈별 접근 정책·Read-only 연결·OS 권한 |

**권장: D**

| 모듈 | SQLite3 | DuckDB |
|---|---|---|
| Collection Worker | 직접 접근 금지 | 접근 금지 |
| Parser Worker | 직접 접근 금지 | 접근 금지 |
| SQLite Writer | Read/Write | 접근 금지 |
| DuckDB Sync | Read | Read/Write |
| Search Module | Read-only | Read-only |
| Analysis Module | Read-only | Read-only |
| Integrity Validator | Read-only | Read-only |
| Maintenance Module | 승인된 Read/Write | 승인된 Read/Write |

SQLite3 및 DuckDB는 서버형 DBMS와 같은 세분화된 사용자 권한 시스템을 기본 제공하지 않으므로, 애플리케이션 연결 정책과 OS 파일 권한을 함께 적용합니다.

### Q233. 데이터베이스 및 파일 암호화

| 선택 | 내용 |
|---|---|
| A | 암호화 미지원 |
| B | 모든 데이터 개별 암호화 |
| C | DB 파일만 암호화 |
| D | OS 저장장치 암호화 우선·추가 암호화 선택 지원 |

**권장: D**

수집 대상이 공개 특허 데이터라는 점과 초기 개발 기간 및 성능을 고려합니다.

| 데이터 유형 | 기본 정책 |
|---|---|
| 공개 특허 서지정보 | 별도 애플리케이션 암호화 없음 |
| 공개 특허 명세서 | 별도 애플리케이션 암호화 없음 |
| 공개 특허 도면 | 별도 애플리케이션 암호화 없음 |
| API 인증정보 | 보안 저장 필수 |
| 사용자 검색 이력 | 접근 제한 |
| 사용자 분석 결과 | 접근 제한 |
| 내부 설정 및 로그 | 접근 제한 및 마스킹 |
| 백업 파일 | 민감정보 포함 여부에 따라 암호화 |

Windows에서는 BitLocker 등 OS 수준의 저장장치 암호화를 권장합니다.

### Q234. HTML 렌더링 보안

| 선택 | 내용 |
|---|---|
| A | 원본 HTML 그대로 렌더링 |
| B | Script 태그 제거 |
| C | HTML Sanitization |
| D | Allowlist Sanitization·CSP·외부 리소스 차단 |

**권장: D**

특허 XML을 HTML로 변환할 때 원본의 의미와 구조는 유지하되 실행 가능한 콘텐츠는 제거합니다.

| 요소 | 정책 |
|---|---|
| 문단 | 허용 |
| 제목 | 허용 |
| 표 | 허용 |
| 위첨자·아래첨자 | 허용 |
| 수학식 | 검증된 형태 허용 |
| 화학 구조식 이미지 | 로컬 참조 허용 |
| 도면 이미지 | 로컬 참조 허용 |
| Script | 차단 |
| Event Handler | 차단 |
| iframe | 기본 차단 |
| Object·Embed | 차단 |
| 외부 CSS | 기본 차단 |
| 외부 이미지 | 기본 차단 |
| JavaScript URL | 차단 |

원본 XML과 렌더링용 HTML은 별도로 관리합니다.

### Q235. 파일 경로 및 파일명 보안

| 선택 | 내용 |
|---|---|
| A | 원본 파일명을 그대로 경로로 사용 |
| B | 특수문자 제거 |
| C | 경로 정규화 |
| D | 경로 검증·Storage Root 격리·예약어 처리 |

**권장: D**

| 위험 요소 | 처리 방식 |
|---|---|
| `../` | 차단 |
| 절대 경로 | 외부 입력에서 차단 |
| Windows 예약 파일명 | 정규화 |
| 제어문자 | 제거 또는 거부 |
| 과도하게 긴 파일명 | 제한 |
| Unicode 충돌 | 정규화 및 충돌 감지 |
| Symlink 경로 이탈 | 차단 |
| 동일 파일명 충돌 | SHA-256 및 내부 ID 활용 |

Q151에서 확정한 SHA-256 기반 물리적 저장 방식과 연계합니다.

### Q236. 외부 파일 및 프로그램 실행 제한

| 선택 | 내용 |
|---|---|
| A | 외부 파일 자동 실행 허용 |
| B | 확장자별 실행 제한 |
| C | 승인된 변환 프로그램만 실행 |
| D | 실행 Allowlist·Shell 금지·Timeout·자원 제한 |

**권장: D**

외부 프로그램 호출이 필요한 경우 인자 배열을 사용하고, 외부에서 수집한 문자열을 Shell 명령으로 직접 실행하지 않습니다.

```python
subprocess.run(
    [approved_executable, input_path, output_path],
    shell=False,
    timeout=120,
    check=True,
)
```

파일 변환 Worker에는 가능한 범위에서 CPU·메모리·실행시간 제한을 적용합니다.

---

## E. 감사·Dependency·보안 운영

### Q237. 설정 변경 이력 및 실행 Snapshot

| 선택 | 내용 |
|---|---|
| A | 변경 이력 미관리 |
| B | 파일 수정일만 기록 |
| C | 설정 변경 내용 기록 |
| D | 변경 이력·설정 Hash·Job별 Snapshot |

**권장: D**

각 수집 Job에 대해 다음 정보를 기록합니다.

| 필드 | 설명 |
|---|---|
| `config_snapshot_id` | 설정 Snapshot ID |
| `config_schema_version` | 설정 Schema 버전 |
| `config_hash` | 정규화 설정 SHA-256 |
| `application_version` | 실행 프로그램 버전 |
| `environment` | 실행 환경 |
| `effective_config` | 실제 적용된 비밀정보 제거 설정 |
| `created_at` | 생성 시각 |
| `job_id` | 관련 Job |

인증키 원문은 Snapshot 및 Hash 계산 대상에서 제외합니다. 인증정보 자체의 변경은 비밀정보가 아닌 Credential 버전 식별자로 추적합니다.

### Q238. 감사 로그 및 보안 이벤트

| 선택 | 내용 |
|---|---|
| A | 일반 로그만 사용 |
| B | 오류 로그 별도 관리 |
| C | 보안 이벤트 로그 관리 |
| D | 일반·감사·보안 로그 분리 및 구조화 |

**권장: D**

| 로그 유형 | 주요 내용 |
|---|---|
| Application Log | 프로그램 일반 실행 |
| Collection Log | 특허 수집 결과 |
| Error Log | 오류 및 예외 |
| Audit Log | 설정·권한·삭제·재처리 변경 |
| Security Log | 인증 오류·차단·보안 검증 실패 |
| Performance Log | 처리량 및 자원 사용률 |

초기 보존 기간은 다음과 같이 권장합니다.

| 로그 유형 | 보존 기간 |
|---|---:|
| 일반 실행 로그 | 30일 |
| Debug 로그 | 7일 |
| 오류 로그 | 90일 |
| 감사 로그 | 365일 |
| 보안 로그 | 365일 |
| 성능 상세 로그 | 30일 |
| 성능 집계 로그 | 365일 |

보존 기간은 설정 가능하도록 하며, 저장공간 부족 시 일반 로그부터 정리합니다. 감사 및 보안 로그는 일반적인 자동 정리 대상과 구분합니다.

### Q239. Python Dependency 관리

| 선택 | 내용 |
|---|---|
| A | 최신 패키지 자동 설치 |
| B | `requirements.txt` 사용 |
| C | 버전 고정 |
| D | 버전 고정·Lock File·취약점 검사·업데이트 검증 |

**권장: D**

```text
pyproject.toml
uv.lock
.python-version
```

초기 Python 패키지 및 가상환경 관리 도구로 `uv`를 권장합니다.

| 라이브러리 후보 | 용도 |
|---|---|
| httpx | Async HTTP Client |
| lxml | XML 파싱 |
| defusedxml | 안전한 XML 처리 |
| pydantic | 설정 및 데이터 검증 |
| pydantic-settings | 환경변수 설정 |
| PyYAML | YAML 설정 |
| duckdb | 분석 데이터베이스 |
| Pillow | 이미지 처리 |
| PyMuPDF | PDF 처리 |
| keyring | OS 인증정보 관리 |
| cryptography | 필요 시 표준 암호화 |
| psutil | 시스템 자원 감지 |
| tenacity | 재시도 정책 |
| pytest | 자동화 테스트 |
| pip-audit | Dependency 취약점 검사 |

SQLite3는 Python 표준 라이브러리를 우선 사용합니다.

라이브러리 목록은 구현 후보이며, 실제 채택 시 라이선스·보안·호환성을 확인합니다. 특히 PyMuPDF는 배포 형태에 따른 라이선스 검토가 필요합니다.

### Q240. 보안 정책 위반 및 복구

| 선택 | 내용 |
|---|---|
| A | 오류 무시 후 계속 실행 |
| B | 전체 프로그램 즉시 종료 |
| C | 해당 파일 또는 요청만 중지 |
| D | 위험도별 격리·중지·감사·승인 기반 복구 |

**권장: D**

| 위험도 | 예시 | 처리 방식 |
|---|---|---|
| INFO | 미등록 선택 필드 | 기록 및 계속 |
| LOW | 예상과 다른 Content-Type | 검증 후 처리 |
| MEDIUM | 파일 형식 불일치 | 해당 파일 격리 |
| HIGH | Path Traversal·XXE 시도 | 차단 및 보안 로그 |
| HIGH | 인증정보 오류 반복 | 해당 Source 중지 |
| CRITICAL | 인증정보 노출 감지 | 관련 작업 중지 및 인증키 교체 검토 |
| CRITICAL | DB 무결성 훼손 | 해당 DB Write 중지 |
| CRITICAL | Storage Root 이탈 | 관련 파일 작업 중지 |

보안 위반으로 격리된 파일은 일반적인 자동 재시도 Queue에 즉시 넣지 않습니다. 원인 검증 또는 운영자 승인 이후 재처리하도록 합니다.

---

# 4. 설정 관리 상세 설계

## 4.1 권장 설정 영역

최종 통합 설정 모델은 다음과 같이 구성합니다.

| 설정 영역 | 역할 |
|---|---|
| `application` | 프로그램 이름 및 실행 환경 |
| `paths` | DB·원본·이미지·임시·로그 경로 |
| `collection` | 수집 범위 및 증분 정책 |
| `sources` | 데이터 소스별 API 설정 |
| `countries` | 국가별 수집 및 Mapping 설정 |
| `authentication` | Secret Reference |
| `database` | SQLite3 및 DuckDB |
| `normalization` | 데이터 정규화 |
| `parsing` | XML·JSON 처리 |
| `files` | 원본 및 부속 파일 |
| `images` | 도면 및 이미지 처리 |
| `performance` | Worker·Queue·Batch |
| `rate_limit` | API 호출량 관리 |
| `retry` | 재시도 및 오류 복구 |
| `security` | 보안 정책 |
| `logging` | 로그 및 감사 정책 |
| `metrics` | 성능 측정 |
| `validation` | 데이터 정합성 검증 |
| `backup` | 백업 정책 |
| `maintenance` | 유지보수 |
| `benchmark` | 성능 시험 |
| `shutdown` | 안전 종료 |

## 4.2 설정 조회 인터페이스

CLI 명령은 다음과 같은 구조를 권장합니다.

```bash
# 설정 파일 검증
patent-collector config validate

# 실제 적용 설정 조회 (인증정보 마스킹)
patent-collector config show --effective

# 특정 설정값 조회
patent-collector config get database.partition_mode

# 설정값의 출처 확인
patent-collector config explain performance.workers.http

# 설정 파일 Migration
patent-collector config migrate

# 인증정보 등록
patent-collector secrets set kipris_plus

# 인증정보 존재 여부 확인
patent-collector secrets status

# 인증정보 연결 검증
patent-collector secrets verify uspto_odp

# 보안 정책 점검
patent-collector security check
```

인증키 등록 시 명령줄 Argument로 평문 인증키를 받는 방식보다는 비표시 입력 프롬프트를 기본으로 사용합니다.

## 4.3 설정값 출처 추적

여러 설정 파일이 병합될 경우 실제 적용된 값이 어디에서 왔는지 확인할 수 있어야 합니다.

예를 들어 HTTP Worker 수를 조회할 경우 다음과 같이 표시합니다.

```text
Configuration Key:
    performance.workers.http

Effective Value:
    4

Source:
    config.production.yaml

Override History:
    config.default.yaml      = 2
    config.production.yaml   = 4

Validation:
    PASSED
```

이 기능은 국가별·환경별 설정이 복잡해졌을 때 운영 오류를 줄이는 데 유용합니다.

---

# 5. 보안 관리 데이터베이스 상세 설계

## 5.1 관리 테이블

기존 관리 SQLite3에 다음 테이블을 추가하는 것을 권장합니다.

| 테이블명 | 역할 |
|---|---|
| `config_schema_registry` | 설정 Schema 버전 |
| `config_snapshot` | 실행 당시 적용 설정 |
| `config_change_history` | 설정 변경 이력 |
| `config_validation_history` | 설정 검증 결과 |
| `credential_registry` | 인증정보 참조 관리 |
| `credential_validation_history` | 인증 검증 결과 |
| `security_policy_registry` | 보안 정책 관리 |
| `security_event` | 보안 이벤트 |
| `security_exception` | 승인된 보안 예외 |
| `quarantined_file` | 격리 파일 관리 |
| `audit_event` | 감사 이벤트 |
| `dependency_inventory` | 사용 패키지 및 버전 |
| `dependency_scan_history` | 취약점 검사 이력 |

## 5.2 `security_event` 테이블

| 필드명 | 자료형 | 설명 |
|---|---|---|
| `event_id` | TEXT | 이벤트 식별자 |
| `event_type` | TEXT | 이벤트 유형 |
| `severity` | TEXT | 위험도 |
| `source_system` | TEXT | 데이터 소스 |
| `country_code` | TEXT | 국가 코드 |
| `job_id` | TEXT | 수집 Job |
| `task_id` | TEXT | 관련 작업 |
| `document_id` | TEXT | 관련 특허 문헌 |
| `file_id` | TEXT | 관련 파일 |
| `policy_id` | TEXT | 위반 정책 |
| `message` | TEXT | 마스킹된 설명 |
| `action_taken` | TEXT | 수행한 조치 |
| `status` | TEXT | 처리 상태 |
| `occurred_at` | DATETIME | 발생 시각 |
| `resolved_at` | DATETIME | 해결 시각 |
| `resolution_note` | TEXT | 해결 내용 |

### 보안 이벤트 유형

| Event Type | 의미 |
|---|---|
| `AUTHENTICATION_FAILED` | 인증 실패 |
| `SECRET_MISSING` | 인증정보 누락 |
| `SECRET_EXPOSURE_DETECTED` | 인증정보 노출 감지 |
| `TLS_VALIDATION_FAILED` | 인증서 검증 실패 |
| `URL_NOT_ALLOWED` | 미승인 URL |
| `SSRF_BLOCKED` | 내부 네트워크 접근 차단 |
| `XML_XXE_BLOCKED` | 외부 Entity 접근 차단 |
| `XML_LIMIT_EXCEEDED` | XML 처리 제한 초과 |
| `ARCHIVE_BOMB_DETECTED` | 비정상 압축파일 감지 |
| `PATH_TRAVERSAL_BLOCKED` | 저장 경로 이탈 차단 |
| `FILE_TYPE_MISMATCH` | 파일 형식 불일치 |
| `FILE_SIZE_EXCEEDED` | 파일 크기 제한 초과 |
| `HTML_UNSAFE_CONTENT` | 위험한 HTML 콘텐츠 |
| `CONFIG_VALIDATION_FAILED` | 설정 검증 실패 |
| `DB_INTEGRITY_FAILED` | DB 무결성 실패 |
| `DEPENDENCY_VULNERABILITY` | 패키지 취약점 |
| `UNAUTHORIZED_EXECUTION` | 미승인 프로그램 실행 요청 |

## 5.3 `security_exception` 테이블

정상적인 특허 데이터가 보안 제한에 의해 처리되지 않는 경우 무조건 보안 정책을 해제하기보다는 예외를 개별적으로 관리합니다.

| 필드명 | 자료형 | 설명 |
|---|---|---|
| `exception_id` | TEXT | 예외 식별자 |
| `policy_id` | TEXT | 대상 보안 정책 |
| `source_system` | TEXT | 적용 Source |
| `endpoint_key` | TEXT | 적용 Endpoint |
| `scope` | TEXT | 예외 적용 범위 |
| `reason` | TEXT | 예외 허용 사유 |
| `approved_by` | TEXT | 승인 주체 |
| `approved_at` | DATETIME | 승인 시각 |
| `expires_at` | DATETIME | 만료 시각 |
| `enabled` | INTEGER | 활성화 여부 |

예를 들어 KIPRIS 특정 API가 HTTPS를 지원하지 않는 것으로 확인된다면, 해당 Endpoint에만 한정된 HTTP 예외를 검토할 수 있습니다.

---

# 6. 초기 Production 보안 설정 권장값

```yaml
config_schema_version: 1

application:
  name: patent_data_collector
  environment: PRODUCTION

configuration:
  strict_validation: true
  allow_unknown_keys: false
  snapshot_enabled: true
  change_history_enabled: true
  migration_backup: true

secrets:
  provider_priority:
    - KEYRING
    - ENV
    - PROTECTED_FILE

  allow_plaintext_in_config: false
  allow_plaintext_in_database: false
  allow_plaintext_in_logs: false
  mask_sensitive_values: true
  interactive_secret_input: true

security:
  enabled: true

  network:
    require_https: true
    verify_tls_certificate: true
    verify_hostname: true
    minimum_tls_version: "1.2"
    allow_http_exceptions: true
    allow_https_to_http_redirect: false
    max_redirects: 5
    validate_redirect_target: true
    domain_allowlist_enabled: true
    block_loopback: true
    block_private_ip: true
    block_link_local_ip: true

  xml:
    allow_external_entities: false
    allow_external_dtd_download: false
    allow_external_schema_download: false
    allow_network_access: false
    allow_xinclude: false
    allow_local_dtd_catalog: true
    max_depth: 256
    max_document_size_mb: 512
    entity_expansion_limit_enabled: true

  json:
    validate_schema: true
    reject_duplicate_keys: true
    preserve_unknown_fields: true
    max_depth: 128
    max_response_size_mb: 128

  archive:
    validate_before_extract: true
    max_archive_size_gb: 2
    max_extracted_size_gb: 5
    max_compression_ratio: 100
    max_file_count: 50000
    max_nested_depth: 2
    allow_absolute_paths: false
    allow_parent_traversal: false
    allow_symlink: false
    allow_hardlink: false

  files:
    validate_extension: true
    validate_magic_bytes: true
    validate_mime_type: true
    enforce_storage_root: true
    normalize_filename: true
    prevent_executable_launch: true

  pdf:
    isolated_worker: true
    execute_javascript: false
    execute_attachments: false
    allow_external_resource_fetch: false
    max_file_size_mb: 512
    max_pages: 5000

  images:
    validate_image: true
    max_pixels_per_page: 100000000
    max_pages_per_file: 5000
    max_file_size_mb: 512
    enforce_worker_memory_limit: true

  html:
    sanitize: true
    allow_script: false
    allow_event_handlers: false
    allow_iframe: false
    allow_external_css: false
    allow_external_images: false
    allow_local_images: true
    content_security_policy: true

  database:
    parameterized_queries: true
    identifier_allowlist: true
    readonly_query_connections: true
    writer_access_restricted: true

  subprocess:
    executable_allowlist: true
    allow_shell: false
    timeout_seconds: 120

  quarantine:
    enabled: true
    auto_retry: false
    retention_days: 30
    max_total_size_mb: 1024

  audit:
    enabled: true
    retention_days: 365

  exceptions:
    enabled: true
    require_reason: true
    require_expiration: true

logging:
  structured_logging: true
  mask_secrets: true
  rotate_logs: true
  max_file_size_mb: 50

  retention:
    application_days: 30
    debug_days: 7
    error_days: 90
    audit_days: 365
    security_days: 365
    performance_detail_days: 30
    performance_summary_days: 365

dependencies:
  lockfile_required: true
  vulnerability_scan_enabled: true
  automatic_production_upgrade: false
```

위 설정의 파일 크기 및 중첩 깊이 제한은 초기 권장값입니다. 실제 USPTO 및 KIPRIS 데이터 표본을 검증한 후 정상 문헌이 과도하게 차단되지 않도록 조정해야 합니다.

---

# 7. 기존 API 요구사항 반영

## 7.1 USPTO ODP API 필드명 수정

사용자가 요청한 Q55 수정 사항을 API 설정 및 Mapping에 유지합니다.

| 구분 | 필드명 |
|---|---|
| 기존 오기 | `applicationMetaData.earlistPublicationDate` |
| 확정 변경 | `applicationMetaData.earliestPublicationDate` |

잘못된 기존 필드명을 신규 요청 생성에 사용하지 않습니다.

## 7.2 KIPRIS Plus CPC API 추가

```yaml
sources:
  kipris_plus:
    endpoints:
      patent_cpc_info:
        enabled: true
        method: GET

        path: >
          /openapi/rest/patUtiModInfoSearchSevice/patentCpcInfo

        request:
          application_number_parameter: applicationNumber
          authentication_parameter: accessKey

        response:
          format: XML
          item_path: response/body/items/patentCpcInfo

          fields:
            cpc_code: CooperativepatentclassificationNumber
            cpc_version_date: CooperativepatentclassificationDate
```

| 원본 API 필드 | 정규화 필드 | 예시 |
|---|---|---|
| `CooperativepatentclassificationNumber` | `cpc_code` | H04L 1/0009 |
| `CooperativepatentclassificationDate` | `cpc_version_date` | (2013.01) |

CPC 조회 결과의 원본 문자열은 보존하고, 검색 및 분석에 사용할 정규화 값은 별도로 관리합니다.

CPC의 주분류·부분류 구분이 제공되지 않는 경우 기존 Q61 확정 정책을 유지하며, API 응답 순서만으로 주분류를 추정하지 않습니다.

---

# 8. 초기 1개월 개발 범위 및 우선순위

| 우선순위 | 기능 |
|---|---|
| P0 | YAML 설정 로딩 |
| P0 | 환경별 설정 분리 |
| P0 | 설정 Deep Merge |
| P0 | Pydantic 설정 검증 |
| P0 | API Key 분리 관리 |
| P0 | 환경변수 및 보호된 Secret 파일 지원 |
| P0 | 인증정보 로그 마스킹 |
| P0 | TLS 인증서 검증 |
| P0 | API Domain Allowlist |
| P0 | XML XXE 차단 |
| P0 | 외부 DTD 자동 다운로드 차단 |
| P0 | 압축파일 Path Traversal 방지 |
| P0 | 압축 해제 용량 제한 |
| P0 | 파일 형식 검증 |
| P0 | Parameterized Query |
| P0 | Read-only 조회 연결 |
| P0 | Storage Root 경로 검증 |
| P0 | HTML Sanitization |
| P0 | 기본 감사 및 보안 로그 |
| P0 | Dependency 버전 고정 |
| P0 | 보안 오류 작업 격리 |
| P1 | OS Keyring 통합 |
| P1 | 다중 Credential Registry |
| P1 | 설정 Snapshot 및 Hash |
| P1 | 설정 변경 이력 |
| P1 | 설정 Migration 자동화 |
| P1 | 설정값 출처 추적 |
| P1 | Dependency 취약점 자동 검사 |
| P1 | 보안 예외 관리 |
| P1 | 상세 격리 파일 관리 |
| P2 | 설정 Hot Reload 고도화 |
| P2 | 중앙 Secret Management |
| P2 | DB 개별 암호화 |
| P2 | 보안 Dashboard |
| P2 | 고급 Sandbox |
| P2 | 다중 사용자 RBAC |
| P2 | 변조 방지 감사 로그 |

P0는 초기 Production 실행을 위한 필수 구현 범위, P1은 초기 개발 이후 안정화 범위, P2는 확장 범위로 구분합니다.

기존 확정 요구사항을 삭제하는 것이 아니라 구현 우선순위를 구분하는 방식입니다.

---

# 9. 보안 합격 기준

Phase 2.9 테스트 및 데이터 검증 단계에서 사용할 보안 합격 기준을 미리 정의합니다.

| Test ID | 평가 항목 | 합격 기준 |
|---|---|---|
| SEC-001 | 인증정보 소스코드 노출 | 0건 |
| SEC-002 | 인증정보 로그 노출 | 0건 |
| SEC-003 | 인증정보 DB 노출 | 0건 |
| SEC-004 | 인증정보 Snapshot 노출 | 0건 |
| SEC-005 | 잘못된 TLS 인증서 허용 | 0건 |
| SEC-006 | 미승인 외부 URL 접근 | 0건 |
| SEC-007 | SSRF 시험 접근 성공 | 0건 |
| SEC-008 | XML External Entity 접근 | 0건 |
| SEC-009 | 외부 DTD 자동 다운로드 | 0건 |
| SEC-010 | XML Expansion 공격 성공 | 0건 |
| SEC-011 | Zip Bomb 제한 초과 해제 | 0건 |
| SEC-012 | Path Traversal 성공 | 0건 |
| SEC-013 | Storage Root 외부 파일 생성 | 0건 |
| SEC-014 | SQL Injection 성공 | 0건 |
| SEC-015 | HTML Script 실행 | 0건 |
| SEC-016 | 미승인 실행파일 실행 | 0건 |
| SEC-017 | Test 환경의 Production DB 변경 | 0건 |
| SEC-018 | 잘못된 필수 설정으로 실행 시작 | 0건 |
| SEC-019 | 미기록 보안 정책 위반 | 0건 |
| SEC-020 | 미승인 격리 파일 자동 재처리 | 0건 |

이 합격 기준은 정의된 시험 시나리오에 대한 기준이며, 시스템에 모든 보안 취약점이 없음을 보증하는 의미는 아닙니다.

---

# 10. Phase 2.8 답변 양식

Q211. 기본 설정 파일 형식: D
Q212. 설정 파일 분리 구조: D
Q213. 설정값 적용 우선순위: D
Q214. 설정 병합 방식: D
Q215. 실행 환경 구분: D
Q216. 설정값 검증: D
Q217. 설정 변경 적용 시점: D
Q218. 설정 버전 및 Migration: D
Q219. API 인증정보 저장 방식: D
Q220. Secret Reference 표현 방식: D
Q221. 인증정보 암호화 및 파일 보호: D
Q222. 다중 API Key 관리: D
Q223. 인증정보 오류 및 만료 대응: D
Q224. 로그 및 데이터 내 인증정보 마스킹: D
Q225. HTTP 및 TLS 보안: D
Q226. API Endpoint 및 외부 URL 제한: D
Q227. 외부 XML 보안: D
Q228. JSON 및 API 응답 검증: D
Q229. 압축파일 보안: D
Q230. PDF·이미지·화학 구조식 파일 보안: D
Q231. SQL Injection 방지: D
Q232. SQLite3 및 DuckDB 접근 권한: D
Q233. 데이터베이스 및 파일 암호화: D
Q234. HTML 렌더링 보안: D
Q235. 파일 경로 및 파일명 보안: D
Q236. 외부 파일 및 프로그램 실행 제한: D
Q237. 설정 변경 이력 및 실행 Snapshot: D
Q238. 감사 로그 및 보안 이벤트: D
Q239. Python Dependency 관리: D
Q240. 보안 정책 위반 및 복구: D

추가 요구사항:

모든 권장안에 동의한다면 **“Q211~Q240 모두 권장안 적용”**이라고 답변하시면 됩니다.

---

# 11. 다음 단계 예고

## Phase 2.9 — 테스트 및 데이터 검증 상세 설계(Q241~Q270)

| 설계 영역 | 주요 검토 사항 |
|---|---|
| 테스트 아키텍처 | Unit·Integration·E2E |
| 테스트 프레임워크 | pytest 및 Fixture |
| API 테스트 | Mock·Replay·Live API |
| Golden Dataset | 국가별 기준 특허 데이터 |
| XML 파싱 검증 | 문단·청구항·표·화학식 |
| 삭제 청구항 | 원본 순서 및 상태 검증 |
| CPC·IPC | 원본 및 정규화 값 검증 |
| 날짜 및 번호 | 국가별 정규화 검증 |
| 출원인·권리자 | Mapping 정확성 검증 |
| 데이터 완전성 | 필수·선택 필드 누락 검증 |
| 이미지 | 도면 수·순서·해시 검증 |
| 화학 구조식 | TIFF·CDX·MOL 참조 검증 |
| 서열 목록 | ST.25·ST.26 참조 검증 |
| SQLite3 | Schema·FK·FTS5·트랜잭션 |
| DuckDB | 증분 동기화 및 데이터 일치 |
| 중복 제거 | 문헌 및 파일 중복 검증 |
| 장애 복구 | 강제 종료 및 Checkpoint |
| 성능 | Benchmark 및 회귀 테스트 |
| 보안 | SEC-001~SEC-020 |
| 최종 합격 기준 | Production Release Gate |

특히 제공해 주신 **US12674003 특허 XML**과 **KIPRIS Plus CPC API 응답 샘플**을 Golden Dataset의 주요 후보로 활용할 예정입니다.

---

# 12. 최종 PRD 완성 현황

| 구분 | 요구사항 수 | 상태 |
|---|---:|---|
| Q1~Q210 | 210개 | 확정 |
| Q211~Q240 | 30개 | 권장안 제시 완료 |
| Q241~Q270 | 30개 | 예정 |
| Q271~Q300 | 30개 | 예정 |
| 합계 | 300개 | 확정률 70% |

현재 단계에서 새롭게 제안한 YAML 구조, Pydantic, `uv`, OS Keyring, 보안 제한값, 로그 보존 기간, Dependency 후보 및 P0~P2 구현 우선순위는 아직 확정되지 않은 권장안입니다.

또한 KIPRIS HTTPS 지원 여부, USPTO 인증 헤더 및 호출 제한 세부 정책, 라이브러리 라이선스, 실제 파일 크기 분포는 구현 전에 검증해야 합니다. 실제 API 호출이나 보안 테스트는 아직 수행하지 않았으며, 최종 통합 PRD 작성 시 Q1~Q210의 확정 원문과 설정 간 충돌 여부도 함께 검증해야 합니다.



# ==========================================================================================

Q211~Q240의 권장안을 모두 **확정 요구사항(Confirmed)**으로 반영합니다.

이로써 **Phase 2.8 — 설정 및 보안 상세 설계**를 마무리하고, **Phase 2.9 — 테스트 및 데이터 검증 상세 설계(Q241~Q270)**를 진행합니다.

# 1. PRD 진행 현황

| 단계 | 설계 영역 | 질문 범위 | 상태 |
|---|---|---|---|
| Phase 1 | 기본 요구사항 정의 | Q1~Q72 | 확정 |
| Phase 2.1 | 시스템 실행 및 수집 아키텍처 | Q73~Q90 | 확정 |
| Phase 2.2~2.3 | 데이터 수집·증분 업데이트·오류 복구 | Q91~Q120 | 확정 |
| Phase 2.4~2.5 | 데이터 정규화·XML 파싱·DB 설계 | Q121~Q150 | 확정 |
| Phase 2.6 | 파일 및 이미지 관리 | Q151~Q180 | 확정 |
| Phase 2.7 | 성능 및 병렬 처리 | Q181~Q210 | 확정 |
| Phase 2.8 | 설정 및 보안 | Q211~Q240 | **확정 완료** |
| Phase 2.9 | 테스트 및 데이터 검증 | Q241~Q270 | **진행 중** |
| Phase 2.10 | 배포 및 운영 | Q271~Q300 | 예정 |
| Phase 3 | 최종 통합 PRD 및 개발 명세 | Q1~Q300 | 예정 |

**현재 확정 요구사항: 240/300개 (80%)**

## 1.1 Phase 2.8 확정 요구사항

| ID | 항목 | 확정 정책 |
|---|---|---|
| Q211 | 설정 파일 형식 | YAML + Pydantic |
| Q212 | 설정 파일 구조 | 기본·환경·기능·국가별 분리 |
| Q213 | 설정 우선순위 | 다단계 병합 및 우선순위 |
| Q214 | 설정 병합 | Deep Merge 및 자료형별 규칙 |
| Q215 | 실행 환경 | Development·Test·Benchmark·Production |
| Q216 | 설정 검증 | Schema·자료형·범위·상호 의존성 |
| Q217 | 설정 변경 | 유형별 적용 시점 |
| Q218 | 설정 버전 | 독립 Schema Version 및 Migration |
| Q219 | 인증정보 저장 | OS Credential Store·환경변수·보호 파일 |
| Q220 | Secret Reference | Provider별 참조 |
| Q221 | 인증정보 보호 | OS 보안 저장소 및 표준 암호화 |
| Q222 | 다중 API Key | Credential Registry |
| Q223 | 인증 오류 | 인증 범위별 중지 및 복구 |
| Q224 | 민감정보 | 전체 저장 영역 통합 마스킹 |
| Q225 | 네트워크 | HTTPS·TLS 검증·제한적 예외 |
| Q226 | 외부 URL | Domain·Scheme·Port·IP 검증 |
| Q227 | XML 보안 | XXE·Entity Expansion·외부 리소스 차단 |
| Q228 | JSON 보안 | Schema·크기·자료형 검증 |
| Q229 | 압축파일 | Zip Bomb·Path Traversal 방지 |
| Q230 | 부속 파일 | 형식 검증 및 처리 격리 |
| Q231 | SQL 보안 | Parameterized Query |
| Q232 | DB 접근 | 모듈별 권한 및 Read-only |
| Q233 | 저장 암호화 | OS 저장장치 암호화 우선 |
| Q234 | HTML 보안 | Sanitization·CSP |
| Q235 | 파일 경로 | Storage Root 격리 |
| Q236 | 외부 실행 | Allowlist·Shell 금지 |
| Q237 | 설정 이력 | Job별 Snapshot·SHA-256 |
| Q238 | 감사 로그 | 일반·감사·보안 로그 분리 |
| Q239 | Dependency | `uv`·Lock File·취약점 검사 |
| Q240 | 보안 위반 | 위험도별 격리 및 승인 기반 복구 |

---

# 2. Phase 2.9 — 테스트 및 데이터 검증 상세 설계

## 2.1 설계 목표

본 시스템은 단순히 API 호출에 성공하거나 특허 데이터를 DB에 저장하는 것만으로 정상 동작을 판단하지 않습니다.

수집된 특허 데이터가 원본 문헌의 내용, 구조, 순서, 식별정보 및 부속 파일과 일치하며, 장애 발생 이후에도 데이터 손실이나 중복 없이 복구될 수 있는지를 검증해야 합니다.

| 검증 영역 | 목표 |
|---|---|
| Accuracy | 원본 특허 데이터와 일치 |
| Completeness | 필수 데이터 누락 방지 |
| Consistency | SQLite3·DuckDB 간 일관성 |
| Integrity | 문헌·청구항·이미지 참조 무결성 |
| Idempotency | 동일 작업 반복 시 중복 방지 |
| Reliability | 장시간 실행 안정성 |
| Recoverability | 장애 발생 후 복구 |
| Performance | 처리량 및 자원 사용량 검증 |
| Security | 외부 데이터 및 인증정보 보호 |
| Traceability | 오류 원인 및 원본 추적 |
| Reproducibility | 동일 입력·동일 버전에서 동일한 결과 |

## 2.2 테스트 아키텍처

```text
                   Test Orchestrator
                          │
       ┌──────────────────┼──────────────────┐
       ▼                  ▼                  ▼
   Unit Tests      Integration Tests     E2E Tests
       │                  │                  │
       └──────────────────┼──────────────────┘
                          ▼
                 Test Data Manager
                          │
       ┌──────────┬───────┼────────┬─────────┐
       ▼          ▼       ▼        ▼         ▼
     Mock       Replay   Golden   Live     Synthetic
      API        Data    Dataset   API       Data
       └──────────┴───────┼────────┴─────────┘
                          ▼
                  Validation Engine
                          │
       ┌──────────┬───────┼────────┬─────────┐
       ▼          ▼       ▼        ▼         ▼
    Metadata     XML     Files     DB     Security
       └──────────┴───────┼────────┴─────────┘
                          ▼
                   Test Result Store
                          │
                          ▼
                    Release Gate
```

---

# 3. Phase 2.9 요구사항 질의(Q241~Q270)

## A. 테스트 아키텍처 및 테스트 데이터

### Q241. 테스트 계층 구성

| 선택 | 내용 |
|---|---|
| A | 수동 테스트 |
| B | Unit Test 중심 |
| C | Unit·Integration·E2E |
| D | 다계층 테스트 및 목적별 독립 실행 |

**권장: D**

| 테스트 계층 | 검증 대상 |
|---|---|
| Unit | 개별 함수 및 클래스 |
| Component | Parser·Adapter·Normalizer |
| Contract | 외부 API 응답 명세 |
| Integration | 모듈 간 데이터 전달 |
| E2E | 수집부터 DB 적재까지 |
| Regression | 기존 기능 및 오류 재발 |
| Performance | 처리량 및 자원 사용량 |
| Security | 보안 정책 |
| Recovery | 장애 및 복구 |
| Acceptance | Production 배포 합격 여부 |

### Q242. 테스트 프레임워크

| 선택 | 내용 |
|---|---|
| A | Python unittest |
| B | pytest |
| C | pytest 및 Mock |
| D | pytest 기반 통합 테스트 도구 구성 |

**권장: D**

| 라이브러리 후보 | 용도 |
|---|---|
| `pytest` | 기본 테스트 프레임워크 |
| `pytest-asyncio` | 비동기 테스트 |
| `pytest-cov` | 코드 커버리지 |
| `pytest-xdist` | 테스트 병렬 실행 |
| `pytest-timeout` | 실행시간 제한 |
| `respx` | HTTPX API Mock |
| `hypothesis` | Property-based Testing |
| `pytest-benchmark` | 성능 측정 |
| `unittest.mock` | 객체 및 함수 Mock |

### Q243. 테스트 디렉터리 구조

| 선택 | 내용 |
|---|---|
| A | 단일 테스트 폴더 |
| B | 모듈별 분리 |
| C | 테스트 계층별 분리 |
| D | 계층·데이터 소스·Fixture별 분리 |

**권장: D**

```text
tests/
├── unit/
├── component/
├── contract/
│   ├── kipris_plus/
│   └── uspto_odp/
├── integration/
├── e2e/
├── regression/
├── performance/
├── security/
├── recovery/
├── acceptance/
├── fixtures/
│   ├── kipris/
│   ├── uspto/
│   ├── xml/
│   ├── json/
│   ├── pdf/
│   ├── images/
│   └── archives/
├── golden/
│   ├── KR/
│   └── US/
├── expected/
├── generators/
└── conftest.py
```

### Q244. 테스트 환경 격리

| 선택 | 내용 |
|---|---|
| A | Production 환경에서 테스트 |
| B | 테스트 DB만 분리 |
| C | DB 및 파일 저장소 분리 |
| D | DB·파일·인증정보·Queue·설정 전체 격리 |

**권장: D**

테스트 환경에서는 Production DB 및 Storage Root에 대한 쓰기 작업을 금지합니다.

| 항목 | TEST 환경 정책 |
|---|---|
| SQLite3 | 독립 임시 DB |
| DuckDB | 독립 임시 DB |
| 이미지 | 임시 저장소 |
| 원본 XML | Fixture 저장소 |
| API Key | 가상 인증키 기본 |
| API 호출 | Mock 기본 |
| Queue | 테스트 전용 Queue |
| 로그 | 테스트 전용 로그 |
| 설정 | TEST Profile |

### Q245. API 테스트 방식

| 선택 | 내용 |
|---|---|
| A | 실제 API 호출만 사용 |
| B | Mock API만 사용 |
| C | Mock 및 Live API |
| D | Mock·Replay·Contract·Live API 혼합 |

**권장: D**

| 방식 | 주요 목적 |
|---|---|
| Mock | 정상·오류 응답 제어 |
| Replay | 실제 API 응답 재현 |
| Contract | API 명세 변경 감지 |
| Live | 실제 인증 및 연결 검증 |

Live API 테스트는 명시적으로 활성화한 경우에만 실행하고 실제 호출량 관리에 포함합니다.

### Q246. Golden Dataset 구성

| 선택 | 내용 |
|---|---|
| A | 임의 특허 1건 |
| B | 국가별 대표 특허 |
| C | 국가별·문헌 유형별 특허 |
| D | 국가·문헌 유형·복잡도·예외 유형별 구성 |

**권장: D**

| 분류 | 초기 검증 대상 |
|---|---|
| KR | 공개특허·등록특허 |
| US | 공개특허·등록특허 |
| 청구항 | 독립항·종속항·삭제항 |
| 명세서 | 단순·복잡 계층 구조 |
| 도면 | 단일·복수·다중 페이지 |
| 표 | 일반 표·병합 셀·복합 표 |
| 수학식 | 인라인·이미지 수식 |
| 화학식 | TIFF·CDX·MOL |
| 서열 목록 | ST.25·ST.26 |
| 분류 | IPC·CPC |
| 예외 | 필드 누락·잘못된 참조 |

초기 Golden Dataset은 KR 및 US를 대상으로 구성하며, 해외 국가별 API 명세 확보 이후 확장합니다.

### Q247. Golden Dataset 규모

| 선택 | 내용 |
|---|---|
| A | 국가별 1건 |
| B | 국가별 10건 |
| C | 국가별 100건 |
| D | 테스트 목적별 단계적 확대 |

**권장: D**

| Dataset | 초기 목표 | 목적 |
|---|---:|---|
| Smoke | 10건 | 기본 실행 검증 |
| Core Golden | 100건 | 핵심 데이터 검증 |
| Extended Golden | 500건 | 다양한 문헌 구조 |
| Regression | 오류 발생 건별 추가 | 오류 재발 방지 |
| Benchmark Small | 1,000건 | 기본 성능 |
| Benchmark Medium | 10,000건 | 실사용 규모 성능 |
| Benchmark Large | 100,000건 이상 | 확장성 검증 |

현재 SSD 여유 공간 50GB를 고려하여 대규모 Benchmark는 이미지 제외 또는 제한된 표본 방식으로 수행합니다.

### Q248. 테스트 데이터 및 기대 결과 관리

| 선택 | 내용 |
|---|---|
| A | 원본 데이터만 저장 |
| B | 기대 결과 JSON 저장 |
| C | 원본 및 기대 결과 버전 관리 |
| D | 원본·기대 결과·Hash·검증 이력 통합 관리 |

**권장: D**

```text
golden/
└── US/
    └── US12674003/
        ├── manifest.yaml
        ├── source/
        ├── expected/
        │   ├── bibliographic.json
        │   ├── claims.json
        │   ├── description.json
        │   ├── classifications.json
        │   ├── assets.json
        │   └── document.html
        └── validation/
```

Golden Dataset의 기대 결과는 실제 Parser 출력만으로 자동 생성하여 확정하지 않고, 원본과 독립적으로 대조한 후 승인합니다.

---

## B. 특허 데이터 및 XML 파싱 검증

### Q249. 서지정보 검증

| 선택 | 내용 |
|---|---|
| A | 문헌번호만 검증 |
| B | 주요 서지정보 검증 |
| C | 전체 Mapping 검증 |
| D | 원본·정규화·필수값·출처 통합 검증 |

**권장: D**

| 검증 항목 | 검증 내용 |
|---|---|
| 국가 코드 | 국가별 Mapping |
| 출원번호 | 원본 및 정규화 값 |
| 공개번호 | 원본 및 정규화 값 |
| 등록번호 | 원본 및 정규화 값 |
| Kind Code | 문헌 유형 일치 |
| 발명의 명칭 | 문자열 보존 |
| 출원일 | 날짜 형식 및 유효성 |
| 공개일 | 날짜 형식 및 유효성 |
| 등록일 | 날짜 형식 및 유효성 |
| 출원인 | 원본 및 정규화 |
| 발명자 | 순서 및 누락 |
| 권리자 | 원본 의미 및 Mapping |
| 우선권 | 국가·번호·날짜 |

### Q250. 날짜 및 특허번호 검증

| 선택 | 내용 |
|---|---|
| A | 문자열 저장만 확인 |
| B | 형식 검증 |
| C | 국가별 정규화 검증 |
| D | 형식·의미·정규화·충돌·원본 보존 검증 |

**권장: D**

날짜의 일부가 제공되지 않거나 유효하지 않은 경우 임의로 보정하지 않습니다.

특허번호는 선행 0, 국가 코드, Kind Code, 구분 문자 및 문헌 유형 차이로 인해 서로 다른 문헌이 동일 문헌으로 잘못 처리되지 않는지 검증합니다.

### Q251. 출원인·권리자·발명자 검증

| 선택 | 내용 |
|---|---|
| A | 문자열 존재 여부 |
| B | 이름 개수 검증 |
| C | 이름·주소·국가 검증 |
| D | 역할·순서·원본 필드·정규화 Mapping 검증 |

**권장: D**

특히 기존 확정 사항인 `applicantCountry`와 `assigneeName`의 의미를 혼동하지 않도록 독립 테스트를 구성합니다.

출원인과 현재 권리자가 다를 수 있으므로 하나의 값으로 임의 통합하지 않습니다.

### Q252. IPC 및 CPC 검증

| 선택 | 내용 |
|---|---|
| A | 분류코드 존재 여부 |
| B | 분류코드 형식 검증 |
| C | 원본 및 정규화 코드 검증 |
| D | 코드·버전·분류 역할·출처·중복 통합 검증 |

**권장: D**

사용자가 제공한 KIPRIS Plus CPC API 응답을 초기 Fixture로 사용합니다.

| 검증 항목 | 기대 결과 |
|---|---|
| CPC 항목 수 | 8개 |
| 첫 번째 원본 코드 | H04L 1/0009 |
| 마지막 원본 코드 | H04L 1/1812 |
| CPC 버전 원본 | (2013.01) |
| 정규화 버전 | 2013.01 |
| 주분류 여부 | 미제공 상태 유지 |
| API 응답 순서 | 보존 |
| 원본 필드명 | 대소문자 포함 정확히 Mapping |

CPC 주분류 정보가 제공되지 않는 경우 응답 순서로 추정하지 않는 Q61 정책을 검증합니다.

### Q253. 명세서 Section 검증

| 선택 | 내용 |
|---|---|
| A | 전체 텍스트 존재 여부 |
| B | 주요 Section 검증 |
| C | Section별 내용 및 순서 검증 |
| D | Section·계층·순서·원본 태그·Mapping 검증 |

**권장: D**

| Section | 검증 대상 |
|---|---|
| Abstract | 요약 |
| Technical Field | 기술분야 |
| Background | 배경기술 |
| Brief Summary | 발명의 요약 |
| Brief Description of Drawings | 도면의 간단한 설명 |
| Detailed Description | 발명의 상세한 설명 |
| Examples | 실시예 |
| Claims | 청구항 |
| Sequence Listing | 서열 목록 참조 |

Section이 존재하지 않는 경우와 존재하지만 내용이 비어 있는 경우를 구분합니다.

### Q254. 문단 및 인라인 XML 검증

| 선택 | 내용 |
|---|---|
| A | XML 태그 전체 제거 |
| B | 문단 텍스트 검증 |
| C | 문단 번호 및 인라인 태그 검증 |
| D | 문단·순서·인라인·참조·공백 통합 검증 |

**권장: D**

사용자가 제공한 USPTO XML에서 다음과 같은 구조를 검증합니다.

```xml
<p id="p-0038" num="0044">
    ...
</p>

<sub>2</sub>
<sup>−6</sup>
<b>1</b>
<i>Science</i>

<figref idref="DRAWINGS">
    FIG. <b>1</b>A
</figref>
```

| 검증 항목 | 정책 |
|---|---|
| Paragraph ID | 원본 보존 |
| Paragraph Number | 원본 보존 |
| 문단 순서 | 원본과 일치 |
| 아래첨자 | 의미 및 표시 보존 |
| 위첨자 | 의미 및 표시 보존 |
| 강조 태그 | HTML 변환 시 보존 |
| 도면 참조 | 참조 관계 보존 |
| Unicode | 문자 손실 방지 |
| Processing Instruction | 안전하게 데이터로 처리 |

### Q255. 청구항 검증

| 선택 | 내용 |
|---|---|
| A | 전체 청구항 텍스트만 검증 |
| B | 청구항 번호 검증 |
| C | 번호·본문·종속 관계 검증 |
| D | 청구항 구조·계층·상태·참조 통합 검증 |

**권장: D**

| 검증 항목 | 내용 |
|---|---|
| Claim ID | 원본 ID |
| Claim Number | 원본 번호 |
| Claim Text | 전체 내용 |
| Claim Type | 독립항·종속항 |
| Claim Reference | 참조 대상 |
| Claim Status | 유효·삭제 등 |
| Nested Claim Text | 중첩 구조 |
| Chemical Formula | 화학식 참조 |
| Claim Order | 원본 순서 |

US12674003의 제공된 XML은 총 27개 청구항으로 구성되며, 독립항은 1항 및 16항입니다. 이를 청구항 파싱 검증의 주요 사례로 사용합니다.

### Q256. 삭제 청구항 및 비연속 청구항 검증

| 선택 | 내용 |
|---|---|
| A | 삭제 청구항 제외 |
| B | 삭제 청구항 번호만 유지 |
| C | 삭제 상태 및 원본 유지 |
| D | 삭제·취소·비연속 번호·참조 관계 통합 검증 |

**권장: D**

기존 Q60 확정 정책에 따른 삭제 청구항 처리 결과를 검증합니다.

테스트 대상에는 다음과 같은 사례를 포함합니다.

| 사례 | 검증 내용 |
|---|---|
| 삭제 청구항 | 삭제 상태 처리 |
| 번호 누락 | 임의 재번호 부여 금지 |
| 비연속 청구항 | 원본 번호 유지 |
| 복수 청구항 참조 | 참조 관계 보존 |
| 존재하지 않는 청구항 참조 | 오류 또는 경고 기록 |
| 순환 참조 | 이상 관계 감지 |

### Q257. 표·수학식·화학식 검증

| 선택 | 내용 |
|---|---|
| A | 일반 텍스트 변환만 검증 |
| B | 이미지 참조 검증 |
| C | 구조 및 표시 검증 |
| D | 원본 구조·HTML·파일·참조 무결성 통합 검증 |

**권장: D**

| 검증 대상 | 검증 항목 |
|---|---|
| Table | 행·열·병합 셀 |
| Table Header | 제목 및 헤더 |
| Table Footnote | 주석 및 참조 |
| Inline Formula | 위첨자·아래첨자 |
| Chemistry | 화학식 ID |
| TIFF | 표시 이미지 |
| CDX | 원본 화학 구조 파일 |
| MOL | 원본 분자 구조 파일 |
| HTML | 구조 및 표시 결과 |

### Q258. 서열 목록 및 기타 부속 문서 검증

| 선택 | 내용 |
|---|---|
| A | 검증하지 않음 |
| B | 파일명만 검증 |
| C | 파일 존재 및 형식 검증 |
| D | 참조·파일·형식·Hash·상태 통합 검증 |

**권장: D**

사용자가 제공한 XML에는 다음과 같은 ST.26 서열 목록 참조가 포함되어 있습니다.

```xml
<us-sequence-list-doc id="SEQLST-1">
    <sequence-list
        file="US12674003-20260707-S00001.XML"
        carriers="internal-electronic"
        seq-file-type="ST.26"/>
</us-sequence-list-doc>
```

서열 목록 파일을 확보하지 못한 경우 정상 수집으로 잘못 표시하지 않고, 참조 발견 여부와 실제 파일 확보 여부를 구분합니다.

---

## C. 파일·이미지·데이터베이스 검증

### Q259. 도면 및 이미지 검증

| 선택 | 내용 |
|---|---|
| A | 파일 존재 여부 |
| B | 이미지 형식 및 크기 |
| C | 이미지 수·순서·Hash |
| D | 원본 참조·파일·순서·변환·품질 통합 검증 |

**권장: D**

| 검증 항목 | 합격 기준 |
|---|---|
| 원본 파일 존재 | 수집 대상 파일 확보 |
| 이미지 형식 | 실제 파일 형식과 일치 |
| SHA-256 | 저장 기록과 일치 |
| 이미지 순서 | 원본 순서 유지 |
| 페이지 수 | 원본과 일치 |
| 이미지 크기 | 변환 정책 충족 |
| 변환 결과 | 손상 없이 열림 |
| 참조 관계 | 해당 문헌 및 Section과 연결 |
| 중복 파일 | 물리적 중복 저장 방지 |

도면 번호와 실제 이미지 파일 수는 반드시 동일하지 않을 수 있으므로 별도 지표로 검증합니다.

### Q260. 원본 파일 및 부속 파일 무결성

| 선택 | 내용 |
|---|---|
| A | 파일 존재 여부 |
| B | 파일 크기 검증 |
| C | SHA-256 검증 |
| D | Manifest·Hash·참조·저장 상태 통합 검증 |

**권장: D**

파일 상태는 다음과 같이 구분하는 것을 권장합니다.

| 상태 | 의미 |
|---|---|
| `REFERENCED` | 원본에서 참조 발견 |
| `PENDING` | 다운로드 대기 |
| `DOWNLOADED` | 다운로드 완료 |
| `VERIFIED` | 무결성 검증 완료 |
| `STORED` | 최종 저장 완료 |
| `MISSING` | 파일 확보 실패 |
| `CORRUPTED` | 파일 손상 |
| `QUARANTINED` | 보안 격리 |
| `SKIPPED_POLICY` | 설정 정책에 따라 제외 |
| `DELETED_BY_POLICY` | 임시 파일 등 정책에 따라 삭제 |

### Q261. SQLite3 검증

| 선택 | 내용 |
|---|---|
| A | DB 파일 생성 여부 |
| B | 테이블 및 레코드 검증 |
| C | Schema·FK·Index 검증 |
| D | Schema·FK·FTS5·트랜잭션·분할·무결성 검증 |

**권장: D**

| 검증 대상 | 방법 |
|---|---|
| DB 구조 | Schema 비교 |
| 물리적 무결성 | `PRAGMA integrity_check` |
| 외래키 | `PRAGMA foreign_key_check` |
| 고유키 | 중복 검사 |
| Index | 정의 및 실행계획 확인 |
| FTS5 | 검색 결과 및 Index 동기화 |
| WAL | 장애 복구 시험 |
| Transaction | Commit·Rollback 검증 |
| Partition | COUNTRY_YEAR 검증 |
| Migration | 버전별 업그레이드 검증 |

### Q262. DuckDB 검증

| 선택 | 내용 |
|---|---|
| A | DB 생성 여부 |
| B | 레코드 수 검증 |
| C | SQLite3 데이터와 비교 |
| D | Schema·증분·삭제·집계·분할·동기화 검증 |

**권장: D**

SQLite3를 기준 데이터 저장소로 하고 DuckDB의 분석용 데이터가 해당 시점의 동기화 기준과 일치하는지 검증합니다.

| 검증 항목 | 정책 |
|---|---|
| Partition | COUNTRY_YEAR |
| 신규 문헌 | 정상 추가 |
| 수정 문헌 | 정상 갱신 |
| 삭제 문헌 | 확정 삭제 정책 적용 |
| 증분 이벤트 | 누락 및 중복 방지 |
| 데이터 건수 | 동일 Snapshot 기준 비교 |
| 데이터 Hash | 정규화된 비교 대상 기준 |
| 집계 결과 | 기준 SQL 결과와 비교 |
| Sync Watermark | 처리 위치 일치 |

### Q263. 데이터 중복 및 Idempotency 검증

| 선택 | 내용 |
|---|---|
| A | 중복 여부만 확인 |
| B | 문헌번호 중복 확인 |
| C | 문헌·파일 중복 확인 |
| D | 문헌·파일·Queue·이벤트·재처리 통합 검증 |

**권장: D**

동일 문헌을 반복 수집하는 시험을 수행합니다.

```text
최초 수집
    ↓
정상 저장
    ↓
동일 문헌 재수집
    ↓
중복 여부 및 변경 여부 확인
    ↓
불필요한 레코드·파일 생성 없음
    ↓
SQLite3 / DuckDB 정합성 확인
```

정상적인 수정 이력이나 수집 감사 이력은 유지하되, 동일한 문헌과 동일한 물리적 파일이 불필요하게 증가하지 않아야 합니다.

### Q264. 데이터 완전성 및 품질 평가

| 선택 | 내용 |
|---|---|
| A | 수집 성공 여부 |
| B | 필수 필드 누락률 |
| C | 필드별 품질 평가 |
| D | 다차원 Data Quality 평가 및 상태 관리 |

**권장: D**

| 품질 지표 | 초기 목표 |
|---|---:|
| 필수 식별정보 정확도 | 100% |
| Golden Dataset 필수 Mapping 정확도 | 100% |
| 청구항 번호 및 순서 정확도 | 100% |
| 원본 대비 문단 누락 | 0건 |
| 저장 완료 파일 Hash 불일치 | 0건 |
| 문헌 중복 저장 | 0건 |
| 고아 참조 | 0건 |
| SQLite3 외래키 위반 | 0건 |
| 동기화 완료 기준 DB 불일치 | 0건 |

원본 API가 제공하지 않은 선택 필드는 데이터 누락 오류와 구분합니다.

---

## D. 장애 복구·성능·보안 검증

### Q265. 오류 및 예외 상황 테스트

| 선택 | 내용 |
|---|---|
| A | 정상 응답만 테스트 |
| B | 일반 오류 테스트 |
| C | HTTP 및 파싱 오류 테스트 |
| D | Fault Injection 기반 전체 Pipeline 검증 |

**권장: D**

| 오류 유형 | 테스트 사례 |
|---|---|
| Network | 연결 실패·Timeout |
| HTTP | 401·403·404·429·500·503 |
| API | 오류 코드·빈 응답 |
| XML | 잘못된 구조·잘린 문서 |
| JSON | 자료형 변경·중복 Key |
| File | 손상·다운로드 중단 |
| Database | Lock·Transaction 실패 |
| Storage | SSD 여유 공간 부족 |
| Worker | 강제 종료 |
| Queue | 중복 이벤트 |
| Configuration | 필수 설정 누락 |
| Authentication | 인증키 만료 |

### Q266. 강제 종료 및 장애 복구 테스트

| 선택 | 내용 |
|---|---|
| A | 정상 종료만 검증 |
| B | 프로그램 재시작 검증 |
| C | Checkpoint 복구 검증 |
| D | Pipeline 단계별 강제 종료 및 복구 검증 |

**권장: D**

| 강제 종료 시점 | 기대 결과 |
|---|---|
| API 요청 직전 | 작업 재개 가능 |
| 다운로드 도중 | 안전한 재개 또는 재다운로드 |
| XML 파싱 도중 | 작업 재처리 |
| 임시 파일 생성 후 | 임시 파일 복구 또는 정리 |
| DB Transaction 도중 | 미완료 Transaction Rollback |
| SQLite Commit 직후 | 중복 없이 후속 처리 |
| DuckDB Sync 도중 | Watermark 기반 재처리 |
| 최종 완료 처리 직전 | 상태 재조정 |

장애 복구 시험은 격리된 테스트 환경에서만 수행합니다.

### Q267. 성능 및 장시간 안정성 테스트

| 선택 | 내용 |
|---|---|
| A | 실행시간만 측정 |
| B | 문헌 처리량 측정 |
| C | CPU·RAM·SSD 측정 |
| D | Benchmark·Stress·Soak·회귀 테스트 |

**권장: D**

| 시험 유형 | 초기 권장 규모 |
|---|---|
| Smoke Performance | 100건 |
| Small Benchmark | 1,000건 |
| Medium Benchmark | 10,000건 |
| Large Benchmark | 100,000건 이상, 선택 실행 |
| Stress Test | 설정된 자원 상한 접근 |
| Soak Test | 24시간 연속 실행 |
| Extended Soak | 72시간 연속 실행 |
| Recovery Benchmark | 장애 이후 복구시간 |
| Regression Benchmark | 이전 버전과 성능 비교 |

초기 성능 기준은 실제 CPU·RAM 사양과 API 응답속도를 측정한 이후 확정합니다.

### Q268. 보안 테스트

| 선택 | 내용 |
|---|---|
| A | 인증정보 노출 검사 |
| B | Dependency 취약점 검사 |
| C | 주요 보안 정책 테스트 |
| D | Phase 2.8 보안 정책 전체 자동 검증 |

**권장: D**

Phase 2.8에서 확정한 SEC-001~SEC-020을 기본 보안 테스트 항목으로 사용합니다.

| 검증 영역 | 기대 결과 |
|---|---|
| 인증정보 노출 | 0건 |
| SQL Injection | 차단 |
| XXE | 차단 |
| 외부 DTD 다운로드 | 차단 |
| SSRF | 차단 |
| Zip Bomb | 제한 적용 |
| Path Traversal | 차단 |
| HTML Script | 실행 차단 |
| 미승인 프로그램 | 실행 차단 |
| 잘못된 TLS 인증서 | 연결 차단 |
| Production 데이터 접근 | TEST 환경에서 차단 |

---

## E. 테스트 자동화 및 배포 합격 기준

### Q269. 테스트 자동화 및 결과 관리

| 선택 | 내용 |
|---|---|
| A | 수동 실행 및 결과 확인 |
| B | 자동 실행 |
| C | 자동 실행 및 Report |
| D | 자동 실행·Report·이력·회귀 비교 |

**권장: D**

```bash
# 빠른 기본 테스트
uv run pytest -m smoke

# Unit Test
uv run pytest tests/unit

# Integration Test
uv run pytest tests/integration

# Golden Dataset 검증
uv run pytest -m golden

# 보안 테스트
uv run pytest -m security

# 장애 복구 테스트
uv run pytest -m recovery

# 성능 테스트
uv run pytest -m benchmark

# 전체 오프라인 테스트
uv run pytest -m "not live"

# 실제 API 연결 검증
uv run pytest -m live
```

테스트 Marker는 프로젝트에서 명시적으로 등록하고, Live API 테스트는 별도 실행 승인 및 인증정보 검증을 거치도록 합니다.

### Q270. Production Release Gate

| 선택 | 내용 |
|---|---|
| A | 프로그램 실행 성공 시 배포 |
| B | 주요 테스트 통과 시 배포 |
| C | 전체 기능 테스트 통과 시 배포 |
| D | 기능·정합성·보안·복구·성능 통합 합격 기준 |

**권장: D**

| 평가 항목 | 초기 합격 기준 |
|---|---|
| P0 기능 테스트 | 100% 통과 |
| Core Golden Dataset | 필수 검증 100% 통과 |
| Critical Regression | 0건 |
| Critical Security Failure | 0건 |
| 데이터 손실 | 0건 |
| 문헌 중복 | 0건 |
| 파일 무결성 오류 | 0건 |
| SQLite3 무결성 오류 | 0건 |
| DuckDB 동기화 오류 | 0건 |
| 장애 복구 테스트 | 필수 시나리오 100% 통과 |
| 설정 검증 | 100% 통과 |
| Migration | 대상 버전 시험 통과 |
| 핵심 모듈 Line Coverage | 90% 이상 목표 |
| 전체 Line Coverage | 80% 이상 목표 |
| 성능 회귀 | 동일 조건 기준 10% 이내 목표 |
| 장시간 실행 | 24시간 시험 통과 |

코드 커버리지는 테스트 품질을 판단하는 보조 지표이며, 높은 커버리지만으로 데이터 정확성이나 시스템 안정성을 보장하지 않습니다.

---

# 4. US12674003 Golden Dataset 상세 설계

사용자가 제공한 US12674003 XML은 일반적인 특허 문헌보다 복잡한 구조를 포함하고 있어 핵심 Parser 검증에 적합합니다.

## 4.1 주요 검증 대상

| 항목 | 제공된 XML 기준 |
|---|---|
| 등록번호 | US12674003 |
| 청구항 수 | 27개 |
| 독립항 | 1항, 16항 |
| 종속항 | 25개 |
| 화학식 참조 ID | CHEM-US-00001~00107 |
| 화학식 파일 매핑 | CDX·MOL |
| 화학식 이미지 | TIFF |
| 서열 목록 | ST.26 |
| 도면 설명 번호 | FIG. 1~81 |
| 명세서 | 다중 Section 및 Heading |
| 표 | 병합 셀 및 복합 구조 |
| 인라인 요소 | 수식·위첨자·아래첨자·강조 |
| 중첩 구조 | Claim Text·UL·LI |
| 특수문자 | α·β·γ·μ·Å·═ 등 |

## 4.2 청구항 종속 관계 검증

| 청구항 | 참조 청구항 | 유형 |
|---:|---:|---|
| 1 | 없음 | 독립항 |
| 2~11 | 1 | 종속항 |
| 12 | 11 | 종속항 |
| 13~15 | 1 | 종속항 |
| 16 | 없음 | 독립항 |
| 17 | 16 | 종속항 |
| 18 | 17 | 종속항 |
| 19 | 18 | 종속항 |
| 20 | 19 | 종속항 |
| 21~22 | 17 | 종속항 |
| 23 | 16 | 종속항 |
| 24 | 23 | 종속항 |
| 25 | 24 | 종속항 |
| 26~27 | 23 | 종속항 |

예를 들어 20항의 종속 관계는 다음과 같습니다.

```text
Claim 20
    └── Claim 19
          └── Claim 18
                └── Claim 17
                      └── Claim 16 (Independent)
```

## 4.3 화학 구조식 참조 검증

```xml
<chemistry id="CHEM-US-00098" num="00098">
    <img
        id="EMI-C00098"
        file="US12674003-20260707-C00098.TIF"
        img-content="chem"
        img-format="tif"/>
</chemistry>

<us-chemistry
    idref="CHEM-US-00098"
    cdx-file="US12674003-20260707-C00098.CDX"
    mol-file="US12674003-20260707-C00098.MOL"/>
```

기대되는 정규화 데이터 구조는 다음과 같습니다.

```json
{
  "document_number": "US12674003",
  "chemistry_id": "CHEM-US-00098",
  "chemistry_number": "00098",
  "section": "CLAIMS",
  "claim_number": 1,
  "assets": [
    {
      "format": "TIFF",
      "filename": "US12674003-20260707-C00098.TIF"
    },
    {
      "format": "CDX",
      "filename": "US12674003-20260707-C00098.CDX"
    },
    {
      "format": "MOL",
      "filename": "US12674003-20260707-C00098.MOL"
    }
  ]
}
```

실제 파일이 확보되기 전에는 각 파일의 상태를 `REFERENCED` 또는 해당 수집 상태로 관리합니다.

## 4.4 주요 Regression Test

| Test ID | 검증 내용 |
|---|---|
| US-XML-001 | 전체 청구항 27개 파싱 |
| US-XML-002 | 독립항 1항 및 16항 식별 |
| US-XML-003 | 20항 다단계 종속 관계 |
| US-XML-004 | 중첩 Claim Text 보존 |
| US-XML-005 | 화학식 ID와 파일 참조 연결 |
| US-XML-006 | TIFF·CDX·MOL 파일 Mapping |
| US-XML-007 | ST.26 서열 목록 참조 |
| US-XML-008 | 문단 ID 및 번호 보존 |
| US-XML-009 | 위첨자 및 아래첨자 보존 |
| US-XML-010 | Unicode 특수문자 보존 |
| US-XML-011 | Table 병합 셀 처리 |
| US-XML-012 | Table Footnote 처리 |
| US-XML-013 | FIG. 1~81 도면 설명 처리 |
| US-XML-014 | Processing Instruction 처리 |
| US-XML-015 | 중첩 UL·LI 처리 |
| US-XML-016 | HTML 변환 후 참조 무결성 |
| US-XML-017 | 외부 리소스 자동 접근 방지 |
| US-XML-018 | 반복 파싱 결과 일관성 |

**주의:** 현재 제공된 XML은 전체 문헌의 중간 부분부터 시작하는 발췌본입니다. 화학식 파일 참조와 청구항은 확인할 수 있지만, 전체 서지정보 및 모든 원본 이미지의 실제 존재 여부는 아직 검증할 수 없습니다. 따라서 전체 문헌 파일 확보 후 최종 Golden Dataset으로 승인해야 합니다.

---

# 5. KIPRIS Plus Golden Dataset 상세 설계

## 5.1 CPC API Fixture

| 항목 | 값 |
|---|---|
| API | patentCpcInfo |
| Application Number | 1020060118886 |
| 응답 형식 | XML |
| Item Path | response/body/items/patentCpcInfo |
| CPC 항목 수 | 8 |
| CPC 버전 | (2013.01) |

## 5.2 기대 결과

| 순서 | 원본 CPC | 정규화 CPC 예시 | 버전 |
|---:|---|---|---|
| 1 | H04L 1/0009 | H04L1/0009 | 2013.01 |
| 2 | H04W 72/042 | H04W72/042 | 2013.01 |
| 3 | H04W 72/1289 | H04W72/1289 | 2013.01 |
| 4 | H04W 72/0446 | H04W72/0446 | 2013.01 |
| 5 | H04L 1/0025 | H04L1/0025 | 2013.01 |
| 6 | H04W 28/06 | H04W28/06 | 2013.01 |
| 7 | H04L 1/0003 | H04L1/0003 | 2013.01 |
| 8 | H04L 1/1812 | H04L1/1812 | 2013.01 |

정규화 CPC 표기는 검색용 값의 예시이며, 최종 저장 형식은 기존 확정 정규화 정책과 일치시킵니다.

## 5.3 주요 테스트

| Test ID | 검증 내용 |
|---|---|
| KR-CPC-001 | XML 정상 파싱 |
| KR-CPC-002 | 8개 CPC 항목 추출 |
| KR-CPC-003 | 원본 CPC 문자열 보존 |
| KR-CPC-004 | 검색용 CPC 정규화 |
| KR-CPC-005 | 버전 문자열 정규화 |
| KR-CPC-006 | 원본 응답 순서 보존 |
| KR-CPC-007 | 주분류 임의 추정 금지 |
| KR-CPC-008 | 빈 resultCode 처리 |
| KR-CPC-009 | 빈 resultMsg 처리 |
| KR-CPC-010 | API Key 마스킹 |
| KR-CPC-011 | 동일 응답 반복 적재 |
| KR-CPC-012 | CPC 미제공 응답 처리 |

---

# 6. 테스트 및 검증 관리 DB 설계

기존 관리 SQLite3에 다음 테이블을 추가하는 것을 권장합니다.

| 테이블명 | 역할 |
|---|---|
| `test_run` | 테스트 실행 이력 |
| `test_case_registry` | 테스트 케이스 정의 |
| `test_case_result` | 개별 테스트 결과 |
| `golden_dataset_registry` | Golden Dataset 관리 |
| `golden_document` | 기준 특허 문헌 |
| `golden_expected_result` | 기대 결과 |
| `validation_run` | 데이터 검증 실행 |
| `validation_result` | 개별 검증 결과 |
| `data_quality_metric` | 데이터 품질 지표 |
| `data_quality_issue` | 데이터 품질 문제 |
| `db_consistency_check` | DB 간 정합성 검증 |
| `file_integrity_check` | 파일 무결성 검증 |
| `benchmark_run` | 성능 시험 이력 |
| `benchmark_metric` | 성능 측정 결과 |
| `regression_case` | 오류 재발 방지 사례 |
| `release_gate_result` | 배포 합격 기준 결과 |

## 6.1 `validation_result` 테이블

| 필드명 | 자료형 | 설명 |
|---|---|---|
| `validation_result_id` | TEXT | 검증 결과 ID |
| `validation_run_id` | TEXT | 검증 실행 ID |
| `validation_rule_id` | TEXT | 검증 규칙 ID |
| `document_id` | TEXT | 문헌 ID |
| `country_code` | TEXT | 국가 코드 |
| `source_system` | TEXT | 데이터 소스 |
| `field_path` | TEXT | 검증 대상 필드 |
| `expected_value` | TEXT | 기대 결과 |
| `actual_value` | TEXT | 실제 결과 |
| `status` | TEXT | 검증 상태 |
| `severity` | TEXT | 오류 심각도 |
| `message` | TEXT | 검증 결과 설명 |
| `source_reference` | TEXT | 원본 데이터 참조 |
| `created_at` | DATETIME | 검증 시각 |

## 6.2 검증 결과 상태

| 상태 | 의미 |
|---|---|
| `PASSED` | 검증 통과 |
| `FAILED` | 검증 실패 |
| `WARNING` | 경고 발생 |
| `SKIPPED` | 정책에 따른 제외 |
| `NOT_APPLICABLE` | 검증 대상 아님 |
| `NOT_AVAILABLE` | 원본 데이터 미확보 |
| `BLOCKED` | 선행 조건 미충족 |
| `ERROR` | 검증 실행 자체 오류 |

---

# 7. 데이터 품질 평가 체계

## 7.1 문헌별 품질 상태

| 상태 | 의미 |
|---|---|
| `VERIFIED` | 적용되는 필수 검증 통과 |
| `PARTIALLY_VERIFIED` | 일부 검증 미완료 |
| `WARNING` | 비치명적 품질 문제 |
| `INCOMPLETE` | 필수 수집 대상 일부 누락 |
| `INVALID` | 필수 데이터 검증 실패 |
| `QUARANTINED` | 보안 또는 무결성 문제 |
| `UNVERIFIED` | 아직 검증하지 않음 |

## 7.2 데이터 품질 점수

품질 점수는 운영상 우선순위 판단을 위한 보조 지표로 사용합니다.

| 평가 영역 | 초기 권장 가중치 |
|---|---:|
| 서지정보 정확성 | 20% |
| 청구항 정확성 | 20% |
| 명세서 완전성 | 20% |
| IPC·CPC 정확성 | 10% |
| 파일 및 이미지 무결성 | 15% |
| 참조 무결성 | 10% |
| 데이터 출처 추적성 | 5% |
| 합계 | 100% |

```text
Data Quality Score =
    Σ (영역별 품질 점수 × 가중치)
```

| 점수 | 등급 |
|---:|---|
| 98~100 | A |
| 95 이상~98 미만 | B |
| 90 이상~95 미만 | C |
| 80 이상~90 미만 | D |
| 80 미만 | F |

필수 식별정보 오류, DB 무결성 훼손 등 치명적인 문제가 발생하면 총점이 높더라도 검증 통과로 처리하지 않습니다.

정책상 이미지 수집을 제외한 문헌은 이미지 미수집으로 감점하지 않도록 적용 가능한 영역만으로 점수를 재산정합니다.

---

# 8. 초기 Production 테스트 설정 권장값

```yaml
testing:
  framework: pytest

  environment_isolation:
    enabled: true
    block_production_database_write: true
    block_production_storage_write: true
    mock_credentials_default: true

  api:
    mock_enabled: true
    replay_enabled: true
    contract_test_enabled: true
    live_enabled_by_default: false
    count_live_requests_in_quota: true

  golden_dataset:
    enabled: true
    countries:
      - KR
      - US

    smoke_document_count: 10
    core_document_count: 100
    extended_document_count: 500

    verify_source_hash: true
    verify_expected_result_hash: true
    require_expected_result_approval: true

  coverage:
    enabled: true
    overall_line_target: 80
    critical_module_line_target: 90

  regression:
    enabled: true
    add_reproduced_bug_cases: true
    compare_normalized_output: true

  recovery:
    enabled: true
    test_forced_shutdown: true
    test_checkpoint_resume: true
    test_transaction_rollback: true
    test_duplicate_event_replay: true

  performance:
    enabled: true
    small_document_count: 1000
    medium_document_count: 10000
    large_document_count: 100000
    large_test_enabled_by_default: false

    soak_test_hours: 24
    extended_soak_test_hours: 72

    max_regression_percent: 10
    respect_storage_limits: true

validation:
  enabled: true

  bibliographic:
    enabled: true
    verify_required_fields: true
    verify_original_values: true
    verify_normalized_values: true

  claims:
    enabled: true
    verify_claim_number: true
    verify_claim_order: true
    verify_claim_reference: true
    verify_deleted_claim_policy: true

  description:
    enabled: true
    verify_section_order: true
    verify_paragraph_order: true
    verify_inline_elements: true
    verify_table_structure: true

  classifications:
    enabled: true
    verify_ipc: true
    verify_cpc: true
    verify_version: true
    infer_primary_classification: false

  files:
    enabled: true
    verify_sha256: true
    verify_file_size: true
    verify_file_format: true
    verify_reference_integrity: true

  database:
    verify_sqlite_integrity: true
    verify_sqlite_foreign_keys: true
    verify_fts_index: true
    verify_duckdb_consistency: true
    verify_partition_policy: true
    verify_sync_watermark: true

  quality:
    enabled: true
    calculate_document_score: true
    critical_failure_overrides_score: true
    exclude_not_applicable_fields: true

release_gate:
  enabled: true

  require_p0_tests_passed: true
  require_core_golden_passed: true
  require_security_tests_passed: true
  require_recovery_tests_passed: true
  require_migration_tests_passed: true

  max_critical_failures: 0
  max_data_loss_count: 0
  max_duplicate_document_count: 0
  max_file_integrity_errors: 0
  max_database_integrity_errors: 0
```

---

# 9. 초기 1개월 개발 범위 및 우선순위

| 우선순위 | 기능 |
|---|---|
| P0 | pytest 테스트 환경 |
| P0 | Production 환경 격리 |
| P0 | KIPRIS API Mock |
| P0 | USPTO API Mock |
| P0 | 실제 API 응답 Fixture |
| P0 | Core Golden Dataset |
| P0 | 서지정보 Mapping 검증 |
| P0 | IPC·CPC 검증 |
| P0 | 명세서 XML 파싱 검증 |
| P0 | 청구항 및 종속 관계 검증 |
| P0 | 삭제 청구항 정책 검증 |
| P0 | 표·수학식·화학식 참조 검증 |
| P0 | 파일 SHA-256 검증 |
| P0 | SQLite3 무결성 검증 |
| P0 | DuckDB 정합성 검증 |
| P0 | COUNTRY_YEAR 분할 검증 |
| P0 | 중복 수집 방지 검증 |
| P0 | Checkpoint 복구 검증 |
| P0 | 핵심 보안 테스트 |
| P0 | 기본 Release Gate |
| P1 | Extended Golden Dataset |
| P1 | Property-based Testing |
| P1 | API Contract 변경 감지 |
| P1 | 자동 Regression Dataset 확장 |
| P1 | 문헌별 품질 점수 |
| P1 | 테스트 결과 관리 DB |
| P1 | 24시간 Soak Test |
| P1 | 성능 회귀 자동 비교 |
| P2 | 72시간 Extended Soak Test |
| P2 | 대규모 Benchmark |
| P2 | 데이터 품질 Dashboard |
| P2 | 고급 Fault Injection |
| P2 | 해외 국가별 Golden Dataset 확장 |

24시간 Soak Test는 구현 우선순위상 P1이지만, 정식 Production 배포 전에 수행해야 하는 Release Gate 항목으로 관리합니다.

---

# 10. Phase 2.9 답변 양식

Q241. 테스트 계층 구성: D
Q242. 테스트 프레임워크: D
Q243. 테스트 디렉터리 구조: D
Q244. 테스트 환경 격리: D
Q245. API 테스트 방식: D
Q246. Golden Dataset 구성: D
Q247. Golden Dataset 규모: D
Q248. 테스트 데이터 및 기대 결과 관리: D
Q249. 서지정보 검증: D
Q250. 날짜 및 특허번호 검증: D
Q251. 출원인·권리자·발명자 검증: D
Q252. IPC 및 CPC 검증: D
Q253. 명세서 Section 검증: D
Q254. 문단 및 인라인 XML 검증: D
Q255. 청구항 검증: D
Q256. 삭제 청구항 및 비연속 청구항 검증: D
Q257. 표·수학식·화학식 검증: D
Q258. 서열 목록 및 기타 부속 문서 검증: D
Q259. 도면 및 이미지 검증: D
Q260. 원본 파일 및 부속 파일 무결성: D
Q261. SQLite3 검증: D
Q262. DuckDB 검증: D
Q263. 데이터 중복 및 Idempotency 검증: D
Q264. 데이터 완전성 및 품질 평가: D
Q265. 오류 및 예외 상황 테스트: D
Q266. 강제 종료 및 장애 복구 테스트: D
Q267. 성능 및 장시간 안정성 테스트: D
Q268. 보안 테스트: D
Q269. 테스트 자동화 및 결과 관리: D
Q270. Production Release Gate: D

추가 요구사항:

모든 권장안에 동의한다면 **“Q241~Q270 모두 권장안 적용”**이라고 답변하시면 됩니다.

---

# 11. 다음 단계 예고

## Phase 2.10 — 배포 및 운영 상세 설계(Q271~Q300)

마지막 요구사항 정의 단계에서는 실제 설치, 실행, 장기 운영 및 유지보수 방법을 확정합니다.

| 설계 영역 | 주요 검토 사항 |
|---|---|
| Python 실행 환경 | 버전 및 가상환경 |
| 프로젝트 패키징 | pyproject.toml |
| 설치 방식 | Windows·Linux |
| CLI | 명령어 및 옵션 |
| 초기 설정 | Setup Wizard |
| 최초 실행 | Preflight Check |
| 스케줄링 | 정기·증분 수집 |
| 백그라운드 실행 | 서비스 및 프로세스 |
| 모니터링 | 진행률 및 상태 |
| 운영 알림 | 오류·인증·저장공간 |
| 백업 | SQLite3·DuckDB·설정 |
| 복구 | 백업 및 Checkpoint |
| 업데이트 | 프로그램 버전 관리 |
| DB Migration | Schema 변경 |
| 저장공간 관리 | SSD 50GB 환경 대응 |
| 로그 관리 | Rotation·Retention |
| 데이터 유지보수 | 재검증·재처리 |
| 운영 문서 | 설치·실행·장애 대응 |
| 개발 일정 | 1개월 구현 계획 |
| 최종 산출물 | PRD·설계서·개발 명세 |

이후 Phase 3에서는 Q1~Q300을 통합하여 실제 개발에 사용할 최종 문서 체계를 작성합니다.

| 예정 산출물 | 파일명 예시 |
|---|---|
| 통합 PRD | `PRD.md` |
| 시스템 아키텍처 | `ARCHITECTURE.md` |
| 데이터베이스 설계 | `DATABASE_SCHEMA.md` |
| API 연동 명세 | `API_SPECIFICATION.md` |
| 데이터 Mapping | `DATA_MAPPING.md` |
| XML 파싱 명세 | `XML_PARSER_SPEC.md` |
| 파일 관리 명세 | `FILE_STORAGE_SPEC.md` |
| 설정 명세 | `CONFIGURATION_SPEC.md` |
| 보안 명세 | `SECURITY_SPEC.md` |
| 테스트 계획 | `TEST_PLAN.md` |
| 배포 및 운영 명세 | `OPERATIONS.md` |
| 개발 일정 | `IMPLEMENTATION_PLAN.md` |
| 요구사항 추적표 | `REQUIREMENTS_TRACEABILITY.md` |
| AI 개발 에이전트 지침 | `AGENTS.md` |

---

# 12. 최종 PRD 완성 현황

| 구분 | 요구사항 수 | 상태 |
|---|---:|---|
| Q1~Q240 | 240개 | 확정 |
| Q241~Q270 | 30개 | 권장안 제시 완료 |
| Q271~Q300 | 30개 | 예정 |
| 합계 | 300개 | **확정률 80%** |

이번 단계에서 새롭게 제안한 Golden Dataset 규모, 테스트 라이브러리, 품질 평가 가중치, 코드 커버리지 목표, 성능 회귀 허용 범위 및 Release Gate는 아직 확정되지 않은 권장안입니다.

또한 실제 API 호출, 파일 다운로드, XML Parser 실행, DB 적재 및 성능 시험은 수행하지 않았습니다. 현재 SSD 여유 공간 50GB 외에 CPU·RAM의 구체적인 사양도 확인되지 않았으므로 성능 합격 기준은 초기 Benchmark 이후 보완해야 합니다. 최종 통합 PRD에서는 기존 확정 요구사항과 신규 검증 정책 사이의 충돌 여부까지 점검하도록 하겠습니다.



# ==========================================================================================

Q241~Q270의 권장안을 모두 **확정 요구사항(Confirmed)**으로 반영합니다.

이로써 **Phase 2.9 — 테스트 및 데이터 검증 상세 설계**를 마무리하고, 마지막 요구사항 정의 단계인 **Phase 2.10 — 배포 및 운영 상세 설계(Q271~Q300)**를 진행합니다.

# 1. PRD 진행 현황

| 단계 | 설계 영역 | 질문 범위 | 상태 |
|---|---|---|---|
| Phase 1 | 기본 요구사항 정의 | Q1~Q72 | 확정 |
| Phase 2.1 | 시스템 실행 및 수집 아키텍처 | Q73~Q90 | 확정 |
| Phase 2.2~2.3 | 데이터 수집·증분 업데이트·오류 복구 | Q91~Q120 | 확정 |
| Phase 2.4~2.5 | 데이터 정규화·XML 파싱·DB 설계 | Q121~Q150 | 확정 |
| Phase 2.6 | 파일 및 이미지 관리 | Q151~Q180 | 확정 |
| Phase 2.7 | 성능 및 병렬 처리 | Q181~Q210 | 확정 |
| Phase 2.8 | 설정 및 보안 | Q211~Q240 | 확정 |
| Phase 2.9 | 테스트 및 데이터 검증 | Q241~Q270 | **확정 완료** |
| Phase 2.10 | 배포 및 운영 | Q271~Q300 | **진행 중** |
| Phase 3 | 최종 통합 PRD 및 개발 명세 | Q1~Q300 | 예정 |

**현재 확정 요구사항: 270/300개 (90%)**

## 1.1 Phase 2.9 확정 요구사항

| ID | 항목 | 확정 정책 |
|---|---|---|
| Q241 | 테스트 계층 | 다계층 테스트 및 목적별 독립 실행 |
| Q242 | 테스트 프레임워크 | pytest 기반 통합 테스트 |
| Q243 | 테스트 디렉터리 | 계층·데이터 소스·Fixture별 분리 |
| Q244 | 테스트 환경 | DB·파일·인증정보·Queue·설정 격리 |
| Q245 | API 테스트 | Mock·Replay·Contract·Live |
| Q246 | Golden Dataset | 국가·문헌 유형·복잡도·예외별 구성 |
| Q247 | Dataset 규모 | 목적별 단계적 확대 |
| Q248 | 기대 결과 관리 | 원본·기대 결과·Hash·검증 이력 |
| Q249 | 서지정보 검증 | 원본·정규화·필수값·출처 |
| Q250 | 날짜·특허번호 | 형식·의미·충돌·원본 보존 |
| Q251 | 출원인·권리자·발명자 | 역할·순서·Mapping 검증 |
| Q252 | IPC·CPC | 코드·버전·역할·출처 검증 |
| Q253 | 명세서 Section | 계층·순서·원본 태그 검증 |
| Q254 | 문단 및 인라인 XML | 구조·참조·공백·Unicode 검증 |
| Q255 | 청구항 | 구조·계층·상태·참조 검증 |
| Q256 | 삭제 청구항 | 기존 Q60 정책 및 비연속 번호 검증 |
| Q257 | 표·수학식·화학식 | 구조·HTML·파일 참조 검증 |
| Q258 | 서열 목록 | 참조·파일·형식·Hash 검증 |
| Q259 | 도면 및 이미지 | 참조·순서·변환·품질 검증 |
| Q260 | 파일 무결성 | Manifest·Hash·저장 상태 |
| Q261 | SQLite3 | Schema·FK·FTS5·WAL·분할 검증 |
| Q262 | DuckDB | 증분·집계·분할·동기화 검증 |
| Q263 | Idempotency | 문헌·파일·Queue·이벤트 검증 |
| Q264 | 데이터 품질 | 다차원 품질 평가 및 상태 관리 |
| Q265 | 오류 테스트 | Fault Injection |
| Q266 | 장애 복구 | Pipeline 단계별 강제 종료 시험 |
| Q267 | 성능 테스트 | Benchmark·Stress·Soak·회귀 |
| Q268 | 보안 테스트 | Phase 2.8 보안 정책 검증 |
| Q269 | 테스트 자동화 | 자동 실행·Report·이력·회귀 비교 |
| Q270 | Release Gate | 기능·정합성·보안·복구·성능 통합 검증 |

---

# 2. Phase 2.10 — 배포 및 운영 상세 설계

## 2.1 설계 목표

본 단계에서는 특허 데이터 수집 시스템을 일회성 Python 프로그램이 아닌, 장기간 반복 실행하고 유지보수할 수 있는 독립적인 데이터 수집 플랫폼으로 운영하기 위한 요구사항을 정의합니다.

특히 기존에 확정된 다음 조건을 운영 설계에 반영합니다.

| 항목 | 적용 조건 |
|---|---|
| 초기 개발 기간 | 1개월 |
| 초기 지원 국가 | KR·US |
| 국내 데이터 소스 | KIPRIS Plus |
| 미국 데이터 소스 | USPTO ODP 및 확정된 원본 수집 경로 |
| 추가 해외 국가 | API 명세 확보 후 확장 |
| 저장장치 | SSD |
| 현재 여유 공간 | 50GB |
| SQLite3 분할 | COUNTRY_YEAR |
| DuckDB 분할 | COUNTRY_YEAR |
| 설정 관리 | YAML + Pydantic |
| 패키지 관리 | uv |
| 테스트 | pytest |
| USPTO API 호출 한도 | 사용자 제공 기준 주간 1,200,000회 |
| 보안 | Phase 2.8 확정 정책 |
| 배포 검증 | Phase 2.9 Release Gate |

## 2.2 운영 아키텍처

```text
                  User / OS Scheduler
                          │
                          ▼
                    Patent CLI
                          │
                          ▼
                  Runtime Supervisor
                          │
            ┌─────────────┼─────────────┐
            ▼             ▼             ▼
       Configuration   Preflight    Credential
         Manager        Checker       Manager
            │             │             │
            └─────────────┼─────────────┘
                          ▼
                    Job Manager
                          │
             ┌────────────┼────────────┐
             ▼            ▼            ▼
         KR Adapter    US Adapter   Future Adapters
             │            │            │
             └────────────┼────────────┘
                          ▼
                   Collection Pipeline
                          │
        ┌─────────┬───────┼────────┬─────────┐
        ▼         ▼       ▼        ▼         ▼
      Fetch     Parse  Normalize  Assets   Validate
        └─────────┴───────┼────────┴─────────┘
                          ▼
                     SQLite3
                          │
                     Sync Engine
                          │
                          ▼
                       DuckDB

    ┌───────────────────────────────────────────┐
    │ Monitoring / Logging / Backup / Recovery │
    │ Storage Management / Maintenance / Audit  │
    └───────────────────────────────────────────┘
```

---

# 3. Phase 2.10 요구사항 질의(Q271~Q300)

## A. 실행 환경 및 설치

### Q271. Python 지원 버전

| 선택 | 내용 |
|---|---|
| A | Python 3.10 |
| B | Python 3.11 |
| C | Python 3.12 |
| D | Python 3.12 기본 및 3.13 호환성 검증 |

**권장: D**

| 항목 | 정책 |
|---|---|
| Production 기본 | Python 3.12 |
| 추가 지원 후보 | Python 3.13 |
| Python 3.13 지원 조건 | 전체 필수 테스트 통과 |
| 버전 관리 | uv |
| 가상환경 | 프로젝트별 `.venv` |
| 시스템 Python 변경 | 금지 |
| Dependency | `uv.lock` 기반 고정 |

Python 버전은 SQLite3, DuckDB, XML 처리 및 이미지 처리 라이브러리의 호환성을 검증한 후 최종 지원 범위를 확정합니다.

### Q272. 운영체제 지원 범위

| 선택 | 내용 |
|---|---|
| A | Windows 전용 |
| B | Linux 전용 |
| C | Windows·Linux 동등 지원 |
| D | Windows 우선 개발 및 Linux 호환 아키텍처 |

**권장: D**

| 운영체제 | 지원 정책 |
|---|---|
| Windows 11 | 초기 Production 검증 대상 |
| Windows 10 | 호환성 검증 후 지원 여부 결정 |
| Linux | 호환성 확보 및 후속 운영 지원 |
| macOS | 초기 공식 지원 제외 |
| WSL2 | 선택적 개발 환경 |

경로, 파일 잠금, 프로세스 실행 및 Credential Store 기능은 운영체제별 Adapter로 분리합니다.

### Q273. 프로그램 설치 방식

| 선택 | 내용 |
|---|---|
| A | Python 파일 직접 실행 |
| B | requirements.txt 기반 설치 |
| C | uv 기반 설치 |
| D | uv 기반 재현 가능한 설치 및 자동 초기화 |

**권장: D**

초기 설치 흐름은 다음과 같습니다.

```text
프로젝트 확보
    ↓
Python 및 uv 환경 확인
    ↓
Dependency 설치
    ↓
설정 파일 생성
    ↓
Storage Root 초기화
    ↓
관리 DB 초기화
    ↓
API 인증정보 등록
    ↓
Preflight Check
    ↓
Smoke Test
    ↓
사용 가능 상태
```

설치 과정에서 기존 DB나 저장 파일을 자동 삭제하지 않습니다.

### Q274. 프로젝트 패키징 방식

| 선택 | 내용 |
|---|---|
| A | 단일 Python Script |
| B | 여러 Script 및 requirements.txt |
| C | Python Package |
| D | pyproject.toml 기반 모듈형 Python Package |

**권장: D**

```text
patent-collector/
├── pyproject.toml
├── uv.lock
├── README.md
├── AGENTS.md
├── .python-version
├── .gitignore
├── src/
│   └── patent_collector/
│       ├── cli/
│       ├── core/
│       ├── adapters/
│       ├── collectors/
│       ├── parsers/
│       ├── normalizers/
│       ├── storage/
│       ├── database/
│       ├── synchronization/
│       ├── validation/
│       ├── security/
│       ├── monitoring/
│       └── maintenance/
├── configs/
├── migrations/
├── scripts/
├── tests/
└── docs/
```

실제 특허 데이터와 API 인증정보는 소스코드 저장소에 포함하지 않습니다.

### Q275. 배포 형태

| 선택 | 내용 |
|---|---|
| A | 소스코드 배포 |
| B | Python Wheel 배포 |
| C | 실행파일 배포 |
| D | 초기 소스코드·Wheel 지원 및 추후 실행파일·Container 확장 |

**권장: D**

| 배포 형태 | 우선순위 |
|---|---|
| Source + uv | P0 |
| Python Wheel | P1 |
| Windows 실행파일 | P2 |
| Docker Container | P2 |
| 중앙 서버 배포 | P2 |

초기 1개월 범위에서는 실행파일 패키징이나 Docker 환경 구성보다 데이터 수집 및 복구 안정성을 우선합니다.

---

## B. CLI 및 초기 실행

### Q276. 사용자 인터페이스

| 선택 | 내용 |
|---|---|
| A | Python Script 직접 실행 |
| B | CLI |
| C | GUI |
| D | CLI 우선 및 GUI·Web UI 확장 가능 구조 |

**권장: D**

| 라이브러리 후보 | 용도 |
|---|---|
| Typer | CLI 명령어 및 옵션 |
| Rich | 진행률 및 결과 표시 |
| Pydantic | 입력값 검증 |
| YAML | 실행 설정 |

CLI는 내부 서비스 계층을 호출하며, 데이터 수집 로직을 CLI에 직접 구현하지 않습니다.

### Q277. CLI 명령어 체계

| 선택 | 내용 |
|---|---|
| A | 단일 실행 명령어 |
| B | 수집·조회 명령어 분리 |
| C | 기능별 Subcommand |
| D | 수집·관리·검증·운영 전체 Subcommand 체계 |

**권장: D**

| 명령어 | 기능 |
|---|---|
| `patent init` | 시스템 초기화 |
| `patent doctor` | 실행 환경 검사 |
| `patent config` | 설정 조회 및 검증 |
| `patent credentials` | 인증정보 관리 |
| `patent collect` | 특허 수집 |
| `patent update` | 증분 업데이트 |
| `patent resume` | 중단 작업 재개 |
| `patent retry` | 실패 작업 재처리 |
| `patent status` | 운영 상태 조회 |
| `patent jobs` | 작업 이력 관리 |
| `patent search` | 로컬 DB 검색 |
| `patent sync` | DuckDB 동기화 |
| `patent validate` | 데이터 검증 |
| `patent backup` | 백업 |
| `patent restore` | 복구 |
| `patent storage` | 저장공간 관리 |
| `patent maintenance` | 유지보수 |
| `patent migrate` | DB Schema Migration |
| `patent version` | 버전 확인 |

명령어 이름은 초기 설계안이며, 최종 CLI 명세에서 옵션과 반환 코드까지 정의합니다.

### Q278. 초기 설정 방식

| 선택 | 내용 |
|---|---|
| A | YAML 직접 작성 |
| B | 기본 설정 파일 제공 |
| C | 대화형 Setup Wizard |
| D | Setup Wizard 및 비대화형 초기화 동시 지원 |

**권장: D**

초기 설정 항목은 다음과 같습니다.

| 설정 항목 | 초기값 |
|---|---|
| 실행 환경 | Production |
| 지원 국가 | KR·US |
| Storage Root | 사용자 지정 |
| SQLite3 분할 | COUNTRY_YEAR |
| DuckDB 분할 | COUNTRY_YEAR |
| API 인증정보 | 보안 저장소 등록 |
| 이미지 정책 | Q68 확정값 |
| PDF 정책 | Q59 확정값 |
| 로그 정책 | 기본 운영 정책 |
| 병렬 처리 | 기존 확정 설정 |
| 저장공간 보호 | 활성화 |
| 자동 검증 | 활성화 |

대화형 실행과 자동화 환경을 모두 지원합니다.

```bash
patent init

patent init --profile production --non-interactive
```

### Q279. Preflight Check

| 선택 | 내용 |
|---|---|
| A | Python 실행 여부 |
| B | 설정 및 인증정보 검사 |
| C | DB·파일·네트워크 검사 |
| D | 전체 실행 조건 검사 및 위험도별 실행 제한 |

**권장: D**

| 검사 대상 | 검사 내용 |
|---|---|
| Python | 지원 버전 |
| Dependency | 설치 및 버전 일치 |
| Configuration | Schema 및 설정 유효성 |
| Credentials | 인증정보 존재 여부 |
| Storage | 접근 권한 및 여유 공간 |
| SQLite3 | 파일 접근 및 Schema |
| DuckDB | 파일 접근 및 Schema |
| Network | 연결 및 TLS |
| API | 인증 및 사용 가능 여부 |
| Runtime | 중복 실행 여부 |
| Migration | 필요 여부 |
| Recovery | 미완료 작업 존재 여부 |

검사 결과는 `PASS`, `WARNING`, `FAIL`, `SKIPPED`로 구분합니다.

기본 Preflight Check는 로컬 검사를 수행하고, 실제 API 호출은 명시적으로 활성화하거나 수집 시작 시 필요한 범위에서 수행합니다.

### Q280. CLI 실행 결과 및 반환 코드

| 선택 | 내용 |
|---|---|
| A | 콘솔 출력만 제공 |
| B | 성공·실패 반환 코드 |
| C | 반환 코드 및 JSON 출력 |
| D | 표준 반환 코드·구조화 출력·로그·Job ID |

**권장: D**

| Exit Code | 의미 |
|---:|---|
| 0 | 정상 완료 |
| 1 | 일반 실행 오류 |
| 2 | 잘못된 입력 또는 설정 |
| 3 | 인증 오류 |
| 4 | API 호출 제한 |
| 5 | 네트워크 오류 |
| 6 | 데이터 파싱 오류 |
| 7 | DB 오류 |
| 8 | 저장공간 부족 |
| 9 | 보안 정책 위반 |
| 10 | 일부 작업 실패 |
| 11 | Migration 필요 |
| 12 | 복구 필요 |
| 13 | 중복 실행 제한 |
| 130 | 사용자 중단 |

```bash
patent status --format json
patent jobs list --format table
patent validate --format json
```

개별 문헌 실패와 전체 Job 실패를 구분하여 반환 코드를 결정합니다.

---

## C. 작업 실행 및 스케줄링

### Q281. 운영 실행 모드

| 선택 | 내용 |
|---|---|
| A | 수동 실행 |
| B | 정기 실행 |
| C | 수동·정기 실행 |
| D | 수동·정기·증분·복구·유지보수 실행 |

**권장: D**

| 실행 모드 | 설명 |
|---|---|
| `FULL` | 지정 범위 전체 수집 |
| `INCREMENTAL` | 증분 수집 |
| `RESUME` | 중단된 Job 재개 |
| `RETRY` | 실패 작업 재처리 |
| `REPROCESS` | 기존 원본 재파싱 |
| `VALIDATE` | 기존 데이터 재검증 |
| `SYNC` | 분석 DB 동기화 |
| `MAINTENANCE` | 저장소 및 DB 유지보수 |
| `DRY_RUN` | 실제 변경 없는 실행 계획 확인 |

### Q282. 스케줄링 방식

| 선택 | 내용 |
|---|---|
| A | 수동 실행만 지원 |
| B | 프로그램 내부 Scheduler |
| C | OS Scheduler |
| D | OS Scheduler 우선 및 내부 Scheduler 확장 |

**권장: D**

| 환경 | 초기 방식 |
|---|---|
| Windows | Task Scheduler |
| Linux | systemd timer 또는 cron |
| 장시간 작업 | 독립 Worker Process |
| 내부 Scheduler | 후속 확장 |
| 중앙 Scheduler | 초기 범위 제외 |

OS Scheduler가 CLI를 실행하는 구조를 사용하여 별도의 상시 실행 서버 없이도 정기 수집을 수행할 수 있도록 합니다.

### Q283. 증분 수집 실행 주기

| 선택 | 내용 |
|---|---|
| A | 매시간 |
| B | 매일 |
| C | 매주 |
| D | 국가·데이터 소스별 독립 설정 |

**권장: D**

| 작업 | 초기 권장 주기 |
|---|---|
| KR 증분 수집 | 매일 |
| US 증분 수집 | 매일 |
| 실패 작업 재시도 | 6시간 간격 |
| DuckDB 동기화 | 기존 확정 적재 정책에 따름 |
| 데이터 무결성 검사 | 매일 경량 검사 |
| 전체 DB 검사 | 매주 |
| 관리 DB 백업 | 매일 |
| 저장공간 검사 | 실행 중 주기적 검사 |
| 유지보수 | 매주 |

실제 API 공개 일정 및 응답 특성을 확인한 후 국가별 주기를 조정할 수 있습니다.

### Q284. 중복 실행 및 프로세스 잠금

| 선택 | 내용 |
|---|---|
| A | 중복 실행 허용 |
| B | 프로그램 전체 단일 실행 |
| C | 국가별 실행 잠금 |
| D | 작업·국가·Partition·쓰기 자원별 잠금 |

**권장: D**

| 잠금 범위 | 정책 |
|---|---|
| Job | 동일 Job 중복 실행 방지 |
| SQLite3 Partition | 쓰기 작업 조정 |
| DuckDB Partition | 동기화 Writer 충돌 방지 |
| Migration | 독점 잠금 |
| Backup | 일관된 Snapshot 확보 |
| Restore | 대상 저장소 독점 잠금 |
| Maintenance | 대상 자원별 잠금 |
| API Quota | 프로세스 간 호출량 공유 |

단순 Lock File의 존재 여부만으로 실행 상태를 판단하지 않고 PID, 실행 식별자, Heartbeat 등을 함께 확인합니다.

### Q285. 백그라운드 실행 및 프로세스 관리

| 선택 | 내용 |
|---|---|
| A | 콘솔 Foreground 실행 |
| B | Background 실행 |
| C | Worker Process 관리 |
| D | Foreground·Background·Supervisor 통합 관리 |

**권장: D**

```text
Runtime Supervisor
    ├── Job Controller
    ├── Collection Workers
    ├── Parser Workers
    ├── Database Writer
    ├── Synchronization Worker
    ├── Heartbeat Monitor
    └── Shutdown Controller
```

| 기능 | 정책 |
|---|---|
| Foreground | 진행률 표시 |
| Background | 독립 로그 및 상태 저장 |
| Heartbeat | Worker 생존 상태 확인 |
| Worker 장애 | 기존 복구 정책 적용 |
| 정상 종료 | 진행 중 작업의 안전한 종료 |
| 강제 종료 | Checkpoint 기반 복구 |
| 프로세스 재시작 | 중복 적재 방지 |

---

## D. 운영 모니터링 및 알림

### Q286. 운영 상태 모니터링

| 선택 | 내용 |
|---|---|
| A | 로그 확인 |
| B | 진행률 표시 |
| C | Job별 상태 및 처리량 |
| D | Job·Worker·API·DB·Storage 통합 모니터링 |

**권장: D**

| 모니터링 영역 | 주요 지표 |
|---|---|
| Job | 실행 상태·진행률 |
| Worker | 활성 수·Heartbeat |
| API | 요청 수·성공률·응답시간 |
| Queue | 대기·실패·재시도 |
| Parser | 처리량·오류율 |
| SQLite3 | 적재 건수·쓰기 지연 |
| DuckDB | Sync Watermark·동기화 지연 |
| CPU | 사용률 |
| RAM | 사용량 |
| SSD | 여유 공간·증가량 |
| Assets | 다운로드·검증·저장 상태 |
| Data Quality | 검증 결과·오류 건수 |

### Q287. 운영 상태 표시 방식

| 선택 | 내용 |
|---|---|
| A | 일반 콘솔 출력 |
| B | Progress Bar |
| C | 실시간 Terminal Dashboard |
| D | Terminal Dashboard·JSON·운영 Report |

**권장: D**

다음은 실제 측정 결과가 아닌 CLI 표시 형식 예시입니다.

```text
PATENT COLLECTOR - PRODUCTION
────────────────────────────────────────────────
Job ID          : KR-EXAMPLE-001
Country         : KR
Mode            : INCREMENTAL
Status          : RUNNING

Discovered      : 10,000
Processed       :  6,420
Completed       :  6,300
Failed          :     20
Pending         :  3,580
In Progress     :    100

Progress        : 64.2%
Throughput      : 12.4 docs/sec

API Requests    : 25,400
SQLite Status   : HEALTHY
DuckDB Status   : SYNCING
Storage Free    : 42.6 GB
────────────────────────────────────────────────
```

처리량과 예상 완료 시간은 실제 측정값으로 계산하며, 초기 데이터가 부족한 경우 표시하지 않습니다.

### Q288. API 사용량 및 Rate Limit 운영

| 선택 | 내용 |
|---|---|
| A | API 오류 발생 시 중지 |
| B | 요청 수 제한 |
| C | API별 Quota 관리 |
| D | Provider·API Group·기간별 Quota 통합 관리 |

**권장: D**

사용자가 Q71에서 제공한 USPTO ODP 기준을 반영합니다.

| 항목 | 초기 정책 |
|---|---|
| 대상 | Patent File Wrapper Documents API 그룹 |
| 주간 한도 | 1,200,000회 |
| 사용량 기록 | 영속 저장 |
| 재시도 요청 | 호출량 포함 |
| Live Test | 호출량 포함 |
| 다중 Worker | 공유 Quota |
| 다중 API Key | Provider 정책에 따라 집계 |
| 한도 초기화 | 공식 초기화 기준 확인 후 설정 |

| 사용률 | 운영 상태 | 권장 동작 |
|---:|---|---|
| 0~80% 미만 | NORMAL | 정상 실행 |
| 80~90% 미만 | WARNING | 경고 |
| 90~95% 미만 | THROTTLED | 선택적 작업 제한 |
| 95~100% 미만 | RESERVED | 필수 작업 우선 |
| 100% 이상 | EXHAUSTED | 대상 API 그룹 호출 중지 |

주간 한도를 모든 USPTO ODP API에 일괄 적용하지 않고 해당 API 그룹의 정책으로 관리합니다. 정확한 초기화 시각 및 별도 API별 한도는 공식 명세 확인이 필요합니다.

### Q289. 운영 알림 방식

| 선택 | 내용 |
|---|---|
| A | 로그만 기록 |
| B | 콘솔 경고 |
| C | 이메일 알림 |
| D | 이벤트 기반 알림 및 채널별 Adapter |

**권장: D**

| 알림 채널 | 우선순위 |
|---|---|
| Console | P0 |
| Log | P0 |
| Local Notification Record | P0 |
| 운영 Report | P1 |
| Windows Notification | P1 |
| Email | P2 |
| Webhook | P2 |
| Teams·Slack | P2 |

외부 알림 채널은 기본 비활성화하며 별도의 인증정보와 설정이 필요합니다.

### Q290. 운영 장애 심각도 및 대응 정책

| 선택 | 내용 |
|---|---|
| A | 모든 오류 동일 처리 |
| B | Warning·Error 구분 |
| C | 심각도별 대응 |
| D | 심각도·영향 범위·자동 복구·승인 정책 |

**권장: D**

| 심각도 | 사례 | 기본 대응 |
|---|---|---|
| INFO | 정상 작업 완료 | 기록 |
| WARNING | 일시적 오류·선택 필드 누락 | 계속 실행 |
| ERROR | 개별 문헌 처리 실패 | 재시도 또는 격리 |
| HIGH | 인증 오류·반복 API 실패 | 영향 범위 중지 |
| CRITICAL | DB 손상·저장공간 임계치 도달 | 영향 작업 안전 중지 |
| SECURITY | 인증정보 노출·보안 위반 | 격리 및 승인 기반 복구 |

보안 위반 대응은 기존 Q240 정책을 우선 적용합니다.

---

## E. 백업·복구·버전 관리

### Q291. 백업 대상

| 선택 | 내용 |
|---|---|
| A | SQLite3만 백업 |
| B | SQLite3·DuckDB 백업 |
| C | DB·설정·원본 파일 백업 |
| D | 데이터 중요도 및 재생성 가능성 기반 계층형 백업 |

**권장: D**

| 백업 대상 | 중요도 | 정책 |
|---|---|---|
| 관리 SQLite3 | Critical | 필수 백업 |
| 특허 SQLite3 | Critical | 필수 백업 |
| DuckDB | Medium | 선택 백업 또는 재생성 |
| 설정 파일 | High | 필수 백업 |
| Migration 이력 | High | 필수 백업 |
| Job Checkpoint | High | 필수 백업 |
| Asset Manifest | High | 필수 백업 |
| 원본 XML·JSON | High | 보존 및 백업 정책 적용 |
| 이미지 및 부속 파일 | High | 저장공간 및 복구 가능성 고려 |
| 임시 PDF | Low | 백업 제외 |
| Cache | Low | 백업 제외 |
| API Key | Critical | 일반 백업 제외 |

DuckDB는 SQLite3 및 동기화에 필요한 원본 데이터로 재생성 가능한 범위에서 선택적으로 백업합니다.

### Q292. 백업 생성 방식

| 선택 | 내용 |
|---|---|
| A | DB 파일 직접 복사 |
| B | 프로그램 종료 후 복사 |
| C | DB Snapshot 기반 백업 |
| D | DB별 안전한 Snapshot·Manifest·Hash 검증 |

**권장: D**

| 대상 | 방식 |
|---|---|
| SQLite3 | SQLite Online Backup API |
| DuckDB | 쓰기 중지 또는 일관된 Export/Snapshot |
| 설정 | 설정 Snapshot |
| 파일 | Manifest 기반 증분 백업 |
| 백업 검증 | SHA-256 |
| 복구 검증 | 독립 임시 환경에서 수행 |

SQLite3 WAL 모드에서 실행 중인 DB 파일만 단순 복사하는 방식은 기본 백업 방식으로 사용하지 않습니다.

### Q293. 백업 주기 및 보존 기간

| 선택 | 내용 |
|---|---|
| A | 수동 백업 |
| B | 매일 전체 백업 |
| C | 일간·주간 백업 |
| D | 저장공간 기반 계층형 백업 및 보존 정책 |

**권장: D**

| 백업 종류 | 초기 주기 | 초기 보존 |
|---|---|---|
| 관리 DB | 매일 | 최근 7개 |
| 변경된 SQLite3 Partition | 매일 | 최근 3개 |
| 주간 Snapshot | 매주 | 최근 4개 |
| 월간 Snapshot | 매월 | 외부 저장소 확보 시 |
| Migration 전 백업 | 변경 직전 | 검증 완료까지 보호 |
| 수동 보호 백업 | 사용자 요청 | 명시적 삭제까지 |

현재 SSD 여유 공간이 50GB이므로 모든 백업 보존 개수를 무조건 충족하는 것보다 저장공간 안전 정책을 우선합니다.

동일 SSD의 백업은 SSD 자체의 고장에 대비한 재해 복구 수단이 될 수 없으므로 외부 저장장치 또는 별도 저장소 사용을 지원하도록 설계합니다.

### Q294. 복구 방식

| 선택 | 내용 |
|---|---|
| A | 전체 시스템 복구 |
| B | DB 단위 복구 |
| C | Partition 단위 복구 |
| D | Job·문헌·Partition·DB·전체 시스템 선택 복구 |

**권장: D**

```text
복구 대상 선택
    ↓
백업 Manifest 및 Hash 검증
    ↓
대상 DB Schema 호환성 확인
    ↓
현재 데이터 보호 Snapshot
    ↓
격리된 위치에 복구
    ↓
무결성 검사
    ↓
사용자 승인 또는 승인된 자동 정책
    ↓
복구 데이터 적용
    ↓
DuckDB 재동기화
    ↓
최종 검증
```

| 복구 범위 | 주요 방법 |
|---|---|
| Job | Checkpoint |
| 개별 문헌 | 원본 재처리 |
| 파일 | 백업 또는 재다운로드 |
| SQLite3 Partition | Snapshot |
| DuckDB Partition | 재생성 또는 Snapshot |
| 관리 DB | 백업 복구 및 상태 재조정 |
| 전체 시스템 | Manifest 기반 복구 |

기존 데이터에 영향을 주는 복구 작업은 기본적으로 Dry Run 및 명시적 확인을 지원합니다.

### Q295. 프로그램 업데이트 및 버전 관리

| 선택 | 내용 |
|---|---|
| A | 소스코드 덮어쓰기 |
| B | Git Tag |
| C | Semantic Versioning |
| D | 독립 버전 관리 및 검증된 업데이트·Rollback |

**권장: D**

| 버전 대상 | 관리 방식 |
|---|---|
| Application | Semantic Versioning |
| DB Schema | 독립 Schema Version |
| Configuration | 독립 Schema Version |
| Parser | 독립 Parser Version |
| Normalizer | 독립 Mapping Version |
| API Adapter | Provider별 Version |
| Asset Conversion | 독립 변환 정책 Version |
| Golden Dataset | Dataset Version |

예시:

```text
Application Version     : 0.1.0
Database Schema Version : 1
Config Schema Version   : 1
KR Adapter Version      : 1.0.0
US Adapter Version      : 1.0.0
US XML Parser Version   : 1.0.0
Mapping Version         : 1.0.0
```

자동 업데이트는 기본 비활성화합니다. 새 버전 적용 전에 호환성, Migration 필요 여부 및 Release Gate 결과를 확인합니다.

### Q296. DB Migration 운영

| 선택 | 내용 |
|---|---|
| A | DB 재생성 |
| B | 수동 SQL 변경 |
| C | Versioned Migration |
| D | Versioned Migration·사전 검증·백업·재개·Rollback |

**권장: D**

```text
Migration 필요 여부 확인
    ↓
대상 Partition 및 변경 범위 분석
    ↓
필요 저장공간 확인
    ↓
Pre-Migration Backup
    ↓
Migration Lock
    ↓
Schema Migration
    ↓
Data Migration
    ↓
Integrity Validation
    ↓
Schema Version 갱신
    ↓
Migration 완료 기록
```

| 정책 | 내용 |
|---|---|
| 자동 Migration | Production 기본 비활성화 |
| Migration Dry Run | 지원 |
| COUNTRY_YEAR | Partition별 적용 상태 관리 |
| 실패 시 | 영향 범위 중지 |
| 재개 | 완료된 단계 및 Partition 식별 |
| Rollback | Transaction 또는 백업 복구 |
| 검증 | Schema·데이터·FK·Index |

여러 Partition의 Migration을 단일 DB Transaction으로 처리할 수 있다고 가정하지 않고 개별 적용 상태를 관리합니다.

---

## F. 저장공간·유지보수·운영 문서

### Q297. SSD 저장공간 관리

| 선택 | 내용 |
|---|---|
| A | 여유 공간 소진 시 중지 |
| B | 고정 여유 공간 확보 |
| C | 저장 유형별 용량 제한 |
| D | 동적 용량 관리·임계치·안전 중지·정리 정책 |

**권장: D**

현재 SSD 여유 공간 50GB를 고려한 초기 운영 예산입니다.

| 저장 영역 | 초기 권장 예산 |
|---|---:|
| SQLite3 특허 데이터 | 10GB |
| DuckDB 분석 데이터 | 5GB |
| 원본 XML·JSON | 5GB |
| 이미지 및 부속 파일 | 8GB |
| 백업 | 4GB |
| 임시 파일·Cache | 2GB |
| 로그 및 관리 데이터 | 1GB |
| 프로그램 및 테스트 환경 | 3GB |
| 안전 여유 공간 | 12GB |
| 합계 | **50GB** |

이 값은 실제 파일 크기를 측정하기 전의 가변 예산이며, 영역별 강제 고정 할당량이 아닙니다.

#### 저장공간 임계치

| 실제 여유 공간 | 상태 | 대응 |
|---:|---|---|
| 15GB 이상 | NORMAL | 정상 실행 |
| 10~15GB 미만 | WARNING | 저장공간 경고 |
| 5~10GB 미만 | RESTRICTED | 선택적 파일 수집 제한 |
| 3~5GB 미만 | CRITICAL | 신규 대용량 작업 중지 |
| 3GB 미만 | EMERGENCY | 쓰기 작업 안전 중지 |

DB Transaction, WAL, Migration 및 파일 변환에 필요한 추가 공간을 고려하여 실제 작업 가능 여부를 사전에 계산합니다.

#### 자동 정리 우선순위

| 순서 | 대상 | 자동 삭제 조건 |
|---:|---|---|
| 1 | 만료된 임시 파일 | 활성 작업 미참조 |
| 2 | 재생성 가능한 Cache | 정책 충족 |
| 3 | 만료된 일반 로그 | 보존 기간 초과 |
| 4 | 만료된 테스트 결과물 | 보호 대상 제외 |
| 5 | 만료된 백업 | 최소 복구본 유지 |
| 6 | 임시 PDF | Q59 정책 충족 |
| 7 | 원본 특허 데이터 | 자동 삭제 금지 |
| 8 | 최종 이미지·부속 파일 | 임의 자동 삭제 금지 |

### Q298. 로그 Rotation 및 데이터 보존

| 선택 | 내용 |
|---|---|
| A | 로그 무기한 보존 |
| B | 날짜별 로그 |
| C | 크기 및 기간 기반 Rotation |
| D | 로그 유형별 Rotation·압축·보존·감사 정책 |

**권장: D**

| 로그 종류 | 초기 보존 기간 | Rotation 기준 |
|---|---:|---|
| Application | 30일 | 50MB |
| API Request | 30일 | 50MB |
| Error | 90일 | 50MB |
| Job Summary | 180일 | 일별 |
| Performance | 30일 | 일별 |
| Validation | 90일 | 일별 |
| Audit | 365일 | 일별 |
| Security | 365일 | 일별 |
| Debug | 7일 | 20MB |

모든 로그의 인증정보 마스킹은 기존 Q224 정책을 적용합니다.

감사 및 보안 로그는 일반 Cache와 동일한 자동 정리 대상으로 취급하지 않습니다. 저장공간이 부족할 경우 별도 보관 위치로 이전하거나 운영자 승인을 요구합니다.

### Q299. 정기 유지보수 및 운영 문서

| 선택 | 내용 |
|---|---|
| A | 수동 유지보수 |
| B | DB 최적화 |
| C | 정기 유지보수 및 운영 매뉴얼 |
| D | 자동 유지보수·검증·재처리·운영 Runbook |

**권장: D**

| 유지보수 작업 | 권장 주기 |
|---|---|
| 임시 파일 정리 | 매일 |
| 만료 Cache 정리 | 매일 |
| 실패 Job 점검 | 매일 |
| SQLite3 경량 검사 | 매일 |
| DuckDB 동기화 점검 | 매일 |
| 파일 참조 검사 | 매주 |
| 전체 DB 무결성 검사 | 매주 |
| Backup 검증 | 매주 |
| FTS5 최적화 필요성 검사 | 매주 |
| SQLite3 WAL Checkpoint 점검 | 매주 |
| DB VACUUM 필요성 검사 | 매월 |
| Dependency 취약점 검사 | 매주 |
| API Contract 변경 검사 | 설정된 주기 |
| Golden Dataset 회귀 검증 | 프로그램 변경 시 |
| 데이터 재파싱 | Parser 변경 시 선택 실행 |

`VACUUM`이나 대규모 DB 재구축은 추가 저장공간이 필요하므로 일정에 따라 무조건 실행하지 않습니다.

#### 운영 문서 구성

| 문서 | 내용 |
|---|---|
| Installation Guide | 설치 및 초기 설정 |
| User Guide | CLI 사용법 |
| Operations Guide | 정기 운영 |
| Troubleshooting Guide | 오류 대응 |
| Backup & Recovery Guide | 백업 및 복구 |
| API Credential Guide | 인증정보 관리 |
| Migration Guide | 버전 및 Schema 변경 |
| Storage Management Guide | 저장공간 관리 |
| Developer Guide | 코드 구조 및 확장 |
| Release Checklist | 배포 전 확인 사항 |

### Q300. 최종 PRD 및 개발 산출물 체계

| 선택 | 내용 |
|---|---|
| A | 단일 PRD |
| B | PRD 및 Architecture |
| C | 기능별 상세 설계서 |
| D | 통합 PRD·개발 명세·Schema·테스트·AI 개발 지침 패키지 |

**권장: D**

최종 산출물은 사람이 검토하기 쉽고 AI 코딩 에이전트가 개발에 직접 활용할 수 있도록 Markdown 중심의 문서 패키지로 구성합니다.

---

# 4. 최종 PRD 문서 패키지 설계

## 4.1 디렉터리 구조

```text
patent-collector/
├── README.md
├── AGENTS.md
├── CHANGELOG.md
├── docs/
│   ├── 00_INDEX.md
│   ├── 01_PRD.md
│   ├── 02_ARCHITECTURE.md
│   ├── 03_API_SPECIFICATION.md
│   ├── 04_DATA_MAPPING.md
│   ├── 05_XML_PARSER_SPEC.md
│   ├── 06_DATABASE_SCHEMA.md
│   ├── 07_FILE_STORAGE_SPEC.md
│   ├── 08_COLLECTION_PIPELINE.md
│   ├── 09_INCREMENTAL_UPDATE_SPEC.md
│   ├── 10_CONCURRENCY_SPEC.md
│   ├── 11_CONFIGURATION_SPEC.md
│   ├── 12_SECURITY_SPEC.md
│   ├── 13_ERROR_RECOVERY_SPEC.md
│   ├── 14_TEST_PLAN.md
│   ├── 15_DATA_VALIDATION_SPEC.md
│   ├── 16_CLI_SPECIFICATION.md
│   ├── 17_OPERATIONS.md
│   ├── 18_BACKUP_RECOVERY.md
│   ├── 19_IMPLEMENTATION_PLAN.md
│   ├── 20_REQUIREMENTS_TRACEABILITY.md
│   ├── 21_ACCEPTANCE_CRITERIA.md
│   ├── 22_DECISION_LOG.md
│   ├── 23_OPEN_ISSUES.md
│   ├── api/
│   │   ├── KIPRIS_PLUS.md
│   │   ├── USPTO_ODP.md
│   │   └── COUNTRY_ADAPTER_TEMPLATE.md
│   ├── schema/
│   │   ├── management_sqlite.sql
│   │   ├── patent_sqlite.sql
│   │   ├── analytics_duckdb.sql
│   │   └── indexes.sql
│   └── examples/
│       ├── KR_CPC_MAPPING.md
│       ├── US_XML_MAPPING.md
│       └── GOLDEN_DATASET_SPEC.md
└── configs/
    ├── default.yaml
    ├── development.yaml
    ├── test.yaml
    ├── benchmark.yaml
    ├── production.yaml
    └── countries/
        ├── KR.yaml
        └── US.yaml
```

## 4.2 문서별 역할

| 문서 | 주요 역할 |
|---|---|
| `01_PRD.md` | 제품 목표·범위·기능·비기능 요구사항 |
| `02_ARCHITECTURE.md` | 시스템 구성 및 모듈 간 관계 |
| `03_API_SPECIFICATION.md` | API Endpoint·입력·출력·오류 |
| `04_DATA_MAPPING.md` | 원본 필드와 정규화 필드 Mapping |
| `05_XML_PARSER_SPEC.md` | XML 구조·태그·표·수식·청구항 처리 |
| `06_DATABASE_SCHEMA.md` | SQLite3·DuckDB·Partition 설계 |
| `07_FILE_STORAGE_SPEC.md` | 원본·이미지·부속 파일 저장 |
| `08_COLLECTION_PIPELINE.md` | 수집 및 적재 처리 흐름 |
| `09_INCREMENTAL_UPDATE_SPEC.md` | 증분 수집 및 변경 감지 |
| `10_CONCURRENCY_SPEC.md` | 병렬 처리·Queue·Rate Limit |
| `11_CONFIGURATION_SPEC.md` | YAML·환경별 설정·검증 |
| `12_SECURITY_SPEC.md` | 인증·네트워크·파일·DB 보안 |
| `13_ERROR_RECOVERY_SPEC.md` | 오류 분류·재시도·복구 |
| `14_TEST_PLAN.md` | 테스트 계층 및 실행 계획 |
| `15_DATA_VALIDATION_SPEC.md` | 데이터 정확성 및 품질 평가 |
| `16_CLI_SPECIFICATION.md` | 명령어·옵션·반환 코드 |
| `17_OPERATIONS.md` | 설치·실행·모니터링·유지보수 |
| `18_BACKUP_RECOVERY.md` | 백업·복구·재해 대응 |
| `19_IMPLEMENTATION_PLAN.md` | 1개월 개발 일정 및 작업 분해 |
| `20_REQUIREMENTS_TRACEABILITY.md` | Q1~Q300 요구사항 추적 |
| `21_ACCEPTANCE_CRITERIA.md` | 개발 완료 및 배포 합격 기준 |
| `22_DECISION_LOG.md` | 확정 설계 결정 및 근거 |
| `23_OPEN_ISSUES.md` | 미확인 명세 및 검증 필요 사항 |
| `AGENTS.md` | AI 코딩 에이전트 개발 지침 |

---

# 5. 운영 관리 DB 추가 설계

기존 관리 SQLite3 설계와 중복되는 테이블은 최종 통합 단계에서 병합하고, 다음 운영 엔터티를 반영합니다.

| 테이블 | 역할 |
|---|---|
| `runtime_instance` | 프로그램 실행 인스턴스 |
| `worker_heartbeat` | Worker 생존 상태 |
| `runtime_lock` | 실행 및 자원 잠금 |
| `scheduler_registry` | 정기 실행 작업 정의 |
| `scheduler_execution` | 스케줄 실행 이력 |
| `preflight_check_run` | 실행 전 검사 이력 |
| `preflight_check_result` | 개별 검사 결과 |
| `operation_event` | 운영 이벤트 |
| `notification_event` | 알림 이벤트 |
| `notification_delivery` | 알림 전달 이력 |
| `storage_usage_snapshot` | 저장공간 측정 이력 |
| `storage_cleanup_run` | 정리 작업 이력 |
| `backup_registry` | 백업 등록 정보 |
| `backup_manifest` | 백업 파일 목록 및 Hash |
| `backup_validation` | 백업 검증 결과 |
| `restore_run` | 복구 작업 이력 |
| `migration_history` | DB Migration 이력 |
| `partition_migration_status` | Partition별 Migration 상태 |
| `maintenance_run` | 유지보수 실행 이력 |
| `application_version_history` | 프로그램 버전 이력 |

## 5.1 `backup_registry` 주요 필드

| 필드명 | 자료형 | 설명 |
|---|---|---|
| `backup_id` | TEXT | 백업 식별자 |
| `backup_type` | TEXT | FULL·INCREMENTAL·SNAPSHOT |
| `target_type` | TEXT | DB·PARTITION·CONFIG·FILES |
| `country_code` | TEXT | 국가 코드 |
| `partition_year` | INTEGER | 분할 연도 |
| `source_path` | TEXT | 원본 경로 |
| `backup_path` | TEXT | 백업 경로 |
| `schema_version` | INTEGER | Schema 버전 |
| `application_version` | TEXT | 프로그램 버전 |
| `size_bytes` | INTEGER | 백업 크기 |
| `sha256` | TEXT | 백업 Hash |
| `status` | TEXT | 백업 상태 |
| `is_protected` | INTEGER | 자동 삭제 보호 여부 |
| `created_at` | TEXT | 생성 시각 |
| `verified_at` | TEXT | 검증 시각 |
| `expires_at` | TEXT | 만료 예정 시각 |

## 5.2 `runtime_instance` 주요 필드

| 필드명 | 자료형 | 설명 |
|---|---|---|
| `instance_id` | TEXT | 실행 식별자 |
| `process_id` | INTEGER | OS PID |
| `host_id` | TEXT | 실행 호스트 식별자 |
| `application_version` | TEXT | 실행 버전 |
| `environment` | TEXT | 실행 환경 |
| `config_hash` | TEXT | 설정 Snapshot Hash |
| `status` | TEXT | 실행 상태 |
| `started_at` | TEXT | 시작 시각 |
| `heartbeat_at` | TEXT | 마지막 Heartbeat |
| `stopped_at` | TEXT | 종료 시각 |
| `exit_code` | INTEGER | 반환 코드 |

## 5.3 운영 상태 모델

| 상태 | 의미 |
|---|---|
| `INITIALIZING` | 초기화 진행 |
| `PREFLIGHT` | 실행 조건 검사 |
| `READY` | 실행 가능 |
| `RUNNING` | 정상 실행 |
| `DEGRADED` | 일부 기능 제한 |
| `THROTTLED` | 호출량 또는 자원 제한 |
| `PAUSED` | 일시 중지 |
| `STOPPING` | 안전 종료 진행 |
| `STOPPED` | 정상 종료 |
| `FAILED` | 실행 실패 |
| `RECOVERY_REQUIRED` | 복구 필요 |
| `MAINTENANCE` | 유지보수 진행 |
| `QUARANTINED` | 보안 격리 |

운영 상태와 개별 Job 상태, 문헌 수집 상태는 서로 독립적으로 관리합니다.

---

# 6. 초기 Production 운영 설정 권장값

다음 YAML은 Phase 2.10의 운영 설정 초안입니다. 이전 단계의 확정 설정을 대체하지 않고 최종 통합 시 병합합니다.

```yaml
runtime:
  environment: production

  python:
    preferred_version: "3.12"
    compatibility_test_versions:
      - "3.13"

  preflight:
    enabled: true
    fail_on_critical_error: true
    check_configuration: true
    check_credentials: true
    check_database: true
    check_storage: true
    check_runtime_lock: true
    live_api_check_default: false

  process:
    heartbeat_interval_seconds: 15
    stale_heartbeat_seconds: 120
    graceful_shutdown_timeout_seconds: 120
    prevent_duplicate_jobs: true

scheduler:
  enabled: false
  backend: os_scheduler

  incremental:
    KR:
      enabled: true
      interval_hours: 24

    US:
      enabled: true
      interval_hours: 24

  retry:
    interval_hours: 6

monitoring:
  enabled: true

  metrics:
    collection_interval_seconds: 15
    persist_interval_seconds: 60

  dashboard:
    terminal_enabled: true
    refresh_interval_seconds: 2

  notifications:
    console_enabled: true
    log_enabled: true
    email_enabled: false
    webhook_enabled: false

quota:
  USPTO_ODP:
    groups:
      patent_file_wrapper_documents:
        weekly_limit: 1200000
        warning_percent: 80
        throttle_percent: 90
        reserve_percent: 95
        stop_percent: 100

        count_retry_requests: true
        count_live_test_requests: true
        persist_usage: true

        reset_policy: provider_defined

storage:
  monitoring:
    enabled: true
    check_interval_seconds: 60

  thresholds_gb:
    warning: 15
    restricted: 10
    critical: 5
    emergency: 3

  cleanup:
    enabled: true
    remove_expired_temp_files: true
    remove_expired_cache: true
    remove_expired_general_logs: true
    protect_original_patent_data: true
    protect_final_assets: true
    protect_active_job_files: true
    protect_required_backups: true

backup:
  enabled: true

  management_database:
    enabled: true
    interval_hours: 24
    retain_count: 7

  patent_database:
    enabled: true
    changed_partitions_only: true
    interval_hours: 24
    retain_count: 3

  duckdb:
    enabled: false
    allow_rebuild: true

  weekly:
    enabled: true
    retain_count: 4

  verification:
    verify_sha256: true
    verify_manifest: true
    verify_database_integrity: true

  protect_pre_migration_backup: true
  include_credentials: false

migration:
  auto_apply: false
  require_preflight: true
  require_backup: true
  require_storage_check: true
  require_integrity_check: true
  track_partition_status: true

maintenance:
  enabled: true

  daily:
    cleanup_temp_files: true
    check_failed_jobs: true
    check_database_health: true
    check_sync_status: true

  weekly:
    full_integrity_check: true
    verify_backups: true
    check_file_references: true
    check_dependencies: true

  monthly:
    evaluate_vacuum_requirement: true
    evaluate_index_optimization: true

updates:
  auto_update: false
  require_release_gate: true
  require_compatibility_check: true
```

---

# 7. 초기 1개월 개발 계획

기존 확정 범위를 바탕으로 다음과 같이 4주간의 구현 순서를 권장합니다.

## Week 1 — 프로젝트 기반 및 API 연동

| 작업 | 우선순위 |
|---|---|
| Python·uv 프로젝트 초기화 | P0 |
| 패키지 및 모듈 구조 생성 | P0 |
| YAML·Pydantic 설정 관리 | P0 |
| CLI 기본 구조 | P0 |
| Credential Manager | P0 |
| 관리 SQLite3 초기화 | P0 |
| COUNTRY_YEAR Partition Manager | P0 |
| HTTP Client 및 Retry | P0 |
| API Quota Manager | P0 |
| KIPRIS Plus Adapter | P0 |
| USPTO ODP Adapter | P0 |
| Mock API 및 Fixture | P0 |

**완료 기준:** KR·US API 요청, 원본 응답 확보 및 수집 작업 상태 기록이 가능해야 합니다.

## Week 2 — XML 파싱 및 정규화

| 작업 | 우선순위 |
|---|---|
| KR 서지정보 Mapping | P0 |
| US 서지정보 Mapping | P0 |
| IPC·CPC Mapping | P0 |
| KIPRIS CPC API 연동 | P0 |
| 명세서 Section Parser | P0 |
| 청구항 Parser | P0 |
| 청구항 종속 관계 | P0 |
| 표·수식·화학식 참조 | P0 |
| 서열 목록 참조 | P0 |
| Unicode 및 HTML 변환 | P0 |
| 원본 파일 Manifest | P0 |
| Golden Dataset 초기 구축 | P0 |

**완료 기준:** 대표 KR·US 특허의 서지정보, 명세서, 청구항 및 부속 파일 참조를 정규화할 수 있어야 합니다.

## Week 3 — DB 적재 및 수집 Pipeline

| 작업 | 우선순위 |
|---|---|
| SQLite3 특허 Schema | P0 |
| DuckDB 분석 Schema | P0 |
| COUNTRY_YEAR DB 적재 | P0 |
| SQLite3 FTS5 | P0 |
| DuckDB 증분 동기화 | P0 |
| 중복 수집 방지 | P0 |
| Checkpoint | P0 |
| 병렬 수집 Pipeline | P0 |
| 파일 및 이미지 수집 | P0 |
| SHA-256 무결성 검사 | P0 |
| 증분 업데이트 | P0 |
| 오류 및 실패 작업 관리 | P0 |

**완료 기준:** API 수집부터 파싱, 파일 관리, SQLite3 적재 및 DuckDB 동기화까지 E2E 실행이 가능해야 합니다.

## Week 4 — 운영 안정화 및 배포 검증

| 작업 | 우선순위 |
|---|---|
| Preflight Check | P0 |
| 운영 상태 조회 | P0 |
| 저장공간 보호 | P0 |
| 정상 종료 및 복구 | P0 |
| 백업 및 복구 | P0 |
| DB Migration 기본 기능 | P0 |
| 데이터 무결성 검증 | P0 |
| Core Golden Dataset 검증 | P0 |
| 보안 테스트 | P0 |
| 장애 복구 테스트 | P0 |
| Benchmark | P0 |
| 24시간 Soak Test | Release Gate |
| 운영 문서 | P0 |
| 최종 Release Gate | P0 |

**완료 기준:** 핵심 기능, 데이터 정확성, 보안, 장애 복구 및 운영 검증 기준을 충족해야 합니다.

4주 일정은 구현 계획의 초안이며 실제 개발 인력, API 접근 가능 여부, 원본 문헌 확보 상태 및 하드웨어 성능에 따라 조정이 필요합니다.

---

# 8. MVP 및 후속 개발 범위

| 기능 | MVP 1개월 | 후속 개발 |
|---|---|---|
| KIPRIS Plus KR 수집 | 포함 | 고도화 |
| USPTO US 수집 | 포함 | 고도화 |
| 기타 해외 국가 | Adapter 구조 | API 확보 후 구현 |
| SQLite3 | 포함 | 최적화 |
| DuckDB | 포함 | 분석 기능 확대 |
| COUNTRY_YEAR 분할 | 포함 | 추가 분할 옵션 |
| XML Parser | 포함 | 예외 유형 확대 |
| 도면·이미지 관리 | 확정 정책 적용 | 고급 변환 |
| 증분 수집 | 포함 | 고급 변경 감지 |
| CLI | 포함 | 기능 확대 |
| GUI | 제외 | P2 |
| Web Dashboard | 제외 | P2 |
| Checkpoint·복구 | 포함 | 고급 장애 복구 |
| Rate Limit 관리 | 포함 | 분산 환경 확장 |
| 저장공간 보호 | 포함 | 다중 저장소 지원 |
| 기본 백업 | 포함 | 외부 저장소 자동화 |
| OS Scheduler | 기본 연동 | 고급 Scheduler |
| Docker | 제외 | P2 |
| 중앙 서버 운영 | 제외 | P2 |
| 데이터 품질 검증 | 포함 | Dashboard 고도화 |
| Golden Dataset | Core 중심 | Extended 확대 |
| AI 특허 분석 | 별도 범위 | 후속 PRD |

---

# 9. 요구사항 추적 체계

최종 PRD에서는 Q1~Q300의 답변을 단순히 질문 번호 순서대로 나열하지 않고, 구현 가능한 요구사항 단위로 변환합니다.

## 9.1 요구사항 ID 체계

| Prefix | 영역 |
|---|---|
| `PRD` | 제품 공통 요구사항 |
| `API` | API 연동 |
| `COL` | 데이터 수집 |
| `INC` | 증분 업데이트 |
| `PAR` | 파싱 |
| `MAP` | 데이터 Mapping |
| `DB` | 데이터베이스 |
| `AST` | 파일 및 이미지 |
| `PERF` | 성능 및 병렬 처리 |
| `CFG` | 설정 |
| `SEC` | 보안 |
| `ERR` | 오류 처리 |
| `REC` | 장애 복구 |
| `TST` | 테스트 |
| `VAL` | 데이터 검증 |
| `CLI` | 사용자 명령어 |
| `OPS` | 운영 |
| `BKP` | 백업 |
| `MIG` | Migration |
| `REL` | 배포 합격 기준 |

## 9.2 추적표 예시

| Requirement ID | 원본 질문 | 요구사항 | 우선순위 | 검증 방법 |
|---|---|---|---|---|
| DB-001 | Q67 | SQLite3 COUNTRY_YEAR 분할 | P0 | Integration Test |
| DB-002 | Q67 | DuckDB COUNTRY_YEAR 분할 | P0 | Integration Test |
| API-001 | Q71 | USPTO 지정 API 그룹 주간 Quota | P0 | Unit Test |
| MAP-001 | Q61 | CPC 주분류 임의 추정 금지 | P0 | Golden Test |
| API-002 | Q55 추가 | KIPRIS CPC API 지원 | P0 | Contract Test |
| API-003 | Q55 수정 | `earliestPublicationDate` 사용 | P0 | Contract Test |
| VAL-001 | Q255 | 청구항 구조 및 참조 검증 | P0 | Golden Test |
| TST-001 | Q246 | Golden Dataset 구성 | P0 | Acceptance Test |
| REL-001 | Q270 | Production Release Gate | P0 | Acceptance Test |
| OPS-001 | Q297 | 저장공간 임계치 관리 | P0 | Recovery Test |
| BKP-001 | Q292 | SQLite3 안전한 Snapshot | P0 | Recovery Test |

요구사항 간 중복은 통합하되 원본 질문과의 추적 관계는 유지합니다.

---

# 10. 최종 PRD 작성 시 반드시 확인할 사항

Q300까지 확정되더라도 모든 외부 기술 명세가 검증된 것은 아닙니다. 다음 항목은 별도 Open Issue로 관리하는 것을 권장합니다.

| Issue ID | 확인 필요 사항 | 처리 방향 |
|---|---|---|
| OI-001 | CPU 모델 및 코어 수 | 실제 환경 Benchmark |
| OI-002 | RAM 총용량 및 여유 용량 | Worker 설정 보완 |
| OI-003 | KIPRIS 해외 국가별 API 명세 | Q70 정책 적용 |
| OI-004 | KIPRIS API별 실제 호출 한도 | 공식 명세 확인 |
| OI-005 | USPTO 주간 Quota 초기화 기준 | 공식 명세 확인 |
| OI-006 | USPTO API 그룹별 별도 한도 | 공식 명세 확인 |
| OI-007 | US12674003 전체 원본 XML | Golden Dataset 확보 |
| OI-008 | US12674003 TIFF·CDX·MOL 실제 파일 | 파일 참조 검증 |
| OI-009 | ST.26 실제 서열 목록 파일 | 부속 문서 검증 |
| OI-010 | KR 대표 특허 전체 원본 | Golden Dataset 확보 |
| OI-011 | 특허 1건당 평균 저장 크기 | 표본 수집 후 측정 |
| OI-012 | 외부 백업 저장장치 | 사용자 환경 확인 |
| OI-013 | Python Dependency 호환성 | 설치 및 테스트 |
| OI-014 | 실제 API 응답시간 및 처리량 | Benchmark |
| OI-015 | Windows·Linux 실행 호환성 | 환경별 테스트 |

미확인 항목은 임의의 값으로 확정하지 않고 `TBD`, `UNVERIFIED`, `BLOCKED` 등의 상태로 관리합니다.

---

# 11. Phase 2.10 답변 양식

Q271. Python 지원 버전: D
Q272. 운영체제 지원 범위: D
Q273. 프로그램 설치 방식: D
Q274. 프로젝트 패키징 방식: D
Q275. 배포 형태: D
Q276. 사용자 인터페이스: D
Q277. CLI 명령어 체계: D
Q278. 초기 설정 방식: D
Q279. Preflight Check: D
Q280. CLI 실행 결과 및 반환 코드: D
Q281. 운영 실행 모드: D
Q282. 스케줄링 방식: D
Q283. 증분 수집 실행 주기: D
Q284. 중복 실행 및 프로세스 잠금: D
Q285. 백그라운드 실행 및 프로세스 관리: D
Q286. 운영 상태 모니터링: D
Q287. 운영 상태 표시 방식: D
Q288. API 사용량 및 Rate Limit 운영: D
Q289. 운영 알림 방식: D
Q290. 운영 장애 심각도 및 대응 정책: D
Q291. 백업 대상: D
Q292. 백업 생성 방식: D
Q293. 백업 주기 및 보존 기간: D
Q294. 복구 방식: D
Q295. 프로그램 업데이트 및 버전 관리: D
Q296. DB Migration 운영: D
Q297. SSD 저장공간 관리: D
Q298. 로그 Rotation 및 데이터 보존: D
Q299. 정기 유지보수 및 운영 문서: D
Q300. 최종 PRD 및 개발 산출물 체계: D

추가 요구사항:

모든 권장안에 동의한다면 기존과 동일하게 **“Q271~Q300 모두 권장안 적용”**이라고 답변하시면 됩니다.

---

# 12. 다음 단계 — Phase 3 최종 통합 PRD

Q271~Q300 확정 이후에는 추가적인 일반 요구사항 질의보다 지금까지 확정한 요구사항을 실제 개발 명세로 전환하는 작업을 우선합니다.

| 단계 | 작업 | 주요 결과물 |
|---|---|---|
| Phase 3.1 | Q1~Q300 요구사항 통합 | Master Requirement Registry |
| Phase 3.2 | 중복·충돌·누락 검토 | Decision Log |
| Phase 3.3 | 시스템 아키텍처 확정 | Architecture Specification |
| Phase 3.4 | API 및 데이터 Mapping 통합 | API·Mapping Specification |
| Phase 3.5 | DB 및 파일 Schema 확정 | SQL·Storage Specification |
| Phase 3.6 | 설정 및 보안 정책 통합 | YAML·Security Specification |
| Phase 3.7 | 테스트 및 합격 기준 통합 | Test Plan·Acceptance Criteria |
| Phase 3.8 | 개발 작업 분해 | Implementation Plan |
| Phase 3.9 | AI 코딩 에이전트 지침 | AGENTS.md |
| Phase 3.10 | 최종 문서 패키지 생성 | Markdown·SQL·YAML·ZIP |

특히 최종 통합 단계에서는 다음 사용자 지정 사항을 누락 없이 반영해야 합니다.

| 항목 | 확정 사항 |
|---|---|
| USPTO ODP 날짜 필드 | `applicationMetaData.earliestPublicationDate` |
| KIPRIS CPC Endpoint | `patentCpcInfo` |
| CPC 번호 필드 | `CooperativepatentclassificationNumber` |
| CPC 날짜 필드 | `CooperativepatentclassificationDate` |
| CPC 주분류 미제공 | 임의 추정 금지 |
| SQLite3 분할 | COUNTRY_YEAR |
| DuckDB 분할 | COUNTRY_YEAR |
| SSD 여유 공간 | 50GB |
| USPTO 지정 API 그룹 주간 한도 | 1,200,000회 |
| US XML 검증 사례 | US12674003 |
| KIPRIS CPC 검증 사례 | 출원번호 1020060118886 |

---

# 13. 최종 진행 현황

| 구분 | 요구사항 수 | 상태 |
|---|---:|---|
| Q1~Q270 | 270개 | 확정 |
| Q271~Q300 | 30개 | 권장안 제시 완료 |
| 전체 | 300개 | **확정률 90%** |
| Phase 3 | 통합 개발 명세 | 대기 |

이번 단계에서 제안한 Python 버전, Windows 우선 지원, CLI 명령어, 백업 주기, 저장공간 배분, 운영 임계치, 로그 보존 기간 및 4주 개발 일정은 사용자 승인 전까지 권장안입니다.

실제 API 호출, 프로그램 설치, DB 생성, 백업·복구 시험 및 Benchmark는 아직 수행하지 않았습니다. 또한 최종 통합 PRD 작성 시 Q1~Q270의 상세 원문과 확정 답변을 대조하여 요구사항 누락이나 충돌이 없는지 확인해야 합니다.

**Q271~Q300 확정 시 총 300개 요구사항 정의를 완료하고, 최종 통합 PRD 및 AI 코딩 에이전트용 개발 명세 패키지 작성 단계로 전환합니다.**

# ==========================================================================================

# 특허 데이터 수집 시스템 — PRD 요구사항 정의 완료

Q271~Q300의 권장안을 모두 **확정 요구사항(Confirmed)**으로 반영합니다.

이로써 Phase 1 및 Phase 2의 총 300개 요구사항에 대한 사용자 의사결정이 완료되었습니다. 이제 **Phase 3 — 최종 통합 PRD 및 AI 코딩 에이전트용 개발 명세 작성** 단계로 전환합니다.

---

# 1. 전체 PRD 진행 현황

| 단계 | 설계 영역 | 질문 범위 | 상태 |
|---|---|---|---|
| Phase 1 | 기본 요구사항 정의 | Q1~Q72 | ✅ 확정 |
| Phase 2.1 | 시스템 실행 및 수집 아키텍처 | Q73~Q90 | ✅ 확정 |
| Phase 2.2~2.3 | 데이터 수집·증분 업데이트·오류 복구 | Q91~Q120 | ✅ 확정 |
| Phase 2.4~2.5 | 데이터 정규화·XML 파싱·DB 설계 | Q121~Q150 | ✅ 확정 |
| Phase 2.6 | 파일 및 이미지 관리 | Q151~Q180 | ✅ 확정 |
| Phase 2.7 | 성능 및 병렬 처리 | Q181~Q210 | ✅ 확정 |
| Phase 2.8 | 설정 및 보안 | Q211~Q240 | ✅ 확정 |
| Phase 2.9 | 테스트 및 데이터 검증 | Q241~Q270 | ✅ 확정 |
| Phase 2.10 | 배포 및 운영 | Q271~Q300 | ✅ 확정 |
| Phase 3 | 최종 통합 PRD 및 개발 명세 | 전체 | 🔄 착수 |
| Phase 4 | 실제 프로그램 개발 | - | 예정 |
| Phase 5 | Production 검증 및 배포 | - | 예정 |

**요구사항 의사결정 완료율: 300/300 (100%)**

단, 요구사항 승인 완료와 개발 명세 작성 및 실제 구현 완료는 구분하여 관리합니다.

---

# 2. Phase 2.10 최종 확정 사항

| ID | 항목 | 확정 정책 |
|---|---|---|
| Q271 | Python 버전 | 3.12 기본, 3.13 호환성 검증 |
| Q272 | 운영체제 | Windows 우선, Linux 호환 |
| Q273 | 설치 | uv 기반 재현 가능한 설치 |
| Q274 | 패키징 | pyproject.toml 기반 모듈형 Package |
| Q275 | 배포 | Source·Wheel 우선 |
| Q276 | 사용자 인터페이스 | CLI 우선, GUI 확장 가능 |
| Q277 | CLI | 기능별 Subcommand |
| Q278 | 초기화 | 대화형·비대화형 동시 지원 |
| Q279 | Preflight | 전체 실행 조건 검증 |
| Q280 | 실행 결과 | Exit Code·JSON·Job ID |
| Q281 | 실행 모드 | 전체·증분·재개·재처리·검증 |
| Q282 | 스케줄링 | OS Scheduler 우선 |
| Q283 | 실행 주기 | 국가·데이터 소스별 독립 설정 |
| Q284 | 실행 잠금 | Job·국가·Partition·자원별 |
| Q285 | 프로세스 관리 | Supervisor·Worker·Heartbeat |
| Q286 | 모니터링 | Job·API·DB·Storage 통합 |
| Q287 | 상태 표시 | Terminal Dashboard·JSON·Report |
| Q288 | API Quota | Provider·API Group·기간별 관리 |
| Q289 | 알림 | 이벤트 기반 Adapter |
| Q290 | 장애 대응 | 심각도·영향 범위별 대응 |
| Q291 | 백업 대상 | 중요도·재생성 가능성 기반 |
| Q292 | 백업 방식 | Snapshot·Manifest·SHA-256 |
| Q293 | 백업 보존 | 저장공간 기반 계층형 보존 |
| Q294 | 복구 | Job·문헌·Partition·전체 복구 |
| Q295 | 버전 관리 | 독립 버전·검증·Rollback |
| Q296 | DB Migration | Versioned Migration |
| Q297 | 저장공간 | 동적 예산·임계치·안전 중지 |
| Q298 | 로그 관리 | Rotation·압축·보존·감사 |
| Q299 | 유지보수 | 정기 검증·자동 유지보수·Runbook |
| Q300 | 최종 산출물 | Markdown·SQL·YAML·AI 개발 지침 |

---

# 3. Phase 3 — 최종 통합 PRD 작성 계획

## 3.1 기본 작성 원칙

최종 PRD는 단순한 요구사항 정리 문서가 아니라 **AI 코딩 에이전트가 실제 프로그램을 구현하고 테스트할 수 있는 수준의 개발 명세서**로 구성합니다.

| 원칙 | 적용 방법 |
|---|---|
| 요구사항 추적성 | Q1~Q300과 구현 요구사항 연결 |
| 명확성 | 추상적인 표현 대신 구체적인 동작 정의 |
| 구현 가능성 | 모듈·인터페이스·Schema·상태 모델 정의 |
| 검증 가능성 | 요구사항별 Acceptance Criteria 정의 |
| 확장성 | 국가별 Adapter 및 기능별 모듈 분리 |
| 일관성 | 문서·SQL·YAML 간 동일한 정책 적용 |
| 데이터 보존 | 원본 데이터와 정규화 데이터 구분 |
| 보안 | 인증정보 및 민감한 운영정보 보호 |
| 장애 복구 | 중단·재실행·부분 실패 고려 |
| AI 개발 친화성 | AGENTS.md 및 작업 단위별 구현 지침 |
| 불확실성 관리 | 미확인 외부 명세를 임의로 생성하지 않음 |

## 3.2 세부 작업 단계

| 단계 | 작업 | 산출물 |
|---|---|---|
| Phase 3.1 | 요구사항 통합 | Master Requirement Registry |
| Phase 3.2 | 중복·충돌·누락 검토 | Decision Log·Open Issues |
| Phase 3.3 | 시스템 아키텍처 | Architecture Specification |
| Phase 3.4 | API 및 데이터 Mapping | API Specification·Mapping |
| Phase 3.5 | DB 및 파일 저장 설계 | SQL Schema·Storage Specification |
| Phase 3.6 | 설정 및 보안 | YAML·Security Specification |
| Phase 3.7 | 테스트 및 검증 | Test Plan·Acceptance Criteria |
| Phase 3.8 | 개발 작업 분해 | Implementation Plan |
| Phase 3.9 | AI 개발 지침 | AGENTS.md |
| Phase 3.10 | 최종 패키징 | Markdown·SQL·YAML·ZIP |

---

# 4. Phase 3.1 — Master PRD 기준선

## 4.1 제품 기본 정보

| 항목 | 정의 |
|---|---|
| 프로젝트명 | Patent Collector |
| 제품 유형 | 특허 데이터 수집 및 관리 플랫폼 |
| 초기 버전 | v0.1.0 |
| 초기 개발 기간 | 1개월 |
| 초기 지원 국가 | 대한민국(KR), 미국(US) |
| 향후 지원 국가 | 국가별 API Adapter 확장 |
| 주요 개발 언어 | Python |
| 기본 Python 버전 | 3.12 |
| 패키지 관리 | uv |
| 운영체제 | Windows 우선 |
| 사용자 인터페이스 | CLI |
| 운영 DB | SQLite3 |
| 분석 DB | DuckDB |
| DB 기본 분할 | COUNTRY_YEAR |
| 설정 파일 | YAML |
| 설정 검증 | Pydantic |
| 테스트 프레임워크 | pytest |
| 저장장치 | SSD |
| 초기 가용 저장공간 | 50GB |
| 개발 문서 | Markdown 중심 |

## 4.2 제품 목표

특허 데이터 제공기관의 API 및 원본 문헌을 이용하여 특허 데이터를 자동 수집하고, 표준화된 구조로 변환하여 로컬 데이터베이스 및 파일 저장소에 관리하는 시스템을 구축합니다.

수집 대상은 단순 서지정보에 한정하지 않고 명세서, 청구항, 분류정보, 도면, 화학식, 수학식, 표, 서열 목록 및 관련 부속 파일까지 확장합니다.

최종적으로 수집된 데이터는 특허 검색, 통계 분석 및 향후 AI 기반 특허 분석 시스템의 기반 데이터로 활용할 수 있어야 합니다.

## 4.3 제품 설계 핵심 목표

| 목표 | 설명 |
|---|---|
| 데이터 완전성 | 수집 가능한 특허 구성요소를 누락 없이 관리 |
| 데이터 정확성 | 원본 정보와 정규화 정보 간 정합성 확보 |
| 데이터 추적성 | 데이터 출처·수집 시각·변환 이력 관리 |
| 자동화 | 반복 수집 및 증분 업데이트 지원 |
| 안정성 | 장애 발생 후 안전하게 작업 재개 |
| 성능 | 병렬 처리 및 효율적인 DB 적재 |
| 확장성 | 국가 및 API 추가 시 기존 코드 변경 최소화 |
| 재현성 | 동일 원본의 재파싱 및 검증 가능 |
| 운영 효율성 | 저장공간·API Quota·백업 관리 |
| 분석 활용성 | SQLite3 검색 및 DuckDB 분석 지원 |

---

# 5. 최종 시스템 아키텍처 기준선

```text
┌──────────────────────────────────────────────────────────────┐
│                     USER INTERFACE                           │
│                  CLI / OS Scheduler                          │
└──────────────────────────────┬───────────────────────────────┘
                               │
┌──────────────────────────────▼───────────────────────────────┐
│                    APPLICATION CORE                          │
│                                                              │
│ Configuration Manager       Credential Manager               │
│ Runtime Supervisor          Preflight Checker                │
│ Job Manager                 Recovery Manager                 │
│ Quota Manager               Event Manager                    │
└──────────────────────────────┬───────────────────────────────┘
                               │
┌──────────────────────────────▼───────────────────────────────┐
│                    COUNTRY ADAPTERS                          │
│                                                              │
│  KR / KIPRIS Plus       US / USPTO       Future Countries    │
└──────────────────────────────┬───────────────────────────────┘
                               │
┌──────────────────────────────▼───────────────────────────────┐
│                    COLLECTION PIPELINE                       │
│                                                              │
│ Discovery → Fetch → Parse → Normalize → Assets → Validate    │
│                                                              │
│ Queue / Retry / Checkpoint / Deduplication / Rate Limit      │
└───────────────┬───────────────────────────────┬───────────────┘
                │                               │
┌───────────────▼───────────────┐ ┌─────────────▼──────────────┐
│       FILE STORAGE            │ │        SQLITE3             │
│                               │ │                            │
│ Raw XML / JSON                │ │ Management Database        │
│ Drawings                      │ │ Patent Database            │
│ Chemical Structures           │ │ COUNTRY_YEAR Partition     │
│ Mathematical Formulae         │ │ FTS5 Search                │
│ Sequence Listings             │ │ Transactional Storage      │
│ Asset Manifest                │ │                            │
└───────────────────────────────┘ └─────────────┬──────────────┘
                                                │
                                  ┌─────────────▼──────────────┐
                                  │      SYNC ENGINE           │
                                  │ Incremental / Watermark    │
                                  └─────────────┬──────────────┘
                                                │
                                  ┌─────────────▼──────────────┐
                                  │         DUCKDB             │
                                  │ COUNTRY_YEAR Partition     │
                                  │ Analytics / Aggregation    │
                                  └────────────────────────────┘

┌──────────────────────────────────────────────────────────────┐
│                    CROSS-CUTTING SERVICES                    │
│                                                              │
│ Logging       Monitoring       Security       Validation     │
│ Backup        Recovery         Maintenance    Migration      │
│ Audit         Storage Guard    Testing        Notifications  │
└──────────────────────────────────────────────────────────────┘
```

---

# 6. 사용자 지정 필수 요구사항

다음 항목은 최종 통합 과정에서 일반적인 권장 설정이나 개발 에이전트의 판단으로 변경되지 않도록 별도로 관리합니다.

| 요구사항 ID | 항목 | 확정값 |
|---|---|---|
| FIX-001 | USPTO ODP 날짜 필드 | `applicationMetaData.earliestPublicationDate` |
| FIX-002 | KIPRIS CPC API | `patentCpcInfo` |
| FIX-003 | CPC 번호 원본 필드 | `CooperativepatentclassificationNumber` |
| FIX-004 | CPC 날짜 원본 필드 | `CooperativepatentclassificationDate` |
| FIX-005 | CPC 주·부분류 미제공 | 임의 추정 금지 |
| FIX-006 | KIPRIS 전체 도면 확보 | Q57-B |
| FIX-007 | USPTO 전체 도면 확보 | Q58-A |
| FIX-008 | PDF 임시 다운로드 | Q59-C |
| FIX-009 | 삭제 청구항 처리 | Q60-A |
| FIX-010 | applicantCountry 의미 | Q62-A |
| FIX-011 | assigneeName 의미 | Q63-C |
| FIX-012 | briefSummary 정의 | Q64-D |
| FIX-013 | 초기 1개월 범위 | Q65-A |
| FIX-014 | SSD 여유 공간 | 50GB |
| FIX-015 | SQLite3 분할 | COUNTRY_YEAR |
| FIX-016 | DuckDB 분할 | COUNTRY_YEAR |
| FIX-017 | Production 이미지 설정 | Q68-B |
| FIX-018 | DB 적재 시점 | Q69-D |
| FIX-019 | 해외 국가별 API | Q70-D |
| FIX-020 | USPTO 지정 API 그룹 주간 한도 | 1,200,000회 |
| FIX-021 | KIPRIS SerialNumber 의미 | Q72-B |
| FIX-022 | US XML 검증 사례 | US12674003 |
| FIX-023 | KR CPC 검증 사례 | 1020060118886 |

최종 문서에서는 `Q57-B`와 같은 선택지 참조만 남기지 않고, 해당 선택지의 실제 정책 내용을 원문과 대조하여 명시해야 합니다.

---

# 7. API 명세 특별 반영 사항

## 7.1 KIPRIS Plus CPC API

| 항목 | 명세 |
|---|---|
| API 명칭 | 특허 CPC 정보 조회 |
| HTTP Method | GET |
| Service | `patUtiModInfoSearchSevice` |
| Operation | `patentCpcInfo` |
| 필수 입력 | `applicationNumber` |
| 인증 입력 | `accessKey` |
| 응답 형식 | XML |
| 반복 데이터 경로 | `/response/body/items/patentCpcInfo` |

### Endpoint

```text
http://plus.kipris.or.kr/openapi/rest/patUtiModInfoSearchSevice/patentCpcInfo
```

### 요청 예시

```text
applicationNumber=1020060118886
accessKey=<API_KEY>
```

실제 API Key는 설정 파일이나 로그에 평문으로 기록하지 않습니다. 사용자 제공 Endpoint는 HTTP이므로 HTTPS 지원 여부와 안전한 인증정보 전송 방법을 Production 연동 전에 검증해야 합니다.

### 데이터 Mapping

| 원본 XML 필드 | 정규화 대상 |
|---|---|
| `CooperativepatentclassificationNumber` | CPC 분류 코드 |
| `CooperativepatentclassificationDate` | CPC 분류 버전 날짜 원본 |
| XML 내 순서 | 원본 분류 순서 |
| 요청 출원번호 | 특허 문헌 연결 식별자 |
| API 식별자 | 데이터 출처 |

### Golden Dataset 기대 결과

| 순서 | CPC 코드 | 원본 날짜 | 정규화 버전 |
|---:|---|---|---|
| 1 | H04L 1/0009 | (2013.01) | 2013-01 |
| 2 | H04W 72/042 | (2013.01) | 2013-01 |
| 3 | H04W 72/1289 | (2013.01) | 2013-01 |
| 4 | H04W 72/0446 | (2013.01) | 2013-01 |
| 5 | H04L 1/0025 | (2013.01) | 2013-01 |
| 6 | H04W 28/06 | (2013.01) | 2013-01 |
| 7 | H04L 1/0003 | (2013.01) | 2013-01 |
| 8 | H04L 1/1812 | (2013.01) | 2013-01 |

기대 CPC 개수는 **8개**입니다. 첫 번째 CPC라는 이유만으로 주분류를 지정하지 않습니다.

또한 `(2013.01)`은 일 단위 날짜가 아니므로 임의로 `2013-01-01`로 변환하지 않습니다.

## 7.2 USPTO ODP 날짜 필드

기존 오기 필드는 사용하지 않습니다.

```diff
- applicationMetaData.earlistPublicationDate
+ applicationMetaData.earliestPublicationDate
```

해당 변경사항은 API 요청 생성기, 설정 파일, Mapping 명세 및 Contract Test에 일관되게 적용합니다.

## 7.3 USPTO API Quota

| 항목 | 확정값 |
|---|---|
| API Provider | USPTO ODP |
| 적용 그룹 | Patent File Wrapper Documents API |
| 주간 한도 | 1,200,000회 |
| 경고 | 960,000회 |
| 선택적 작업 제한 | 1,080,000회 |
| 필수 작업 우선 | 1,140,000회 |
| 호출 중지 | 1,200,000회 |

다른 USPTO API 그룹에도 동일한 한도가 적용된다고 가정하지 않습니다.

---

# 8. USPTO XML Golden Dataset 검증 기준

사용자가 제공한 US12674003 XML은 복잡한 특허 명세서 파싱을 검증하기 위한 주요 사례로 활용합니다.

| 검증 항목 | 제공 XML 내 확인 대상 |
|---|---|
| 문단 ID | `p-0038` 등 |
| 문단 번호 | `num` 속성 |
| Section Heading | `heading` |
| Section 계층 | `level` |
| 인라인 수식 | `in-line-formulae` |
| 아래첨자 | `sub` |
| 위첨자 | `sup` |
| 굵은 글씨 | `b` |
| 이탤릭체 | `i` |
| 밑줄 | `u` |
| 도면 참조 | `figref` |
| 화학식 | `chemistry` |
| 이미지 | `img` |
| 중첩 목록 | `ul`, `li` |
| 표 | `tables`, `table`, `tgroup` |
| 표 주석 | Table Footnote |
| 청구항 | `claim` |
| 중첩 청구항 본문 | `claim-text` |
| 종속 청구항 | `claim-ref` |
| 서열 목록 | `us-sequence-list-doc` |
| CDX 파일 | `cdx-file` |
| MOL 파일 | `mol-file` |
| TIFF 파일 | `file` |

### 확인 가능한 기대 데이터

| 항목 | 기대 결과 |
|---|---|
| 특허 등록번호 | US12674003 |
| 청구항 수 | 27개 |
| 독립 청구항 | 1, 16 |
| 종속 청구항 | 25개 |
| 화학 구조 참조 ID | CHEM-US-00001~00107 |
| 화학 구조 참조 개수 | 107개 |
| 서열 목록 형식 | ST.26 |
| 서열 목록 파일 | US12674003-20260707-S00001.XML |
| 화학 구조 파일 형식 | TIFF·CDX·MOL |

특히 화학 구조 참조 107개는 XML에 선언된 참조 개수이며, 실제 파일 107개씩이 정상적으로 확보되었다는 의미는 아닙니다.

---

# 9. 초기 Production 운영 기준선

## 9.1 저장공간 예산

| 영역 | 초기 예산 |
|---|---:|
| SQLite3 | 10GB |
| DuckDB | 5GB |
| 원본 XML·JSON | 5GB |
| 이미지 및 부속 파일 | 8GB |
| 백업 | 4GB |
| 임시 파일·Cache | 2GB |
| 로그 및 관리 데이터 | 1GB |
| 프로그램 및 테스트 환경 | 3GB |
| 안전 여유 공간 | 12GB |
| **합계** | **50GB** |

## 9.2 저장공간 보호

| 여유 공간 | 상태 | 대응 |
|---|---|---|
| 15GB 이상 | NORMAL | 정상 실행 |
| 10~15GB 미만 | WARNING | 경고 |
| 5~10GB 미만 | RESTRICTED | 선택적 수집 제한 |
| 3~5GB 미만 | CRITICAL | 신규 대용량 작업 중지 |
| 3GB 미만 | EMERGENCY | 안전 종료 |

## 9.3 운영 기본값

| 항목 | 확정 기준 |
|---|---|
| KR 증분 수집 | 24시간 |
| US 증분 수집 | 24시간 |
| 실패 작업 재시도 | 6시간 |
| Worker Heartbeat | 15초 |
| Heartbeat 만료 판단 | 120초 |
| 정상 종료 대기 | 120초 |
| 저장공간 검사 | 60초 |
| 관리 DB 백업 | 매일 |
| 변경 Partition 백업 | 매일 |
| 전체 무결성 검사 | 매주 |
| 자동 업데이트 | 비활성화 |
| 자동 Migration | 비활성화 |
| 외부 알림 | 기본 비활성화 |
| 원본 데이터 자동 삭제 | 금지 |
| 인증정보 일반 백업 | 제외 |

---

# 10. 최종 개발 산출물 구조

최종 패키지명은 **`patent-collector-prd-v1.0.0.zip`**으로 정의합니다.

```text
patent-collector-prd-v1.0.0/
│
├── README.md
├── AGENTS.md
├── CHANGELOG.md
│
├── docs/
│   ├── 00_INDEX.md
│   ├── 01_PRD.md
│   ├── 02_ARCHITECTURE.md
│   ├── 03_API_SPECIFICATION.md
│   ├── 04_DATA_MAPPING.md
│   ├── 05_XML_PARSER_SPEC.md
│   ├── 06_DATABASE_SCHEMA.md
│   ├── 07_FILE_STORAGE_SPEC.md
│   ├── 08_COLLECTION_PIPELINE.md
│   ├── 09_INCREMENTAL_UPDATE_SPEC.md
│   ├── 10_CONCURRENCY_SPEC.md
│   ├── 11_CONFIGURATION_SPEC.md
│   ├── 12_SECURITY_SPEC.md
│   ├── 13_ERROR_RECOVERY_SPEC.md
│   ├── 14_TEST_PLAN.md
│   ├── 15_DATA_VALIDATION_SPEC.md
│   ├── 16_CLI_SPECIFICATION.md
│   ├── 17_OPERATIONS.md
│   ├── 18_BACKUP_RECOVERY.md
│   ├── 19_IMPLEMENTATION_PLAN.md
│   ├── 20_REQUIREMENTS_TRACEABILITY.md
│   ├── 21_ACCEPTANCE_CRITERIA.md
│   ├── 22_DECISION_LOG.md
│   ├── 23_OPEN_ISSUES.md
│   │
│   ├── api/
│   │   ├── KIPRIS_PLUS.md
│   │   ├── USPTO_ODP.md
│   │   └── COUNTRY_ADAPTER_TEMPLATE.md
│   │
│   ├── schema/
│   │   ├── management_sqlite.sql
│   │   ├── patent_sqlite.sql
│   │   ├── analytics_duckdb.sql
│   │   └── indexes.sql
│   │
│   └── examples/
│       ├── KR_CPC_MAPPING.md
│       ├── US_XML_MAPPING.md
│       └── GOLDEN_DATASET_SPEC.md
│
└── configs/
    ├── default.yaml
    ├── development.yaml
    ├── test.yaml
    ├── benchmark.yaml
    ├── production.yaml
    └── countries/
        ├── KR.yaml
        └── US.yaml
```

| 산출물 유형 | 예정 수량 |
|---|---:|
| 루트 Markdown 문서 | 3 |
| 상세 설계 Markdown 문서 | 24 |
| API 명세 문서 | 3 |
| 예제 및 검증 문서 | 3 |
| SQL 파일 | 4 |
| YAML 설정 파일 | 7 |
| **전체 파일** | **44** |

---

# 11. AI 코딩 에이전트 개발 지침

최종 `AGENTS.md`에는 다음과 같은 개발 통제 원칙을 적용합니다.

| ID | 개발 통제 원칙 |
|---|---|
| AGT-001 | 확정 PRD를 임의로 변경하지 않는다. |
| AGT-002 | 구현 전 관련 상세 명세를 확인한다. |
| AGT-003 | 미확인 API Endpoint 및 필드를 생성하지 않는다. |
| AGT-004 | 사용자 지정 데이터 Mapping을 우선한다. |
| AGT-005 | API 인증정보를 코드에 하드코딩하지 않는다. |
| AGT-006 | 원본 특허 데이터를 임의 삭제하지 않는다. |
| AGT-007 | DB Schema 변경 시 Migration을 작성한다. |
| AGT-008 | 기능 구현과 테스트 작성을 함께 수행한다. |
| AGT-009 | 외부 API 호출을 최소화하고 Mock을 우선한다. |
| AGT-010 | COUNTRY_YEAR 분할 정책을 유지한다. |
| AGT-011 | 재실행 시 중복 데이터가 생성되지 않도록 한다. |
| AGT-012 | 장애 복구 및 Checkpoint 정책을 유지한다. |
| AGT-013 | 모든 파일 참조와 Hash를 검증한다. |
| AGT-014 | 구현 결과를 Requirement ID와 연결한다. |
| AGT-015 | 완료하지 않은 기능을 완료 상태로 표시하지 않는다. |
| AGT-016 | 테스트 결과를 임의로 생성하지 않는다. |
| AGT-017 | 성능 측정 없이 처리량을 보장하지 않는다. |
| AGT-018 | 저장공간 보호 정책을 우회하지 않는다. |
| AGT-019 | 문서 간 충돌 발견 시 Decision Log에 기록한다. |
| AGT-020 | Release Gate 통과 전 Production 완료를 선언하지 않는다. |

---

# 12. Phase 3.2 — 통합 시 우선 검토 사항

요구사항 300개가 승인되었으므로 추가적인 일반 설계 질문을 반복하지 않습니다. 다만 실제 구현 과정에서 문제가 될 수 있는 사항은 다음과 같이 관리합니다.

| 검토 항목 | 처리 방향 |
|---|---|
| 1개월 개발 범위와 전체 기능 수 | P0·P1·P2 우선순위 구분 |
| 50GB SSD와 전체 특허 수집 | 표본 측정 기반 수집 가능 범위 산정 |
| 전체 도면 확보와 이미지 저장 예산 | 저장공간 제한 및 안전 중지 정책 적용 |
| 백업 보존과 SSD 용량 | 필수 복구본 우선 보호 |
| SQLite3·DuckDB 이중 저장 | 증분 동기화 및 재생성 정책 적용 |
| 병렬 처리와 DB Writer 충돌 | Partition별 쓰기 제어 |
| API 재시도와 Quota | 모든 실제 호출량 통합 관리 |
| XML 원본과 정규화 데이터 | 원본 보존 및 Parser Version 관리 |
| PDF 임시 파일과 파일 보존 | Q59 확정 정책 적용 |
| 외부 API 명세 변경 | Contract Test 및 Adapter Version 관리 |
| KIPRIS HTTP Endpoint와 보안 | HTTPS 지원 여부 검증 |
| 자동화와 파괴적 작업 | 삭제·복구·Migration 승인 정책 적용 |

---

# 13. 최종 진행 상태 및 남은 작업

| 구분 | 상태 |
|---|---|
| Q1~Q300 사용자 의사결정 | **100% 완료** |
| Phase 1 요구사항 정의 | 완료 |
| Phase 2 상세 요구사항 정의 | 완료 |
| Phase 3.1 통합 기준선 | 초안 작성 |
| Phase 3.2 충돌·누락 검토 | 착수 |
| 상세 개발 명세 44개 파일 | 작성 예정 |
| SQL Schema 실행 검증 | 미수행 |
| YAML Schema 검증 | 미수행 |
| 실제 API 연동 검증 | 미수행 |
| 최종 ZIP 패키지 | 미생성 |
| 프로그램 구현 | 미착수 |

현재 작성한 내용은 최종 통합 PRD의 기준선입니다. Q1~Q300의 상세 원문 전체를 대조한 추적성 검증은 아직 완료하지 않았으며, 실제 API 명세, 하드웨어 성능, 부속 파일 확보 가능성 등도 검증이 필요합니다.

이후에는 기존 확정 요구사항을 우선 적용하고, 추가적인 사용자 판단이 반드시 필요한 충돌이나 외부 명세 부족이 발견된 경우에만 별도로 확인하는 방식으로 진행합니다.

**다음 작업은 Phase 3.2 요구사항 정합성 검토 및 Phase 3.3 시스템 아키텍처 상세 명세 작성입니다.**


# ==========================================================================================




# ==========================================================================================




# ==========================================================================================




# ==========================================================================================




# ==========================================================================================




# ==========================================================================================




# ==========================================================================================




# ==========================================================================================




# ==========================================================================================




# ==========================================================================================




# ==========================================================================================




# ==========================================================================================




# ==========================================================================================




# ==========================================================================================




# ==========================================================================================




# ==========================================================================================









