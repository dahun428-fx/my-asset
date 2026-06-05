"""Read-only tool registry for the financial assistant."""

from __future__ import annotations

from typing import Any


def _won(value: float | int) -> str:
    return f"₩{int(round(value)):,}"


def snapshot_summary(context: dict[str, Any]) -> dict[str, Any]:
    g = context["grounding"]
    return {
        "headline": f"현재 순자산은 {_won(g['net_worth'])}입니다.",
        "details": [
            f"총자산은 {_won(g['total_assets_gross'])}입니다.",
            f"총부채는 {_won(g['total_loans'])}입니다.",
        ],
    }


def cashflow_health(context: dict[str, Any]) -> dict[str, Any]:
    g = context["grounding"]
    details = [
        f"월 잉여금은 {_won(g['monthly_surplus'])}입니다.",
        f"저축률은 {g['savings_rate_pct']:.1f}%입니다.",
    ]
    if "SAVINGS_RATE_UNDER_10" in context["alerts"]:
        details.append("현재 저축률이 10% 미만이라 소비·상환 구조를 같이 점검해야 합니다.")
    return {
        "headline": "현금흐름 기준으로 저축 여력이 크지 않습니다." if g["savings_rate_pct"] < 20 else "현금흐름은 비교적 안정적입니다.",
        "details": details,
    }


def debt_risk(context: dict[str, Any]) -> dict[str, Any]:
    g = context["grounding"]
    ratio = g["debt_ratio_pct"]
    if ratio >= 70:
        status = "위험 구간입니다."
    elif ratio >= 50:
        status = "주의 구간입니다."
    else:
        status = "상대적으로 안정 구간입니다."
    details = [f"현재 부채비율은 {ratio:.1f}%로 {status}"]
    if g["credit_line_usage_pct"] > 0:
        details.append(f"마이너스통장 사용률은 {g['credit_line_usage_pct']:.1f}%입니다.")
    return {
        "headline": "부채 안정성 진단 결과입니다.",
        "details": details,
    }


def projection_summary(context: dict[str, Any]) -> dict[str, Any]:
    g = context["grounding"]
    return {
        "headline": f"현재 시뮬레이션 기준 마지막 연도는 {g['final_projection_year']}년입니다.",
        "details": [
            f"그 시점의 예상 순자산은 {_won(g['final_projection_net_worth'])}입니다.",
        ],
    }


def advisory_summary(context: dict[str, Any]) -> dict[str, Any]:
    g = context["grounding"]
    details: list[str] = []
    if g["savings_rate_pct"] < 10:
        details.append("먼저 월 지출 구조를 줄여 저축률을 10% 이상으로 복구하는 것이 우선입니다.")
    if g["debt_ratio_pct"] > 50:
        details.append("부채비율이 높아서 공격적 투자 확대보다 상환 우선순위를 검토할 필요가 있습니다.")
    if g["credit_line_usage_pct"] >= 70:
        details.append("마이너스통장 사용률이 높다면 단기 유동성 방어가 우선입니다.")
    if not details:
        details.append("현재 구조에서는 현금흐름 유지와 장기 투자 분산을 같이 검토할 수 있습니다.")
    return {
        "headline": "현재 데이터 기준의 우선순위입니다.",
        "details": details,
    }


TOOL_REGISTRY = {
    "snapshot_summary": snapshot_summary,
    "cashflow_health": cashflow_health,
    "debt_risk": debt_risk,
    "projection_summary": projection_summary,
    "advisory_summary": advisory_summary,
}


def run_tool(tool_name: str, context: dict[str, Any]) -> dict[str, Any]:
    return TOOL_REGISTRY[tool_name](context)
