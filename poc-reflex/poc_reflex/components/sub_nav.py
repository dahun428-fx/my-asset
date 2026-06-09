"""Sub-nav — frosted bar with breadcrumb + unsaved badge + save CTA."""

from __future__ import annotations

import reflex as rx

from ..state import State
from ..styles import (
    BADGE_PADDING,
    COLOR_CANVAS,
    COLOR_DIVIDER_SOFT,
    COLOR_INK,
    COLOR_INK_MUTED_48,
    COLOR_PRIMARY,
    PANEL_RADIUS_SM,
    SHADOW_SM,
)
from .drawer import hamburger_button


def sub_nav(page_name: str) -> rx.Component:
    return rx.hstack(
        hamburger_button(),
        rx.vstack(
            rx.text(
                "내 자산 운영 보드",
                color=COLOR_INK_MUTED_48,
                display={"initial": "none", "sm": "block"},
                style={"font_size": "11px", "font_weight": "700", "letter_spacing": "0.12em", "text_transform": "uppercase"},
            ),
            rx.text(
                page_name,
                color=COLOR_INK,
                style={
                    "font_family": '"Iowan Old Style", "Palatino Linotype", "Book Antiqua", serif',
                    "font_size": "24px",
                    "font_weight": "700",
                    "letter_spacing": "-0.03em",
                    "line_height": "1.05",
                },
            ),
            spacing="0",
            align="start",
            min_width="0",
        ),
        rx.spacer(),
        rx.cond(
            State.unsaved,
            rx.hstack(
                rx.box(width="6px", height="6px", bg=COLOR_PRIMARY, border_radius="50%", aria_hidden="true"),
                rx.text("미저장 변경", size="1", color=COLOR_PRIMARY, weight="bold"),
                bg="rgba(15, 118, 110, 0.10)",
                padding=BADGE_PADDING,
                border_radius="9999px",
                spacing="2",
                align="center",
                role="status",
                aria_live="polite",
            ),
            rx.fragment(),
        ),
        rx.text(
            rx.cond(State.unsaved, "저장 전 변경 있음", "저장됨"),
            size="1",
            color=COLOR_INK_MUTED_48,
            display={"initial": "none", "md": "inline"},
            role="status",
            aria_live="polite",
        ),
        rx.button(
            rx.icon("sparkles", size=14, aria_hidden="true"),
            "AI",
            on_click=State.toggle_assistant,
            size="2",
            radius="full",
            variant="soft",
            color_scheme="gray",
            aria_label="AI 도우미 열기",
            display={"initial": "none", "sm": "inline-flex"},
        ),
        rx.button(
            "저장",
            on_click=State.save,
            size="2",
            radius="full",
            # editorial teal gradient — color_scheme 제거 (Radix 토큰과 gradient 충돌 회피)
            style={
                "background": "linear-gradient(135deg, #18161a 0%, #0f766e 100%)",
                "color": "#fffaf4",
            },
            aria_label="변경사항 저장",
        ),
        padding={"initial": "12px 16px", "md": "16px 24px"},
        # frosted blur — 단일 background 속성 (bg+background_color 중복 제거)
        background="rgba(255, 250, 244, 0.78)",
        backdrop_filter="saturate(180%) blur(20px)",
        border_bottom=f"1px solid {COLOR_DIVIDER_SOFT}",
        box_shadow=SHADOW_SM,
        width="100%",
        spacing="3",
        align="center",
        position="sticky",
        top="0",
        z_index="100",
        # margin-bottom 제거 (sticky containment 보장) — 페이지 컨텐트가 padding으로 간격 조정
        border_radius={"initial": "0", "md": f"0 0 {PANEL_RADIUS_SM} {PANEL_RADIUS_SM}"},
    )
