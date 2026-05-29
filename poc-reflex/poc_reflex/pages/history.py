"""연도별 이력 — 연말정산 영수증 시계열 (읽기 전용).

차트/지표는 State.@rx.var (DB의 taxHistory 기반, reactive). 모듈 레벨 파일 I/O 없음.
"""

from __future__ import annotations

import reflex as rx

from ..components import empty_state, hero, metric_card, section_label
from ..state import State
from ..styles import COLOR_CANVAS, COLOR_HAIRLINE


def _chart_box(figure_var) -> rx.Component:
    return rx.box(
        rx.plotly(data=figure_var, width="100%", height="320px"),
        padding={"initial": "12px", "md": "16px"},
        bg=COLOR_CANVAS,
        border=f"1px solid {COLOR_HAIRLINE}",
        border_radius="18px",
        width="100%",
        overflow="hidden",
    )


def _content() -> rx.Component:
    m = State.history_metrics
    return rx.vstack(
        section_label("최신 연도 핵심 지표"),
        rx.grid(
            metric_card("총수입", m["income"], m["income_growth"], accent=True),
            metric_card("카드사용", m["spending"], m["spending_growth"]),
            metric_card("4대보험 부담", m["ins4"], "국민연금·건강·고용"),
            metric_card("결정세액", m["tax"], "연말정산 후 산출"),
            columns={"initial": "1", "xs": "2", "md": "4"},
            spacing={"initial": "3", "md": "4"},
            width="100%",
        ),
        section_label("수입 추이"),
        _chart_box(State.history_salary_figure),
        section_label("카드 · 현금 사용"),
        _chart_box(State.history_spending_figure),
        section_label("보험 · 세금 상세"),
        rx.grid(
            _chart_box(State.history_insurance_figure),
            _chart_box(State.history_medical_figure),
            columns={"initial": "1", "md": "2"},
            spacing={"initial": "3", "md": "4"},
            width="100%",
        ),
        rx.box(height="1rem"),
        _chart_box(State.history_4ins_figure),
        rx.box(height="1rem"),
        _chart_box(State.history_tax_figure),
        section_label("연도별 누적"),
        rx.grid(
            metric_card("총수입 누적", m["cum_income"], "전 기간 합계", accent=True),
            metric_card("카드사용 누적", m["cum_spending"], "신용+직불+현금영수증"),
            metric_card("국민연금 본인 누적", m["cum_nps"], "본인 부담분"),
            metric_card("건강보험 누적", m["cum_health"], "본인 부담분"),
            metric_card("보장성보험료 누적", m["cum_insur"], "세액공제 한도 100만"),
            metric_card("의료비 누적", m["cum_medical"], "총소득 3% 초과분 공제"),
            metric_card("환급액 누적", m["cum_refund"], "원천징수 환급"),
            metric_card("청년감면 누적", m["cum_youth"], "중소기업 청년 소득세 감면"),
            columns={"initial": "1", "xs": "2", "md": "4"},
            spacing={"initial": "3", "md": "4"},
            width="100%",
        ),
        spacing="0",
        align="stretch",
        width="100%",
    )


def page() -> rx.Component:
    return rx.vstack(
        hero("History", "연도별 이력", "5년의 흐름 속에 진짜 변화가 보인다."),
        rx.cond(
            State.has_history,
            _content(),
            empty_state(
                "이력 데이터가 없습니다",
                "연말정산 연도별 데이터가 등록되면 여기에 차트가 표시됩니다.",
            ),
        ),
        width="100%",
        spacing="0",
        align="stretch",
    )
