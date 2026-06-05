"""예적금 · 현금 — 인라인 편집 테이블 + 총 예치금액 / 월 이자수입.

편집: editable_table (State.savings CRUD). 저장은 sub-nav '저장'(→ MongoDB).
"""

from __future__ import annotations

import reflex as rx

from ..components import editable_table, hero, metric_card, section_label
from ..state import State

_COLUMNS = [
    {"field": "type", "label": "구분", "type": "select",
     "options": ["보통예금", "정기예금", "적금", "CMA", "외화예금"], "width": "1 1 110px"},
    {"field": "institution", "label": "금융기관", "type": "text", "width": "1 1 110px"},
    {"field": "product", "label": "상품명", "type": "text", "width": "1 1 120px"},
    {"field": "amount", "label": "예치금액(₩)", "type": "number", "width": "1 1 130px"},
    {"field": "interest_rate", "label": "이자율(%)", "type": "number", "width": "1 1 90px"},
    {"field": "maturity_date", "label": "만기일", "type": "text", "width": "1 1 110px"},
    {"field": "note", "label": "메모", "type": "text", "width": "1 1 120px"},
]


def page() -> rx.Component:
    return rx.vstack(
        hero("예적금", "예적금 · 현금", "안전한 저축의 현황을 한눈에."),
        section_label("보유 상품"),
        editable_table(
            State.savings,
            _COLUMNS,
            on_update=State.update_savings,
            on_add=State.add_savings,
            on_delete=State.delete_savings,
            add_label="+ 예적금 추가",
            row_label="예적금",
        ),
        rx.cond(
            State.savings.length() > 0,
            rx.vstack(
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
