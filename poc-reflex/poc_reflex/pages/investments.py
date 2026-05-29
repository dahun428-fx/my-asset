"""투자자산 — 포트폴리오 평가손익 (읽기 전용).

Sprint 4 표준 패턴 적용:
- rx.heading 대신 rx.text + 명시적 style (strikethrough 방지)
- TABULAR_NUMS_STYLE 큰 숫자에 적용
- 단일 Action Blue + 손익 텍스트 한정 GAIN_GREEN / LOSS_RED
- 메트릭은 State.won_* 변수만 사용
"""

from __future__ import annotations

import reflex as rx

from ..components import empty_state, hero, metric_card, section_label
from ..state import State
from ..styles import (
    COLOR_CANVAS,
    COLOR_HAIRLINE,
    COLOR_INK,
    COLOR_INK_MUTED_48,
    COLOR_PEARL,
    COLOR_PRIMARY,
    GAIN_GREEN,
    LOSS_RED,
    TABULAR_NUMS_STYLE,
)


def _investment_card(item) -> rx.Component:
    """단일 종목 카드 — name + type + ₩평가금액 + 매수/손익 meta."""
    qty = item["quantity"].to(int)
    cur = item["current_price"].to(int)
    pur = item["purchase_price"].to(int)
    market_value = qty * cur
    cost = pur * qty
    profit = market_value - cost
    return_rate = rx.cond(cost > 0, profit * 100 / cost, 0)
    is_gain = profit >= 0

    return rx.box(
        rx.vstack(
            rx.hstack(
                rx.vstack(
                    rx.text(
                        item["name"],
                        color=COLOR_INK,
                        style={
                            "font_size": "15px",
                            "font_weight": "600",
                            "letter_spacing": "-0.01em",
                            "text_decoration": "none",
                        },
                    ),
                    rx.text(
                        item["type"],
                        color=COLOR_INK_MUTED_48,
                        style={"font_size": "12px", "margin_top": "2px"},
                    ),
                    spacing="0",
                    align="start",
                    flex="1",
                ),
                rx.text(
                    "₩" + market_value.to_string(),
                    color=COLOR_INK,
                    style={
                        "font_size": "20px",
                        "font_weight": "600",
                        "letter_spacing": "-0.01em",
                        "text_decoration": "none",
                        **TABULAR_NUMS_STYLE,
                    },
                ),
                width="100%",
                align="start",
                spacing="3",
            ),
            rx.hstack(
                rx.text(
                    "매수 ₩" + cost.to_string(),
                    color=COLOR_INK_MUTED_48,
                    style={"font_size": "12px", **TABULAR_NUMS_STYLE},
                ),
                rx.text(
                    "·",
                    color=COLOR_INK_MUTED_48,
                    style={"font_size": "12px"},
                ),
                rx.text(
                    "손익 ₩"
                    + profit.to_string()
                    + " ("
                    + return_rate.to_string()
                    + "%)",
                    color=rx.cond(is_gain, GAIN_GREEN, LOSS_RED),
                    style={
                        "font_size": "12px",
                        "font_weight": "500",
                        **TABULAR_NUMS_STYLE,
                    },
                ),
                spacing="2",
                align="center",
                wrap="wrap",
                margin_top="8px",
            ),
            rx.cond(
                item["note"] != "",
                rx.text(
                    item["note"],
                    color=COLOR_INK_MUTED_48,
                    style={
                        "font_size": "12px",
                        "margin_top": "4px",
                        "font_style": "italic",
                    },
                ),
                rx.fragment(),
            ),
            spacing="2",
            align="stretch",
            width="100%",
        ),
        padding="20px 22px",
        bg=COLOR_PEARL,
        border=f"1px solid {COLOR_HAIRLINE}",
        border_radius="14px",
        width="100%",
        transition="all 0.18s ease",
        _hover={"background_color": COLOR_CANVAS},
    )


def page() -> rx.Component:
    return rx.vstack(
        hero("Investments", "투자자산", "포트폴리오 성과를 한눈에."),
        rx.cond(
            State.investments.length() == 0,
            empty_state(
                "아직 등록된 투자자산이 없습니다.",
                "data.json에서 추가하세요.",
            ),
            rx.fragment(),
        ),
        rx.cond(
            State.investments.length() > 0,
            rx.vstack(
                section_label("보유 종목"),
                rx.vstack(
                    rx.foreach(State.investments, _investment_card),
                    spacing="3",
                    width="100%",
                ),
                rx.box(
                    rx.text(
                        "세부 종목 입력은 Phase 2에서 지원 예정",
                        color=COLOR_INK_MUTED_48,
                        style={"font_size": "12px"},
                    ),
                    padding="10px 14px",
                    bg=COLOR_PEARL,
                    border=f"1px solid {COLOR_HAIRLINE}",
                    border_radius="10px",
                    margin_top="12px",
                    width="100%",
                ),
                section_label("요약"),
                rx.grid(
                    metric_card(
                        "매수금액",
                        State.won_total_investment_cost,
                        "원금 합계",
                    ),
                    metric_card(
                        "평가금액",
                        State.won_total_investments,
                        "시가 × 수량",
                        accent=True,
                    ),
                    metric_card(
                        "평가손익",
                        State.won_investment_profit,
                        State.investment_return_rate_str,
                    ),
                    metric_card(
                        "연간 배당",
                        State.won_annual_dividend,
                        "배당 합계",
                    ),
                    columns={"initial": "1", "xs": "2", "md": "4"},
                    spacing={"initial": "3", "md": "4"},
                    width="100%",
                ),
                spacing="0",
                align="stretch",
                width="100%",
            ),
            rx.fragment(),
        ),
        width="100%",
        spacing="0",
        align="stretch",
    )
