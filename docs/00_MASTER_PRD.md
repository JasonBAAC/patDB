# Master PRD

근거 표기: [Qn] 확정 요구사항, [DEC-nnn] 소유자 결정, (원문 n) 승인 원문 줄, PROPOSED 원문 근거 없는 설계 제안. 우선순위: 승인 원문 > Master PRD > Register(`01`) > ADR(`20`) > 상세 설계.

- 목적: 특허 본문 정보(text, image)를 DB화하여 RAG DB·Graph DB 등 특허 Task의 기본자료로 활용 (원문 2).
- 소스: USPTO ODP(US), KIPRIS Plus(KR 및 해외) (원문 9~12). 초기 US·KR 검증 후 JP·CN·EP·WO 확장 [Q5], 해외 API는 US/KR 구축 이후 검토 [Q70-D].
- 범위: 1,000만 건 이상 [Q1-E], 특정 기간 전체 수집 [Q2-D], 2020년 이후 [Q16-D], 공개일 기준 [Q17-B], 특허만 [Q34-A], 원문 언어만 [Q6-A].
- 저장 단위: 출원번호(applicationNumber, PK) 기준 하나의 Row에 공개·등록문헌 함께 저장 [Q3-C][DEC-002]. 등록문헌 우선, 없으면 공개문헌 [Q4-D].
- DB: SQLite3·DuckDB·MongoDB 세 DB [Q15][DEC-001]. Canonical JSON을 기준으로 각각 독립 적재 [Q15-F][DEC-003]. SQLite3·DuckDB는 COUNTRY_YEAR 파일 분할 [Q67][DEC-006].
- 보존: Raw 원본과 Canonical은 삭제 없이 보존 [DEC-004].
- 운영: Linux/WSL2 Ubuntu [Q35-C][Q51][DEC-005], SSD 여유 50GB [Q66].
- 일정: 프로그램 개발 및 전체 데이터 구축을 포함한 1개월 [Q50][Q65-A].
- 상태: Production NOT READY. 남은 Blocker는 `OPEN_ISSUES.md`, 대조 결과는 `21`·`22` 참조.

## 관련 확정 요구사항 (등록부 발췌)

- [Q300-D] 최종 PRD 및 개발 산출물 체계: 통합 PRD·개발 명세·Schema·테스트·AI 개발 지침 패키지
