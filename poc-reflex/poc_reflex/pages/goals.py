"""목표관리 — 재무 목표별 진행률 카드 (읽기 전용).

savings/real_estate 표준 패턴 + progress bar (HTML/CSS).
- 좌상단: 목표명 + ₩target_amount caption
- 우상단: 진행률 % (큰 숫자, 100% 이상이면 GAIN_GREEN + 체크 아이콘)
- 하단: progress bar 6px, width = current/target * 100% (clamp 100)
- 카드 하단 메타: ₩current / ₩target
- 빈 상태: empty_state
"""

from __future__ import annotations

import reflex as rx

from ..components import editable_table, empty_state, hero, metric_card, section_label
from ..state import State
from ..styles import (
    COLOR_CANVAS,
    COLOR_DIVIDER_SOFT,
    COLOR_HAIRLINE,
    COLOR_INK,
    COLOR_INK_MUTED_48,
    COLOR_INK_MUTED_80,
    COLOR_PEARL,
    COLOR_PRIMARY,
    GAIN_GREEN,
    TABULAR_NUMS_STYLE,
)

_COLUMNS = [
    {"field": "name", "label": "목표명", "type": "text", "width": "1 1 140px"},
    {"field": "target_amount", "label": "목표금액(₩)", "type": "number", "width": "1 1 130px"},
    {"field": "current_amount", "label": "현재금액(₩)", "type": "number", "width": "1 1 130px"},
    {"field": "monthly_contribution", "label": "월저축액(₩)", "type": "number", "width": "1 1 120px"},
    {"field": "target_date", "label": "목표일", "type": "text", "width": "1 1 110px"},
]


def _progress_bar(width_str, achieved, value_label) -> rx.Component:
    """6px 막대 — progressbar role + aria-valuenow (스크린리더 진행률 안내)."""
    return rx.box(
        rx.box(
            width=width_str,
            height="100%",
            bg=rx.cond(achieved, GAIN_GREEN, COLOR_PRIMARY),
            border_radius="9999px",
            transition="width 0.4s ease",
            style={
                "@media (prefers-reduced-motion: reduce)": {
                    "transition": "none",
                },
            },
        ),
        width="100%",
        height="6px",
        bg=COLOR_DIVIDER_SOFT,
        border_radius="9999px",
        overflow="hidden",
        margin_top="1rem",
        role="progressbar",
        aria_valuenow=value_label,
        aria_valuemin="0",
        aria_valuemax="100",
        aria_label="목표 진행률",
    )


def _goal_card(item: rx.Var) -> rx.Component:
    """단일 목표 카드 (State.goals_display 기반 — 콤마 포맷·진행률 사전 계산)."""
    achieved = item["achieved"]
    return rx.box(
        rx.vstack(
            # ─── 상단: 좌측(이름/목표액) ↔ 우측(진행률 %) ───
            rx.hstack(
                rx.vstack(
                    rx.text(
                        "GOAL",
                        size="1",
                        weight="bold",
                        color=COLOR_PRIMARY,
                        text_transform="uppercase",
                        letter_spacing="0.04em",
                    ),
                    rx.text(
                        item["name"],
                        color=COLOR_INK,
                        style={
                            "font_size": "20px",
                            "font_weight": "600",
                            "line_height": "1.2",
                            "letter_spacing": "-0.01em",
                            "margin_top": "4px",
                            "text_decoration": "none",
                        },
                    ),
                    rx.text(
                        item["won_target"],
                        size="1",
                        color=COLOR_INK_MUTED_48,
                        margin_top="0.25rem",
                        style=TABULAR_NUMS_STYLE,
                    ),
                    spacing="0",
                    align="start",
                ),
                rx.spacer(),
                rx.hstack(
                    rx.cond(
                        achieved,
                        rx.icon("circle-check", size=22, color=GAIN_GREEN),
                        rx.fragment(),
                    ),
                    rx.text(
                        item["pct_int"].to_string() + "%",
                        color=rx.cond(achieved, GAIN_GREEN, COLOR_INK),
                        style={
                            "font_size": "28px",
                            "font_weight": "600",
                            "line_height": "1.1",
                            "letter_spacing": "-0.02em",
                            "text_decoration": "none",
                            "white_space": "nowrap",
                            **TABULAR_NUMS_STYLE,
                        },
                    ),
                    spacing="2",
                    align="center",
                ),
                width="100%",
                align="start",
                spacing="3",
                wrap="wrap",
            ),
            # ─── progress bar ───
            _progress_bar(item["pct_width"], achieved, item["pct_int"]),
            # ─── 하단 메타: 현재 / 목표 ───
            rx.text(
                item["current_target"],
                size="1",
                color=COLOR_INK_MUTED_80,
                margin_top="0.75rem",
                style=TABULAR_NUMS_STYLE,
            ),
            rx.cond(
                item["has_date"],
                rx.text(
                    item["date_label"],
                    size="1",
                    color=COLOR_INK_MUTED_48,
                    margin_top="0.25rem",
                ),
                rx.fragment(),
            ),
            spacing="0",
            align="stretch",
            width="100%",
        ),
        padding=rx.breakpoints(initial="20px", md="24px"),
        bg=COLOR_PEARL,
        border=f"1px solid {COLOR_HAIRLINE}",
        border_radius="18px",
        width="100%",
        transition="background-color 0.18s ease",
        _hover={"background_color": COLOR_CANVAS},
        style={
            "@media (prefers-reduced-motion: reduce)": {
                "transition": "none",
            },
        },
    )


def page() -> rx.Component:
    return rx.vstack(
        hero("목표", "목표관리", "가까이 갈수록 선명해지는 미래."),
        rx.cond(
            State.goals.length() == 0,
            empty_state(
                "아직 목표가 없습니다.",
                "아래 '목표 추가' 버튼으로 첫 재무 목표를 등록해 보세요.",
                cta_label="목표 추가",
                on_cta_click=State.add_goals,
            ),
            rx.vstack(
                rx.foreach(State.goals_display, _goal_card),
                spacing="3",
                width="100%",
            ),
        ),
        section_label("목표 편집"),
        editable_table(
            State.goals,
            _COLUMNS,
            on_update=State.update_goals,
            on_add=State.add_goals,
            on_delete=State.delete_goals,
            add_label="+ 목표 추가",
            row_label="목표",
        ),
        section_label("요약"),
        rx.grid(
            metric_card(
                "등록된 목표 수",
                State.goals.length().to_string() + "개",
                "활성 재무 목표",
                accent=True,
            ),
            metric_card(
                "평균 진행률",
                "—",
                "상세 계산은 추후 제공",
            ),
            columns={"initial": "1", "xs": "2", "md": "3"},
            spacing={"initial": "3", "md": "4"},
            width="100%",
        ),
        width="100%",
        spacing="0",
        align="stretch",
    )
