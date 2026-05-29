"""자산현황 (대시보드) — Hero (순자산) + Supporting + 자산구성 + gauge + 알림.

v0.2 적용: spec 02 § 2.1 위계 구조 + redesign-spec § 6.4
"""

from __future__ import annotations

import json
from pathlib import Path

import reflex as rx

from ..components import (
    hero,
    hero_metric_card,
    metric_card,
    section_label,
    sparkline,
)
from ..state import State


# ─── history.json 기반 순자산 proxy sparkline 데이터 ───
_HISTORY_FILE = Path(__file__).parent.parent.parent.parent / "history.json"


def _compute_net_worth_proxy() -> tuple[list[int], list[int]]:
    """history.json에서 연도별 순자산 추정 추이.

    proxy = 누적 (income - spending - tax) — 단순 흑자 누적.
    실제 부동산 자산 변동은 미반영 (Phase 2에서 snapshots 도입 시 정확화).
    """
    if not _HISTORY_FILE.exists():
        return [], []
    h = json.loads(_HISTORY_FILE.read_text(encoding="utf-8"))
    years = sorted(h.keys())
    cumulative = 0
    xs = []
    ys = []
    for y in years:
        d = h[y]
        income = d["income"]["total"]
        spending = d["spending"]["total"]
        tax = d["tax"]["determined"]
        cumulative += max(0, income - spending - tax)
        xs.append(int(y))
        ys.append(cumulative)
    return xs, ys


_SPARKLINE_X, _SPARKLINE_Y = _compute_net_worth_proxy()


def _net_worth_delta_label() -> str:
    """6년 전 대비 누적 흑자 증가율 텍스트."""
    if len(_SPARKLINE_Y) < 2 or _SPARKLINE_Y[0] == 0:
        return ""
    delta = _SPARKLINE_Y[-1] - _SPARKLINE_Y[0]
    pct = delta / max(1, _SPARKLINE_Y[0]) * 100
    return f"누적 흑자 +₩{delta:,} (지난 {len(_SPARKLINE_Y)}년)"
from ..styles import (
    ASSET_CATEGORY_COLORS,
    COLOR_CANVAS,
    COLOR_DIVIDER_SOFT,
    COLOR_HAIRLINE,
    COLOR_INK,
    COLOR_INK_MUTED_48,
    COLOR_PEARL,
    COLOR_PRIMARY,
    DANGER_RED,
    SAFE_GREEN,
    TABULAR_NUMS_STYLE,
    WARN_AMBER,
)


# ─── 자산 배분 stacked horizontal bar ───
def _legend_row(color: str, name: str, value_str, pct_var) -> rx.Component:
    return rx.hstack(
        rx.box(width="10px", height="10px", bg=color, border_radius="3px"),
        rx.text(name, color=COLOR_INK, style={"font_size": "13px", "font_weight": "500"}),
        rx.spacer(),
        rx.text(value_str, color=COLOR_INK, style={"font_size": "13px", "font_weight": "600", **TABULAR_NUMS_STYLE}),
        rx.text(
            pct_var.to(int).to_string() + "%",
            color=COLOR_INK_MUTED_48,
            style={"font_size": "12px", "min_width": "40px", "text_align": "right", **TABULAR_NUMS_STYLE},
        ),
        spacing="3",
        align="center",
        width="100%",
    )


def _breakdown_chart() -> rx.Component:
    denom = (
        State.total_savings
        + State.total_real_estate_equity
        + State.total_investments
        + State.total_pension
    )
    safe_denom = rx.cond(denom > 0, denom, 1)
    sav_pct = State.total_savings * 100 / safe_denom
    re_pct = State.total_real_estate_equity * 100 / safe_denom
    inv_pct = State.total_investments * 100 / safe_denom
    pen_pct = State.total_pension * 100 / safe_denom

    stacked = rx.box(
        rx.hstack(
            rx.box(width=sav_pct.to_string() + "%", height="100%", bg=ASSET_CATEGORY_COLORS["savings"]),
            rx.box(width=re_pct.to_string() + "%", height="100%", bg=ASSET_CATEGORY_COLORS["real_estate"]),
            rx.box(width=inv_pct.to_string() + "%", height="100%", bg=ASSET_CATEGORY_COLORS["investments"]),
            rx.box(width=pen_pct.to_string() + "%", height="100%", bg=ASSET_CATEGORY_COLORS["pension"]),
            spacing="0",
            width="100%",
            height="100%",
        ),
        width="100%",
        height="28px",
        border_radius="9999px",
        overflow="hidden",
        bg=COLOR_DIVIDER_SOFT,
    )

    return rx.box(
        rx.vstack(
            rx.text("자산 배분", color=COLOR_INK, style={"font_size": "15px", "font_weight": "600"}),
            stacked,
            rx.vstack(
                _legend_row(ASSET_CATEGORY_COLORS["savings"], "예적금/현금", State.won_total_savings, sav_pct),
                _legend_row(ASSET_CATEGORY_COLORS["real_estate"], "부동산 (순자산)", State.won_total_real_estate_equity, re_pct),
                _legend_row(ASSET_CATEGORY_COLORS["investments"], "투자자산", State.won_total_investments, inv_pct),
                _legend_row(ASSET_CATEGORY_COLORS["pension"], "연금자산", State.won_total_pension, pen_pct),
                spacing="2",
                margin_top="1rem",
                width="100%",
            ),
            spacing="3",
            align="stretch",
            width="100%",
        ),
        padding={"initial": "20px", "md": "24px"},
        bg=COLOR_CANVAS,
        border=f"1px solid {COLOR_HAIRLINE}",
        border_radius="18px",
        width="100%",
    )


# ─── 부채 비율 gauge ───
def _debt_gauge() -> rx.Component:
    is_danger = State.debt_ratio_pct >= 70
    is_warn = (State.debt_ratio_pct >= 50) & (State.debt_ratio_pct < 70)
    gauge_color = rx.cond(is_danger, DANGER_RED, rx.cond(is_warn, WARN_AMBER, SAFE_GREEN))
    status_label = rx.cond(is_danger, "위험", rx.cond(is_warn, "주의", "안전"))
    fill_pct = rx.cond(State.debt_ratio_pct > 100, 100.0, State.debt_ratio_pct)

    return rx.box(
        rx.vstack(
            rx.text("부채 비율", color=COLOR_INK, style={"font_size": "15px", "font_weight": "600"}),
            rx.box(
                rx.box(
                    width=fill_pct.to_string() + "%",
                    height="100%",
                    bg=gauge_color,
                    border_radius="9999px",
                    transition="width 0.4s ease",
                ),
                width="100%",
                height="14px",
                bg=COLOR_DIVIDER_SOFT,
                border_radius="9999px",
                overflow="hidden",
                margin_top="2rem",
            ),
            rx.hstack(
                rx.text(
                    State.debt_ratio_str,
                    color=COLOR_INK,
                    style={
                        "font_size": "44px",
                        "font_weight": "600",
                        "letter_spacing": "-0.02em",
                        "line_height": "1",
                        **TABULAR_NUMS_STYLE,
                    },
                ),
                rx.spacer(),
                rx.box(
                    rx.text(status_label, style={"font_size": "12px", "font_weight": "600"}, color=gauge_color),
                    padding="4px 10px",
                    border_radius="9999px",
                    bg="rgba(0,0,0,0.04)",
                ),
                width="100%",
                align="end",
                margin_top="1rem",
            ),
            rx.hstack(
                rx.text("안전 < 50%", color=COLOR_INK_MUTED_48, style={"font_size": "11px"}),
                rx.spacer(),
                rx.text("위험 ≥ 70%", color=COLOR_INK_MUTED_48, style={"font_size": "11px"}),
                width="100%",
            ),
            spacing="2",
            align="stretch",
            width="100%",
        ),
        padding={"initial": "20px", "md": "24px"},
        bg=COLOR_CANVAS,
        border=f"1px solid {COLOR_HAIRLINE}",
        border_radius="18px",
        width="100%",
        height="100%",
    )


# ─── 알림 카드 (최하단 — 결정 D) ───
def _alert_card(icon: str, title, body, color: str) -> rx.Component:
    return rx.hstack(
        rx.icon(icon, size=18, color=color),
        rx.vstack(
            rx.text(title, color=COLOR_INK, style={"font_size": "13px", "font_weight": "600"}),
            rx.text(body, color=COLOR_INK_MUTED_48, style={"font_size": "12px"}),
            spacing="0",
            align="start",
            flex="1",
        ),
        spacing="3",
        align="start",
        padding="14px 18px",
        bg=COLOR_PEARL,
        border=f"1px solid {COLOR_HAIRLINE}",
        border_left=f"3px solid {color}",
        border_radius="12px",
        width="100%",
    )


def _alerts_section() -> rx.Component:
    return rx.vstack(
        rx.cond(
            State.debt_ratio_pct > 50,
            _alert_card(
                "triangle-alert",
                "부채 비율 50% 초과",
                "총자산 대비 부채 50%를 넘어섰습니다. 상환 계획 점검 권장.",
                WARN_AMBER,
            ),
            rx.fragment(),
        ),
        rx.cond(
            State.credit_line_usage_pct >= 70,
            _alert_card(
                "credit-card",
                "마이너스통장 한도 임박",
                "한도 600만 / 70% 임계 도달.",
                WARN_AMBER,
            ),
            rx.fragment(),
        ),
        rx.cond(
            (State.savings_rate_pct > 0) & (State.savings_rate_pct < 10),
            _alert_card(
                "trending-down",
                "저축률 10% 미만",
                "저축률 개선 권장. 권장 20%+.",
                WARN_AMBER,
            ),
            rx.fragment(),
        ),
        _alert_card(
            "info",
            "주담대 이자 공제 가능성 (R15)",
            "2025년 진입 주담대 + 세대주. 만기 15년 이상 확인 시 이자 공제 가능.",
            COLOR_PRIMARY,
        ),
        spacing="2",
        align="stretch",
        width="100%",
    )


# ─── Main page ───
def page() -> rx.Component:
    return rx.vstack(
        hero("Overview", "종합 자산현황", "자산, 부채, 순자산을 한눈에."),

        # Hero: 순자산 + sparkline (history proxy)
        hero_metric_card(
            eyebrow="Net Worth · 순자산",
            value=State.won_net_worth,
            description=_net_worth_delta_label() or "자산 − 부채 합계",
            sparkline=sparkline(_SPARKLINE_X, _SPARKLINE_Y, width="260px", height="80px")
                if _SPARKLINE_X else None,
        ),

        # Supporting metrics
        rx.grid(
            metric_card("총 자산", State.won_total_assets_gross, "예적금·부동산·투자·연금", accent=True),
            metric_card("총 부채", State.won_total_loans, "주담대·신용·마이너스"),
            metric_card("월 잉여금", State.won_monthly_surplus, "수입 − 지출", accent=True),
            columns={"initial": "1", "xs": "2", "md": "3"},
            spacing={"initial": "3", "md": "4"},
            width="100%",
            margin_top="1.5rem",
        ),

        # 자산 구성
        section_label("자산 구성"),
        rx.grid(
            _breakdown_chart(),
            _debt_gauge(),
            columns={"initial": "1", "md": "2"},
            spacing={"initial": "3", "md": "4"},
            width="100%",
        ),

        # 알림 (최하단)
        section_label("알림 · 인사이트"),
        _alerts_section(),

        width="100%",
        spacing="0",
        align="stretch",
    )
