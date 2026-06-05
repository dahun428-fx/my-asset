# Action Workflow

## Purpose

읽기 전용 보조 계층 위에 승인형 쓰기 워크플로우를 추가한다. 이 계층의 목적은 LLM이나 규칙 엔진이 직접 데이터를 저장하지 못하게 하고, 항상 `proposal -> approval -> apply` 흐름을 강제하는 것이다.

## Components

- `ai/proposals.py`
  자연어 변경 요청을 구조화된 proposal로 변환한다.
- `ai/persistence.py`
  승인 대기 proposal과 trace를 파일 기반으로 저장한다.
- `ai/action_assistant.py`
  proposal 생성, 승인, 취소를 담당한다.
- `ai/system.py`
  읽기/쓰기 흐름을 하나의 진입점에서 오케스트레이션한다.
- `ai/llm.py`
  표현 계층용 모델 어댑터 경계를 제공한다.

## Invariants

- snapshot은 proposal 단계에서 직접 바뀌지 않는다.
- proposal은 session 단위로 저장된다.
- 승인 전에는 원본 snapshot이 유지된다.
- 적용 후에는 trace가 반드시 남는다.
- 모델 호출은 표현 계층에서만 허용된다.

## Execution Modes

### Read mode

```text
message -> router -> context -> read-only tool -> response
```

### Write mode

```text
message -> proposal parser -> pending proposal store -> approval gate -> apply -> trace
```

## Evaluation

- action harness: `python3 scripts/run_action_harness.py`
- full deterministic harness: `python3 scripts/run_harness.py`
- read-only chat harness: `python3 scripts/run_chat_harness.py`

## Current Proposal Surface

현재 제안 가능한 필드는 아래다.

- `cashflow.income.급여`
- `cashflow.expense.저축`
- `cashflow.expense.투자`
- `cashflow.expense.생활비`
- `cashflow.expense.주거비`
- `simulation.savings_return`
- `simulation.investment_return`
- `simulation.real_estate_appreciation`
- `simulation.inflation`
- `simulation.years`

그리고 canonical structured command로 더 넓은 surface를 제안할 수 있다.

- `update savings[0].amount 30000000`
- `update goals[0].monthly_contribution 700000`
- `update loans[1].balance 10000000`

이 범위는 여전히 intentionally narrow 하다. 먼저 승인형 하네스 자체를 검증한 뒤, 이후 자산/부채/목표 영역으로 확장한다.

## LLM Boundary

`ai/llm.py`는 모델을 선택적으로 붙일 수 있는 경계다. 기본값은 `DeterministicAdapter`이며, 외부 모델이 없어도 하네스는 모두 동작해야 한다.

외부 모델을 붙일 때도 아래를 바꾸지 않는다.

1. 계산은 `harness/engine.py`
2. proposal 생성은 규칙/검증 코드
3. 저장은 승인 후만 가능
4. 모델은 초안 응답을 다듬는 역할만 수행
