"""Hero (eyebrow + h1 + lead) + section label."""

from __future__ import annotations

import reflex as rx

from ..styles import (
    COLOR_ACCENT_WARM,
    COLOR_DIVIDER_SOFT,
    COLOR_INK,
    COLOR_INK_MUTED_48,
    COLOR_INK_MUTED_80,
    HERO_MARGIN_BOTTOM,
    SECTION_LABEL_MARGIN_BOTTOM,
    SECTION_LABEL_MARGIN_TOP,
    SECTION_TEXT_MARGIN_TOP,
)


def hero(eyebrow: str, title: str, lead: str | None = None) -> rx.Component:
    children = [
        rx.text(
            eyebrow,
            color=COLOR_ACCENT_WARM,
            style={
                "font_size": "12px",
                "font_weight": "700",
                "letter_spacing": "0.14em",
                "text_transform": "uppercase",
            },
        ),
        rx.text(
            title,
            color=COLOR_INK,
            # rx.text의 as_=는 inline 요소만 — heading은 role+aria-level로 시맨틱 유지
            role="heading",
            aria_level="1",
            font_size={"initial": "34px", "sm": "42px", "md": "56px"},
            margin_top="0.4rem",
            style={
                "font_family": '"Iowan Old Style", "Palatino Linotype", "Book Antiqua", serif',
                "font_weight": "700",
                "line_height": "0.98",
                "letter_spacing": "-0.03em",
                "text_decoration": "none",
                "text_wrap": "balance",
            },
        ),
    ]
    if lead:
        children.append(
            rx.text(
                lead,
                size={"initial": "3", "md": "4"},
                color=COLOR_INK_MUTED_80,
                weight="regular",
                margin_top=SECTION_TEXT_MARGIN_TOP,
                max_width="720px",
                style={"line_height": "1.65"},
            )
        )
    return rx.vstack(
        *children,
        spacing="0",
        align="start",
        margin_bottom=HERO_MARGIN_BOTTOM,
        width="100%",
    )


def section_label(text: str) -> rx.Component:
    # 시각은 11px 캡션. role=heading + aria-level=2 로 시맨틱만 유지.
    return rx.hstack(
        rx.text(
            text,
            color=COLOR_INK_MUTED_48,
            role="heading",
            aria_level="2",
            style={
                "font_size": "11px",
                "font_weight": "700",
                "letter_spacing": "0.12em",
                "text_transform": "uppercase",
            },
            white_space="nowrap",
        ),
        rx.divider(border_color=COLOR_DIVIDER_SOFT, width="100%", aria_hidden="true"),
        spacing="3",
        align="center",
        margin_top=SECTION_LABEL_MARGIN_TOP,
        margin_bottom=SECTION_LABEL_MARGIN_BOTTOM,
        width="100%",
    )
