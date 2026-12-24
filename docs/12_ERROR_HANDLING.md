# 오류 처리

- 401/403 인증 실패, 429 제한, 5xx 일시 장애, malformed 응답, disk full, DB lock 구분. 오류 코드 registry 참조.
- 재시도: 오류 유형별 + Exponential Backoff + Jitter + Retry-After [Q77-D], API·오류 유형별 설정, 기본 5회 [Q78-D].
- 최종 실패는 실패 전용 Queue와 재처리 기능 [Q79-D]. 호출 한도 도달 시 해당 API만 일시 중지, 복구 후 자동 재개 [Q81-D].
- 인증 오류는 인증 범위별 작업 중지·알림·재개 [Q223-D]. 응답 지연·429·503 기반 호출량 조절 [Q194-D].
