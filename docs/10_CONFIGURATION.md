# 환경설정

- `configs/default.yaml`, `schemas/config.schema.json`. YAML 기본 + Typed Configuration [Q211-D], 기본·환경·기능·국가별 분리 [Q212-D], 환경 Development·Test·Benchmark·Production [Q215-D]. Production 기본 비활성.
- 현재 값: `partition_mode: COUNTRY_YEAR` [Q67], `partition_year_basis: DOCUMENT_PUBLICATION_YEAR` [Q127-D], `uspto_documents_weekly_limit: 1200000` [Q71], `quota_reset: null` (원문 미확인).
- 저장공간 (원문 9.2): 15GB 이상 NORMAL, 10~15GB WARNING, 5~10GB RESTRICTED(선택적 수집 제한), 3~5GB CRITICAL(신규 대용량 작업 중지), 3GB 미만 EMERGENCY(안전 종료). 구현: `core.disk_level`이 5단계를 판정하고 `doctor`가 `disk_level`을 보고한다. 단계별 대응(수집 제한·중지·안전 종료)은 당분간 구현하지 않고 보고만 한다(소유자 결정 2026-12-24). RESTRICTED의 "선택적", CRITICAL의 "대용량" 범위가 원문에 정의되어 있지 않다. 쓰기 가드는 기존 `min_free_bytes` 10GB를 유지한다.
- 저장공간 예산 (원문 9.1): SQLite3 10GB, DuckDB 5GB, 원본 XML·JSON 5GB, 이미지 8GB, 백업 4GB, 임시·Cache 2GB, 로그 1GB, 프로그램 3GB, 안전 여유 12GB.
- Quota 임계값 80/90/95% [Q190-D].
- 비밀값: OS Credential Store·환경변수·보호된 Secret 파일 [Q219-D], dotenv 환경변수 (원문 13).

## 관련 확정 요구사항 (등록부 발췌)

- [Q85-D] 데이터 저장공간 부족 시 처리: 경고·수집 중단 임계값을 각각 설정 가능
- [Q213-D] 설정값 적용 우선순위: 다단계 설정 병합 및 명시적 우선순위
- [Q214-D] 설정 병합 방식: Deep Merge 및 자료형별 병합 규칙
- [Q216-D] 설정값 검증: Schema·자료형·범위·상호 의존성 검증
- [Q217-D] 설정 변경 적용 시점: 설정 유형별 적용 시점 구분
- [Q218-D] 설정 버전 및 Migration: 독립 Schema Version·Migration·백업
- [Q220-D] Secret Reference 표현 방식: Provider별 Secret Reference
- [Q221-D] 인증정보 암호화 및 파일 보호: OS 보안 저장소 우선·필요 시 표준 암호화
- [Q222-D] 다중 API Key 관리: Credential Registry 및 인증 범위별 호출량 관리
- [Q297-D] SSD 저장공간 관리: 동적 용량 관리·임계치·안전 중지·정리 정책
