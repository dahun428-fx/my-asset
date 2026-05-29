"""Sidebar — 4 그룹 nav with Lucide 아이콘 + 라우트 기반 링크."""

from __future__ import annotations

import reflex as rx

from ..state import State
from ..styles import (
    COLOR_DIVIDER_SOFT,
    COLOR_HAIRLINE,
    COLOR_INK,
    COLOR_INK_MUTED_48,
    COLOR_PARCHMENT,
    COLOR_PRIMARY,
)
from .theme_toggle import theme_toggle

# (display, route, icon) — 한국어 그룹 라벨 (v0.2 결정 K)
NAV_GROUPS: list[tuple[str, list[tuple[str, str, str]]]] = [
    (
        "종합",
        [
            ("자산현황", "/", "house"),
        ],
    ),
    (
        "자산·부채",
        [
            ("예적금", "/savings", "piggy-bank"),
            ("부동산", "/real-estate", "building"),
            ("투자자산", "/investments", "trending-up"),
            ("연금자산", "/pension", "shield-check"),
            ("대출/부채", "/loans", "credit-card"),
        ],
    ),
    (
        "현금흐름·계획",
        [
            ("월별현금흐름", "/cashflow", "arrow-left-right"),
            ("자산시뮬레이션", "/simulation", "rocket"),
            ("목표관리", "/goals", "target"),
        ],
    ),
    (
        "이력",
        [
            ("연도별 이력", "/history", "history"),
        ],
    ),
]


def _nav_link(label: str, route: str, icon: str, current_route: str) -> rx.Component:
    is_active = route == current_route
    return rx.link(
        rx.hstack(
            rx.icon(icon, size=16),
            rx.text(
                label,
                size="2",
                display={"initial": "none", "md": "inline"},
            ),
            padding={"initial": "10px", "md": "8px 12px"},
            border_radius="8px",
            width="100%",
            justify={"initial": "center", "md": "start"},
            align="center",
            spacing="3",
            color=COLOR_PRIMARY if is_active else COLOR_INK,
            font_weight="600" if is_active else "400",
            bg="rgba(0, 102, 204, 0.08)" if is_active else "transparent",
            _hover={
                "background": (
                    "rgba(0, 102, 204, 0.08)" if is_active else "rgba(0, 0, 0, 0.035)"
                ),
            },
            transition="background-color 0.12s ease",
        ),
        href=route,
        text_decoration="none",
        color="inherit",
        width="100%",
    )


def _nav_group(label: str, items: list[tuple[str, str, str]], current_route: str) -> rx.Component:
    return rx.vstack(
        rx.text(
            label,
            color=COLOR_INK_MUTED_48,
            padding_left="12px",
            margin_top="1.25rem",
            margin_bottom="0.5rem",
            display={"initial": "none", "md": "block"},
            style={
                # group-label-ko (v0.2 결정 K)
                "font_size": "12px",
                "font_weight": "600",
                "letter_spacing": "-0.01em",
                "line_height": "1.4",
                "text_transform": "none",
            },
        ),
        *[_nav_link(name, route, icon, current_route) for name, route, icon in items],
        spacing="1",
        align="stretch",
        width="100%",
    )


def _sidebar_footer() -> rx.Component:
    """ThemeToggle + 온보딩 다시 보기 link (v0.2 결정 I+N)."""
    return rx.vstack(
        rx.divider(border_color=COLOR_DIVIDER_SOFT, margin_y="0.75rem"),
        theme_toggle(State.theme_mode, State.cycle_theme, variant="with-label"),
        rx.text(
            "↺ 온보딩 다시 보기",
            on_click=State.show_onboarding,
            color=COLOR_INK_MUTED_48,
            padding="6px 12px",
            border_radius="8px",
            cursor="pointer",
            display={"initial": "none", "md": "block"},
            style={"font_size": "12px"},
            _hover={"background": "rgba(0,0,0,0.04)"},
        ),
        spacing="1",
        align="stretch",
        width="100%",
        display={"initial": "none", "md": "flex"},
    )


def sidebar(current_route: str = "/") -> rx.Component:
    return rx.vstack(
        rx.hstack(
            rx.text("◐", color=COLOR_INK, style={"font_size": "22px"}),
            rx.text(
                "My Asset",
                color=COLOR_INK,
                display={"initial": "none", "md": "block"},
                style={
                    "font_size": "18px",
                    "font_weight": "600",
                    "letter_spacing": "-0.02em",
                },
            ),
            spacing="2",
            align="center",
            margin_bottom="0.25rem",
        ),
        rx.text(
            "Personal wealth,",
            size="1",
            color=COLOR_INK_MUTED_48,
            display={"initial": "none", "md": "block"},
            style={
                "white_space": "normal",
                "word_break": "keep-all",
                "line_height": "1.4",
                "font_size": "11px",
            },
        ),
        rx.text(
            "beautifully tracked.",
            size="1",
            color=COLOR_INK_MUTED_48,
            margin_bottom="0.5rem",
            display={"initial": "none", "md": "block"},
            style={
                "white_space": "normal",
                "word_break": "keep-all",
                "line_height": "1.4",
                "font_size": "11px",
            },
        ),
        rx.vstack(
            *[_nav_group(label, items, current_route) for label, items in NAV_GROUPS],
            spacing="0",
            align="stretch",
            width="100%",
            flex="1",
        ),
        _sidebar_footer(),
        spacing="0",
        align="stretch",
        padding={"initial": "1rem 0.5rem", "md": "1.5rem 1rem"},
        width={"initial": "64px", "md": "260px"},
        min_width={"initial": "64px", "md": "260px"},
        max_width={"initial": "64px", "md": "260px"},
        bg=COLOR_PARCHMENT,
        border_right=f"1px solid {COLOR_HAIRLINE}",
        height="100vh",
        position="sticky",
        top="0",
        flex_shrink="0",
        overflow_y="auto",
        overflow_x="hidden",
        box_sizing="border-box",
    )
