"""
data.json + history.json → MongoDB Atlas 마이그레이션

사용법:
    1) .env 파일에 MONGODB_URI 설정
    2) uv run python migrate.py

userId 전략: 사용자 이름의 deterministic UUID + SHA256 prefix
            (같은 이름이면 항상 같은 userId — 재실행 시 중복 생성 안 됨)
"""
from __future__ import annotations

import hashlib
import json
import os
import sys
import uuid
from datetime import datetime, timedelta, timezone
from pathlib import Path

from dotenv import load_dotenv
from pymongo import ASCENDING, DESCENDING, MongoClient

# ──────────────────────────────────────────────
# 설정
# ──────────────────────────────────────────────
load_dotenv()

KST = timezone(timedelta(hours=9))
ROOT = Path(__file__).parent
DATA_FILE = ROOT / "data.json"
HISTORY_FILE = ROOT / "history.json"

DB_NAME = os.getenv("MONGODB_DB", "myasset")
USER_NAME = os.getenv("USER_NAME", "정다훈")
MONGODB_URI = os.getenv("MONGODB_URI")

if not MONGODB_URI:
    sys.exit(
        "ERROR: MONGODB_URI 환경변수가 없습니다.\n"
        "  → .env 파일에 다음을 추가하세요:\n"
        "    MONGODB_URI=mongodb+srv://USER:PASS@cluster0.xxxxx.mongodb.net/myasset"
    )


# ──────────────────────────────────────────────
# 헬퍼
# ──────────────────────────────────────────────
def make_user_id(name: str) -> str:
    """UUID v5 (deterministic) + SHA256 prefix 조합. 같은 name → 같은 userId."""
    name_hash = hashlib.sha256(name.encode("utf-8")).hexdigest()[:12]
    det_uuid = uuid.uuid5(uuid.NAMESPACE_DNS, f"myasset:{name}")
    return f"u_{det_uuid.hex[:8]}_{name_hash}"


def now_kst() -> datetime:
    return datetime.now(KST)


def parse_date(value: str | None) -> datetime | None:
    if not value:
        return None
    try:
        return datetime.fromisoformat(value).replace(tzinfo=KST)
    except (ValueError, TypeError):
        return None


# ──────────────────────────────────────────────
# 마이그레이션
# ──────────────────────────────────────────────
def main() -> None:
    USER_ID = make_user_id(USER_NAME)
    current_period = now_kst().strftime("%Y-%m")

    print(f"\n🔧 Migration starting")
    print(f"   DB:       {DB_NAME}")
    print(f"   userId:   {USER_ID}")
    print(f"   period:   {current_period}\n")

    # ── 데이터 로드 ──
    with open(DATA_FILE, encoding="utf-8") as f:
        data = json.load(f)
    with open(HISTORY_FILE, encoding="utf-8") as f:
        history = json.load(f)

    # ── 연결 ──
    client = MongoClient(MONGODB_URI, serverSelectionTimeoutMS=10_000)
    try:
        client.admin.command("ping")
    except Exception as e:
        sys.exit(f"ERROR: MongoDB 연결 실패\n   {e}")
    db = client[DB_NAME]
    print("✅ MongoDB 연결 성공\n")

    # ──────────────────── 1. users ────────────────────
    print("→ users")
    db.users.replace_one(
        {"userId": USER_ID},
        {
            "userId": USER_ID,
            "name": USER_NAME,
            "birthDate": datetime(1991, 4, 29, tzinfo=KST),
            "email": "rubcustomer@gmail.com",
            "household": {"dependents": 0, "isHouseholder": True},
            "company": {
                "name": "주식회사 대웅",
                "joinedAt": datetime(2025, 7, 1, tzinfo=KST),
                "annualSalary": 45000000,
                "role": "",
            },
            "preferences": {
                "primaryGoal": "은퇴자금 마련",
                "riskTolerance": "moderate",
            },
            "createdAt": now_kst(),
            "updatedAt": now_kst(),
        },
        upsert=True,
    )

    # ──────────────────── 2. assets (통합) ────────────────────
    print("→ assets (savings + real_estate + investment + pension)")
    db.assets.delete_many({"userId": USER_ID})
    assets: list[dict] = []

    for s in data.get("savings", []):
        assets.append(
            {
                "userId": USER_ID,
                "category": "savings",
                "subType": s.get("type", ""),
                "institution": s.get("institution", ""),
                "name": s.get("product", ""),
                "amount": s.get("amount", 0),
                "interestRate": s.get("interest_rate", 0),
                "maturityDate": parse_date(s.get("maturity_date")),
                "note": s.get("note", ""),
                "createdAt": now_kst(),
                "updatedAt": now_kst(),
            }
        )

    for r in data.get("real_estate", []):
        assets.append(
            {
                "userId": USER_ID,
                "category": "real_estate",
                "subType": r.get("type", ""),
                "institution": "",
                "name": r.get("location", "") or "부동산",
                "amount": r.get("market_value", 0),
                "location": r.get("location", ""),
                "acquiredDate": parse_date(r.get("acquired_date")),
                "purchasePrice": r.get("purchase_price", 0),
                "marketValue": r.get("market_value", 0),
                "depositReceived": r.get("deposit_received", 0),
                "monthlyRent": r.get("monthly_rent", 0),
                "linkedLoanBalance": r.get("loan_balance", 0),
                "note": r.get("note", ""),
                "createdAt": now_kst(),
                "updatedAt": now_kst(),
            }
        )

    for i in data.get("investments", []):
        qty = i.get("quantity", 0) or 0
        cur = i.get("current_price", 0) or 0
        assets.append(
            {
                "userId": USER_ID,
                "category": "investment",
                "subType": i.get("type", ""),
                "institution": "",
                "name": i.get("name", ""),
                "amount": qty * cur,
                "purchaseDate": parse_date(i.get("purchase_date")),
                "purchasePrice": i.get("purchase_price", 0),
                "quantity": qty,
                "currentPrice": cur,
                "annualDividend": i.get("annual_dividend", 0),
                "note": i.get("note", ""),
                "createdAt": now_kst(),
                "updatedAt": now_kst(),
            }
        )

    for p in data.get("pension", []):
        assets.append(
            {
                "userId": USER_ID,
                "category": "pension",
                "subType": p.get("type", ""),
                "institution": p.get("institution", ""),
                "name": p.get("product", ""),
                "amount": p.get("balance", 0),
                "monthlyContribution": p.get("monthly_contribution", 0),
                "expectedPayoutAge": p.get("expected_payout_age", 65),
                "note": p.get("note", ""),
                "createdAt": now_kst(),
                "updatedAt": now_kst(),
            }
        )

    if assets:
        db.assets.insert_many(assets)

    # ──────────────────── 3. liabilities ────────────────────
    print("→ liabilities")
    db.liabilities.delete_many({"userId": USER_ID})
    liabilities: list[dict] = []
    for l in data.get("loans", []):
        liabilities.append(
            {
                "userId": USER_ID,
                "type": l.get("type", ""),
                "institution": l.get("institution", ""),
                "principal": l.get("principal", 0),
                "balance": l.get("balance", 0),
                "interestRate": l.get("interest_rate", 0),
                "monthlyPayment": l.get("monthly_payment", 0),
                "repaymentType": l.get("repayment_type", ""),
                "maturityDate": parse_date(l.get("maturity_date")),
                "linkedAssetId": None,
                "note": l.get("note", ""),
                "createdAt": now_kst(),
                "updatedAt": now_kst(),
            }
        )
    if liabilities:
        db.liabilities.insert_many(liabilities)

    # ──────────────────── 4. cashflowSnapshots (이번 달) ────────────────────
    print(f"→ cashflowSnapshots [{current_period}]")
    cf = data.get("cashflow", {})
    income = cf.get("income", {})
    expense = cf.get("expense", {})
    total_income = sum(income.values())
    total_expense = sum(expense.values())
    surplus = total_income - total_expense
    saving_invest = expense.get("저축", 0) + expense.get("투자", 0)
    savings_rate = saving_invest / total_income if total_income else 0

    db.cashflowSnapshots.replace_one(
        {"userId": USER_ID, "period": current_period},
        {
            "userId": USER_ID,
            "period": current_period,
            "income": income,
            "expense": expense,
            "totals": {
                "income": total_income,
                "expense": total_expense,
                "surplus": surplus,
                "savingsRate": round(savings_rate, 4),
            },
            "note": "초기 마이그레이션 (이번 달 스냅샷)",
            "createdAt": now_kst(),
            "updatedAt": now_kst(),
        },
        upsert=True,
    )

    # ──────────────────── 5. simulations ────────────────────
    print("→ simulations (active version)")
    sim = data.get("simulation", {})
    db.simulations.update_many({"userId": USER_ID}, {"$set": {"active": False}})
    db.simulations.insert_one(
        {
            "userId": USER_ID,
            "version": 1,
            "active": True,
            "assumptions": {
                "savingsReturn": sim.get("savings_return", 3.5),
                "investmentReturn": sim.get("investment_return", 7.0),
                "realEstateAppreciation": sim.get("real_estate_appreciation", 3.0),
                "inflation": sim.get("inflation", 2.5),
                "years": sim.get("years", 30),
            },
            "label": "초기 마이그레이션",
            "createdAt": now_kst(),
        }
    )

    # ──────────────────── 6. goals ────────────────────
    print("→ goals")
    db.goals.delete_many({"userId": USER_ID})
    goals: list[dict] = []
    for idx, g in enumerate(data.get("goals", []), 1):
        if not g.get("name"):
            continue
        goals.append(
            {
                "userId": USER_ID,
                "name": g.get("name"),
                "targetAmount": g.get("target_amount", 0),
                "currentAmount": g.get("current_amount", 0),
                "monthlyContribution": g.get("monthly_contribution", 0),
                "targetDate": parse_date(g.get("target_date")),
                "status": "active",
                "priority": idx,
                "note": "",
                "createdAt": now_kst(),
                "updatedAt": now_kst(),
            }
        )
    if goals:
        db.goals.insert_many(goals)

    # ──────────────────── 7. taxHistory ────────────────────
    print(f"→ taxHistory ({len(history)} years)")
    db.taxHistory.delete_many({"userId": USER_ID})
    tax_docs: list[dict] = []
    for year_str, h in history.items():
        tax_docs.append(
            {
                "userId": USER_ID,
                "year": int(year_str),
                "company": h.get("company", ""),
                "period": h.get("period", ""),
                "income": h.get("income", {}),
                "deductions": h.get("deductions", {}),
                "spending": h.get("spending", {}),
                "expenses": h.get("expenses", {}),
                "tax": h.get("tax", {}),
                "sourcePdfHash": "",
                "note": h.get("note", ""),
                "createdAt": now_kst(),
            }
        )
    if tax_docs:
        db.taxHistory.insert_many(tax_docs)

    # ──────────────────── 8. assetSnapshots (현재) ────────────────────
    print(f"→ assetSnapshots [{current_period}]")
    savings_total = sum(a["amount"] for a in assets if a["category"] == "savings")
    re_total = sum(a["amount"] for a in assets if a["category"] == "real_estate")
    inv_total = sum(a["amount"] for a in assets if a["category"] == "investment")
    pen_total = sum(a["amount"] for a in assets if a["category"] == "pension")
    re_loan = sum(
        a.get("linkedLoanBalance", 0) for a in assets if a["category"] == "real_estate"
    )
    total_assets = savings_total + re_total + inv_total + pen_total
    total_liab = sum(l["balance"] for l in liabilities)
    net_worth = total_assets - total_liab
    debt_ratio = total_liab / total_assets if total_assets else 0

    db.assetSnapshots.replace_one(
        {"userId": USER_ID, "period": current_period},
        {
            "userId": USER_ID,
            "snapshotDate": now_kst(),
            "period": current_period,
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
            "createdAt": now_kst(),
        },
        upsert=True,
    )

    # ──────────────────── 인덱스 ────────────────────
    print("\n→ creating indexes")
    db.users.create_index([("userId", ASCENDING)], unique=True)
    db.assets.create_index([("userId", ASCENDING), ("category", ASCENDING)])
    db.assets.create_index([("userId", ASCENDING), ("updatedAt", DESCENDING)])
    db.liabilities.create_index([("userId", ASCENDING), ("type", ASCENDING)])
    db.cashflowSnapshots.create_index(
        [("userId", ASCENDING), ("period", DESCENDING)], unique=True
    )
    db.simulations.create_index([("userId", ASCENDING), ("active", ASCENDING)])
    db.simulations.create_index([("userId", ASCENDING), ("version", DESCENDING)])
    db.goals.create_index(
        [("userId", ASCENDING), ("status", ASCENDING), ("priority", ASCENDING)]
    )
    db.taxHistory.create_index(
        [("userId", ASCENDING), ("year", ASCENDING)], unique=True
    )
    db.assetSnapshots.create_index(
        [("userId", ASCENDING), ("period", DESCENDING)], unique=True
    )
    db.assetSnapshots.create_index(
        [("userId", ASCENDING), ("snapshotDate", DESCENDING)]
    )

    # ──────────────────── 검증 ────────────────────
    print("\n✅ Migration complete\n")
    print(f"   userId:        {USER_ID}")
    print(f"   period:        {current_period}")
    print(f"   total assets:  ₩{total_assets:,}")
    print(f"   total liab:    ₩{total_liab:,}")
    print(f"   net worth:     ₩{net_worth:,}")
    print(f"   debt ratio:    {debt_ratio*100:.2f}%\n")

    print("   ── 컬렉션 문서 수 ──")
    for coll in [
        "users",
        "assets",
        "liabilities",
        "cashflowSnapshots",
        "simulations",
        "goals",
        "taxHistory",
        "assetSnapshots",
    ]:
        count = db[coll].count_documents({"userId": USER_ID})
        print(f"   {coll:24s} {count:3d}")


if __name__ == "__main__":
    main()
