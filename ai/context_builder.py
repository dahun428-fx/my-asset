"""Context builder for grounding financial assistant responses."""

from __future__ import annotations

from typing import Any

from harness.engine import build_snapshot_summary


def build_context(snapshot: dict[str, Any], *, current_year: int | None = None) -> dict[str, Any]:
    summary = build_snapshot_summary(snapshot, current_year=current_year)
    metrics = summary["metrics"]
    return {
        "summary": summary,
        "grounding": {
            "net_worth": metrics["net_worth"],
            "total_assets_gross": metrics["total_assets_gross"],
            "total_loans": metrics["total_loans"],
            "monthly_surplus": metrics["monthly_surplus"],
            "savings_rate_pct": metrics["savings_rate_pct"],
            "debt_ratio_pct": metrics["debt_ratio_pct"],
            "credit_line_usage_pct": metrics["credit_line_usage_pct"],
            "final_projection_year": summary["projection"]["final_year"],
            "final_projection_net_worth": summary["projection"]["final_net_worth"],
        },
        "alerts": summary["alerts"],
    }
