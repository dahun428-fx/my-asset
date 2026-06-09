"""
MongoDB 연결 + JSON ↔ DB 매퍼 레이어.

app.py가 사용하던 dict 구조(data.json)와 같은 모양을 유지하면서
실제 저장소는 MongoDB로 옮긴다.

핵심:
- get_data(user_id) → 기존 data.json과 동일한 dict 반환
- save_data(user_id, data) → 컬렉션별로 분산 저장
- get_history(user_id) → 기존 history.json과 동일한 dict 반환
"""
from __future__ import annotations

import hashlib
import os
import uuid
from datetime import datetime, timedelta, timezone
from functools import lru_cache
from pathlib import Path

from dotenv import load_dotenv
from pymongo import MongoClient
from pymongo.database import Database

load_dotenv()

KST = timezone(timedelta(hours=9))
DB_NAME = os.getenv("MONGODB_DB", "myasset")
MONGODB_URI = os.getenv("MONGODB_URI")
USER_NAME = os.getenv("USER_NAME", "정다훈")


# ──────────────────────────────────────────────
# 연결
# ──────────────────────────────────────────────
@lru_cache(maxsize=1)
def get_client() -> MongoClient:
    if not MONGODB_URI:
        raise RuntimeError("MONGODB_URI 환경변수가 없습니다. .env 확인.")
    return MongoClient(MONGODB_URI, serverSelectionTimeoutMS=10_000)


def get_db() -> Database:
    return get_client()[DB_NAME]


def make_user_id(name: str) -> str:
    name_hash = hashlib.sha256(name.encode("utf-8")).hexdigest()[:12]
    det_uuid = uuid.uuid5(uuid.NAMESPACE_DNS, f"myasset:{name}")
    return f"u_{det_uuid.hex[:8]}_{name_hash}"


@lru_cache(maxsize=1)
def current_user_id() -> str:
    return make_user_id(USER_NAME)


def now_kst() -> datetime:
    return datetime.now(KST)


def current_period() -> str:
    return now_kst().strftime("%Y-%m")


# ──────────────────────────────────────────────
# DB → dict (load)
# ──────────────────────────────────────────────
def _date_to_str(d) -> str:
    if d is None:
        return ""
    if isinstance(d, datetime):
        return d.strftime("%Y-%m-%d")
    return str(d)


def _doc_to_savings(d: dict) -> dict:
    return {
        "type": d.get("subType", ""),
        "institution": d.get("institution", ""),
        "product": d.get("name", ""),
        "amount": d.get("amount", 0),
        "interest_rate": d.get("interestRate", 0),
        "maturity_date": _date_to_str(d.get("maturityDate")),
        "note": d.get("note", ""),
        "_meta": d.get("_meta", {}),
    }


def _doc_to_real_estate(d: dict) -> dict:
    return {
        "type": d.get("subType", ""),
        "location": d.get("location", ""),
        "acquired_date": _date_to_str(d.get("acquiredDate")),
        "purchase_price": d.get("purchasePrice", 0),
        "market_value": d.get("marketValue", d.get("amount", 0)),
        "deposit_received": d.get("depositReceived", 0),
        "monthly_rent": d.get("monthlyRent", 0),
        "loan_balance": d.get("linkedLoanBalance", 0),
        "note": d.get("note", ""),
        "_meta": d.get("_meta", {}),
    }


def _doc_to_investment(d: dict) -> dict:
    return {
        "type": d.get("subType", ""),
        "name": d.get("name", ""),
        "purchase_date": _date_to_str(d.get("purchaseDate")),
        "purchase_price": d.get("purchasePrice", 0),
        "quantity": d.get("quantity", 0),
        "current_price": d.get("currentPrice", 0),
        "annual_dividend": d.get("annualDividend", 0),
        "note": d.get("note", ""),
        "_meta": d.get("_meta", {}),
    }


def _doc_to_pension(d: dict) -> dict:
    return {
        "type": d.get("subType", ""),
        "institution": d.get("institution", ""),
        "product": d.get("name", ""),
        "balance": d.get("amount", 0),
        "monthly_contribution": d.get("monthlyContribution", 0),
        "expected_payout_age": d.get("expectedPayoutAge", 65),
        "note": d.get("note", ""),
        "_meta": d.get("_meta", {}),
    }


def _doc_to_loan(d: dict) -> dict:
    return {
        "type": d.get("type", ""),
        "institution": d.get("institution", ""),
        "principal": d.get("principal", 0),
        "balance": d.get("balance", 0),
        "interest_rate": d.get("interestRate", 0),
        "monthly_payment": d.get("monthlyPayment", 0),
        "repayment_type": d.get("repaymentType", ""),
        "maturity_date": _date_to_str(d.get("maturityDate")),
        "acquired_date": _date_to_str(d.get("acquiredDate")),
        "credit_limit": d.get("creditLimit", 0),
        "is_owner_resident": d.get("isOwnerResident", False),
        "maturity_years": d.get("maturityYears"),
        "note": d.get("note", ""),
        "_meta": d.get("_meta", {}),
    }


def _doc_to_goal(d: dict) -> dict:
    return {
        "name": d.get("name", ""),
        "target_amount": d.get("targetAmount", 0),
        "current_amount": d.get("currentAmount", 0),
        "monthly_contribution": d.get("monthlyContribution", 0),
        "target_date": _date_to_str(d.get("targetDate")),
        "_meta": d.get("_meta", {}),
    }


DEFAULT_CASHFLOW = {
    "income": {"급여": 0, "부업/사업소득": 0, "이자수입": 0, "배당수입": 0, "월세수입": 0, "기타수입": 0},
    "expense": {"주거비": 0, "식비": 0, "교통비": 0, "통신비": 0, "보험료": 0, "부모님 용돈": 0, "교육/자기계발": 0, "대출상환": 0, "투자": 0, "저축": 0, "기타지출": 0},
}
DEFAULT_SIMULATION = {
    "savings_return": 3.5,
    "investment_return": 7.0,
    "real_estate_appreciation": 3.0,
    "inflation": 2.5,
    "years": 30,
}


def get_data(user_id: str | None = None) -> dict:
    """DB에서 현재 사용자의 모든 자산 데이터를 가져와 data.json 호환 dict로 반환."""
    user_id = user_id or current_user_id()
    db = get_db()

    # assets는 category별 분기
    savings, real_estate, investments, pension = [], [], [], []
    for doc in db.assets.find({"userId": user_id}).sort("_id", 1):
        cat = doc.get("category")
        if cat == "savings":
            savings.append(_doc_to_savings(doc))
        elif cat == "real_estate":
            real_estate.append(_doc_to_real_estate(doc))
        elif cat == "investment":
            investments.append(_doc_to_investment(doc))
        elif cat == "pension":
            pension.append(_doc_to_pension(doc))

    loans = [_doc_to_loan(d) for d in db.liabilities.find({"userId": user_id}).sort("_id", 1)]
    goals = [_doc_to_goal(d) for d in db.goals.find({"userId": user_id}).sort("priority", 1)]

    # cashflow: 현재 월 스냅샷
    cf_doc = db.cashflowSnapshots.find_one({"userId": user_id, "period": current_period()})
    if cf_doc:
        cashflow = {
            "income": cf_doc.get("income", DEFAULT_CASHFLOW["income"]),
            "expense": cf_doc.get("expense", DEFAULT_CASHFLOW["expense"]),
        }
    else:
        cashflow = {k: dict(v) for k, v in DEFAULT_CASHFLOW.items()}

    # simulation: active version
    sim_doc = db.simulations.find_one({"userId": user_id, "active": True})
    if sim_doc and "assumptions" in sim_doc:
        a = sim_doc["assumptions"]
        simulation = {
            "savings_return": a.get("savingsReturn", DEFAULT_SIMULATION["savings_return"]),
            "investment_return": a.get("investmentReturn", DEFAULT_SIMULATION["investment_return"]),
            "real_estate_appreciation": a.get(
                "realEstateAppreciation", DEFAULT_SIMULATION["real_estate_appreciation"]
            ),
            "inflation": a.get("inflation", DEFAULT_SIMULATION["inflation"]),
            "years": a.get("years", DEFAULT_SIMULATION["years"]),
        }
    else:
        simulation = dict(DEFAULT_SIMULATION)

    return {
        "savings": savings,
        "real_estate": real_estate,
        "investments": investments,
        "loans": loans,
        "pension": pension,
        "cashflow": cashflow,
        "simulation": simulation,
        "goals": goals,
    }


# ──────────────────────────────────────────────
# dict → DB (save)
# ──────────────────────────────────────────────
def _parse_date(s) -> datetime | None:
    if not s or s == "":
        return None
    try:
        if isinstance(s, datetime):
            return s if s.tzinfo else s.replace(tzinfo=KST)
        return datetime.fromisoformat(str(s)).replace(tzinfo=KST)
    except (ValueError, TypeError):
        return None


def _savings_to_doc(item: dict, user_id: str) -> dict:
    return {
        "userId": user_id,
        "category": "savings",
        "_meta": item.get("_meta", {}),
        "subType": item.get("type", ""),
        "institution": item.get("institution", ""),
        "name": item.get("product", ""),
        "amount": item.get("amount", 0),
        "interestRate": item.get("interest_rate", 0),
        "maturityDate": _parse_date(item.get("maturity_date")),
        "note": item.get("note", ""),
        "updatedAt": now_kst(),
    }


def _real_estate_to_doc(item: dict, user_id: str) -> dict:
    return {
        "userId": user_id,
        "category": "real_estate",
        "_meta": item.get("_meta", {}),
        "subType": item.get("type", ""),
        "institution": "",
        "name": item.get("location", "") or "부동산",
        "amount": item.get("market_value", 0),
        "location": item.get("location", ""),
        "acquiredDate": _parse_date(item.get("acquired_date")),
        "purchasePrice": item.get("purchase_price", 0),
        "marketValue": item.get("market_value", 0),
        "depositReceived": item.get("deposit_received", 0),
        "monthlyRent": item.get("monthly_rent", 0),
        "linkedLoanBalance": item.get("loan_balance", 0),
        "note": item.get("note", ""),
        "updatedAt": now_kst(),
    }


def _investment_to_doc(item: dict, user_id: str) -> dict:
    qty = item.get("quantity", 0) or 0
    cur = item.get("current_price", 0) or 0
    return {
        "userId": user_id,
        "category": "investment",
        "_meta": item.get("_meta", {}),
        "subType": item.get("type", ""),
        "institution": "",
        "name": item.get("name", ""),
        "amount": qty * cur,
        "purchaseDate": _parse_date(item.get("purchase_date")),
        "purchasePrice": item.get("purchase_price", 0),
        "quantity": qty,
        "currentPrice": cur,
        "annualDividend": item.get("annual_dividend", 0),
        "note": item.get("note", ""),
        "updatedAt": now_kst(),
    }


def _pension_to_doc(item: dict, user_id: str) -> dict:
    return {
        "userId": user_id,
        "category": "pension",
        "_meta": item.get("_meta", {}),
        "subType": item.get("type", ""),
        "institution": item.get("institution", ""),
        "name": item.get("product", ""),
        "amount": item.get("balance", 0),
        "monthlyContribution": item.get("monthly_contribution", 0),
        "expectedPayoutAge": item.get("expected_payout_age", 65),
        "note": item.get("note", ""),
        "updatedAt": now_kst(),
    }


def _loan_to_doc(item: dict, user_id: str) -> dict:
    return {
        "userId": user_id,
        "type": item.get("type", ""),
        "institution": item.get("institution", ""),
        "principal": item.get("principal", 0),
        "balance": item.get("balance", 0),
        "interestRate": item.get("interest_rate", 0),
        "monthlyPayment": item.get("monthly_payment", 0),
        "repaymentType": item.get("repayment_type", ""),
        "maturityDate": _parse_date(item.get("maturity_date")),
        "acquiredDate": _parse_date(item.get("acquired_date")),
        "creditLimit": item.get("credit_limit", 0),
        "isOwnerResident": item.get("is_owner_resident", False),
        "maturityYears": item.get("maturity_years"),
        "linkedAssetId": None,
        "_meta": item.get("_meta", {}),
        "note": item.get("note", ""),
        "updatedAt": now_kst(),
    }


def _goal_to_doc(item: dict, user_id: str, priority: int) -> dict:
    return {
        "userId": user_id,
        "name": item.get("name", ""),
        "targetAmount": item.get("target_amount", 0),
        "currentAmount": item.get("current_amount", 0),
        "monthlyContribution": item.get("monthly_contribution", 0),
        "targetDate": _parse_date(item.get("target_date")),
        "status": "active",
        "_meta": item.get("_meta", {}),
        "priority": priority,
        "note": "",
        "updatedAt": now_kst(),
    }


def save_data(data: dict, user_id: str | None = None) -> None:
    """data.json 호환 dict를 DB로 분산 저장. 카테고리별로 통째 교체."""
    user_id = user_id or current_user_id()
    db = get_db()
    now = now_kst()

    # 1. assets — category별로 분산 저장 (delete + insertMany)
    db.assets.delete_many({"userId": user_id})
    asset_docs = []
    for item in data.get("savings", []):
        doc = _savings_to_doc(item, user_id)
        doc["createdAt"] = now
        asset_docs.append(doc)
    for item in data.get("real_estate", []):
        doc = _real_estate_to_doc(item, user_id)
        doc["createdAt"] = now
        asset_docs.append(doc)
    for item in data.get("investments", []):
        doc = _investment_to_doc(item, user_id)
        doc["createdAt"] = now
        asset_docs.append(doc)
    for item in data.get("pension", []):
        doc = _pension_to_doc(item, user_id)
        doc["createdAt"] = now
        asset_docs.append(doc)
    if asset_docs:
        db.assets.insert_many(asset_docs)

    # 2. liabilities — 통째 교체
    db.liabilities.delete_many({"userId": user_id})
    loan_docs = []
    for item in data.get("loans", []):
        doc = _loan_to_doc(item, user_id)
        doc["createdAt"] = now
        loan_docs.append(doc)
    if loan_docs:
        db.liabilities.insert_many(loan_docs)

    # 3. cashflow — 현재 월만 upsert (이전 월 이력 보존)
    cf = data.get("cashflow", {})
    income = cf.get("income", {})
    expense = cf.get("expense", {})
    total_income = sum(income.values())
    total_expense = sum(expense.values())
    surplus = total_income - total_expense
    saving_invest = expense.get("저축", 0) + expense.get("투자", 0)
    savings_rate = saving_invest / total_income if total_income else 0
    db.cashflowSnapshots.update_one(
        {"userId": user_id, "period": current_period()},
        {
            "$set": {
                "income": income,
                "expense": expense,
                "totals": {
                    "income": total_income,
                    "expense": total_expense,
                    "surplus": surplus,
                    "savingsRate": round(savings_rate, 4),
                },
                "updatedAt": now,
            },
            "$setOnInsert": {
                "userId": user_id,
                "period": current_period(),
                "note": "",
                "createdAt": now,
            },
        },
        upsert=True,
    )

    # 4. simulation — active version만 업데이트 (새 버전 안 만듬)
    sim = data.get("simulation", {})
    db.simulations.update_one(
        {"userId": user_id, "active": True},
        {
            "$set": {
                "assumptions": {
                    "savingsReturn": sim.get("savings_return", 3.5),
                    "investmentReturn": sim.get("investment_return", 7.0),
                    "realEstateAppreciation": sim.get("real_estate_appreciation", 3.0),
                    "inflation": sim.get("inflation", 2.5),
                    "years": sim.get("years", 30),
                },
                "updatedAt": now,
            },
            "$setOnInsert": {
                "userId": user_id,
                "version": 1,
                "active": True,
                "label": "초기",
                "createdAt": now,
            },
        },
        upsert=True,
    )

    # 5. goals — 통째 교체
    db.goals.delete_many({"userId": user_id})
    goal_docs = []
    for idx, item in enumerate(data.get("goals", []), 1):
        if not item.get("name"):
            continue
        doc = _goal_to_doc(item, user_id, idx)
        doc["createdAt"] = now
        goal_docs.append(doc)
    if goal_docs:
        db.goals.insert_many(goal_docs)

    # 6. assetSnapshots — 현재 월 자산 합계 자동 갱신
    savings_total = sum(d.get("amount", 0) for d in asset_docs if d.get("category") == "savings")
    re_total = sum(d.get("amount", 0) for d in asset_docs if d.get("category") == "real_estate")
    inv_total = sum(d.get("amount", 0) for d in asset_docs if d.get("category") == "investment")
    pen_total = sum(d.get("amount", 0) for d in asset_docs if d.get("category") == "pension")
    re_loan = sum(
        d.get("linkedLoanBalance", 0)
        for d in asset_docs
        if d.get("category") == "real_estate"
    )
    total_assets = savings_total + re_total + inv_total + pen_total
    total_liab = sum(d.get("balance", 0) for d in loan_docs)
    net_worth = total_assets - total_liab
    debt_ratio = total_liab / total_assets if total_assets else 0
    db.assetSnapshots.update_one(
        {"userId": user_id, "period": current_period()},
        {
            "$set": {
                "snapshotDate": now,
                "totalAssets": total_assets,
                "totalLiabilities": total_liab,
                "netWorth": net_worth,
                "debtRatio": round(debt_ratio, 4),
                "breakdown": {
                    "savings": savings_total,
                    "realEstate": re_total,
                    "investments": inv_total,
                    "pension": pen_total,
                },
                "realEstateEquity": re_total - re_loan,
            },
            "$setOnInsert": {
                "userId": user_id,
                "period": current_period(),
                "createdAt": now,
            },
        },
        upsert=True,
    )


# ──────────────────────────────────────────────
# History (readonly)
# ──────────────────────────────────────────────
def get_history(user_id: str | None = None) -> dict:
    """DB의 taxHistory를 history.json 호환 dict로 반환."""
    user_id = user_id or current_user_id()
    db = get_db()
    result = {}
    for doc in db.taxHistory.find({"userId": user_id}).sort("year", 1):
        result[str(doc["year"])] = {
            "company": doc.get("company", ""),
            "period": doc.get("period", ""),
            "income": doc.get("income", {}),
            "deductions": doc.get("deductions", {}),
            "spending": doc.get("spending", {}),
            "expenses": doc.get("expenses", {}),
            "tax": doc.get("tax", {}),
            "note": doc.get("note", ""),
        }
    return result
