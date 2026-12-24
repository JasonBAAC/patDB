# 장애 복구

- 상태는 수집·파싱·검증·적재·이미지 처리 단계별로 개별 관리 [Q87-D]. 원문 처리 상태: PENDING, FETCHING, FETCHED, PARSING, PARSED, VALIDATED, LOADING, COMPLETED, PARTIAL, FAILED (원문 1794). 실행 상태: RUNNING, PAUSED, STOPPING, STOPPED, FAILED (원문 18179).
- 구현 상태명은 유지하고 원문 상태와의 대응만 기록한다 (소유자 결정 2026-12-24, ADR 참조). 대응은 PROPOSED:

| 구현 (`core.State`, `operations.tasks`) | 원문 대응 |
|---|---|
| PENDING | PENDING (처리 대기) |
| RUNNING | RUNNING (정상 실행) / 처리 중 단계(FETCHING·PARSING·LOADING) |
| SUCCEEDED | COMPLETED (전체 적재 완료) |
| FAILED | FAILED |
| PAUSED | PAUSED (일시 중지) |
| CANCELLED | STOPPED (정상 종료) |
| (없음) | STOPPING, FETCHED, PARSED, VALIDATED, PARTIAL: 구현에 대응 상태 없음 |
- 비정상 종료 후 체크포인트와 개별 특허 상태 기준으로 미완료만 재시작 [Q76-D]. 개별 특허 재다운로드·재파싱·재검증·재적재·이미지 재처리 [Q90-D].
- Heartbeat 15초, 만료 120초, 정상 종료 대기 120초 (원문 9.3). 단계별 Graceful Shutdown [Q210-D].
- 복구: Job·문헌·Partition·DB·전체 선택 복구 [Q294-D]. 외부 API exactly-once는 보장하지 않는다.
