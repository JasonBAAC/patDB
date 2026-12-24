# XML 파서

- Mixed content와 tail 순서 유지. claim-text 중첩, claim-ref, figref, chemistry, img, sub/sup, table, list, PI, ID/IDREF 보존 [Q102~Q116]. 원본 바이트 별도 보관 [DEC-004].
- 삭제 청구항은 allClaims에 포함 [Q60-A], 삭제·비연속 번호 검증 [Q256-D].
- briefSummary는 국가별 XML 구조에 따라 Mapping 규칙 설정 [Q64-D]. 국가별 Section 원본 명칭과 공통 유형 모두 저장 [Q100-C].
- 문단: 원본 문단 ID·번호·순서 저장 [Q101-D]. 미정의 태그는 텍스트 추출 + 원본 구조 보존 + 로그 [Q105-D].
- 대용량은 파일 크기 기반 DOM·Streaming 자동 선택 [Q198-D]. 국가별 파서 버전 저장 [Q118-D].
- 보안: XXE·Entity Expansion·외부 리소스 금지, 크기 제한 [Q227-D].
- KIPRIS XML (원문 KR-XML-001~014): 선언된 Encoding으로 엄격 복호화(EUC-KR 선언은 상위 집합인 CP949로 복호화: 실측 2026-12-25 6건에 CP949 전용 글자, WHATWG Encoding 표준도 EUC-KR 라벨을 windows-949로 처리), 선언과 실제 Byte 불일치·이미 손상된 텍스트(U+FFFD) 거부(001). Stylesheet 미로딩(002), Comment 무시(003), `<br/>`→줄바꿈(004), 문단·청구항 `num` 보존(005·006), 발명의 명칭 원문 보존(007), 초록과 대표도면 분리(008), 하위 Section XML 보존(009), `patcit` 추출(010), IPC는 CPC와 구분해 role 없이 보존(014). Root는 `KR_OpenPatent`(공개특허)와 `KR_RegisterPatent`(등록특허, 실제 응답에서 확인)만 허용하고(013), 그 밖의 Root(정정공보 등)는 거부한다. 본문은 `PatentCAFDOC` 또는 PCT 국내단계 문헌의 `PCTPatentCAFDOC`(실측 2026-12-25, 49건, 하위 구조 동일 + `sequence-list-doc`·`non-patent-literature`) 중 정확히 하나. 그 밖의 최상위 요소(`KR_QRCodeInformation`, `authority-correction` 등)는 `other_elements`에 XML 그대로 보존.
- KIPRIS Test Fixture: 출원 1020140083007의 실제 등록공보·공개공보 응답 Byte(`kr_register_patent_1020140083007.xml`, `kr_open_patent_1020140083007.xml`), 원문 9095행이 Fixture로 지정한 실제 응답 원본 Byte(`tests/fixtures/kr_open_patent_1020140022331.xml`, sha256 `6d390d8b…`)와 합성 EUC-KR 파일(`kr_open_patent_synthetic.xml`). 실제 파일 파싱 결과가 원문 9075~9095 표(번호·날짜·청구항 2·도면 7·대표도면 i0008·문단 0001~0048·초록 0001a)와 일치함을 테스트로 고정. 응답은 `response.text`가 아닌 원본 Byte(`response.content`)로 저장해야 한다(텍스트 재복호화 시 한글 손실 확인됨).

## 관련 확정 요구사항 (등록부 발췌)

- [Q99-D] 명세서 Section 분리 방식: 모든 Section과 하위 Section을 계층형으로 저장
- [Q117-D] 이미지 파일 미확보 시 처리: 이미지 누락 표시 + 텍스트 저장 + 이미지 별도 재처리 Queue 등록
- [Q119-D] 데이터 무결성 검증: C + 청구항·도면·화학식 참조 무결성 검증
