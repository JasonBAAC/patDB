# XML 파서

- Mixed content와 tail 순서 유지. claim-text 중첩, claim-ref, figref, chemistry, img, sub/sup, table, list, PI, ID/IDREF 보존 [Q102~Q116]. 원본 바이트 별도 보관 [DEC-004].
- 삭제 청구항은 allClaims에 포함 [Q60-A], 삭제·비연속 번호 검증 [Q256-D].
- briefSummary는 국가별 XML 구조에 따라 Mapping 규칙 설정 [Q64-D]. 국가별 Section 원본 명칭과 공통 유형 모두 저장 [Q100-C].
- 문단: 원본 문단 ID·번호·순서 저장 [Q101-D]. 미정의 태그는 텍스트 추출 + 원본 구조 보존 + 로그 [Q105-D].
- 대용량은 파일 크기 기반 DOM·Streaming 자동 선택 [Q198-D]. 국가별 파서 버전 저장 [Q118-D].
- 보안: XXE·Entity Expansion·외부 리소스 금지, 크기 제한 [Q227-D].
- KIPRIS XML (원문 KR-XML-001~014): 선언된 Encoding으로 엄격 복호화, 선언과 실제 Byte 불일치·이미 손상된 텍스트(U+FFFD) 거부(001). Stylesheet 미로딩(002), Comment 무시(003), `<br/>`→줄바꿈(004), 문단·청구항 `num` 보존(005·006), 발명의 명칭 원문 보존(007), 초록과 대표도면 분리(008), 하위 Section XML 보존(009), `patcit` 추출(010), IPC는 CPC와 구분해 role 없이 보존(014). Root는 `KR_OpenPatent`(공개특허, 013)만 허용하며, 등록공보 Root는 원문에서 확인되지 않아 거부한다.
- KIPRIS Test Fixture는 실제 샘플 구조를 따른 합성 EUC-KR 파일(`tests/fixtures/kr_open_patent_synthetic.xml`). 제공된 실제 파일은 한글이 이미 손상되어(U+FFFD) 파서가 거부하며, 저장소에 포함하지 않는다.

## 관련 확정 요구사항 (등록부 발췌)

- [Q99-D] 명세서 Section 분리 방식: 모든 Section과 하위 Section을 계층형으로 저장
- [Q117-D] 이미지 파일 미확보 시 처리: 이미지 누락 표시 + 텍스트 저장 + 이미지 별도 재처리 Queue 등록
- [Q119-D] 데이터 무결성 검증: C + 청구항·도면·화학식 참조 무결성 검증
