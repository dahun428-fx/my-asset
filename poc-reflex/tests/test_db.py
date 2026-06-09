"""db.py 매퍼 라운드트립 테스트 (Mongo 불필요 — 순수 dict↔doc 변환만 검증).

특히 한때 저장 시 유실되던 대출 필드(credit_limit/is_owner_resident/maturity_years)를
회귀 방지로 고정한다.
"""

from poc_reflex import backend  # noqa: F401 — 리포 루트를 sys.path에 올린다

import db


def test_loan_round_trip_preserves_all_fields():
    item = {
        "type": "마이너스통장",
        "institution": "신한",
        "principal": 0,
        "balance": 5_000_000,
        "interest_rate": 5.5,
        "monthly_payment": 0,
        "repayment_type": "만기일시",
        "maturity_date": "2030-01-01",
        "acquired_date": "2025-01-01",
        "credit_limit": 30_000_000,
        "is_owner_resident": True,
        "maturity_years": 15,
        "note": "x",
    }
    back = db._doc_to_loan(db._loan_to_doc(item, "u_test"))
    for key in (
        "type", "institution", "principal", "balance", "interest_rate",
        "monthly_payment", "repayment_type", "credit_limit",
        "is_owner_resident", "maturity_years", "note",
    ):
        assert back[key] == item[key], f"loan field lost: {key}"
    assert back["maturity_date"] == "2030-01-01"
    assert back["acquired_date"] == "2025-01-01"


def test_savings_round_trip():
    item = {
        "type": "정기예금", "institution": "국민", "product": "직장인적금",
        "amount": 1_000_000, "interest_rate": 3.2, "maturity_date": "2026-12-31", "note": "",
    }
    back = db._doc_to_savings(db._savings_to_doc(item, "u"))
    for key in ("type", "institution", "product", "amount", "interest_rate"):
        assert back[key] == item[key], key
    assert back["maturity_date"] == "2026-12-31"


def test_investment_round_trip():
    item = {
        "type": "ETF", "name": "S&P500", "purchase_date": "2024-01-01",
        "purchase_price": 10_000, "quantity": 50, "current_price": 13_000,
        "annual_dividend": 20_000, "note": "",
    }
    back = db._doc_to_investment(db._investment_to_doc(item, "u"))
    for key in ("type", "name", "purchase_price", "quantity", "current_price", "annual_dividend"):
        assert back[key] == item[key], key


def test_pension_round_trip():
    item = {
        "type": "개인형 IRP", "institution": "미래에셋", "product": "IRP",
        "balance": 8_000_000, "monthly_contribution": 300_000,
        "expected_payout_age": 60, "note": "",
    }
    back = db._doc_to_pension(db._pension_to_doc(item, "u"))
    for key in ("type", "institution", "product", "balance", "monthly_contribution", "expected_payout_age"):
        assert back[key] == item[key], key


def test_real_estate_round_trip():
    item = {
        "type": "아파트", "location": "서울", "acquired_date": "2019-01-01",
        "purchase_price": 400_000_000, "market_value": 480_000_000,
        "deposit_received": 0, "monthly_rent": 0, "loan_balance": 180_000_000, "note": "",
    }
    back = db._doc_to_real_estate(db._real_estate_to_doc(item, "u"))
    for key in ("type", "location", "purchase_price", "market_value", "deposit_received", "monthly_rent", "loan_balance"):
        assert back[key] == item[key], key
    assert back["acquired_date"] == "2019-01-01"


def test_goal_round_trip():
    item = {
        "name": "내집마련", "target_amount": 100_000_000,
        "current_amount": 30_000_000, "monthly_contribution": 1_000_000,
        "target_date": "2030-01-01",
    }
    back = db._doc_to_goal(db._goal_to_doc(item, "u", 1))
    for key in ("name", "target_amount", "current_amount", "monthly_contribution"):
        assert back[key] == item[key], key
    assert back["target_date"] == "2030-01-01"


# ─── F0 신뢰도: _meta 사이드카가 save↔load 라운드트립에서 보존돼야 한다 ───
_META = {"amount": {"source": "확인됨", "updated_at": "2026-06-05"}}


def test_meta_survives_round_trip_all_domains():
    """모든 도메인 매퍼가 _meta 사이드카를 저장·복원해야 한다(소실 시 신뢰도 영속 불가)."""
    cases = [
        (db._savings_to_doc, db._doc_to_savings, {"amount": 1, "_meta": _META}, ("u",)),
        (db._real_estate_to_doc, db._doc_to_real_estate, {"market_value": 1, "_meta": _META}, ("u",)),
        (db._investment_to_doc, db._doc_to_investment, {"quantity": 1, "current_price": 1, "_meta": _META}, ("u",)),
        (db._pension_to_doc, db._doc_to_pension, {"balance": 1, "_meta": _META}, ("u",)),
        (db._loan_to_doc, db._doc_to_loan, {"balance": 1, "_meta": _META}, ("u",)),
        (db._goal_to_doc, db._doc_to_goal, {"target_amount": 1, "_meta": _META}, ("u", 1)),
    ]
    for to_doc, to_dict, item, extra in cases:
        back = to_dict(to_doc(item, *extra))
        assert back.get("_meta") == _META, f"{to_doc.__name__} dropped _meta"
