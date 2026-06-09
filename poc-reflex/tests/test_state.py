"""State 계산 var + 입력 coercion + CRUD 이벤트 테스트."""

import pytest

from poc_reflex.state import State, _coerce, _to_float, _to_int


def make_state() -> State:
    return State(_reflex_internal_init=True)


# ─── coercion 헬퍼 ───
def test_to_int():
    assert _to_int("1000") == 1000
    assert _to_int("") == 0
    assert _to_int(None) == 0
    assert _to_int("abc") == 0
    assert _to_int("3.9") == 3


def test_to_float():
    assert _to_float("3.8") == 3.8
    assert _to_float("") == 0.0
    assert _to_float("x") == 0.0


def test_coerce_by_field_type():
    assert _coerce("savings", "amount", "100") == 100
    assert _coerce("savings", "interest_rate", "3.8") == 3.8
    assert _coerce("savings", "product", "신한") == "신한"  # 비숫자 필드는 문자열 보존


# ─── 합계/비율 ───
def test_total_savings():
    st = make_state()
    st.savings = [{"amount": 1000}, {"amount": 500}, {"amount": "0"}]
    assert st.total_savings == 1500


def test_net_worth():
    st = make_state()
    st.savings = [{"amount": 1000}]
    st.loans = [{"balance": 300}]
    assert st.net_worth == 700


def test_debt_ratio_no_assets_is_zero():
    st = make_state()
    assert st.debt_ratio_pct == 0.0


def test_investment_profit_and_return():
    st = make_state()
    st.investments = [{"quantity": 10, "current_price": 50, "purchase_price": 30}]
    assert st.total_investments == 500
    assert st.investment_profit == 200
    assert round(st.investment_return_rate, 2) == 66.67


def test_investment_return_divide_by_zero():
    st = make_state()
    st.investments = [{"quantity": 0, "current_price": 0, "purchase_price": 0}]
    assert st.investment_return_rate == 0.0


def test_credit_line_usage():
    st = make_state()
    st.loans = [{"type": "마이너스통장", "credit_limit": 100, "balance": 70}]
    assert st.credit_line_usage_pct == 70.0


def test_alert_count_flags_high_credit_usage():
    st = make_state()
    st.loans = [{"type": "마이너스통장", "credit_limit": 100, "balance": 80}]
    assert st.alert_count >= 1


# ─── CRUD 이벤트 ───
def test_add_and_delete_savings():
    st = make_state()
    st.savings = []
    st.add_savings()
    assert len(st.savings) == 1
    assert st.unsaved is True
    st.delete_savings(0)
    assert len(st.savings) == 0


def test_update_savings_coerces_numeric():
    st = make_state()
    st.savings = [{"amount": 0, "interest_rate": 0.0, "product": ""}]
    st.update_savings(0, "amount", "5000")
    st.update_savings(0, "interest_rate", "3.5")
    st.update_savings(0, "product", "청년적금")
    assert st.savings[0]["amount"] == 5000
    assert st.savings[0]["interest_rate"] == 3.5
    assert st.savings[0]["product"] == "청년적금"


def test_set_scenario_applies_preset():
    st = make_state()
    st.set_scenario("낙관")
    assert st.simulation["investment_return"] == 10.0
    assert st.sim_scenario == "낙관"


def test_set_sim_marks_custom():
    st = make_state()
    st.set_sim("inflation", "4.0")
    assert st.simulation["inflation"] == 4.0
    assert st.sim_scenario == "사용자 정의"


def test_set_income_updates_total_and_surplus():
    st = make_state()
    st.cashflow = {"income": {"급여": 0}, "expense": {"식비": 1000}}
    st.set_income("급여", "3000")
    assert st.total_income == 3000
    assert st.monthly_surplus == 2000


def test_assistant_read_only_message_appends_history():
    st = make_state()
    st.savings = [{"amount": 1000000}]
    st.loans = [{"balance": 300000}]
    st.cashflow = {"income": {"급여": 1000000}, "expense": {"생활비": 500000}}
    st.assistant_input = "내 순자산이 얼마야?"
    st.send_assistant_message()
    assert len(st.assistant_messages) == 2
    assert st.assistant_messages[0]["role"] == "user"
    assert st.assistant_messages[1]["role"] == "assistant"
    assert "₩700,000" in st.assistant_messages[1]["content"]


def test_assistant_write_flow_requires_approval_then_marks_unsaved():
    st = make_state()
    st.cashflow = {"income": {"급여": 4000000}, "expense": {"저축": 800000}}
    st.assistant_input = "저축을 120만원으로 변경해"
    st.send_assistant_message()
    assert st.assistant_pending_proposal["new_value"] == 1200000
    assert st.cashflow["expense"]["저축"] == 800000
    st.assistant_approve()
    assert st.cashflow["expense"]["저축"] == 1200000
    assert st.unsaved is True
    assert st.assistant_pending_proposal == {}


def test_assistant_simulation_proposal_summary():
    st = make_state()
    st.simulation = {"investment_return": 7.0}
    st.assistant_quick_prompt("투자수익률을 8%로 변경해")
    assert "투자수익률" in st.assistant_pending_summary
    assert "7.0% -> 8.0%" in st.assistant_pending_summary


# ─── 시뮬레이션 / 이력 reactive vars ───
def test_sim_projection_spans_years():
    st = make_state()
    st.savings = [{"amount": 1_000_000}]
    st.simulation = {"savings_return": 3.0, "investment_return": 5.0,
                     "real_estate_appreciation": 2.0, "inflation": 2.0, "years": 10}
    # 시작 연도 + 10년 = 마지막 연도가 시작보다 10 큼
    assert st.sim_final_year - st._sim_rows[0]["연도"] == 10
    assert len(st._sim_rows) == 11


_SAMPLE_HISTORY = {
    "2023": {"income": {"salary": 40_000_000, "bonus": 0, "total": 42_000_000},
             "deductions": {"national_pension": 1_000_000, "health_insurance": 800_000, "employment_insurance": 200_000},
             "spending": {"credit_card": 10_000_000, "debit_card": 0, "cash_receipt": 0, "total": 10_000_000},
             "expenses": {"insurance_premium": 600_000, "medical": 200_000, "donation": 0},
             "tax": {"determined": 500_000, "refund_amount": 100_000, "smb_youth_reduction": 0}},
    "2024": {"income": {"salary": 44_000_000, "bonus": 0, "total": 46_000_000},
             "deductions": {"national_pension": 1_100_000, "health_insurance": 900_000, "employment_insurance": 220_000},
             "spending": {"credit_card": 12_000_000, "debit_card": 0, "cash_receipt": 0, "total": 12_000_000},
             "expenses": {"insurance_premium": 700_000, "medical": 300_000, "donation": 0},
             "tax": {"determined": 600_000, "refund_amount": 150_000, "smb_youth_reduction": 0}},
}


def test_history_metrics_and_flags():
    st = make_state()
    st.history_data = _SAMPLE_HISTORY
    assert st.has_history is True
    m = st.history_metrics
    assert m["latest_year"] == "2024"
    assert m["income"] == "₩46,000,000"
    assert m["cum_income"] == "₩88,000,000"


def test_net_worth_proxy_label():
    st = make_state()
    st.history_data = _SAMPLE_HISTORY
    assert st.has_net_worth_proxy is True
    assert "누적 흑자" in st.net_worth_delta_label


# ─── F0 신뢰도: 편집 시 '확인됨' 스탬프 (trust_stamp) ───
def test_update_stamps_confirmed_meta(monkeypatch):
    """사용자가 필드를 편집하면 _meta에 source=확인됨, updated_at=오늘이 찍힌다."""
    import poc_reflex.state as state_mod

    monkeypatch.setattr(state_mod, "_today_str", lambda: "2026-06-05")
    st = make_state()
    st.savings = [{"amount": 0}]
    st.update_savings(0, "amount", "1000")
    assert st.savings[0]["amount"] == 1000  # 기존 coercion 무회귀
    assert st.savings[0]["_meta"]["amount"] == {"source": "확인됨", "updated_at": "2026-06-05"}


def test_update_stamps_confirmed_across_domains(monkeypatch):
    """6개 도메인 모두 공유 헬퍼로 동일하게 스탬프된다 (대표로 loans 확인)."""
    import poc_reflex.state as state_mod

    monkeypatch.setattr(state_mod, "_today_str", lambda: "2026-06-05")
    st = make_state()
    st.loans = [{"interest_rate": 0.0}]
    st.update_loans(0, "interest_rate", "3.8")
    assert st.loans[0]["interest_rate"] == 3.8
    assert st.loans[0]["_meta"]["interest_rate"]["source"] == "확인됨"


# ─── F0 신뢰도: 요약 computed vars (trust_summary) ───
def test_trust_summary_counts_and_issues(monkeypatch):
    """누락/오래됨/미확인 카운트와 trust_issues 리스트가 정확하다."""
    import poc_reflex.state as state_mod

    monkeypatch.setattr(state_mod, "_today_str", lambda: "2026-06-05")
    st = make_state()
    st.loans = [{
        "balance": 1_000, "interest_rate": 3.8, "maturity_date": "",
        "_meta": {
            "balance": {"source": "미확인", "updated_at": "2026-06-01"},
            "interest_rate": {"source": "미확인", "updated_at": "2026-06-01"},
        },
    }]
    st.real_estate = [{
        "market_value": 500_000_000, "acquired_date": "2020-01-01",
        "_meta": {
            "market_value": {"source": "확인됨", "updated_at": "2026-01-01"},  # >30d → 오래됨
            "acquired_date": {"source": "확인됨", "updated_at": "2026-06-01"},  # 신선
        },
    }]
    assert st.trust_missing_count == 1       # loans.maturity_date
    assert st.trust_stale_count == 1         # real_estate.market_value
    assert st.trust_unconfirmed_count == 2   # loans.balance, loans.interest_rate
    assert len(st.trust_issues) == 4
    issue = next(x for x in st.trust_issues if x["field"] == "maturity_date")
    assert issue["domain"] == "loans" and issue["status"] == "누락" and issue["label"]


# ─── F0 신뢰도: load_from_db 마이그레이션 통합 (load) ───
def test_load_from_db_backfills_meta(monkeypatch):
    """로드 시 _meta 없는 데이터에 '미확인' 시드가 백필된다."""
    import poc_reflex.state as state_mod

    monkeypatch.setattr(state_mod, "_today_str", lambda: "2026-06-05")
    monkeypatch.setattr(
        state_mod.backend, "get_data",
        lambda: {"savings": [{"amount": 1_000, "maturity_date": ""}]},
    )
    monkeypatch.setattr(state_mod.backend, "get_history", lambda: {})
    st = make_state()
    st.load_from_db()
    assert st.savings[0]["_meta"]["amount"] == {"source": "미확인", "updated_at": "2026-06-05"}
    # 빈 필수 필드는 시드 안 됨 → 파생 누락 유지
    assert "maturity_date" not in st.savings[0]["_meta"]


if __name__ == "__main__":
    raise SystemExit(pytest.main([__file__, "-q"]))
