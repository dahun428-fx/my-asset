"""Sidebar — 4 그룹 nav with Lucide 아이콘 + 라우트 기반 링크."""

from __future__ import annotations

import reflex as rx

from ..state import State
from ..styles import (
    COLOR_ACCENT_WARM,
    COLOR_DIVIDER_SOFT,
    COLOR_HAIRLINE,
    COLOR_INK,
    COLOR_INK_MUTED_48,
    COLOR_PARCHMENT,
    COLOR_PRIMARY,
    NAV_ACTIVE_GRADIENT,
    PANEL_RADIUS_SM,
    PANEL_RADIUS_XS,
    SIDEBAR_WIDTH,
    SHADOW_SM,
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


def _nav_link(
    label: str,
    route: str,
    icon: str,
    current_route: str,
    on_navigate=None,
) -> rx.Component:
    is_active = route == current_route
    return rx.link(
        rx.hstack(
            rx.box(
                width="4px",
                height="26px",
                border_radius="9999px",
                background=COLOR_PRIMARY if is_active else "transparent",
                display={"initial": "none", "md": "block"},
            ),
            rx.icon(icon, size=16),
            rx.text(
                label,
                size="2",
                display={"initial": "none", "md": "inline"},
            ),
            padding={"initial": "11px", "md": "10px 12px"},
            border_radius=PANEL_RADIUS_XS,
            width="100%",
            justify={"initial": "center", "md": "start"},
            align="center",
            spacing="3",
            color=COLOR_PRIMARY if is_active else COLOR_INK,
            font_weight="600" if is_active else "400",
            background=NAV_ACTIVE_GRADIENT if is_active else "transparent",
            box_shadow=SHADOW_SM if is_active else "none",
            _hover={
                "background": (
                    NAV_ACTIVE_GRADIENT if is_active else "rgba(24, 22, 26, 0.05)"
                ),
            },
            transition="background-color 0.12s ease",
            style={
                "@media (prefers-reduced-motion: reduce)": {
                    "transition": "none",
                },
            },
        ),
        href=route,
        on_click=on_navigate,
        aria_current="page" if is_active else None,
        # aria_label 제거 — 자식 텍스트가 이미 액세서블 네임 제공 (스크린리더 중복 발음 회피)
        text_decoration="none",
        color="inherit",
        width="100%",
    )


def _nav_group(
    label: str,
    items: list[tuple[str, str, str]],
    current_route: str,
    on_navigate=None,
) -> rx.Component:
    return rx.vstack(
        rx.text(
            label,
            color=COLOR_INK_MUTED_48,
            padding_left="12px",
            margin_top="1.25rem",
            margin_bottom="0.5rem",
            display={"initial": "none", "md": "block"},
            style={
                "font_size": "11px",
                "font_weight": "700",
                "letter_spacing": "0.10em",
                "line_height": "1.4",
                "text_transform": "uppercase",
            },
        ),
        *[
            _nav_link(name, route, icon, current_route, on_navigate)
            for name, route, icon in items
        ],
        spacing="1",
        align="stretch",
        width="100%",
    )


def _sidebar_footer() -> rx.Component:
    """ThemeToggle + 온보딩 다시 보기 link (v0.2 결정 I+N)."""
    return rx.vstack(
        rx.divider(border_color=COLOR_DIVIDER_SOFT, margin_y="0.75rem"),
        theme_toggle(State.theme_mode, State.cycle_theme, variant="with-label"),
        rx.button(
            "↺ 온보딩 다시 보기",
            on_click=State.show_onboarding,
            color=COLOR_INK_MUTED_48,
            padding="6px 12px",
            border_radius=PANEL_RADIUS_XS,
            cursor="pointer",
            display={"initial": "none", "md": "block"},
            style={"font_size": "12px"},
            variant="ghost",
            _hover={"background": "rgba(24,22,26,0.04)"},
        ),
        spacing="1",
        align="stretch",
        width="100%",
        display={"initial": "none", "md": "flex"},
    )


def sidebar(current_route: str = "/") -> rx.Component:
    return rx.vstack(
        rx.hstack(
            rx.box(
                rx.text("◐", color=COLOR_PARCHMENT, style={"font_size": "20px"}),
                width="42px",
                height="42px",
                border_radius=PANEL_RADIUS_XS,
                background="linear-gradient(135deg, #18161a 0%, #0f766e 100%)",
                display="flex",
                align_items="center",
                justify_content="center",
                box_shadow=SHADOW_SM,
            ),
            rx.vstack(
                rx.text(
                    "My Asset",
                    color=COLOR_INK,
                    display={"initial": "none", "md": "block"},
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
                    display={"initial": "none", "md": "block"},
                    style={"font_size": "10px", "font_weight": "700", "letter_spacing": "0.16em"},
                ),
                spacing="0",
                align="start",
            ),
            spacing="3",
            align="center",
            margin_bottom="0.4rem",
        ),
        rx.text(
            "현금흐름부터 순자산 변화까지 한 화면에서 관리합니다.",
            color=COLOR_INK_MUTED_48,
            margin_bottom="1rem",
            display={"initial": "none", "md": "block"},
            style={
                "white_space": "normal",
                "word_break": "keep-all",
                "line_height": "1.6",
                "font_size": "12px",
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
        width=SIDEBAR_WIDTH,
        min_width=SIDEBAR_WIDTH,
        max_width=SIDEBAR_WIDTH,
        # 단일 background — bg(COLOR_PARCHMENT) 대신 그라데이션만 사용 (CSS 단축속성 충돌 제거)
        background="linear-gradient(180deg, rgba(255,250,244,0.72) 0%, rgba(241,232,221,0.96) 100%)",
        border_right=f"1px solid {COLOR_HAIRLINE}",
        height="100vh",
        position="sticky",
        top="0",
        flex_shrink="0",
        overflow_y="auto",
        overflow_x="hidden",
        box_sizing="border-box",
        border_radius={"initial": "0", "md": f"0 {PANEL_RADIUS_SM} {PANEL_RADIUS_SM} 0"},
    )
