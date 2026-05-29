"""연금자산 — IRP · 회사 DC · 국민연금 (읽기 전용).

savings/real_estate 표준 패턴 준수:
- hero(eyebrow/title/lead) + 카드 리스트 + section_label("요약") + metric_card 3개
- 큰 금액 표시는 rx.text + style (heading 금지) + TABULAR_NUMS_STYLE
- 국민연금(예상수령): "자산 합산 제외" 칩 노출
"""

from __future__ import annotations

import reflex as rx

from ..components import editable_table, empty_state, hero, metric_card, section_label
from ..state import State
from ..styles import (
    COLOR_CANVAS,
    COLOR_HAIRLINE,
    COLOR_INK,
    COLOR_INK_MUTED_48,
    COLOR_INK_MUTED_80,
    COLOR_PARCHMENT,
    COLOR_PEARL,
    COLOR_PRIMARY,
    TABULAR_NUMS_STYLE,
)

_COLUMNS = [
    {"field": "type", "label": "구분", "type": "select",
     "options": ["회사 퇴직연금(DC)", "회사 퇴직연금(DB)", "개인형 IRP", "연금저축펀드",
                 "연금저축보험", "국민연금(예상수령)", "기타"], "width": "1 1 130px"},
    {"field": "institution", "label": "운용사", "type": "text", "width": "1 1 110px"},
    {"field": "product", "label": "상품/운용", "type": "text", "width": "1 1 120px"},
    {"field": "balance", "label": "평가금액(₩)", "type": "number", "width": "1 1 130px"},
    {"field": "monthly_contribution", "label": "월 납입(₩)", "type": "number", "width": "1 1 110px"},
    {"field": "expected_payout_age", "label": "수령나이", "type": "number", "width": "1 1 90px"},
    {"field": "note", "label": "메모", "type": "text", "width": "1 1 120px"},
]


def _excluded_chip() -> rx.Component:
    """국민연금(예상수령) 전용 — '자산 합산 제외' 표시 칩."""
    return rx.box(
        rx.text(
            "자산 합산 제외",
            color=COLOR_INK_MUTED_48,
            weight="medium",
            style={"font_size": "11px", "line_height": "1"},
        ),
        bg=COLOR_INK_MUTED_48 + "1f",  # ~12% alpha — neutral 배경
        padding="2px 8px",
        border_radius="9999px",
        style={"display": "inline-flex", "align_items": "center"},
    )


def _pension_card(item: rx.Var) -> rx.Component:
    """단일 연금 카드.

    - 상단: type + product 칩 + (NPS이면 '자산 합산 제외' 칩)
    - 메인: ₩balance (큰 금액)
    - 보조: 월 납입 · 예상수령 연령 · note
    """
    is_nps = item["type"] == "국민연금(예상수령)"

    return rx.box(
        rx.vstack(
            # ─── eyebrow type ───
            rx.hstack(
                rx.text(
                    item["type"].to_string(),
                    size="1",
                    weight="bold",
                    color=COLOR_PRIMARY,
                    text_transform="uppercase",
                    letter_spacing="0.04em",
                ),
                rx.spacer(),
                rx.cond(is_nps, _excluded_chip(), rx.fragment()),
                width="100%",
                align="center",
            ),
            # ─── product (제목) ───
            rx.text(
                item["product"].to_string(),
                as_="div",
                color=COLOR_INK,
                font_size="18px",
                margin_top="0.25rem",
                style={"font_weight": "600", "letter_spacing": "-0.01em", "text_decoration": "none"},
            ),
            # ─── institution (캡션) ───
            rx.cond(
                item["institution"],
                rx.text(
                    item["institution"].to_string(),
                    size="2",
                    color=COLOR_INK_MUTED_48,
                    margin_top="0.125rem",
                ),
                rx.fragment(),
            ),
            # ─── balance (큰 금액) ───
            rx.text(
                "₩" + item["balance"].to_string(),
                color=COLOR_INK,
                style={
                    "font_size": "28px",
                    "font_weight": "600",
                    "line_height": "1.1",
                    "letter_spacing": "-0.02em",
                    "margin_top": "12px",
                    "text_decoration": "none",
                    "white_space": "nowrap",
                    **TABULAR_NUMS_STYLE,
                },
            ),
            # ─── 보조 메타: 월 납입 · 예상수령 · note ───
            rx.text(
                "월 납입 ₩"
                + item["monthly_contribution"].to_string()
                + "  ·  예상수령 연령 "
                + item["expected_payout_age"].to_string()
                + "세",
                size="2",
                color=COLOR_INK_MUTED_80,
                margin_top="0.5rem",
                style=TABULAR_NUMS_STYLE,
            ),
            rx.cond(
                item["note"],
                rx.text(
                    item["note"].to_string(),
                    size="1",
                    color=COLOR_INK_MUTED_48,
                    margin_top="0.5rem",
                ),
                rx.fragment(),
            ),
            spacing="0",
            align="start",
            width="100%",
        ),
        padding={"initial": "16px 18px", "md": "20px 24px"},
        bg=COLOR_PEARL,
        border=f"1px solid {COLOR_HAIRLINE}",
        border_radius="18px",
        width="100%",
        transition="background-color 0.18s ease",
        _hover={"background_color": COLOR_CANVAS},
    )


def page() -> rx.Component:
    return rx.vstack(
        hero("Pension", "연금자산", "IRP · 회사 DC · 국민연금까지."),
        rx.cond(
            State.pension.length() == 0,
            empty_state(
                "아직 등록된 연금자산이 없어요",
                "IRP · 퇴직연금 · 국민연금을 등록하면 은퇴 후 현금흐름의 기둥이 보입니다.",
            ),
            rx.vstack(
                rx.foreach(State.pension, _pension_card),
                spacing="3",
                width="100%",
            ),
        ),
        section_label("항목 편집"),
        editable_table(
            State.pension,
            _COLUMNS,
            on_update=State.update_pension,
            on_add=State.add_pension,
            on_delete=State.delete_pension,
            add_label="+ 연금 추가",
        ),
        section_label("요약"),
        rx.grid(
            metric_card(
                "총 연금자산",
                State.won_total_pension,
                "IRP · DC 합계 (국민연금 제외)",
                accent=True,
            ),
            metric_card(
                "월 총 납입액",
                State.won_monthly_pension_contribution,
                "개인 + 회사 부담금",
            ),
            metric_card(
                "연간 납입액",
                State.won_annual_pension_contribution,
                "세액공제 한도 체크용",
            ),
            columns={"initial": "1", "xs": "2", "md": "3"},
            spacing={"initial": "3", "md": "4"},
            width="100%",
        ),
        width="100%",
        spacing="0",
        align="stretch",
    )
