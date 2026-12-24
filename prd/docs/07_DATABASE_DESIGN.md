# DB 설계

두 DB 모두 COUNTRY_YEAR. migrations의 DDL은 실행 가능한 최소 설계 후보이며 전체 승인 스키마 아님. 특허 revision과 outbox 동일 SQLite 트랜잭션 제안. partition_year 정의 확인 전 운영 적재 금지.
