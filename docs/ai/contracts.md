# Financial Harness Contracts

## Purpose

이 문서는 `my-asset` 하네스의 결정론적 계약을 정의한다. AI 계층은 이 계약 위에서만 동작해야 하며, 숫자 계산 결과를 직접 추론해서는 안 된다.

관련 구현:

- 엔진: `harness/engine.py`
- fixture: `harness/fixtures/profiles/*.json`
- 계약 파일: `harness/fixtures/contracts/core-metrics.json`
- 실행기: `scripts/run_harness.py`

## Deterministic Contract Surface

다음 항목은 반드시 코드로 계산한다.

| Category | Contract keys |
|---|---|
| Snapshot totals | `total_savings`, `total_real_estate_value`, `total_real_estate_equity`, `total_investments`, `total_pension`, `total_loans`, `total_assets_gross`, `net_worth` |
| Cashflow | `total_income`, `total_expense`, `monthly_surplus`, `savings_rate_pct` |
| Risk | `debt_ratio_pct`, `credit_line_usage_pct`, `weighted_avg_loan_rate` |
| Derived metrics | `monthly_loan_payment`, `estimated_monthly_interest`, `real_estate_appreciation`, `investment_profit`, `investment_return_rate`, `annual_dividend` |
| Pension | `monthly_pension_contribution`, `annual_pension_contribution` |
| Alerts | `R03_CREDIT_LINE_USAGE_HIGH`, `R15_OWNER_RESIDENT_MORTGAGE`, `DEBT_RATIO_OVER_50`, `SAVINGS_RATE_UNDER_10`, `MONTHLY_SURPLUS_NEGATIVE` |
| Projection | `final_year`, `final_net_worth`, `final_real_net_worth` |

## Formula Rules

### Snapshot

- `total_savings = sum(savings[].amount)`
- `total_real_estate_value = sum(real_estate[].market_value)`
- `total_real_estate_equity = sum(real_estate[].market_value - real_estate[].loan_balance)`
- `total_investments = sum(investments[].quantity * investments[].current_price)`
- `total_pension = sum(pension[].balance)`
- `total_loans = sum(loans[].balance)`
- `total_assets_gross = total_savings + total_real_estate_value + total_investments + total_pension`
- `net_worth = total_assets_gross - total_loans`

### Cashflow

- `total_income = sum(cashflow.income.values())`
- `total_expense = sum(cashflow.expense.values())`
- `monthly_surplus = total_income - total_expense`
- `savings_rate_pct = monthly_surplus / total_income * 100`, 단 `total_income == 0` 이면 `0.0`

### Risk

- `debt_ratio_pct = total_loans / total_assets_gross * 100`, 단 `total_assets_gross == 0` 이면 `0.0`
- `credit_line_usage_pct = balance / credit_limit * 100` for first `마이너스통장`, 단 한도 없으면 `0.0`
- `weighted_avg_loan_rate = sum(balance * interest_rate) / total_loans`, 단 `total_loans == 0` 이면 `0.0`

### Projection

초기값:

- `savings = total_savings`
- `investments = total_investments + total_pension`
- `real_estate = total_real_estate_value`
- `loans = total_loans`
- `cf_savings = cashflow.expense["저축"]`
- `cf_invest = cashflow.expense["투자"]`

연도별 갱신:

- `savings = savings * (1 + savings_return) + cf_savings * 12`
- `investments = investments * (1 + investment_return) + cf_invest * 12`
- `real_estate = real_estate * (1 + real_estate_appreciation)`
- `loans = max(0, loans - 12_000_000)`
- `net_worth = savings + investments + real_estate - loans`
- `real_net_worth = net_worth / ((1 + inflation) ** year_offset)`

## AI Boundary Rules

- LLM은 위 계약값을 직접 계산하지 않는다.
- LLM은 계산 결과를 요약하거나 설명할 수만 있다.
- 계약값이 없는 질문은 먼저 어떤 툴/계산이 필요한지 분해한다.
- 저장/수정/삭제 요청은 별도 승인 흐름 없이는 실행하지 않는다.

## Fixture Policy

- 원본 개인정보를 그대로 넣지 않는다.
- 비식별 synthetic fixture만 사용한다.
- fixture는 최소한 정상/고부채/희소입력 3종을 유지한다.

## Regression Policy

모델, 프롬프트, 툴 라우터, 저장 로직을 변경하기 전에 `scripts/run_harness.py`가 통과해야 한다. 이 하네스가 깨진 상태에서는 AI 계층 변경을 배포하지 않는다.
