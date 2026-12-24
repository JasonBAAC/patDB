# 시스템 구조

CLI → Orchestrator → Provider Adapter → Raw Storage → Parser → Normalizer → Validator → Persistence → Sync. 논리 흐름이며 실제 적재 시점은 Q69 확인 필요. SQLite 원장 및 DuckDB 파생 분석 DB, 단일 writer와 bounded queue는 제안안이다.
