"""Sub-nav — frosted bar with breadcrumb + unsaved badge + save CTA."""

from __future__ import annotations

import reflex as rx

from ..state import State
from ..styles import COLOR_DIVIDER_SOFT, COLOR_INK, COLOR_INK_MUTED_48, COLOR_PRIMARY
from .drawer import hamburger_button


def sub_nav(page_name: str) -> rx.Component:
    return rx.hstack(
        hamburger_button(),
        rx.hstack(
            rx.text(
                "My Asset",
                color=COLOR_INK_MUTED_48,
                size="2",
                display={"initial": "none", "sm": "inline"},
            ),
            rx.text(
                "/",
                color=COLOR_INK_MUTED_48,
                size="2",
                display={"initial": "none", "sm": "inline"},
            ),
            rx.text(page_name, color=COLOR_INK, size="2", weight="bold"),
            spacing="2",
            align="center",
            min_width="0",
        ),
        rx.spacer(),
        rx.cond(
            State.unsaved,
            rx.hstack(
                rx.box(width="6px", height="6px", bg=COLOR_PRIMARY, border_radius="50%"),
                rx.text("미저장 변경", size="1", color=COLOR_PRIMARY, weight="bold"),
                bg="rgba(0, 102, 204, 0.08)",
                padding="4px 10px",
                border_radius="9999px",
                spacing="2",
                align="center",
            ),
            rx.fragment(),
        ),
        rx.text(
            "방금 동기화",
            size="1",
            color=COLOR_INK_MUTED_48,
            display={"initial": "none", "md": "inline"},
        ),
        rx.button(
            "저장",
            on_click=State.save,
            size="2",
            radius="full",
            color_scheme="blue",
        ),
        padding={"initial": "10px 16px", "md": "14px 32px"},
        bg="rgba(245, 245, 247, 0.92)",
        backdrop_filter="saturate(180%) blur(20px)",
        border_bottom=f"1px solid {COLOR_DIVIDER_SOFT}",
        width="100%",
        spacing="3",
        align="center",
        position="sticky",
        top="0",
        z_index="100",
    )
