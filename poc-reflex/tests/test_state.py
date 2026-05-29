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


if __name__ == "__main__":
    raise SystemExit(pytest.main([__file__, "-q"]))
