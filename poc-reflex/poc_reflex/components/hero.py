"""Hero (eyebrow + h1 + lead) + section label."""

from __future__ import annotations

import reflex as rx

from ..styles import COLOR_DIVIDER_SOFT, COLOR_INK, COLOR_INK_MUTED_48, COLOR_INK_MUTED_80


def hero(eyebrow: str, title: str, lead: str | None = None) -> rx.Component:
    children = [
        rx.text(
            eyebrow,
            size="1",
            weight="bold",
            color=COLOR_INK_MUTED_48,
            text_transform="uppercase",
            letter_spacing="0.04em",
        ),
        rx.text(
            title,
            as_="div",
            color=COLOR_INK,
            font_size={"initial": "28px", "sm": "35px", "md": "48px"},
            margin_top="0.25rem",
            style={
                "font_weight": "700",
                "line_height": "1.07",
                "letter_spacing": "-0.02em",
                "text_decoration": "none",
            },
        ),
    ]
    if lead:
        children.append(
            rx.text(
                lead,
                size={"initial": "3", "md": "5"},
                color=COLOR_INK_MUTED_80,
                weight="regular",
                margin_top="0.5rem",
            )
        )
    return rx.vstack(
        *children,
        spacing="0",
        align="start",
        margin_bottom="2rem",
        width="100%",
    )


def section_label(text: str) -> rx.Component:
    return rx.hstack(
        rx.text(
            text,
            size="1",
            weight="bold",
            color=COLOR_INK_MUTED_48,
            text_transform="uppercase",
            letter_spacing="0.04em",
            white_space="nowrap",
        ),
        rx.divider(border_color=COLOR_DIVIDER_SOFT, width="100%"),
        spacing="3",
        align="center",
        margin_top="3rem",
        margin_bottom="1.5rem",
        width="100%",
    )
