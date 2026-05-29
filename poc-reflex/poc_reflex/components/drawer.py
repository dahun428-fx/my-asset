"""모바일 햄버거 drawer — sidebar 컨텐츠를 슬라이드 인.

spec 02 § 4 + 결정 I+N+L: drawer 안에 nav + ThemeToggle + 온보딩 link + 검색
"""

from __future__ import annotations

import reflex as rx

from ..state import State
from ..styles import (
    COLOR_CANVAS,
    COLOR_DIVIDER_SOFT,
    COLOR_HAIRLINE,
    COLOR_INK,
    COLOR_INK_MUTED_48,
    COLOR_PARCHMENT,
    COLOR_PRIMARY,
)
from .sidebar import NAV_GROUPS, _nav_group
from .theme_toggle import theme_toggle


def hamburger_button() -> rx.Component:
    """sub-nav 좌측에 들어갈 햄버거 버튼 (xs/sm만 표시)."""
    return rx.box(
        rx.icon("menu", size=20, color=COLOR_INK),
        on_click=State.toggle_drawer,
        cursor="pointer",
        padding="8px",
        border_radius="8px",
        display={"initial": "inline-flex", "md": "none"},
        align_items="center",
        justify_content="center",
        _hover={"background": "rgba(0,0,0,0.04)"},
    )


def drawer() -> rx.Component:
    """좌측 슬라이드 인 drawer. State.drawer_open으로 토글."""
    drawer_content = rx.vstack(
        # 헤더
        rx.hstack(
            rx.hstack(
                rx.text("◐", color=COLOR_INK, style={"font_size": "22px"}),
                rx.text(
                    "My Asset",
                    color=COLOR_INK,
                    style={"font_size": "18px", "font_weight": "600", "letter_spacing": "-0.02em"},
                ),
                spacing="2",
                align="center",
            ),
            rx.spacer(),
            rx.box(
                rx.icon("x", size=20, color=COLOR_INK_MUTED_48),
                on_click=State.close_drawer,
                cursor="pointer",
                padding="6px",
                border_radius="8px",
                _hover={"background": "rgba(0,0,0,0.04)"},
            ),
            width="100%",
            align="center",
            margin_bottom="0.5rem",
        ),
        # nav 그룹들
        rx.vstack(
            *[_nav_group(label, items, "/") for label, items in NAV_GROUPS],
            spacing="0",
            align="stretch",
            width="100%",
            flex="1",
        ),
        # 푸터
        rx.divider(border_color=COLOR_DIVIDER_SOFT, margin_y="0.75rem"),
        theme_toggle(State.theme_mode, State.cycle_theme, variant="with-label"),
        rx.text(
            "↺ 온보딩 다시 보기",
            on_click=State.show_onboarding,
            color=COLOR_INK_MUTED_48,
            padding="6px 12px",
            border_radius="8px",
            cursor="pointer",
            style={"font_size": "12px"},
            _hover={"background": "rgba(0,0,0,0.04)"},
        ),
        spacing="0",
        align="stretch",
        padding="1.5rem 1rem",
        width="280px",
        max_width="80vw",
        height="100vh",
        bg=COLOR_PARCHMENT,
        position="fixed",
        top="0",
        left="0",
        z_index="1001",
        overflow_y="auto",
        style={
            "transform": rx.cond(State.drawer_open, "translateX(0)", "translateX(-100%)"),
            "transition": "transform 0.24s cubic-bezier(0.4, 0, 0.2, 1)",
            "box_shadow": rx.cond(State.drawer_open, "8px 0 32px rgba(0,0,0,0.12)", "none"),
        },
    )

    # backdrop
    backdrop = rx.box(
        on_click=State.close_drawer,
        position="fixed",
        top="0",
        left="0",
        width="100vw",
        height="100vh",
        bg="rgba(0,0,0,0.4)",
        z_index="1000",
        display=rx.cond(State.drawer_open, "block", "none"),
        style={
            "transition": "opacity 0.18s ease",
        },
    )

    return rx.fragment(backdrop, drawer_content)
