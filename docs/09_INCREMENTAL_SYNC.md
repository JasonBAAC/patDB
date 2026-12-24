# 증분 동기화

SQLite outbox event_id 기준 DuckDB 적용. DuckDB 데이터 변경 및 applied_events 기록을 동일 트랜잭션에 수행. 재시도 시 applied_events 확인. 파티션별 진행 위치 관리. SQLite 원장으로 재구축 가능하도록 설계. 제안안.
