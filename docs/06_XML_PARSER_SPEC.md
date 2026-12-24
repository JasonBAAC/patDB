# XML 파서

- Mixed content와 tail 순서 유지. claim-text 중첩, claim-ref, figref, chemistry, img, sub/sup, table, list, PI, ID/IDREF 보존 [Q102~Q116]. 원본 바이트 별도 보관 [DEC-004].
- 삭제 청구항은 allClaims에 포함 [Q60-A], 삭제·비연속 번호 검증 [Q256-D].
- briefSummary는 국가별 XML 구조에 따라 Mapping 규칙 설정 [Q64-D]. 국가별 Section 원본 명칭과 공통 유형 모두 저장 [Q100-C].
- 문단: 원본 문단 ID·번호·순서 저장 [Q101-D]. 미정의 태그는 텍스트 추출 + 원본 구조 보존 + 로그 [Q105-D].
- 대용량은 파일 크기 기반 DOM·Streaming 자동 선택 [Q198-D]. 국가별 파서 버전 저장 [Q118-D].
- 보안: XXE·Entity Expansion·외부 리소스 금지, 크기 제한 [Q227-D].

## 관련 확정 요구사항 (등록부 발췌)

- [Q99-D] 명세서 Section 분리 방식: 모든 Section과 하위 Section을 계층형으로 저장
- [Q117-D] 이미지 파일 미확보 시 처리: 이미지 누락 표시 + 텍스트 저장 + 이미지 별도 재처리 Queue 등록
- [Q119-D] 데이터 무결성 검증: C + 청구항·도면·화학식 참조 무결성 검증
