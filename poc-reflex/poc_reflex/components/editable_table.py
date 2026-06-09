"""재사용 편집 테이블 — 자산/부채/목표 도메인 공통 인라인 CRUD.

각 도메인 페이지가 columns 스펙 + State의 update/add/delete 이벤트를 넘겨 재사용한다.
- text / number 셀: rx.input (on_blur 로 State 반영 → 키 입력마다 round-trip 방지)
- select 셀: rx.select
- 행 끝 삭제 버튼, 하단 "+ 추가" 버튼
- 행은 가로 스크롤 가능한 카드(모바일 대응 최소선)
"""

from __future__ import annotations

import reflex as rx

from ..styles import (
    COLOR_CANVAS,
    COLOR_HAIRLINE,
    COLOR_INK,
    COLOR_INK_MUTED_48,
    COLOR_PEARL,
    PANEL_RADIUS_SM,
    PANEL_RADIUS_XS,
    SECTION_TEXT_MARGIN_TOP,
    TABLE_HEADER_PADDING,
    TABLE_MOBILE_CARD_PADDING,
    TABLE_ROW_PADDING,
)
from .primitives import section_stack, soft_panel


def _control(item, idx, col, on_update) -> rx.Component:
    field = col["field"]
    ctype = col.get("type", "text")
    label = col["label"]
    input_name = f"row_{idx}_{field}"

    if ctype == "select":
        return rx.select(
            col["options"],
            value=item[field],
            on_change=lambda v, f=field: on_update(idx, f, v),
            size="2",
            width="100%",
            aria_label=label,
            name=input_name,
        )

    return rx.debounce_input(
        rx.input(
            value=item[field].to_string() if ctype == "number" else item[field],
            type="number" if ctype == "number" else "text",
            on_change=lambda v, f=field: on_update(idx, f, v),
            size="2",
            width="100%",
            aria_label=label,
            name=input_name,
            placeholder=label + "…",
            input_mode="decimal" if ctype == "number" else None,
            # 금융 도메인 — 브라우저 자동완성 차단 (Reflex `auto_complete=False` → autocomplete="off")
            auto_complete=False,
            spell_check=False if ctype == "number" else None,
        ),
        debounce_timeout=350,
    )


def _desktop_cell(item, idx, col, on_update) -> rx.Component:
    return rx.box(
        _control(item, idx, col, on_update),
        flex=col.get("width", "1 1 120px"),
        min_width="0",
    )


def _mobile_field(item, idx, col, on_update) -> rx.Component:
    return rx.vstack(
        rx.text(
            col["label"],
            size="1",
            weight="bold",
            color=COLOR_INK_MUTED_48,
            style={"letter_spacing": "0.04em"},
        ),
        _control(item, idx, col, on_update),
        spacing="1",
        align="stretch",
        width="100%",
    )


def _desktop_row(item, idx, columns, on_update, on_delete) -> rx.Component:
    cells = [_desktop_cell(item, idx, col, on_update) for col in columns]
    cells.append(
        rx.box(
            rx.button(
                rx.icon("trash-2", size=16),
                on_click=lambda: on_delete(idx),
                variant="ghost",
                color_scheme="gray",
                size="2",
                aria_label="항목 삭제",
            ),
            flex="0 0 auto",
        )
    )
    return rx.hstack(
        *cells,
        spacing="2",
        align="center",
        width="100%",
        padding=TABLE_ROW_PADDING,
        border_bottom=f"1px solid {COLOR_HAIRLINE}",
    )


def _mobile_row(item, idx, columns, on_update, on_delete, row_label: str) -> rx.Component:
    return soft_panel(
        rx.vstack(
            rx.hstack(
                rx.text(
                    row_label,
                    color=COLOR_INK,
                    style={"font_size": "14px", "font_weight": "700"},
                ),
                rx.spacer(),
                rx.button(
                    "삭제",
                    on_click=lambda: on_delete(idx),
                    variant="ghost",
                    color_scheme="gray",
                    size="2",
                    # 시각 라벨이 "삭제"이므로 aria_label 중복 제거
                ),
                width="100%",
                align="center",
            ),
            rx.grid(
                *[_mobile_field(item, idx, col, on_update) for col in columns],
                columns={"initial": "1", "xs": "2"},
                spacing="3",
                width="100%",
            ),
            spacing="3",
            align="stretch",
            width="100%",
        ),
        padding=TABLE_MOBILE_CARD_PADDING,
        bg=COLOR_CANVAS,
    )


def editable_table(
    rows,
    columns: list[dict],
    on_update,
    on_add,
    on_delete,
    add_label: str = "+ 항목 추가",
    row_label: str = "항목",
) -> rx.Component:
    """편집 가능한 테이블.

    columns: [{"field": str, "label": str, "type": "text"|"number"|"select", "options": [...], "width": flex}]
    on_update: State.update_<domain> (idx, field, value)
    on_add / on_delete: State.add_<domain> / State.delete_<domain>
    """
    header = rx.hstack(
        *[
            rx.box(
                rx.text(
                    col["label"],
                    size="1",
                    weight="bold",
                    color=COLOR_INK_MUTED_48,
                    style={"text_transform": "uppercase", "letter_spacing": "0.04em"},
                ),
                flex=col.get("width", "1 1 120px"),
                min_width="0",
            )
            for col in columns
        ],
        rx.box(width="40px", flex="0 0 auto"),
        spacing="2",
        align="center",
        width="100%",
        padding=TABLE_HEADER_PADDING,
        bg=COLOR_PEARL,
        border_bottom=f"1px solid {COLOR_HAIRLINE}",
    )

    desktop_table = rx.box(
        rx.vstack(
            header,
            rx.foreach(
                rows,
                lambda item, idx: _desktop_row(item, idx, columns, on_update, on_delete),
            ),
            spacing="0",
            align="stretch",
            width="100%",
            min_width="640px",
        ),
        width="100%",
        overflow_x="auto",
        border=f"1px solid {COLOR_HAIRLINE}",
        border_radius=PANEL_RADIUS_XS,
        bg=COLOR_CANVAS,
        display={"initial": "none", "md": "block"},
    )

    mobile_table = section_stack(
        rx.foreach(
            rows,
            lambda item, idx: _mobile_row(item, idx, columns, on_update, on_delete, row_label),
        ),
        spacing="3",
        display={"initial": "flex", "md": "none"},
    )

    return section_stack(
        rx.box(
            mobile_table,
            desktop_table,
            width="100%",
        ),
        rx.button(
            add_label,
            on_click=on_add,
            variant="soft",
            color_scheme="blue",
            size="2",
            radius="full",
            margin_top=SECTION_TEXT_MARGIN_TOP,
            aria_label=add_label.replace("+ ", ""),
        ),
        spacing="0",
    )
