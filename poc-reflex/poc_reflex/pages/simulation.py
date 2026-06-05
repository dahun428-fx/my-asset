"""자산 시뮬레이션 — reactive 30년 자산 추이 + 편집 가능 가정값 + 시나리오 프리셋.

차트/마일스톤은 State.@rx.var (DB 자산 + 현금흐름 저축·투자 기반).
시나리오 버튼 클릭 → 프리셋 적용, 가정값 입력 → 즉시 재계산.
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


def _scenario_button(label: str) -> rx.Component:
    is_active = State.sim_scenario == label
    return rx.button(
        rx.text(
            label,
            color=rx.cond(is_active, COLOR_PRIMARY, COLOR_INK_MUTED_80),
            style={"font_size": "13px", "font_weight": "600", "letter_spacing": "-0.01em",
                   "text_align": "center", "text_decoration": "none"},
        ),
        on_click=State.set_scenario(label),
        padding="10px 12px",
        bg=rx.cond(is_active, COLOR_CANVAS, COLOR_PEARL),
        border=rx.cond(is_active, f"1px solid {COLOR_PRIMARY}", f"1px solid {COLOR_HAIRLINE}"),
        border_radius="10px",
        width="100%",
        variant="ghost",
        aria_label=f"{label} 시나리오 적용",
        transition="background-color 0.18s ease, border-color 0.18s ease",
        _hover={"border_color": COLOR_PRIMARY},
        style={
            "@media (prefers-reduced-motion: reduce)": {
                "transition": "none",
            },
        },
    )


def _assumption_input(label: str, field: str, unit: str) -> rx.Component:
    return rx.box(
        rx.vstack(
            rx.text(label, size="1", weight="bold", color=COLOR_INK_MUTED_48,
                    text_transform="uppercase", letter_spacing="0.04em"),
            rx.hstack(
                rx.debounce_input(
                    rx.input(
                        value=State.simulation[field].to_string(),
                        type="number",
                        on_change=lambda v: State.set_sim(field, v),
                        size="2",
                        width="84px",
                        aria_label=label,
                        name=field,
                        style=TABULAR_NUMS_STYLE,
                    ),
                    debounce_timeout=350,
                ),
                rx.text(unit, color=COLOR_INK_MUTED_80, style={"font_size": "13px", "margin_left": "4px"}),
                spacing="0",
                align="center",
                margin_top="6px",
            ),
            spacing="0",
            align="start",
        ),
        padding={"initial": "14px 16px", "md": "18px 20px"},
        bg=COLOR_PEARL,
        border=f"1px solid {COLOR_HAIRLINE}",
        border_radius="14px",
        width="100%",
    )


def page() -> rx.Component:
    return rx.vstack(
        hero("시뮬레이션", "자산 성장 시뮬레이션", "지금부터 30년, 어디까지 갈 수 있을까."),
        rx.grid(
            _scenario_button("보수"),
            _scenario_button("기본"),
            _scenario_button("낙관"),
            _scenario_button("사용자 정의"),
            columns={"initial": "2", "sm": "4"},
            spacing="2",
            width="100%",
        ),
        section_label("시뮬레이션 가정값 (직접 편집)"),
        rx.grid(
            _assumption_input("예적금 수익률", "savings_return", "%"),
            _assumption_input("투자자산 수익률", "investment_return", "%"),
            _assumption_input("부동산 상승률", "real_estate_appreciation", "%"),
            _assumption_input("물가상승률", "inflation", "%"),
            _assumption_input("기간", "years", "년"),
            columns={"initial": "1", "xs": "2", "sm": "3", "md": "5"},
            spacing="3",
            width="100%",
        ),
        section_label("연도별 자산 추이"),
        rx.box(
            rx.plotly(data=State.simulation_figure, width="100%", height="460px"),
            width="100%",
            padding={"initial": "12px", "md": "16px"},
            bg=COLOR_CANVAS,
            border=f"1px solid {COLOR_HAIRLINE}",
            border_radius="18px",
        ),
        rx.text(
            "※ 현재 자산 + 현금흐름의 월 저축·투자 기준 복리 추정 (연 1,200만 원 대출 상환 가정).",
            size="1",
            color=COLOR_INK_MUTED_48,
            margin_top="0.75rem",
        ),
        section_label("최종 연도 마일스톤"),
        rx.grid(
            metric_card("최종 예적금", State.won_sim_final_savings, "원리금 + 정기 저축"),
            metric_card("최종 투자합", State.won_sim_final_invest, "투자자산 + 연금"),
            metric_card("최종 부동산", State.won_sim_final_real_estate, "시세 상승 누적"),
            metric_card("최종 순자산 (실질)", State.won_sim_final_real_net, "인플레 반영", accent=True),
            columns={"initial": "1", "xs": "2", "md": "4"},
            spacing={"initial": "3", "md": "4"},
            width="100%",
        ),
        width="100%",
        spacing="0",
        align="stretch",
    )
