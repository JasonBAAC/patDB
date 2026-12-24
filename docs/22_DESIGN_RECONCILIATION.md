# 22. 확정 요구사항 ↔ 상세 설계 문서 대조

- 대상: `docs/00`, `docs/02`~`docs/20`, `configs/default.yaml`
- 기준: `requirements.json` (Q1~Q300 확정, 2026-12-24) 및 승인 원문 `2026_patentDB_PRD.md` (괄호 안 숫자는 원문 줄 번호)
- 이 문서는 대조 결과만 기록한다. 설계 문서 본문은 아직 수정하지 않았다.

## 요약

| 구분 | 건수 | 조치 |
|---|---:|---|
| A. 원문 확정으로 해소되는 설계 미확정 항목 | 17 | 설계 문서 반영 가능 |
| B. 원문으로 뒷받침되는 설계 제안(PROPOSED → 확정 후보) | 12 | 근거 Q 연결 후 확정 표기 가능 |
| C. 원문 근거가 없거나 원문과 다른 설계 제안 | 6 | 수정 또는 PROPOSED 유지 |
| D. 원문 내부 상충 또는 설계 누락 | 7 | **소유자 결정 필요** |
| E. 원문으로도 미해결 | 6 | Blocker 유지 |

## A. 원문 확정으로 해소되는 설계 미확정 항목

| 문서 | 현재 설계 문구 | 확정 요구사항 |
|---|---|---|
| 00 | 초기 범위 의미 Q65 대조 전 미확정 | Q65-A: 프로그램 개발 및 전체 데이터 구축을 포함한 1개월. Q50 1개월 이내 |
| 00 | (범위 미기재) | Q1-E 1,000만 건 이상, Q2-D 특정 기간 전체 수집, Q16-D 2020년 이후, Q17-B 공개일 기준, Q34-A 특허만 |
| 02, 07 | 실제 적재 시점 Q69 확인 필요 | Q69-D: Configuration으로 선택 |
| 04, 07 | 분할 연도 의미 미확정 / `partition_year_basis: null` | Q127-D: COUNTRY_YEAR의 연도 기준은 문헌 발행연도. Q131-D: 연도 미확인 문헌은 UNKNOWN 분할 후 재분류 |
| 05 | CPC role NULL은 제안안, Q61 확인 필요 | Q61-D: 전문 XML에서 구분을 확인한 후 저장 (아래 C-1 참조) |
| 05 | applicantCountry 확정 금지 | Q62-A: API에 명시된 출원인 국가만 저장 |
| 05 | assigneeName 확정 금지 | Q63-C: 확인 가능한 현재 권리자 |
| 05 | SerialNumber 확정 금지 | Q72-B: 문헌 고유 Serial Number인 경우에만 저장 (Q12-D와 함께 적용) |
| 06 | 삭제 청구항 Q60 확인 필요 | Q60-A: 삭제 청구항을 allClaims에 포함. Q256-D 검증 |
| 06 | briefSummary Q64 확인 필요 | Q64-D: 국가별 XML 구조에 따라 Mapping 규칙 설정 |
| 08 | 도면 확보 Q57~58 확인 필요 | Q57-B: KIPRIS XML에 도면 다운로드 경로 포함. Q58-A: USPTO 전문 XML에 이미지 다운로드 경로 포함. Q163-D 국가별 Drawing Adapter |
| 08 | PDF 정책 Q59 확인 필요 | Q59-C: PDF 임시 다운로드는 Configuration에서 선택. Q40: PDF 원본은 저장하지 않음 |
| 08 | Q68 확인 필요 | Q68-B: Text DB 먼저 구축, 이미지는 후속 수집 |
| 08 | (형식 미기재) | Q27-C 원본+PNG 저장, Q48 drawingPath는 PNG 경로, Q49 썸네일 기본 최대 1024px, Q28-B 대표도면 우선 |
| 03 | KIPRIS 호출 제한 미기재 | Q36 기본 40 requests/sec(설정 가능), Q37 일일 제한 없음, Q38-A PatentDB 전용 ID |
| 18 | Gate: 요구사항 원문, 분할 연도, 이미지/PDF 정책, 적재 시점 | 위 항목으로 해소. 나머지 Gate는 E 참조 |
| 19 | 나머지 요구사항은 원문 확보 후 연결 | Q1~Q300 근거 확보 완료. 추적성 연결 가능 |

## B. 원문으로 뒷받침되는 설계 제안

| 문서 | 설계 제안 | 근거 |
|---|---|---|
| 02 | SQLite 원장 + DuckDB 파생 분석 DB | Q121-D 역할 구분, Q122-A SQLite3가 Source of Truth, Q123-B SQLite3 적재 후 DuckDB 동기화 |
| 02 | 단일 writer, bounded queue | Q201-D 분할 DB별 Single Writer, Q195-D 영구 Queue + 제한된 메모리 Queue, Q196-D |
| 09 | outbox 기반 DuckDB 증분 동기화 | Q204-D 변경 이벤트 기반 증분 Batch, Q124-D, Q125-D 동기화 Queue |
| 10 | 80/95% quota 임계값 | Q190-D 권장 설정: 경고 80%(960,000), 제한 강화 90%(1,080,000), 신규 일반 요청 중지 95%(1,140,000) (13009~13011). Q80-E 기본 90% |
| 10 | 비밀값 환경변수 주입 | Q219-D OS Credential Store·환경변수·보호된 Secret 파일 |
| 11 | XXE, ZIP Slip/Bomb, 경로 이탈, SQLi, TLS, redirect allowlist | Q225~Q236 |
| 12 | 제한된 재시도, backoff, Retry-After | Q77-D 오류 유형별 재시도 + Exponential Backoff + Jitter + Retry-After, Q78-D 기본 5회 |
| 14 | pytest 기반 계층 테스트 | Q241-D, Q242-D, Q245-D Mock·Replay·Contract·Live 혼합 |
| 15 | 처리량·자원·파일 크기 측정 | Q208-D, Q209-D |
| 17 | 30일 계획 | Q50, Q65-A |
| 20 | Python 3.12, uv, pytest, SHA-256, Typer, Pydantic, lxml | Q271-D 3.12 기본, Q273-D uv, Q274-D pyproject, Q242-D, Q151/154-D SHA-256, Typer(17246), Pydantic(Q211 확정표 15495), lxml(14869) |
| 20 | HTTPX | 원문에는 `respx`(HTTPX Mock, 15630)만 명시. 간접 근거 |

## C. 원문 근거가 없거나 원문과 다른 설계 제안

1. **05 CPC role NULL**: Q61-D는 "전문 XML에서 구분을 확인한 후 저장"이다. NULL은 XML에서도 확인되지 않을 때만 쓸 수 있다. 현재 구현(README: "CPC role remains null pending Q61")은 무조건 NULL로 두므로 Q61-D와 다르다.
2. **10 안전 여유 10GB (`min_free_bytes: 10000000000`)**: 원문 9.2(19043~)는 5단계 기준이다. 15GB 이상 NORMAL, 10~15GB WARNING, 5~10GB RESTRICTED, 3~5GB CRITICAL(신규 대용량 작업 중지), 3GB 미만 EMERGENCY(안전 종료). 9.1 예산의 안전 여유는 12GB다. 단일 10GB 값은 원문 단계와 맞지 않는다.
3. **13 Job 상태 `SUCCEEDED/CANCELLED`**: 원문에 없는 상태명이다. 원문의 처리 상태는 PENDING→FETCHING→…→COMPLETED/PARTIAL/FAILED(1794~)이고, Q87-D는 단계별(수집·파싱·검증·적재·이미지) 상태를 개별 관리한다. 실행 상태는 RUNNING/PAUSED/STOPPING/STOPPED/FAILED(18179~)다.
4. **14 coverage 80%/핵심 90%**: 원문에 수치가 없다(`pytest-cov` 도구만 언급, 15627). PROPOSED로 유지한다.
5. **15 "40GB 사용 가능 가정"**: 원문 9.1은 50GB를 영역별로 배분한다(SQLite 10, DuckDB 5, 원본 5, 이미지 8, 백업 4, 임시 2, 로그 1, 프로그램 3, 안전 여유 12). 40GB 가정은 원문과 다르다.
6. **03 "다른 Endpoint는 추정 금지"**: 원문에는 다음 Endpoint가 있다. `https://api.uspto.gov/api/v1/patent/applications/search`, KIPRIS `patentFullTextFileInfo`(Q21 답변, 4362), `patentCpcInfo`, 기본 경로 `plus.kipris.or.kr/openapi/rest/`, `kipo-api/kipi/`. 현재 구현은 USPTO 경로를 비워 두었지만, USPTO search 경로는 원문 근거로 채울 수 있다.

## D. 원문 내부 상충 또는 설계 누락 (소유자 결정 필요)

결정 현황(2026-12-24, 전 항목 결정 완료):

| 상충 | 결정 | 재확인 | 대체/수정 | 영향 검토 |
|---|---|---|---|---|
| D-1 | DEC-001 MongoDB 유지 | Q15·Q52·Q54 | - | - |
| D-2 | DEC-002 저장 단위 Q3-C | Q3 | Q93 | Q82·Q135~Q137 |
| D-3 | DEC-003 세 DB 독립 적재 | Q15 | Q123 | Q122·Q124·Q125·Q204 |
| D-4 | DEC-006 SQLite3·DuckDB DB 파일 분할 | Q67 | Q29 | - |
| D-5 | DEC-005 Linux/WSL2 운영 | Q35·Q51 | Q272 | - |
| D-6 | DEC-004 Canonical 및 Raw 원본 삭제 없이 보존 | 원문 9.3(19070) | Q86 일부 수정(만료 원본 삭제 제외) | Q84·Q158 |
| D-7 | DEC-007 Specification Column JSON 타입 통일(abstract 포함) | Q9 | Q41 일부 수정(abstract도 JSON) | Q98·Q148 |

원문 9319행 이후(Phase 2, Q73~)는 "기존 PRD와 Q1~Q56 원문이 조회되지 않는다"(9325)는 전제로 작성되었다. 그래서 초기 확정 사항과 어긋나는 부분이 있다.

| # | 항목 | 초기 확정 | 후기 확정 | 설계 문서 현황 |
|---|---|---|---|---|
| D-1 | **MongoDB** | 원문 도입부 "세 곳 DB에 적재"(53~56), 국가코드별 Collection(109), Q15-F, Q52 단일 서버, Q54 Overflow Collection | 9319행 이후 MongoDB 언급 0건. 명시적 제외 결정 없음 | 00~20 어디에도 없음 |
| D-2 | 저장 단위 | Q3-C 출원번호당 한 Row에 공개·등록문헌 함께 저장 (+ "applicationNumber가 primary key") | Q93-C 출원·문헌 테이블 분리 + 관계 테이블, Q135/136 Application·Document Key | 04는 문헌 식별자 중심 |
| D-3 | DB 적재 방식 | Q15-F Canonical JSON 기준 세 DB에 독립 적재 | Q123-B SQLite3 적재 후 DuckDB 동기화, Q122-A SQLite3 Source of Truth | 02/09는 후기 방식 |
| D-4 | DB 파일 분할 | Q29-A DB 종류별 단일 파일 → v0.5에서 "Configuration 선택"으로 변경(6683) | Q67 COUNTRY_YEAR 기본값, Q127~Q133 | 07은 COUNTRY_YEAR (후기와 일치. 변경 경위만 기록 필요) |
| D-5 | 운영 OS | Q35-C Linux Server, Q51 WSL2 Ubuntu(Host Windows, 8308) | Q272-D Windows 우선 개발 및 Linux 호환 | README는 Windows PowerShell 기준 |
| D-6 | 원본 자동 삭제 | 원문 9.3 운영 기본값 "원본 데이터 자동 삭제: 금지"(19070), AGENTS.md "원본 삭제 금지" | Q86-D 저장공간 부족 시 "보존기간 만료 원본 삭제" 허용 | 08은 "원본 삭제 금지" |
| D-7 | 명세서 저장 형식 | Q9-B SQLite 명세서 Column은 문단번호 포함 JSON String, Q41 abstract는 String·나머지 JSON Object | Q98-E Plain Text + HTML + 원본 XML, Q148-D 문단·Section 기반 저장 | 04/07 미기재 |

## E. 원문으로도 미해결 (Blocker 유지)

1. USPTO quota 초기화 시점과 다른 API 그룹 한도: 원문에도 "추가 확인 필요"로 남아 있다(9595).
2. 실제 API 인증, HTTPS 지원 여부(KIPRIS 샘플은 http)와 실제 연결 검증.
3. 해외 국가별 API 명세: Q70-D에 따라 US/KR 구축 이후 검토한다.
4. 전체 USPTO XML과 실제 이미지·화학구조 파일: 원문에는 샘플만 있다.
5. 전체 승인 DDL: 원문에는 설계 수준 스키마가 있지만 `migrations/`는 최소 후보 상태다. 상세 대조는 별도 작업이 필요하다.
6. Golden Dataset 합계 오류(125 vs 120): 이번 대조 범위 밖이다.
