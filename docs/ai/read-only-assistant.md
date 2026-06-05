# Read-Only Assistant

## Purpose

`ai/` 패키지는 하네스 위에서 동작하는 읽기 전용 금융 보조 계층이다. 이 계층은 아직 외부 LLM에 의존하지 않으며, 하네스 규율을 먼저 강제하기 위해 다음 흐름으로 구성된다.

```text
message
  -> router
  -> context builder
  -> read-only tool
  -> policy gate
  -> response
```

## Modules

- `ai/router.py`
  질문을 `snapshot_summary`, `cashflow_diagnosis`, `debt_risk_review`, `projection_summary`, `advisory_summary` 중 하나로 라우팅한다.
- `ai/context_builder.py`
  `harness.engine.build_snapshot_summary()`를 호출해 grounding context를 만든다.
- `ai/tools.py`
  각 intent에 대응하는 읽기 전용 응답용 도구를 제공한다.
- `ai/policy.py`
  권고성 답변에 금융 도메인 정책 문구를 추가한다.
- `ai/assistant.py`
  전체 오케스트레이션을 담당한다.
- `ai/llm.py`
  read/write 공통 표현 계층의 모델 어댑터 경계를 제공한다.

## Invariants

- 계산은 `harness/engine.py`만 사용한다.
- assistant는 snapshot을 변경하지 않는다.
- advisory 응답도 저장/수정/삭제를 직접 실행하지 않는다.
- response는 항상 grounding context와 alert 결과에 기반한다.

## Evaluation

- deterministic engine eval: `python3 scripts/run_harness.py`
- read-only chat eval: `python3 scripts/run_chat_harness.py`
- scenario replay eval: `python3 scripts/run_replay_harness.py`
- single query debug:

```bash
python3 scripts/ask_assistant.py \
  --fixture harness/fixtures/profiles/balanced_profile.json \
  --message "내 순자산이 얼마야?" \
  --current-year 2026
```

## Next Step

외부 LLM을 붙일 때도 이 레이어를 우회하지 않는다. 현재도 `ai/llm.py` 경계를 통해 read/write 응답을 선택적으로 polish할 수 있으며, 기본값은 `DeterministicAdapter`다.

즉, LLM은 계산 엔진을 대체하지 않고, 하네스 위의 표현 계층으로만 진입해야 한다.
