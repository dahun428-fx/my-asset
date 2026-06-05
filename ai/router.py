"""Intent routing for the read-only financial assistant."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(slots=True)
class RouteDecision:
    intent: str
    tool_name: str
    rationale: str


def route_message(message: str) -> RouteDecision:
    text = message.strip().lower()

    if any(keyword in text for keyword in ("시뮬레이션", "몇 년 뒤", "미래", "projection")):
        return RouteDecision(
            intent="projection_summary",
            tool_name="projection_summary",
            rationale="사용자가 미래 시뮬레이션 또는 기간별 결과를 요청했다.",
        )
    if any(keyword in text for keyword in ("저축률", "왜 낮", "왜 적", "흑자", "잉여금")):
        return RouteDecision(
            intent="cashflow_diagnosis",
            tool_name="cashflow_health",
            rationale="사용자가 현금흐름과 저축률 진단을 요청했다.",
        )
    if any(keyword in text for keyword in ("부채비율", "안전한 편", "위험한 편", "레버리지")):
        return RouteDecision(
            intent="debt_risk_review",
            tool_name="debt_risk",
            rationale="사용자가 부채 안정성 평가를 요청했다.",
        )
    if any(keyword in text for keyword in ("순자산", "총자산", "총 부채", "부채 얼마", "자산 얼마")):
        return RouteDecision(
            intent="snapshot_summary",
            tool_name="snapshot_summary",
            rationale="사용자가 현재 자산/부채/순자산 요약을 요청했다.",
        )
    if any(keyword in text for keyword in ("추천", "줄이면", "우선", "어떻게", "계획")):
        return RouteDecision(
            intent="advisory_summary",
            tool_name="advisory_summary",
            rationale="사용자가 권고성 답변을 요청했다.",
        )
    return RouteDecision(
        intent="snapshot_summary",
        tool_name="snapshot_summary",
        rationale="명확한 의도가 없어서 기본 재무 요약으로 라우팅했다.",
    )
