"""모바일 햄버거 drawer — sidebar 컨텐츠를 슬라이드 인.

spec 02 § 4 + 결정 I+N+L: drawer 안에 nav + ThemeToggle + 온보딩 link + 검색
"""

from __future__ import annotations

import reflex as rx

from ..state import State
from ..styles import (
    COLOR_ACCENT_WARM,
    COLOR_DIVIDER_SOFT,
    COLOR_INK,
    COLOR_INK_MUTED_48,
    COLOR_PARCHMENT,
    SHADOW_MD,
    SHADOW_SM,
)
from .sidebar import NAV_GROUPS, _nav_group
from .theme_toggle import theme_toggle


def hamburger_button() -> rx.Component:
    """sub-nav 좌측에 들어갈 햄버거 버튼 (xs/sm만 표시)."""
    return rx.button(
        rx.icon("menu", size=20, color=COLOR_INK),
        on_click=State.toggle_drawer,
        padding="10px",
        border_radius="12px",
        display={"initial": "inline-flex", "md": "none"},
        align_items="center",
        justify_content="center",
        background="rgba(255,250,244,0.72)",
        box_shadow=SHADOW_SM,
        variant="ghost",
        aria_label="메뉴 열기",
        _hover={"background": "rgba(24,22,26,0.04)"},
    )


def drawer(current_route: str) -> rx.Component:
    """좌측 슬라이드 인 drawer. State.drawer_open으로 토글."""
    drawer_content = rx.vstack(
        # 헤더
        rx.hstack(
            rx.hstack(
                rx.box(
                    rx.text("◐", color=COLOR_PARCHMENT, style={"font_size": "20px"}),
                    width="40px",
                    height="40px",
                    border_radius="12px",
                    background="linear-gradient(135deg, #18161a 0%, #0f766e 100%)",
                    display="flex",
                    align_items="center",
                    justify_content="center",
                ),
                rx.vstack(
                    rx.text(
                        "My Asset",
                        color=COLOR_INK,
                        style={
                            "font_family": '"Iowan Old Style", "Palatino Linotype", "Book Antiqua", serif',
                            "font_size": "22px",
                            "font_weight": "700",
                            "letter_spacing": "-0.04em",
                        },
                    ),
                    rx.text(
                        "PRIVATE WEALTH OS",
                        color=COLOR_ACCENT_WARM,
                        style={"font_size": "10px", "font_weight": "700", "letter_spacing": "0.16em"},
                    ),
                    spacing="0",
                    align="start",
                ),
                spacing="3",
                align="center",
            ),
            rx.spacer(),
            rx.button(
                rx.icon("x", size=20, color=COLOR_INK_MUTED_48),
                on_click=State.close_drawer,
                padding="8px",
                border_radius="12px",
                variant="ghost",
                aria_label="메뉴 닫기",
                _hover={"background": "rgba(24,22,26,0.04)"},
            ),
            width="100%",
            align="center",
            margin_bottom="0.75rem",
        ),
        # nav 그룹들
        rx.vstack(
            *[
                _nav_group(label, items, current_route, State.close_drawer)
                for label, items in NAV_GROUPS
            ],
            spacing="0",
            align="stretch",
            width="100%",
            flex="1",
        ),
        # 푸터
        rx.divider(border_color=COLOR_DIVIDER_SOFT, margin_y="0.75rem"),
        theme_toggle(State.theme_mode, State.cycle_theme, variant="with-label"),
        rx.button(
            "↺ 온보딩 다시 보기",
            on_click=State.show_onboarding,
            color=COLOR_INK_MUTED_48,
            padding="6px 12px",
            border_radius="12px",
            style={"font_size": "12px"},
            variant="ghost",
            _hover={"background": "rgba(24,22,26,0.04)"},
        ),
        spacing="0",
        align="stretch",
        padding="1.5rem 1rem",
        width="280px",
        max_width="80vw",
        height="100vh",
        position="fixed",
        top="0",
        left="0",
        z_index="1001",
        overflow_y="auto",
        overscroll_behavior="contain",
        role="dialog",
        aria_modal="true",
        aria_label="메인 메뉴",
        aria_hidden=rx.cond(State.drawer_open, "false", "true"),
        tab_index=rx.cond(State.drawer_open, 0, -1),
        style={
            "transform": rx.cond(State.drawer_open, "translateX(0)", "translateX(-100%)"),
            "transition": "transform 0.24s cubic-bezier(0.4, 0, 0.2, 1)",
            "box_shadow": rx.cond(State.drawer_open, SHADOW_MD, "none"),
            "background": "linear-gradient(180deg, rgba(255,250,244,0.82) 0%, rgba(241,232,221,0.98) 100%)",
            "pointerEvents": rx.cond(State.drawer_open, "auto", "none"),
            "@media (prefers-reduced-motion: reduce)": {
                "transition": "none",
            },
        },
    )

    # backdrop — rx.button for click-to-close (div+onClick 회피)
    backdrop = rx.button(
        on_click=State.close_drawer,
        position="fixed",
        top="0",
        left="0",
        width="100vw",
        height="100vh",
        bg="rgba(0,0,0,0.4)",
        z_index="1000",
        aria_label="메뉴 닫기",
        variant="ghost",
        border_radius="0",
        display=rx.cond(State.drawer_open, "block", "none"),
        tab_index=rx.cond(State.drawer_open, 0, -1),
    )

    return rx.fragment(backdrop, drawer_content)
