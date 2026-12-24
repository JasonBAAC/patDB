# 보안

- XXE·Entity Expansion [Q227-D], Zip Bomb·Path Traversal·Symlink [Q229-D], 파일 Magic Bytes·크기·격리 [Q230-D], SQL Injection [Q231-D], 경로·파일명 [Q235-D], 외부 프로그램 실행 제한 [Q236-D].
- HTTPS 기본·인증서 검증 [Q225-D], Domain·Scheme·Port·Redirect 검증 [Q226-D].
- 실제 전송 `api.HttpTransport`: HTTPS + 인증서 검증 기본 [Q225-D], HTTP는 `http_exceptions`에 명시한 Host만(현재 `plus.kipris.or.kr`, 원문 Endpoint가 http이고 HTTPS 지원 미확인), 등록 Host·Scheme·Port 고정, Redirect 미추적, 경로 이탈 거부 [Q226-D]. 다운로드 URL은 `plus.kipris.or.kr` 기본 Port의 `/openapi/fileToss.jsp?arg=`만 허용. `Client`는 `live=True`로 명시해야 실제 전송을 받으며, CLI `collect-kr`은 `--live`와 1~100 범위의 `--limit`을 요구하며 `--repeat`으로 100건 이하 배치를 반복한다 [DEC-012]. Production 비활성 유지. 인증키는 `KIPRIS_ACCESS_KEY` 환경변수에서만 읽음 [DEC-010]. 인증키와 `arg`는 Manifest·Report에 기록하지 않음(테스트로 확인).
- 인증정보: 로그·오류·DB·Manifest·설정 Snapshot 통합 마스킹 [Q224-D]. HTTP 샘플 URL로 실제 비밀 전송 금지.
- 감사·보안 로그 분리 [Q238-D]. Dependency 버전 고정·Lock File·취약점 검사 [Q239-D].

## 관련 확정 요구사항 (등록부 발췌)

- [Q232-D] SQLite3 및 DuckDB 접근 권한: 모듈별 접근 정책·Read-only 연결·OS 권한
- [Q233-D] 데이터베이스 및 파일 암호화: OS 저장장치 암호화 우선·추가 암호화 선택 지원
- [Q234-D] HTML 렌더링 보안: Allowlist Sanitization·CSP·외부 리소스 차단
- [Q237-D] 설정 변경 이력 및 실행 Snapshot: 변경 이력·설정 Hash·Job별 Snapshot
- [Q240-D] 보안 정책 위반 및 복구: 위험도별 격리·중지·감사·승인 기반 복구
