"""월별현금흐름 — 편집 가능한 수입/지출 + reactive 누적 잉여금 / 지출 도넛.

차트는 State.@rx.var figure (DB 데이터 기반, 편집 시 자동 갱신).
수입/지출 항목은 debounce_input 으로 State.cashflow 에 반영.
"""

from __future__ import annotations

import reflex as rx

from ..components import hero, metric_card, section_label
from ..state import State
from ..styles import (
    COLOR_CANVAS,
    COLOR_HAIRLINE,
    COLOR_INK,
    COLOR_INK_MUTED_48,
    COLOR_INK_MUTED_80,
    COLOR_PEARL,
    COLOR_PRIMARY,
    TABULAR_NUMS_STYLE,
)


def _flow_edit_row(kv, on_change) -> rx.Component:
    """단일 항목 편집 행 — 라벨 + 금액 입력(debounce)."""
    return rx.hstack(
        rx.text(kv[0], color=COLOR_INK_MUTED_80, style={"font_size": "13px"}, flex="1", min_width="0"),
        rx.debounce_input(
            rx.input(
                value=kv[1].to_string(),
                type="number",
                on_change=lambda v: on_change(kv[0], v),
                size="2",
                text_align="right",
                width="150px",
                aria_label=kv[0],
                name="cashflow_" + kv[0],
                style=TABULAR_NUMS_STYLE,
            ),
            debounce_timeout=350,
        ),
        width="100%",
        align="center",
        padding="8px 0",
        border_bottom=f"1px solid {COLOR_HAIRLINE}",
        spacing="3",
    )


def _flow_card(eyebrow: str, total_var, items_var, on_change, accent_color: str) -> rx.Component:
    return rx.box(
        rx.vstack(
            rx.hstack(
                rx.text(eyebrow, size="1", weight="bold", color=COLOR_INK_MUTED_48,
                        text_transform="uppercase", letter_spacing="0.04em"),
                rx.spacer(),
                rx.text(
                    total_var,
                    color=accent_color,
                    style={"font_size": "20px", "font_weight": "600", "letter_spacing": "-0.01em",
                           "text_decoration": "none", **TABULAR_NUMS_STYLE},
                ),
                width="100%",
                align="center",
            ),
            rx.box(height="12px"),
            rx.foreach(items_var, lambda kv: _flow_edit_row(kv, on_change)),
            spacing="0",
            align="stretch",
            width="100%",
        ),
        padding={"initial": "20px 22px", "md": "24px 28px"},
        bg=COLOR_PEARL,
        border=f"1px solid {COLOR_HAIRLINE}",
        border_radius="18px",
        width="100%",
        height="100%",
    )


def _chart_panel(fig_var) -> rx.Component:
    return rx.box(
        rx.plotly(data=fig_var, width="100%", height="320px"),
        width="100%",
        padding={"initial": "12px", "md": "16px"},
        bg=COLOR_CANVAS,
        border=f"1px solid {COLOR_HAIRLINE}",
        border_radius="18px",
    )


def page() -> rx.Component:
    return rx.vstack(
        hero("현금흐름", "월별 현금흐름", "들어오는 돈, 나가는 돈."),
        section_label("요약"),
        rx.grid(
            metric_card("월 잉여금", State.won_monthly_surplus,
                        rx.cond(State.monthly_surplus >= 0, "흑자", "적자 — 지출 조정 필요"), accent=True),
            metric_card("연간 잉여금", State.won_annual_surplus, "월 잉여금 × 12"),
            metric_card("저축률", State.savings_rate_str, "잉여금 ÷ 총수입", accent=True),
            columns={"initial": "1", "sm": "2", "md": "3"},
            spacing={"initial": "3", "md": "4"},
            width="100%",
        ),
        section_label("수입 · 지출 (직접 편집)"),
        rx.grid(
            _flow_card("수입", State.won_total_income, State.income_items, State.set_income, COLOR_PRIMARY),
            _flow_card("지출", State.won_total_expense, State.expense_items, State.set_expense, COLOR_INK),
            columns={"initial": "1", "md": "2"},
            spacing={"initial": "3", "md": "4"},
            width="100%",
        ),
        section_label("시각화"),
        rx.grid(
            _chart_panel(State.cashflow_cumulative_figure),
            _chart_panel(State.expense_donut_figure),
            columns={"initial": "1", "md": "2"},
            spacing={"initial": "3", "md": "4"},
            width="100%",
        ),
        rx.text(
            "※ 금액을 수정하면 차트와 요약이 즉시 갱신됩니다. 저장은 상단 '저장' 버튼.",
            size="1",
            color=COLOR_INK_MUTED_48,
            margin_top="0.75rem",
        ),
        width="100%",
        spacing="0",
        align="stretch",
    )
