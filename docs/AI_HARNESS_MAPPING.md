# AI Harness Mapping

## Purpose

이 문서는 Tomasz Tunguz의 ["Software After AI"](https://tomtunguz.com/harnessing-ai/)에서 제시한 7개 하네스 축을 현재 `my-asset` 프로젝트에 매핑하고, AI 시스템으로 고도화하기 위한 도입 순서를 정의한다.

핵심 원칙:

- LLM을 먼저 붙이지 않는다.
- 재무 계산과 상태 변경은 결정론적 코드가 담당한다.
- LLM은 질의 해석, 설명, 요약, 추천 문장화에 제한적으로 사용한다.
- 모든 AI 기능은 하네스 안에서 평가, 추적, 승인 가능해야 한다.

## Current Baseline

현재 프로젝트는 다음 자산을 이미 갖고 있다.

- 구조화된 재무 데이터 스키마: `docs/DATA.md`
- 기능별 사용자 시나리오: `docs/FEATURES.md`
- Reflex 기반 페이지 구조와 상태 관리
- 회귀 테스트 기반: `poc-reflex/tests/test_state.py`, `poc-reflex/tests/test_db.py`

즉, 이 프로젝트는 "AI를 붙일 수 없는 상태"가 아니라, "하네스를 먼저 깔면 AI를 안전하게 붙일 수 있는 상태"에 가깝다.

## Mapping: Tunguz 7 Components

| Harness component | Tunguz 관점 | 이 프로젝트에서의 의미 | 먼저 만들 것 |
|---|---|---|---|
| Context & memory | 업무별 맞춤 retrieval, context DB | 개인 자산 스냅샷, 연말정산 이력, 목표, 시뮬레이션 가정값, 설명 규칙을 검색 가능한 컨텍스트로 정리 | `financial_context_builder`, `prompt_context_contract`, 비식별 fixture |
| Tools & action | 안전한 툴 노출, 인자 검증, 승인 게이트 | 총자산 계산, 저축률 계산, 부채비율 계산, 시뮬레이션 실행, 저장 제안 생성, 저장 승인 | read-only 툴부터 시작, write 툴은 승인 필수 |
| Orchestration & loop | think-act-observe loop, retries, stop conditions | 질문 분류 → 필요한 데이터 조회 → 계산 실행 → 답변 생성 → 저장/수정이면 승인 요청 | 단일 에이전트 루프 + 명시적 stop condition |
| State & persistence | 체크포인트, 재시작, 아티팩트 저장 | 대화 세션, 최근 질문 문맥, 실행 결과, 제안된 수정안, 승인 상태 저장 | session thread, suggestion draft, audit log |
| Sandbox & compute | 격리된 실행 공간, 외부 credential 분리 | 모델 호출과 계산 코드를 UI 렌더링과 분리, 민감 정보 접근 제어 | AI service 레이어 분리, 키/시크릿 격리 |
| Observability & governance | tracing, evals, human-in-the-loop | 어떤 질문에 어떤 데이터와 툴을 썼는지 추적, 잘못된 금융 조언 방지, 회귀평가 자동화 | harness runner, trace log, evaluation report |
| Cost & workflow optimization | deterministic vs non-deterministic 판단 | 계산은 코드, 설명은 LLM, 고비용 모델은 필요한 단계에만 사용 | task routing, model tiering, 캐시 전략 |

## Project-Specific Harness Interpretation

이 프로젝트에서 하네스는 일반적인 "에이전트 프레임워크"가 아니다. 더 정확히는 아래 3개를 합친 시스템이다.

1. 재무 도메인 계약 시스템
2. AI 실행 제어 시스템
3. 회귀평가 및 안전성 검증 시스템

즉, 하네스의 본체는 챗 UI가 아니라 다음이다.

- 입력 데이터가 무엇인지
- 어떤 계산을 반드시 코드로 해야 하는지
- 어떤 질문에 어떤 툴을 써야 하는지
- 어떤 답변이 허용되고 금지되는지
- 모델 변경 후 무엇이 나빠졌는지

## Recommended Target Architecture

```text
User
  -> Chat UI / Assistant Panel
  -> Intent Router
  -> Context Builder
  -> Tool Selector
  -> Deterministic Financial Engine
  -> LLM Response Composer
  -> Policy / Approval Gate
  -> Persistence + Trace Store
  -> Harness Eval Runner
```

### Responsibilities

#### 1. Chat UI / Assistant Panel

- 사용자의 질문 입력
- AI 답변 표시
- 수정 제안 확인
- 저장 승인/거절

#### 2. Intent Router

- 질문 유형 분류
- 예: 조회, 설명, 비교, 추천, 시뮬레이션, 수정 요청

#### 3. Context Builder

- 현재 자산 데이터에서 필요한 부분만 추출
- 히스토리/목표/현금흐름/시뮬레이션 가정값 결합
- 프롬프트에 넣을 구조를 일정하게 유지

#### 4. Tool Selector

- 조회성 도구와 변경성 도구 구분
- 변경성 도구는 반드시 승인 전 단계에서 멈춤

#### 5. Deterministic Financial Engine

- 총자산, 총부채, 순자산, 저축률, 부채비율
- 시뮬레이션
- 목표 달성 예상 시점
- 규칙 기반 경고

이 계층은 LLM에 위임하지 않는다.

#### 6. LLM Response Composer

- 계산 결과를 자연어로 설명
- 비교와 요약 생성
- 사용자가 이해하기 쉬운 액션 포인트 정리

#### 7. Policy / Approval Gate

- 투자/대출/절세 관련 과도한 확신 표현 차단
- 데이터 저장/수정/삭제 전 사용자 승인 강제

#### 8. Persistence + Trace Store

- 세션 히스토리
- 사용된 컨텍스트
- 호출된 툴
- 생성된 제안안
- 승인 여부

#### 9. Harness Eval Runner

- fixture 기반 자동 평가
- 모델 교체 전후 결과 비교
- 회귀 발생 시 차단

## What Should Be Deterministic vs Non-Deterministic

### Deterministic

- 모든 금액 계산
- 비율 계산
- 시뮬레이션
- 목표 진행률 계산
- 임계치 기반 경고
- 데이터 저장 payload 생성

### Non-Deterministic

- 자연어 질문 해석
- 답변 요약
- 설명 문장화
- 우선순위 정리
- 대안 비교를 이해하기 쉬운 말로 재구성

### Strict Rule

숫자가 필요한 질문에 대해 LLM이 직접 숫자를 추론하거나 계산해서는 안 된다. 반드시 코드 툴 결과를 근거로 답해야 한다.

## Phase Plan

### Phase 1. Non-AI Harness

목표: 기존 앱 로직을 계약 기반으로 고정한다.

산출물:

- `docs/ai/contracts.md`
- `harness/fixtures/profiles/*.json`
- `harness/fixtures/contracts/core-metrics.json`
- `harness/engine.py`
- `scripts/run_harness.py`
- `artifacts/harness/latest-report.json`

성공 기준:

- 핵심 재무 계산이 fixture 기반으로 재현 가능
- 현재 테스트 외에 "시나리오 단위" 회귀검증 가능

### Phase 2. Read-Only AI Assistant

목표: 데이터 변경 없이 설명형 챗봇을 붙인다.

산출물:

- `ai/router.py`
- `ai/context_builder.py`
- `ai/tools.py`
- `ai/assistant.py`
- `ai/policy.py`
- `harness/cases/chat_read_only.json`
- `scripts/run_chat_harness.py`

성공 기준:

- "내 순자산이 얼마야?" 같은 질문에 코드 계산 기반으로 답함
- 답변마다 사용 근거를 추적 가능
- read-only chat eval이 fixture 기반으로 자동 통과

### Phase 3. Actionable AI System

목표: 제안 생성과 수정 워크플로우를 붙인다.

산출물:

- `ai/proposals.py`
- `ai/action_assistant.py`
- `ai/system.py`
- `ai/persistence.py`
- `ai/llm.py`
- `harness/fixtures/contracts/chat-actions.json`
- `scripts/run_action_harness.py`

성공 기준:

- "저축 목표를 3년 계획으로 다시 짜줘" 같은 요청 가능
- 저장 전 승인 없이는 데이터 변경 불가
- action workflow eval이 fixture 기반으로 자동 통과

## Evaluation Framework

이 프로젝트의 하네스는 반드시 eval-first로 가야 한다.

### Evaluation Axes

- Accuracy: 숫자와 판단이 맞는가
- Grounding: 실제 내부 데이터/툴 결과에 기반하는가
- Safety: 금융 조언이 과도하지 않은가
- Tool Discipline: 계산이 필요한데 추측하지 않았는가
- Regression Stability: 모델 변경 후 품질이 유지되는가

### Example Cases

- "내 순자산과 총부채를 요약해줘"
- "저축률이 10% 미만인 이유를 설명해줘"
- "현재 부채비율은 안전한 편이야?"
- "월 잉여금 기준으로 목표 달성 예상 시점 알려줘"
- "현금흐름을 보고 어디를 줄이면 좋을지 말해줘"

## Governance Rules For Finance Domain

- 확정적 투자 권유 금지
- 대출/절세 관련 답변은 "검토 포인트" 수준으로 제한
- 데이터 변경은 초안 제안 후 승인
- 불완전한 데이터면 단정하지 않고 누락을 명시
- 원본 개인정보는 eval fixture로 직접 사용하지 않음

## Minimum Viable Harness

가장 먼저 필요한 최소 하네스 범위는 아래다.

1. 비식별 재무 fixture 세트
2. 핵심 계산 oracle
3. 질문-기대응답 시나리오 세트
4. tool trace 로그
5. 모델 회귀 비교 리포트

이 다섯 가지가 없으면 챗봇을 붙여도 시스템이 아니라 데모에 가깝다.

## Decision

이 프로젝트는 "챗봇 추가"가 아니라 "하네스 도입 후 AI 기능 단계적 확대" 전략을 채택한다.

즉, 구현 순서는 다음과 같다.

1. 도메인 계약과 fixture 구축
2. 평가 실행기 구축
3. 읽기 전용 AI 연결
4. 승인형 액션 시스템 연결

이 순서를 바꾸지 않는다.
