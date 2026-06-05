"""투자자산 — 인라인 편집 테이블 + 포트폴리오 평가손익 metric."""

from __future__ import annotations

import reflex as rx

from ..components import editable_table, hero, metric_card, section_label
from ..state import State

_COLUMNS = [
    {"field": "type", "label": "구분", "type": "select",
     "options": ["주식", "ETF", "펀드", "채권", "암호화폐", "기타"], "width": "1 1 90px"},
    {"field": "name", "label": "종목명", "type": "text", "width": "1 1 120px"},
    {"field": "purchase_date", "label": "매수일", "type": "text", "width": "1 1 110px"},
    {"field": "purchase_price", "label": "매수단가(₩)", "type": "number", "width": "1 1 120px"},
    {"field": "quantity", "label": "수량", "type": "number", "width": "1 1 80px"},
    {"field": "current_price", "label": "현재가(₩)", "type": "number", "width": "1 1 110px"},
    {"field": "annual_dividend", "label": "연간배당(₩)", "type": "number", "width": "1 1 110px"},
    {"field": "note", "label": "메모", "type": "text", "width": "1 1 120px"},
]


def page() -> rx.Component:
    return rx.vstack(
        hero("투자", "투자자산", "포트폴리오 성과를 한눈에."),
        section_label("보유 종목"),
        editable_table(
            State.investments,
            _COLUMNS,
            on_update=State.update_investments,
            on_add=State.add_investments,
            on_delete=State.delete_investments,
            add_label="+ 종목 추가",
            row_label="종목",
        ),
        rx.cond(
            State.investments.length() > 0,
            rx.vstack(
                section_label("요약"),
                rx.grid(
                    metric_card("매수금액", State.won_total_investment_cost, "원금 합계"),
                    metric_card("평가금액", State.won_total_investments, "시가 × 수량", accent=True),
                    metric_card("평가손익", State.won_investment_profit, State.investment_return_rate_str),
                    metric_card("연간 배당", State.won_annual_dividend, "배당 합계"),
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
