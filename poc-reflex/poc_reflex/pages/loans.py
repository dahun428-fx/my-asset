"""대출 · 부채 — 정직하게, 한눈에 (읽기 전용).

savings/real_estate 표준 패턴 + 부채 도메인 규칙:
- 6% 이상: '고금리' 칩
- 마이너스통장: credit_limit 사용률 표시 + R03(70%↑) 경고 칩
- 주택담보대출 + is_owner_resident: R15 정보 칩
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
    DANGER_RED,
    LOSS_RED,
    TABULAR_NUMS_STYLE,
    WARN_AMBER,
)

_COLUMNS = [
    {"field": "type", "label": "구분", "type": "select",
     "options": ["주택담보대출", "신용대출", "전세대출", "마이너스통장", "카드론", "기타"], "width": "1 1 120px"},
    {"field": "institution", "label": "금융기관", "type": "text", "width": "1 1 100px"},
    {"field": "principal", "label": "원금(₩)", "type": "number", "width": "1 1 120px"},
    {"field": "balance", "label": "잔액(₩)", "type": "number", "width": "1 1 120px"},
    {"field": "interest_rate", "label": "이자율(%)", "type": "number", "width": "1 1 90px"},
    {"field": "monthly_payment", "label": "월상환(₩)", "type": "number", "width": "1 1 110px"},
    {"field": "repayment_type", "label": "상환방식", "type": "select",
     "options": ["원리금균등", "원금균등", "만기일시", "거치식"], "width": "1 1 110px"},
    {"field": "credit_limit", "label": "한도(₩,마통)", "type": "number", "width": "1 1 120px"},
    {"field": "maturity_date", "label": "만기일", "type": "text", "width": "1 1 110px"},
    {"field": "note", "label": "메모", "type": "text", "width": "1 1 120px"},
]


# ─── 칩 헬퍼 ────────────────────────────────────────────────


def _pill(text: str | rx.Var, fg: str, bg: str) -> rx.Component:
    """공통 칩: 11px / 9999px / 2px 8px."""
    return rx.box(
        rx.text(
            text,
            color=fg,
            weight="medium",
            style={"font_size": "11px", "line_height": "1"},
        ),
        bg=bg,
        padding="2px 8px",
        border_radius="9999px",
        style={"display": "inline-flex", "align_items": "center"},
    )


def _high_rate_chip() -> rx.Component:
    """이자율 6% 이상 — '고금리' 경고."""
    return _pill("고금리", LOSS_RED, "rgba(192, 57, 43, 0.08)")


def _r03_chip() -> rx.Component:
    """마이너스통장 사용률 70% 이상 — R03 경고."""
    return _pill("R03  사용률 70%↑", DANGER_RED, "rgba(192, 57, 43, 0.10)")


def _r15_chip() -> rx.Component:
    """주담대 + 세대주 — R15 공제 점검 안내."""
    return _pill(
        "세대주 · 공제 가능성 점검 (R15)",
        COLOR_PRIMARY,
        "rgba(0, 102, 204, 0.08)",
    )


def _institution_chip(institution: rx.Var) -> rx.Component:
    return _pill(institution.to_string(), COLOR_INK_MUTED_48, COLOR_PARCHMENT)


# ─── 대출 카드 ──────────────────────────────────────────────


def _loan_card(item: rx.Var) -> rx.Component:
    """단일 대출 카드.

    상단: type + (institution 칩) + (고금리 칩)
    메인: ₩balance
    보조: 이자율 · 월상환 · 상환방식
    하단(조건부):
      - 마이너스통장: 한도 / 사용률 + (R03 칩)
      - 주담대 + is_owner_resident: R15 칩
      - note
    """
    rate = item["interest_rate"].to(float)
    is_high_rate = rate >= 6
    is_credit_line = item["type"] == "마이너스통장"
    is_mortgage_resident = (item["type"] == "주택담보대출") & (
        item["is_owner_resident"] == True  # noqa: E712 — Reflex Var 비교
    )
    # credit_limit는 마이너스통장에만 존재. JS optional access는 undefined를 반환.
    # Reflex Var 비교에는 int 타입이 필요하므로 .to(int) 캐스팅 — 없으면 0으로 본다.
    credit_limit = item["credit_limit"].to(int)
    has_credit_limit = is_credit_line & (credit_limit > 0)
    r03_active = is_credit_line & (State.credit_line_usage_pct >= 70)

    return rx.box(
        rx.vstack(
            # ─── 상단 메타 (type / institution / 고금리) ───
            rx.hstack(
                rx.text(
                    item["type"].to_string(),
                    size="1",
                    weight="bold",
                    color=COLOR_PRIMARY,
                    text_transform="uppercase",
                    letter_spacing="0.04em",
                ),
                rx.cond(
                    item["institution"],
                    _institution_chip(item["institution"]),
                    rx.fragment(),
                ),
                rx.spacer(),
                rx.cond(is_high_rate, _high_rate_chip(), rx.fragment()),
                width="100%",
                align="center",
                spacing="2",
                wrap="wrap",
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
            # ─── 보조: 이자율 · 월상환 · 방식 ───
            rx.text(
                "이자율 "
                + rate.to_string()
                + "%  ·  월 ₩"
                + item["monthly_payment"].to_string()
                + "  ·  "
                + item["repayment_type"].to_string(),
                size="2",
                color=COLOR_INK_MUTED_80,
                margin_top="0.5rem",
                style=TABULAR_NUMS_STYLE,
            ),
            # ─── 마이너스통장 한도 / 사용률 ───
            rx.cond(
                has_credit_limit,
                rx.hstack(
                    rx.text(
                        "한도 ₩"
                        + credit_limit.to_string()
                        + "  ·  사용 "
                        + State.credit_line_usage_str
                        + " (R03/R04)",
                        size="1",
                        color=COLOR_INK_MUTED_48,
                        style=TABULAR_NUMS_STYLE,
                    ),
                    rx.cond(r03_active, _r03_chip(), rx.fragment()),
                    spacing="2",
                    align="center",
                    margin_top="0.5rem",
                    wrap="wrap",
                ),
                rx.fragment(),
            ),
            # ─── 주담대 + 세대주: R15 정보 칩 ───
            rx.cond(
                is_mortgage_resident,
                rx.box(_r15_chip(), margin_top="0.5rem"),
                rx.fragment(),
            ),
            # ─── note ───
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


# ─── 페이지 ────────────────────────────────────────────────


def page() -> rx.Component:
    return rx.vstack(
        hero("Liabilities", "대출 · 부채", "갚아야 할 돈, 정직하게."),
        rx.cond(
            State.loans.length() == 0,
            empty_state(
                "등록된 대출이 없어요",
                "주담대 · 신용대출 · 마이너스통장을 등록하면 부채 구조가 보입니다.",
            ),
            rx.vstack(
                rx.foreach(State.loans, _loan_card),
                spacing="3",
                width="100%",
            ),
        ),
        section_label("항목 편집"),
        editable_table(
            State.loans,
            _COLUMNS,
            on_update=State.update_loans,
            on_add=State.add_loans,
            on_delete=State.delete_loans,
            add_label="+ 대출 추가",
        ),
        section_label("요약"),
        rx.grid(
            metric_card(
                "총 대출잔액",
                State.won_total_loans,
                "현재 잔액 합계",
                accent=True,
            ),
            metric_card(
                "월 총 상환액",
                State.won_monthly_loan_payment,
                "원리금 합계",
            ),
            metric_card(
                "가중평균 이자율",
                State.weighted_avg_loan_rate_str,
                "잔액 가중 평균",
            ),
            columns={"initial": "1", "xs": "2", "md": "3"},
            spacing={"initial": "3", "md": "4"},
            width="100%",
        ),
        width="100%",
        spacing="0",
        align="stretch",
    )
