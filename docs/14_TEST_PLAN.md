# 테스트 계획

- pytest 기반 [Q242-D], 다계층 독립 실행 [Q241-D], 전체 격리 [Q244-D]. API는 Mock·Replay·Contract·Live 혼합 [Q245-D].
- Golden Dataset: 국가·문헌 유형·복잡도·예외 유형별 [Q246-D], 단계적 확대 [Q247-D]. 후보: US12674003 XML, KIPRIS CPC 응답 샘플 (원문 15448).
- 검증 범위 Q249~Q263, Fault Injection [Q265-D], 강제 종료 복구 [Q266-D], 보안 [Q268-D], Release Gate [Q270-D].
- coverage 80%/핵심 90% 목표는 원문 근거 없음 (PROPOSED).

## 관련 확정 요구사항 (등록부 발췌)

- [Q243-D] 테스트 디렉터리 구조: 계층·데이터 소스·Fixture별 분리
- [Q248-D] 테스트 데이터 및 기대 결과 관리: 원본·기대 결과·Hash·검증 이력 통합 관리
- [Q264-D] 데이터 완전성 및 품질 평가: 다차원 Data Quality 평가 및 상태 관리
- [Q267-D] 성능 및 장시간 안정성 테스트: Benchmark·Stress·Soak·회귀 테스트
- [Q269-D] 테스트 자동화 및 결과 관리: 자동 실행·Report·이력·회귀 비교
