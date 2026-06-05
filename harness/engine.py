"""Deterministic financial engine for the AI harness.

This module is intentionally UI-agnostic. The Reflex state layer and future AI
agents should both rely on these pure functions instead of reimplementing
financial calculations ad hoc.
"""

from __future__ import annotations

from datetime import datetime
from typing import Any

ANNUAL_LOAN_PAYDOWN = 12_000_000


def _as_int(value: Any) -> int:
    if value in ("", None):
        return 0
    try:
        return int(float(value))
    except (TypeError, ValueError):
        return 0


def _as_float(value: Any) -> float:
    if value in ("", None):
        return 0.0
    try:
        return float(value)
    except (TypeError, ValueError):
        return 0.0


def _sum_amount(rows: list[dict], field: str) -> int:
    return sum(_as_int(row.get(field, 0)) for row in rows)


def compute_metrics(data: dict[str, Any]) -> dict[str, Any]:
    """Compute deterministic financial metrics from a snapshot."""
    savings = data.get("savings", [])
    real_estate = data.get("real_estate", [])
    investments = data.get("investments", [])
    pension = data.get("pension", [])
    loans = data.get("loans", [])
    cashflow = data.get("cashflow", {})
    income = cashflow.get("income", {})
    expense = cashflow.get("expense", {})

    total_savings = _sum_amount(savings, "amount")
    total_real_estate_value = _sum_amount(real_estate, "market_value")
    total_real_estate_equity = sum(
        _as_int(row.get("market_value", 0)) - _as_int(row.get("loan_balance", 0))
        for row in real_estate
    )
    total_investments = sum(
        _as_int(row.get("quantity", 0)) * _as_int(row.get("current_price", 0))
        for row in investments
    )
    total_pension = _sum_amount(pension, "balance")
    total_loans = _sum_amount(loans, "balance")

    total_assets_gross = (
        total_savings
        + total_real_estate_value
        + total_investments
        + total_pension
    )
    net_worth = total_assets_gross - total_loans

    total_income = sum(_as_int(value) for value in income.values())
    total_expense = sum(_as_int(value) for value in expense.values())
    monthly_surplus = total_income - total_expense

    total_investment_cost = sum(
        _as_int(row.get("quantity", 0)) * _as_int(row.get("purchase_price", 0))
        for row in investments
    )
    investment_profit = total_investments - total_investment_cost

    credit_line_usage_pct = 0.0
    for loan in loans:
        if loan.get("type") == "마이너스통장":
            limit = _as_int(loan.get("credit_limit", 0))
            if limit > 0:
                credit_line_usage_pct = _as_int(loan.get("balance", 0)) / limit * 100
                break

    weighted_avg_loan_rate = 0.0
    if total_loans > 0:
        weighted_avg_loan_rate = sum(
            _as_int(loan.get("balance", 0)) * _as_float(loan.get("interest_rate", 0))
            for loan in loans
        ) / total_loans

    debt_ratio_pct = 0.0
    if total_assets_gross > 0:
        debt_ratio_pct = total_loans / total_assets_gross * 100

    savings_rate_pct = 0.0
    if total_income > 0:
        savings_rate_pct = monthly_surplus / total_income * 100

    investment_return_rate = 0.0
    if total_investment_cost > 0:
        investment_return_rate = investment_profit / total_investment_cost * 100

    return {
        "total_savings": total_savings,
        "total_real_estate_value": total_real_estate_value,
        "total_real_estate_equity": total_real_estate_equity,
        "total_investments": total_investments,
        "total_pension": total_pension,
        "total_loans": total_loans,
        "total_assets_gross": total_assets_gross,
        "net_worth": net_worth,
        "debt_ratio_pct": debt_ratio_pct,
        "total_income": total_income,
        "total_expense": total_expense,
        "monthly_surplus": monthly_surplus,
        "savings_rate_pct": savings_rate_pct,
        "credit_line_usage_pct": credit_line_usage_pct,
        "weighted_avg_loan_rate": weighted_avg_loan_rate,
        "monthly_loan_payment": _sum_amount(loans, "monthly_payment"),
        "estimated_monthly_interest": int(sum(
            _as_int(row.get("amount", 0)) * _as_float(row.get("interest_rate", 0)) / 100 / 12
            for row in savings
        )),
        "total_monthly_rent": _sum_amount(real_estate, "monthly_rent"),
        "real_estate_appreciation": sum(
            _as_int(row.get("market_value", 0)) - _as_int(row.get("purchase_price", 0))
            for row in real_estate
        ),
        "total_investment_cost": total_investment_cost,
        "investment_profit": investment_profit,
        "investment_return_rate": investment_return_rate,
        "annual_dividend": _sum_amount(investments, "annual_dividend"),
        "monthly_pension_contribution": _sum_amount(pension, "monthly_contribution"),
        "annual_pension_contribution": _sum_amount(pension, "monthly_contribution") * 12,
    }


def compute_alerts(data: dict[str, Any], metrics: dict[str, Any] | None = None) -> list[str]:
    """Return deterministic alert codes for a snapshot."""
    metrics = metrics or compute_metrics(data)
    alerts: list[str] = []
    if metrics["credit_line_usage_pct"] >= 70:
        alerts.append("R03_CREDIT_LINE_USAGE_HIGH")

    for loan in data.get("loans", []):
        if loan.get("type") == "주택담보대출" and loan.get("is_owner_resident"):
            alerts.append("R15_OWNER_RESIDENT_MORTGAGE")
            break

    if metrics["debt_ratio_pct"] > 50:
        alerts.append("DEBT_RATIO_OVER_50")
    if 0 < metrics["savings_rate_pct"] < 10:
        alerts.append("SAVINGS_RATE_UNDER_10")
    if metrics["monthly_surplus"] < 0:
        alerts.append("MONTHLY_SURPLUS_NEGATIVE")
    return alerts


def run_projection(
    data: dict[str, Any],
    *,
    current_year: int | None = None,
) -> list[dict[str, float]]:
    """Run the deterministic forward projection used by the harness."""
    metrics = compute_metrics(data)
    simulation = data.get("simulation", {})
    expense = data.get("cashflow", {}).get("expense", {})

    savings_assets = float(metrics["total_savings"])
    invest_assets = float(metrics["total_investments"] + metrics["total_pension"])
    real_estate_assets = float(metrics["total_real_estate_value"])
    loan_balance = float(metrics["total_loans"])
    cf_savings = _as_int(expense.get("저축", 0))
    cf_invest = _as_int(expense.get("투자", 0))

    savings_return = _as_float(simulation.get("savings_return", 3.5)) / 100
    investment_return = _as_float(simulation.get("investment_return", 7.0)) / 100
    real_estate_return = _as_float(simulation.get("real_estate_appreciation", 3.0)) / 100
    inflation = _as_float(simulation.get("inflation", 2.5)) / 100
    years = _as_int(simulation.get("years", 30))
    base_year = current_year or datetime.now().year

    rows = [{
        "year": base_year,
        "savings": savings_assets,
        "investments": invest_assets,
        "real_estate": real_estate_assets,
        "loans": loan_balance,
        "net_worth": savings_assets + invest_assets + real_estate_assets - loan_balance,
        "real_net_worth": savings_assets + invest_assets + real_estate_assets - loan_balance,
    }]
    for offset in range(1, years + 1):
        savings_assets = savings_assets * (1 + savings_return) + cf_savings * 12
        invest_assets = invest_assets * (1 + investment_return) + cf_invest * 12
        real_estate_assets = real_estate_assets * (1 + real_estate_return)
        loan_balance = max(0.0, loan_balance - ANNUAL_LOAN_PAYDOWN)
        net_worth = savings_assets + invest_assets + real_estate_assets - loan_balance
        rows.append({
            "year": base_year + offset,
            "savings": savings_assets,
            "investments": invest_assets,
            "real_estate": real_estate_assets,
            "loans": loan_balance,
            "net_worth": net_worth,
            "real_net_worth": net_worth / ((1 + inflation) ** offset),
        })
    return rows


def build_snapshot_summary(
    data: dict[str, Any],
    *,
    current_year: int | None = None,
) -> dict[str, Any]:
    """Build a single deterministic bundle for harness evaluation and AI grounding."""
    metrics = compute_metrics(data)
    projection = run_projection(data, current_year=current_year)
    return {
        "metrics": metrics,
        "alerts": compute_alerts(data, metrics),
        "projection": {
            "rows": projection,
            "final_year": projection[-1]["year"],
            "final_net_worth": projection[-1]["net_worth"],
            "final_real_net_worth": projection[-1]["real_net_worth"],
        },
    }
