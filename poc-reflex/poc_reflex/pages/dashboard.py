"""자산현황 (대시보드) — Hero (순자산) + Supporting + 자산구성 + gauge + 알림.

v0.2 적용: spec 02 § 2.1 위계 구조 + redesign-spec § 6.4
"""

from __future__ import annotations

import reflex as rx

from ..components import (
    content_grid,
    hero,
    hero_metric_card,
    metric_card,
    metric_grid,
    page_stack,
    section_label,
    section_stack,
    soft_panel,
    surface_card,
)
from ..state import State
from ..styles import (
    ASSET_CATEGORY_COLORS,
    COLOR_ACCENT_WARM,
    COLOR_DIVIDER_SOFT,
    COLOR_HAIRLINE,
    COLOR_INK,
    COLOR_INK_MUTED_48,
    COLOR_PRIMARY,
    DANGER_RED,
    PANEL_RADIUS_LG,
    SAFE_GREEN,
    SECTION_TEXT_MARGIN_TOP,
    TABULAR_NUMS_STYLE,
    WARN_AMBER,
)


def _net_worth_sparkline() -> rx.Component:
    """순자산 proxy 추이 미니 차트 (history 데이터 있을 때만)."""
    return rx.cond(
        State.has_net_worth_proxy,
        rx.box(
            rx.plotly(data=State.net_worth_sparkline_figure, width="100%", height="100%"),
            width="280px",
            height="92px",
        ),
        rx.fragment(),
    )


def _insight_tile(label: str, value, description: str) -> rx.Component:
    return soft_panel(
        rx.vstack(
            rx.text(label, color=COLOR_INK_MUTED_48, style={"font_size": "11px", "font_weight": "700", "letter_spacing": "0.12em", "text_transform": "uppercase"}),
            rx.text(value, color=COLOR_INK, style={"font_size": "26px", "font_weight": "700", "letter_spacing": "-0.03em", **TABULAR_NUMS_STYLE}),
            rx.text(description, color=COLOR_INK_MUTED_48, style={"font_size": "12px"}),
            spacing="0",
            align="start",
            width="100%",
        ),
        padding={"initial": "18px 18px 16px 18px", "md": "18px 18px 16px 18px"},
        background="rgba(255,250,244,0.70)",
    )


def _insight_band() -> rx.Component:
    return content_grid(
        _insight_tile("저축률", State.savings_rate_str, "월 수입 대비 남기는 비율"),
        _insight_tile("부채 압력", State.debt_ratio_str, "총자산 대비 부채 비중"),
        _insight_tile("유동성", State.won_total_savings, "즉시 활용 가능한 현금성 자산"),
        columns={"initial": "1", "sm": "3"},
        margin_top=SECTION_TEXT_MARGIN_TOP,
    )


# ─── 자산 배분 stacked horizontal bar ───
def _legend_row(color: str, name: str, value_str, pct_str) -> rx.Component:
    return rx.hstack(
        rx.box(width="11px", height="11px", bg=color, border_radius="9999px"),
        rx.text(name, color=COLOR_INK, style={"font_size": "13px", "font_weight": "600"}),
        rx.spacer(),
        rx.text(value_str, color=COLOR_INK, style={"font_size": "13px", "font_weight": "600", **TABULAR_NUMS_STYLE}),
        rx.text(
            pct_str,
            color=COLOR_INK_MUTED_48,
            style={"font_size": "12px", "min_width": "48px", "text_align": "right", **TABULAR_NUMS_STYLE},
        ),
        spacing="2",
        align="center",
        width="100%",
    )


def _breakdown_chart() -> rx.Component:
    pct = State.alloc_pct
    stacked = rx.box(
        rx.hstack(
            rx.box(width=pct["savings"], height="100%", bg=ASSET_CATEGORY_COLORS["savings"]),
            rx.box(width=pct["real_estate"], height="100%", bg=ASSET_CATEGORY_COLORS["real_estate"]),
            rx.box(width=pct["investments"], height="100%", bg=ASSET_CATEGORY_COLORS["investments"]),
            rx.box(width=pct["pension"], height="100%", bg=ASSET_CATEGORY_COLORS["pension"]),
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

    return surface_card(
        rx.vstack(
            rx.text("자산 구성", color=COLOR_ACCENT_WARM, style={"font_size": "11px", "font_weight": "700", "letter_spacing": "0.12em", "text_transform": "uppercase"}),
            rx.text("자산 배분", color=COLOR_INK, style={"font_size": "24px", "font_weight": "700", "letter_spacing": "-0.03em"}),
            rx.text("순자산을 어떤 자산군이 만들고 있는지 직관적으로 보여줍니다.", color=COLOR_INK_MUTED_48, style={"font_size": "13px", "line_height": "1.6"}),
            stacked,
            rx.vstack(
                _legend_row(ASSET_CATEGORY_COLORS["savings"], "예적금/현금", State.won_total_savings, pct["savings"]),
                _legend_row(ASSET_CATEGORY_COLORS["real_estate"], "부동산 (순자산)", State.won_total_real_estate_equity, pct["real_estate"]),
                _legend_row(ASSET_CATEGORY_COLORS["investments"], "투자자산", State.won_total_investments, pct["investments"]),
                _legend_row(ASSET_CATEGORY_COLORS["pension"], "연금자산", State.won_total_pension, pct["pension"]),
                spacing="3",
                margin_top="1.25rem",
                width="100%",
            ),
            spacing="4",
            align="stretch",
            width="100%",
        ),
        padding={"initial": "22px", "md": "26px"},
        radius=PANEL_RADIUS_LG,
    )


# ─── 부채 비율 gauge ───
def _debt_gauge() -> rx.Component:
    is_danger = State.debt_ratio_pct >= 70
    is_warn = (State.debt_ratio_pct >= 50) & (State.debt_ratio_pct < 70)
    gauge_color = rx.cond(is_danger, DANGER_RED, rx.cond(is_warn, WARN_AMBER, SAFE_GREEN))
    status_label = rx.cond(is_danger, "위험", rx.cond(is_warn, "주의", "안전"))
    fill_pct = rx.cond(State.debt_ratio_pct > 100, 100.0, State.debt_ratio_pct)

    return surface_card(
        rx.vstack(
            rx.text("부채 관리", color=COLOR_ACCENT_WARM, style={"font_size": "11px", "font_weight": "700", "letter_spacing": "0.12em", "text_transform": "uppercase"}),
            rx.text("부채 비율", color=COLOR_INK, style={"font_size": "24px", "font_weight": "700", "letter_spacing": "-0.03em"}),
            rx.box(
                rx.box(
                    width=fill_pct.to_string() + "%",
                    height="100%",
                    bg=gauge_color,
                    border_radius="9999px",
                    transition="width 0.4s ease",
                    style={
                        "@media (prefers-reduced-motion: reduce)": {
                            "transition": "none",
                        },
                    },
                ),
                width="100%",
                height="16px",
                bg=COLOR_DIVIDER_SOFT,
                border_radius="9999px",
                overflow="hidden",
                margin_top="1.5rem",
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
                    padding="6px 12px",
                    border_radius="9999px",
                    bg="rgba(24,22,26,0.05)",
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
            soft_panel(
                rx.text("50% 아래는 안정 구간, 70%부터는 빠른 상환 전략이 필요합니다.", color=COLOR_INK_MUTED_48, style={"font_size": "13px", "line_height": "1.6"}),
                padding="14px 16px",
                background="rgba(24,22,26,0.03)",
                margin_top="0.75rem",
            ),
            spacing="3",
            align="stretch",
            width="100%",
        ),
        padding={"initial": "22px", "md": "26px"},
        height="100%",
        radius=PANEL_RADIUS_LG,
    )


# ─── 알림 카드 (최하단 — 결정 D) ───
def _alert_card(icon: str, title, body, color: str) -> rx.Component:
    return surface_card(
        rx.hstack(
            rx.icon(icon, size=18, color=color),
            rx.vstack(
                rx.text(title, color=COLOR_INK, style={"font_size": "14px", "font_weight": "700"}),
                rx.text(body, color=COLOR_INK_MUTED_48, style={"font_size": "13px", "line_height": "1.55"}),
                spacing="0",
                align="start",
                flex="1",
            ),
            spacing="3",
            align="start",
            width="100%",
        ),
        padding="16px 18px",
        border_left=f"4px solid {color}",
        radius="18px",
    )


def _alerts_section() -> rx.Component:
    return section_stack(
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
        spacing="3",
    )


# ─── Main page ───
def page() -> rx.Component:
    return page_stack(
        hero("개요", "돈의 흐름과 자산의 무게를 더 선명하게.", "핵심 지표는 크게, 리스크는 빠르게, 자산 구성은 한 번에 읽히도록 정리했습니다."),

        # Hero: 순자산 + sparkline (history proxy)
        hero_metric_card(
            eyebrow="순자산",
            value=State.won_net_worth,
            description=State.net_worth_delta_label,
            sparkline=_net_worth_sparkline(),
        ),
        _insight_band(),

        # Supporting metrics
        metric_grid(
            metric_card("총 자산", State.won_total_assets_gross, "예적금·부동산·투자·연금", accent=True),
            metric_card("총 부채", State.won_total_loans, "주담대·신용·마이너스"),
            metric_card("월 잉여금", State.won_monthly_surplus, "수입 − 지출", accent=True),
            columns={"initial": "1", "xs": "2", "md": "3"},
            margin_top="1.25rem",
        ),

        # 자산 구성
        section_label("자산 구성"),
        content_grid(
            _breakdown_chart(),
            _debt_gauge(),
            columns={"initial": "1", "md": "2"},
        ),

        # 알림 (최하단)
        section_label("신호와 알림"),
        _alerts_section(),
    )
