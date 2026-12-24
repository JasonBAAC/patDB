# 오류 처리

401/403 인증 실패, 429 제한, 5xx 일시 장애, malformed 응답, disk full, DB lock 구분. 재시도는 제한된 횟수 및 backoff, Retry-After 적용. 오류 코드 registry 참조.
