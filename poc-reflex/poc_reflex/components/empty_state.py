"""Empty state — 큰 caption + 설명 + 선택적 CTA."""

from __future__ import annotations

import reflex as rx

from ..styles import (
    COLOR_HAIRLINE,
    COLOR_INK,
    COLOR_INK_MUTED_48,
    COLOR_PEARL,
    PANEL_RADIUS_SM,
    SECTION_TEXT_MARGIN_TOP,
)
from .primitives import soft_panel


def empty_state(
    title: str,
    description: str,
    cta_label: str | None = None,
    on_cta_click=None,
) -> rx.Component:
    children = [
        rx.box(
            rx.icon("inbox", size=40, color=COLOR_INK_MUTED_48, aria_hidden="true"),
            display="flex",
            align_items="center",
            justify_content="center",
            width="80px",
            height="80px",
            border_radius="50%",
            bg=COLOR_PEARL,
            border=f"1px solid {COLOR_HAIRLINE}",
            margin="0 auto 1.5rem auto",
            aria_hidden="true",
        ),
        rx.text(
            title,
            color=COLOR_INK,
            role="heading",
            aria_level="3",
            text_align="center",
            font_size="20px",
            style={"font_weight": "600", "letter_spacing": "-0.01em", "text_decoration": "none"},
        ),
        rx.text(
            description,
            size="3",
            color=COLOR_INK_MUTED_48,
            text_align="center",
            margin_top=SECTION_TEXT_MARGIN_TOP,
            margin_bottom="2rem",
            max_width="480px",
            style={"line_height": "1.6"},
        ),
    ]
    if cta_label and on_cta_click is not None:
        children.append(
            rx.button(
                cta_label,
                on_click=on_cta_click,
                size="3",
                radius="full",
                # editorial palette teal (Radix "blue" 와 mismatch 해소)
                style={"background_color": "#0f766e", "color": "#fffaf4"},
            )
        )

    return soft_panel(
        rx.vstack(
            *children,
            spacing="0",
            align="center",
            justify="center",
            width="100%",
        ),
        padding="4rem 2rem",
        radius=PANEL_RADIUS_SM,
    )
