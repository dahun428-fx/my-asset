from harness.engine import build_snapshot_summary, compute_alerts, compute_metrics, run_projection


def test_compute_metrics_balanced_profile():
    data = {
        "savings": [{"amount": 1000}, {"amount": "500"}],
        "real_estate": [{"market_value": 10000, "loan_balance": 4000, "purchase_price": 9000, "monthly_rent": 50}],
        "investments": [{"quantity": 10, "current_price": 50, "purchase_price": 40, "annual_dividend": 30}],
        "pension": [{"balance": 2000, "monthly_contribution": 100}],
        "loans": [{"balance": 3000, "interest_rate": 5.0, "monthly_payment": 200}],
        "cashflow": {"income": {"급여": 2000}, "expense": {"생활비": 1200, "저축": 300, "투자": 100}},
        "simulation": {"years": 2},
    }
    metrics = compute_metrics(data)
    assert metrics["total_savings"] == 1500
    assert metrics["total_real_estate_equity"] == 6000
    assert metrics["total_assets_gross"] == 14000
    assert metrics["net_worth"] == 11000
    assert metrics["monthly_surplus"] == 400
    assert metrics["investment_return_rate"] == 25.0


def test_compute_alerts_detects_multiple_flags():
    data = {
        "savings": [{"amount": 10}],
        "real_estate": [],
        "investments": [],
        "pension": [],
        "loans": [
            {"type": "마이너스통장", "balance": 80, "credit_limit": 100, "interest_rate": 5.0},
            {"type": "주택담보대출", "balance": 200, "is_owner_resident": True, "interest_rate": 4.0},
        ],
        "cashflow": {"income": {"급여": 100}, "expense": {"생활비": 95}},
    }
    alerts = compute_alerts(data)
    assert alerts == [
        "R03_CREDIT_LINE_USAGE_HIGH",
        "R15_OWNER_RESIDENT_MORTGAGE",
        "DEBT_RATIO_OVER_50",
        "SAVINGS_RATE_UNDER_10",
    ]


def test_projection_and_summary_are_consistent():
    data = {
        "savings": [{"amount": 1000000, "interest_rate": 3.0}],
        "real_estate": [],
        "investments": [],
        "pension": [],
        "loans": [{"balance": 6000000, "interest_rate": 4.0}],
        "cashflow": {"income": {"급여": 1000000}, "expense": {"저축": 100000, "투자": 0}},
        "simulation": {"savings_return": 3.0, "investment_return": 5.0, "real_estate_appreciation": 0, "inflation": 2.0, "years": 1},
    }
    projection = run_projection(data, current_year=2030)
    summary = build_snapshot_summary(data, current_year=2030)
    assert projection[-1]["year"] == 2031
    assert summary["projection"]["final_year"] == 2031
    assert summary["projection"]["final_net_worth"] == projection[-1]["net_worth"]
