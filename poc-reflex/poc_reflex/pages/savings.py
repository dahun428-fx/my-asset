"""예적금 · 현금 — 보유 예적금 카드 리스트 + 총 예치금액 / 월 이자수입.

읽기 전용. Sprint 4 표준 패턴 적용:
- rx.heading 대신 rx.text + 명시적 style (strikethrough 방지)
- TABULAR_NUMS_STYLE 큰 숫자에 적용
- 단일 Action Blue, no chrome shadow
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
    TABULAR_NUMS_STYLE,
)


def _savings_card(item) -> rx.Component:
    """단일 예적금 항목 카드 — institution + product + ₩amount + meta."""
    return rx.box(
        rx.vstack(
            rx.hstack(
                rx.vstack(
                    rx.text(
                        item["product"],
                        color=COLOR_INK,
                        style={
                            "font_size": "15px",
                            "font_weight": "600",
                            "letter_spacing": "-0.01em",
                            "text_decoration": "none",
                        },
                    ),
                    rx.text(
                        rx.cond(
                            item["institution"] != "",
                            item["institution"],
                            item["type"],
                        ),
                        color=COLOR_INK_MUTED_48,
                        style={"font_size": "12px", "margin_top": "2px"},
                    ),
                    spacing="0",
                    align="start",
                    flex="1",
                ),
                rx.text(
                    "₩" + item["amount"].to_string(),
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
            rx.text(
                rx.cond(
                    item["note"] != "",
                    "금리 "
                    + item["interest_rate"].to_string()
                    + "% · "
                    + item["note"].to_string(),
                    "금리 " + item["interest_rate"].to_string() + "%",
                ),
                color=COLOR_INK_MUTED_48,
                style={"font_size": "12px", "margin_top": "8px"},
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
        hero("Savings", "예적금 · 현금", "안전한 저축의 현황을 한눈에."),
        rx.cond(
            State.savings.length() == 0,
            empty_state(
                "예적금이 없습니다.",
                "data.json에서 추가하세요.",
            ),
            rx.fragment(),
        ),
        rx.cond(
            State.savings.length() > 0,
            rx.vstack(
                section_label("보유 상품"),
                rx.vstack(
                    rx.foreach(State.savings, _savings_card),
                    spacing="3",
                    width="100%",
                ),
                section_label("요약"),
                rx.grid(
                    metric_card(
                        "총 예치금액",
                        State.won_total_savings,
                        State.savings.length().to_string() + "개 상품",
                        accent=True,
                    ),
                    metric_card(
                        "월 이자수입 (추정)",
                        State.won_estimated_monthly_interest,
                        "잔액 × 금리 ÷ 12",
                    ),
                    columns={"initial": "1", "xs": "2", "md": "2"},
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
