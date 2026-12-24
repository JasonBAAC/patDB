# 장애 복구

Job 상태: PENDING → RUNNING → SUCCEEDED/FAILED/PAUSED/CANCELLED. PAUSED 또는 재시도 가능 FAILED → PENDING. worker lease 만료 시 재할당. commit 직후 장애는 outbox/applied_events 대조. 외부 API exactly-once 보장 안 함.
