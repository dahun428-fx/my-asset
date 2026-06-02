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
    COLOR_PRIMARY,
)


def _cell(item, idx, col, on_update) -> rx.Component:
    field = col["field"]
    ctype = col.get("type", "text")
    width = col.get("width", "1 1 120px")

    if ctype == "select":
        control = rx.select(
            col["options"],
            # 문자열 Var는 raw로 — .to_string()은 JSON 인코딩되어 따옴표가 붙는다
            value=item[field],
            on_change=lambda v, f=field: on_update(idx, f, v),
            size="2",
            width="100%",
        )
    else:
        # 숫자만 .to_string(); 텍스트는 raw Var (따옴표 방지)
        control = rx.debounce_input(
            rx.input(
                value=item[field].to_string() if ctype == "number" else item[field],
                type="number" if ctype == "number" else "text",
                on_change=lambda v, f=field: on_update(idx, f, v),
                size="2",
                width="100%",
            ),
            debounce_timeout=350,
        )
    return rx.box(control, flex=width, min_width="0")


def _row(item, idx, columns, on_update, on_delete) -> rx.Component:
    cells = [_cell(item, idx, col, on_update) for col in columns]
    cells.append(
        rx.box(
            rx.button(
                rx.icon("trash-2", size=16),
                on_click=lambda: on_delete(idx),
                variant="ghost",
                color_scheme="gray",
                size="2",
            ),
            flex="0 0 auto",
        )
    )
    return rx.hstack(
        *cells,
        spacing="2",
        align="center",
        width="100%",
        padding="10px 12px",
        border_bottom=f"1px solid {COLOR_HAIRLINE}",
    )


def editable_table(
    rows,
    columns: list[dict],
    on_update,
    on_add,
    on_delete,
    add_label: str = "+ 항목 추가",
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
        padding="8px 12px",
        bg=COLOR_PEARL,
        border_bottom=f"1px solid {COLOR_HAIRLINE}",
    )

    return rx.vstack(
        rx.box(
            rx.vstack(
                header,
                rx.foreach(
                    rows,
                    lambda item, idx: _row(item, idx, columns, on_update, on_delete),
                ),
                spacing="0",
                align="stretch",
                width="100%",
                min_width="640px",
            ),
            width="100%",
            overflow_x="auto",
            border=f"1px solid {COLOR_HAIRLINE}",
            border_radius="14px",
            bg=COLOR_CANVAS,
        ),
        rx.button(
            add_label,
            on_click=on_add,
            variant="soft",
            color_scheme="blue",
            size="2",
            radius="full",
            margin_top="0.75rem",
        ),
        spacing="0",
        align="start",
        width="100%",
    )
