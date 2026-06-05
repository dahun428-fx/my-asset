# Harness Operations

## Command Set

하네스 운영 기준 명령은 아래 네 개다.

- deterministic contract suite
  - `python3 scripts/run_harness.py`
- read-only chat suite
  - `python3 scripts/run_chat_harness.py`
- action workflow suite
  - `python3 scripts/run_action_harness.py`
- scenario replay suite
  - `python3 scripts/run_replay_harness.py`
- full suite
  - `python3 scripts/run_full_harness.py`
- provider mode check
  - `python3 scripts/check_provider.py`

## Artifacts

실행 후 아래 아티팩트가 생성된다.

- `artifacts/harness/latest-report.json`
- `artifacts/harness/chat-report.json`
- `artifacts/harness/action-report.json`
- `artifacts/harness/replay-report.json`
- `artifacts/harness/full-report.json`
- `artifacts/harness/traces.jsonl`
- `artifacts/harness/pending_actions/*.json`

## Operational Rules

- 모델, 프롬프트, 라우터, proposal 규칙, 저장 로직을 바꾸기 전에 full suite를 통과시킨다.
- 승인형 워크플로우 변경 시 `action-report.json`과 trace artifact를 함께 본다.
- 배포 전에는 root test suite와 `poc-reflex` test suite를 모두 통과시킨다.

## Current Maturity

현재 하네스는 아래를 충족한다.

1. 결정론적 재무 엔진
2. fixture 기반 회귀 계약
3. read-only chat harness
4. approval-gated write harness
5. trace / pending proposal persistence
6. optional LLM adapter boundary
7. Reflex 앱 내 assistant panel 연동
8. 최근 trace와 provider mode 가시화

아직 미완인 부분은 "실제 UI/서비스 경계에 연결된 실운영형 모델 호출"과 "더 넓은 도메인 쓰기 surface"다. 따라서 운영상으로는 하네스 기반 아키텍처는 갖췄지만, 액션 범위는 intentionally narrow 하다.
