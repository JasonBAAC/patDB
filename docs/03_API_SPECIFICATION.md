# API 명세

원문 Endpoint Registry (원문 6754~6780). 원문에 "확인 필요"로 남은 Endpoint는 추정하지 않는다.

| Service ID | Endpoint | Method | 인증 | 응답 |
|---|---|---|---|---|
| KIPRIS_KR_OPEN_DATE | `openDateSearchInfo` | GET | accessKey | XML |
| KIPRIS_KR_BIBLIO_DETAIL | `http://plus.kipris.or.kr/kipo-api/kipi/patUtiModInfoSearchSevice/getBibliographyDetailInfoSearch` (원문 6973) | GET | ServiceKey | XML |
| KIPRIS_KR_FULLTEXT_INFO | `http://plus.kipris.or.kr/openapi/rest/patUtiModInfoSearchSevice/patentFullTextFileInfo` [Q21] | GET | accessKey | XML |
| KIPRIS_KR_CPC | `http://plus.kipris.or.kr/openapi/rest/patUtiModInfoSearchSevice/patentCpcInfo` [Q55-KR-CPC] | GET | accessKey | XML |
| KIPRIS_KR_FILE_DOWNLOAD | `fileToss.jsp` | GET | arg 기반 URL | Binary/XML |
| USPTO_APPLICATION_SEARCH | `https://api.uspto.gov/api/v1/patent/applications/search` (원문 7411) | POST | x-api-key | JSON |
| USPTO_GRANT_XML | `grantDocumentMetaData.fileLocationURI` | GET | 확인 필요 | XML |
| USPTO_PUBLICATION_XML | `pgpubDocumentMetaData.fileLocationURI` | GET | 확인 필요 | XML |
| USPTO_GRANT_SEARCH, USPTO_INCREMENTAL_SEARCH | 검색 API 재사용 검토 | POST | x-api-key | JSON |

- 확인 필요(원문): KIPRIS 등록일·Family·변동·정정 API, `openDateSearchInfo` 기본 경로, USPTO XML 다운로드 인증, USPTO 이미지 다운로드·정정 API.
- USPTO 검색 필드: `applicationMetaData.earliestPublicationDate` (`earlistPublicationDate` 금지) [Q55-US-FIX].
- KIPRIS: 기본 40 requests/sec, 설정 가능 [Q36], 일일 제한 없음 [Q37], PatentDB 전용 ID [Q38-A]. ID 기준 초당 50건 이상 시 이용제한 (원문 4378).
- USPTO: Patent File Wrapper Documents API 그룹 주간 1,200,000회 [Q71]. 경고 80%(960,000), 제한 강화 90%(1,080,000), 신규 일반 요청 중지 95%(1,140,000) [Q190-D][Q80-E]. 초기화 시점은 원문에서도 미확인 (원문 9595).
- 제한 구현: Token Bucket 및 기간별 호출량 제한 [Q189-D], 전체·국가·API 그룹·Endpoint별 동시 요청 제한 [Q188-D].
- HTTPS 기본·인증서 검증 [Q225-D]. KIPRIS 샘플은 http이므로 운영 전 HTTPS 지원 확인 필요. 인증키는 로그·샘플 URL에 기록 금지.
- KR 수집 구현(`kr_pipeline`, 2026-12-24): `openDateSearchInfo`(openDate·docsStart·accessKey) → 특허(출원번호 앞 `10`)만 선별(원문 4.3) → `patentFullTextFileInfo`(applicationNumber·accessKey) → 모든 전문파일 항목의 `path`를 원본 Byte로 다운로드 (실측 2026-12-24: 실제 요소 이름은 `response/body/items/fullTextFileInfo`, 원문 9.3 샘플의 `filePathInfo`도 허용. 한 출원에 같은 docName 2건, path는 `http://plus.kipris.or.kr/openapi/fileToss.jsp?arg=`)(`fileToss.jsp?arg=`) → `parse_kipris`. 문헌 유형은 XML 내용으로 판정, 응답 순서로 판정하지 않음(원문 9.4). 파싱 가능한 전문이 없으면 DEFERRED(원문 5.2), 일부만 파싱되면 파싱된 문헌은 저장하고 PARTIAL로 두어 다음 실행에서 재시도. 실측: 출원 1020140083007의 전문파일 2건은 등록공보(KR_RegisterPatent)와 공개공보(KR_OpenPatent)였고, 등록공보가 먼저 왔다. Pagination(실제 API 실측 2026-12-24, openDate 20150903, Total 526): docsStart는 1부터 세는 Record 위치, Page당 30건, SearchStartNumber는 docsStart-1을 반환(docsStart=1이면 1). 다음 docsStart = docsStart + 반환 건수, 반환된 SearchStartNumber가 규칙과 다르면 거부. 같은 공개일 전체 Discovery(18 Page, 526건, 중복 0, 특허 511·실용신안 15) 실측 통과, 반복·빈 Page·전체 건수 변경·전체 건수 초과는 거부(K-DISC-001~008). 호출 간격 기본 초당 10건(PROPOSED, 원문 한도 초당 50건 미만). 인증키 환경변수는 `KIPRIS_ACCESS_KEY` [DEC-010]. 수집은 한 배치 최대 100건, `--repeat`이면 미완료 출원 전체를 배치로 이어서 수집(한 실행에서 출원당 1회 시도, 배치마다 진행 상황을 stderr로 출력) [DEC-012]. KIPRIS HTTPS 지원 여부는 미확인이라 HTTP 예외 유지.

## 관련 확정 요구사항 (등록부 발췌)

- [Q7] KIPRIS Plus에서 현재 사용 가능한 API 상품은 무엇인가요?: API 명세서(특허/실용 등록공보)는 다음과 같다
- [Q56] 실제 명세서 전문 XML 제공: Q56의 **KIPRIS Plus 실제 명세서 전문 XML 예시**를 확인했습니다.
- [Q187-D] HTTP Client 관리: 데이터 소스별 Connection Pool 및 Keep-Alive
- [Q191-D] KIPRIS Plus 호출 제한: 서비스·API·인증키별 제한 및 사용량 기록
- [Q192-D] API 호출량 집계 기준: 전체 시도·성공·실패·재시도·차감 추정량 구분
- [Q193-D] HTTP Timeout 설정: 연결·읽기·전체 요청·파일 다운로드별 Timeout
- [Q228-D] JSON 및 API 응답 검증: 응답 크기·Schema·자료형·오류 응답 통합 검증
