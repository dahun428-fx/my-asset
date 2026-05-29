"""부동산 — 보유 부동산 카드 리스트 + 시가/순자산/임대수입 metric.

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


def _real_estate_card(item) -> rx.Component:
    """단일 부동산 카드 — type + location + ₩market_value + meta."""
    return rx.box(
        rx.vstack(
            rx.hstack(
                rx.vstack(
                    rx.text(
                        item["type"],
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
                            item["location"] != "",
                            item["location"],
                            "(소재지 미입력)",
                        ),
                        color=COLOR_INK_MUTED_48,
                        style={"font_size": "12px", "margin_top": "2px"},
                    ),
                    spacing="0",
                    align="start",
                    flex="1",
                ),
                rx.text(
                    "₩" + item["market_value"].to_string(),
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
                "취득 ₩"
                + item["purchase_price"].to_string()
                + " · 대출잔액 ₩"
                + item["loan_balance"].to_string()
                + " · 월세 ₩"
                + item["monthly_rent"].to_string(),
                color=COLOR_INK_MUTED_48,
                style={"font_size": "12px", "margin_top": "8px"},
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
        hero("Real Estate", "부동산", "내가 살고 있는 곳, 가지고 있는 가치."),
        rx.cond(
            State.real_estate.length() == 0,
            empty_state(
                "아직 등록된 부동산이 없습니다.",
                "data.json에서 추가하세요.",
            ),
            rx.fragment(),
        ),
        rx.cond(
            State.real_estate.length() > 0,
            rx.vstack(
                section_label("보유 부동산"),
                rx.vstack(
                    rx.foreach(State.real_estate, _real_estate_card),
                    spacing="3",
                    width="100%",
                ),
                section_label("요약"),
                rx.grid(
                    metric_card(
                        "총 시가",
                        State.won_total_real_estate_value,
                        "시장가 기준",
                    ),
                    metric_card(
                        "순자산가치",
                        State.won_total_real_estate_equity,
                        "시가 − 대출잔액",
                        accent=True,
                    ),
                    metric_card(
                        "월 임대수입",
                        State.won_total_monthly_rent,
                        "월세 합계",
                    ),
                    columns={"initial": "1", "xs": "2", "md": "3"},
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
