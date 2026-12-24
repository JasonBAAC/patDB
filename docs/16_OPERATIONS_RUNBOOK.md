# 운영

- 운영 환경: Linux/WSL2 Ubuntu [DEC-005]. 스케줄은 OS Scheduler 우선 [Q282-D].
- 절차: doctor → config validate → collect --dry-run → 소량 수집 → db verify → report. Preflight Check [Q279-D]. 명령은 구현 예정.
- 원문 9.3 기본값: 저장공간 검사 60초, 관리 DB·변경 Partition 백업 매일, 전체 무결성 검사 매주, 자동 업데이트·자동 Migration 비활성, 외부 알림 기본 비활성, 원본 데이터 자동 삭제 금지, 인증정보 일반 백업 제외.
- 로그: 구조화 JSON + 관리 DB 요약 [Q88-D], 기본 30일 [Q89-D]. 장애 시 신규 작업 중단, 원본 보존, 백업 복원 검증 전 파괴적 작업 금지.

## 관련 확정 요구사항 (등록부 발췌)

- [Q275-D] 배포 형태: 초기 소스코드·Wheel 지원 및 추후 실행파일·Container 확장
- [Q276-D] 사용자 인터페이스: CLI 우선 및 GUI·Web UI 확장 가능 구조
- [Q277-D] CLI 명령어 체계: 수집·관리·검증·운영 전체 Subcommand 체계
- [Q278-D] 초기 설정 방식: Setup Wizard 및 비대화형 초기화 동시 지원
- [Q280-D] CLI 실행 결과 및 반환 코드: 표준 반환 코드·구조화 출력·로그·Job ID
- [Q281-D] 운영 실행 모드: 수동·정기·증분·복구·유지보수 실행
- [Q284-D] 중복 실행 및 프로세스 잠금: 작업·국가·Partition·쓰기 자원별 잠금
- [Q285-D] 백그라운드 실행 및 프로세스 관리: Foreground·Background·Supervisor 통합 관리
- [Q286-D] 운영 상태 모니터링: Job·Worker·API·DB·Storage 통합 모니터링
- [Q287-D] 운영 상태 표시 방식: Terminal Dashboard·JSON·운영 Report
- [Q288-D] API 사용량 및 Rate Limit 운영: Provider·API Group·기간별 Quota 통합 관리
- [Q289-D] 운영 알림 방식: 이벤트 기반 알림 및 채널별 Adapter
- [Q290-D] 운영 장애 심각도 및 대응 정책: 심각도·영향 범위·자동 복구·승인 정책
- [Q291-D] 백업 대상: 데이터 중요도 및 재생성 가능성 기반 계층형 백업
- [Q292-D] 백업 생성 방식: DB별 안전한 Snapshot·Manifest·Hash 검증
- [Q293-D] 백업 주기 및 보존 기간: 저장공간 기반 계층형 백업 및 보존 정책
- [Q295-D] 프로그램 업데이트 및 버전 관리: 독립 버전 관리 및 검증된 업데이트·Rollback
- [Q298-D] 로그 Rotation 및 데이터 보존: 로그 유형별 Rotation·압축·보존·감사 정책
- [Q299-D] 정기 유지보수 및 운영 문서: 자동 유지보수·검증·재처리·운영 Runbook
- [Q288-D] API 사용량 및 Rate Limit 운영: Provider·API Group·기간별 Quota 통합 관리
