"""ThemeToggle — 라이트/다크/시스템 cycle.

spec 03 § 2.15 + 결정 N: 사이드바 푸터 (md+) + drawer 안 (xs)
3-state cycle: light → dark → system → light
"""

from __future__ import annotations

import reflex as rx

from ..styles import COLOR_INK, COLOR_INK_MUTED_48, COLOR_PRIMARY, NAV_ACTIVE_GRADIENT


def _next_theme(current: str) -> str:
    if current == "light":
        return "dark"
    if current == "dark":
        return "system"
    return "light"


# State는 메인 State에서 관리하지만, 컴포넌트 자체는 변수 전달 받음
def theme_toggle(
    current_theme: str | rx.Var,
    on_toggle,
    variant: str = "with-label",  # "icon-only" | "with-label"
) -> rx.Component:
    """다크 모드 토글 버튼."""
    if isinstance(current_theme, rx.Var):
        icon_name = rx.match(
            current_theme,
            ("light", "sun"),
            ("dark", "moon"),
            ("system", "monitor"),
            "sun",
        )
        label = rx.match(
            current_theme,
            ("light", "라이트"),
            ("dark", "다크"),
            ("system", "시스템"),
            "라이트",
        )
    else:
        icon_name = {"light": "sun", "dark": "moon", "system": "monitor"}.get(
            current_theme, "sun"
        )
        label = {"light": "라이트", "dark": "다크", "system": "시스템"}.get(
            current_theme, "라이트"
        )

    if variant == "icon-only":
        return rx.button(
            rx.icon(icon_name, size=18, color=COLOR_INK_MUTED_48),
            on_click=on_toggle,
            padding="8px",
            border_radius="12px",
            display="inline-flex",
            align_items="center",
            justify_content="center",
            transition="background-color 0.12s ease",
            variant="ghost",
            aria_label="테마 변경",
            _hover={"background": "rgba(24,22,26,0.04)"},
            style={
                "@media (prefers-reduced-motion: reduce)": {
                    "transition": "none",
                },
            },
        )

    # with-label — light(기본)이 아니면 accent 색으로 active 상태 강조
    accent = (
        rx.cond(current_theme != "light", COLOR_PRIMARY, COLOR_INK_MUTED_48)
        if isinstance(current_theme, rx.Var)
        else (COLOR_PRIMARY if current_theme != "light" else COLOR_INK_MUTED_48)
    )
    return rx.button(
        rx.icon(icon_name, size=16, color=accent, aria_hidden="true"),
        rx.text(
            label,
            color=accent,
            style={"font_size": "13px", "font_weight": "600"},
        ),
        on_click=on_toggle,
        padding="10px 12px",
        border_radius="12px",
        spacing="2",
        align="center",
        justify="start",
        width="100%",
        variant="ghost",
        # 시각 라벨이 존재 — aria_label 제거 (중복 발음 회피)
        background=rx.cond(current_theme != "light", NAV_ACTIVE_GRADIENT, "transparent")
        if isinstance(current_theme, rx.Var)
        else (NAV_ACTIVE_GRADIENT if current_theme != "light" else "transparent"),
        transition="background-color 0.12s ease",
        _hover={"background": "rgba(24,22,26,0.04)"},
        style={
            "@media (prefers-reduced-motion: reduce)": {
                "transition": "none",
            },
        },
    )
