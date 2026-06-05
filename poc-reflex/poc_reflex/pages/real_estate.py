"""부동산 — 인라인 편집 테이블 + 시가/순자산/임대수입 metric."""

from __future__ import annotations

import reflex as rx

from ..components import editable_table, hero, metric_card, section_label
from ..state import State

_COLUMNS = [
    {"field": "type", "label": "구분", "type": "select",
     "options": ["아파트", "오피스텔", "단독주택", "상가", "토지", "기타"], "width": "1 1 100px"},
    {"field": "location", "label": "소재지", "type": "text", "width": "1 1 110px"},
    {"field": "acquired_date", "label": "취득일", "type": "text", "width": "1 1 110px"},
    {"field": "purchase_price", "label": "취득가(₩)", "type": "number", "width": "1 1 130px"},
    {"field": "market_value", "label": "현재시가(₩)", "type": "number", "width": "1 1 130px"},
    {"field": "deposit_received", "label": "받은보증금(₩)", "type": "number", "width": "1 1 120px"},
    {"field": "monthly_rent", "label": "월세(₩)", "type": "number", "width": "1 1 100px"},
    {"field": "loan_balance", "label": "대출잔액(₩)", "type": "number", "width": "1 1 130px"},
    {"field": "note", "label": "메모", "type": "text", "width": "1 1 120px"},
]


def page() -> rx.Component:
    return rx.vstack(
        hero("부동산", "부동산", "내가 살고 있는 곳, 가지고 있는 가치."),
        section_label("보유 부동산"),
        editable_table(
            State.real_estate,
            _COLUMNS,
            on_update=State.update_real_estate,
            on_add=State.add_real_estate,
            on_delete=State.delete_real_estate,
            add_label="+ 부동산 추가",
            row_label="부동산",
        ),
        rx.cond(
            State.real_estate.length() > 0,
            rx.vstack(
                section_label("요약"),
                rx.grid(
                    metric_card("총 시가", State.won_total_real_estate_value, "시장가 기준"),
                    metric_card("순자산가치", State.won_total_real_estate_equity, "시가 − 대출잔액", accent=True),
                    metric_card("월 임대수입", State.won_total_monthly_rent, "월세 합계"),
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
