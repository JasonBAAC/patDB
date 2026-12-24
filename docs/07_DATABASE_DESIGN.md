# DB 설계

- 세 DB: SQLite3(운영·조회), DuckDB(분석) [Q121-D], MongoDB [DEC-001]. Canonical JSON 기준 독립 적재 [DEC-003].
- SQLite3·DuckDB 파일 분할 [DEC-006], 기본 COUNTRY_YEAR [Q67]. 연도 기준은 문헌 발행연도 [Q127-D]. 파일명은 국가코드_연도 + 별도 스키마 버전 [Q128-D]. 최초 적재 시 생성 [Q129-C]. Partition Registry [Q130-D]. UNKNOWN 분할 [Q131-D]. 통합 조회 [Q132-D].
- SQLite3 저장소(`storage.Store`)는 출원번호 키 [DEC-008]로 Row를 관리한다. `document_key` 컬럼명은 유지하되 값은 출원번호 키다. `store_meta.key_scheme=APPLICATION_NUMBER`가 없는 기존 문헌 키 Partition은 열지 않고 거부하며, 변환하거나 삭제하지 않는다 (소유자 결정 2026-12-24).
- DB 종류별 단일 파일 [Q29-A]은 대체됨 (원문 v0.5에서 Configuration 선택으로 변경, 원문 6683).
- MongoDB: 국가코드(KR, US 등)별 Collection, Document 단위 적재 (원문 109). 초기 단일 서버 [Q52]. 16 MiB 초과 시 별도 Overflow Collection [Q54].
- SQLite3: 문헌 단위 원자성 Batch 트랜잭션 [Q144-D], WAL [Q202-D], FTS5 [Q147-D], 바이너리는 외부 파일시스템 [Q149-D].
- 삭제: 논리 삭제 기본 [Q143-D]. Raw 원본과 Canonical은 삭제하지 않는다 [DEC-004].
- Migration: 버전별 사전 검증·복구·이력 [Q150-D][Q296-D]. `migrations/`의 DDL은 최소 후보이며 승인된 전체 스키마가 아니다.

## 관련 확정 요구사항 (등록부 발췌)

- [Q126-D] 데이터베이스 재구성 기능: 전체·국가·연도·테이블 단위 재구성
- [Q133-D] 분할 방식 변경 지원: 분할 모드 변경 및 검증 가능한 Migration 지원
- [Q145-D] Batch 적재 크기: 설정 가능한 Batch 크기 및 메모리 제한
- [Q146-D] 데이터베이스 인덱스 정책: 필수 인덱스 및 선택적 분석 인덱스 구분
- [Q203-D] SQLite3 Batch 적재: 문헌 원자성 유지·건수·용량·시간 기반 Batch
- [Q205-D] DuckDB 메모리 및 Thread 설정: RAM·CPU 기반 자동 설정 및 수동 Override
