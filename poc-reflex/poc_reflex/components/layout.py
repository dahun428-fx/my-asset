"""페이지 레이아웃 래퍼 — sidebar + sub_nav + content + drawer.

xs/sm: sidebar hidden, drawer 사용
md+: sidebar 표시
"""

from __future__ import annotations

import reflex as rx

from ..state import State
from ..styles import APP_BG_GRADIENT, COLOR_CANVAS, COLOR_HAIRLINE, COLOR_INK, WARN_AMBER
from .assistant_panel import assistant_panel
from .drawer import drawer
from .sidebar import sidebar
from .sub_nav import sub_nav


def _connection_banner() -> rx.Component:
    """DB 로드/연결 실패 시 상단 경고 배너 (성공 시 미표시)."""
    return rx.cond(
        State.connection_error != "",
        rx.hstack(
            rx.icon("triangle-alert", size=18, color=WARN_AMBER, aria_hidden="true"),
            rx.text(
                State.connection_error,
                size="2",
                color=COLOR_INK,
                # 긴 오류 메시지 처리 — overflow-wrap 허용
                style={"overflow_wrap": "anywhere", "line_height": "1.5"},
                flex="1",
                min_width="0",
            ),
            rx.spacer(),
            rx.button(
                "다시 시도",
                on_click=State.reload_from_db,
                size="1",
                variant="soft",
                color_scheme="amber",
            ),
            width="100%",
            align="center",
            spacing="3",
            padding="10px 16px",
            background="rgba(197, 138, 58, 0.10)",
            border=f"1px solid {WARN_AMBER}40",
            border_radius="11px",
            margin_bottom="1rem",
            role="status",
            aria_live="polite",
        ),
        rx.fragment(),
    )


def page_layout(content: rx.Component, page_name: str, current_route: str) -> rx.Component:
    return rx.fragment(
        # 모바일 drawer (xs/sm에서만 표시되는 fixed 요소)
        rx.box(
            drawer(current_route),
            display={"initial": "block", "md": "none"},
        ),
        assistant_panel(),
        # 본 레이아웃 (sidebar + main)
        rx.hstack(
            # 사이드바: md+ 만 표시
            rx.box(
                sidebar(current_route),
                display={"initial": "none", "md": "block"},
            ),
            rx.vstack(
                sub_nav(page_name),
                rx.box(
                    _connection_banner(),
                    content,
                    width="100%",
                    max_width="1240px",
                    margin="0 auto",
                    padding={
                        "initial": "1.5rem 1rem 4rem 1rem",
                        "sm": "2rem 1.5rem 5rem 1.5rem",
                        "md": "2.75rem 2.5rem 5rem 2.5rem",
                    },
                ),
                spacing="0",
                align="stretch",
                width="100%",
                min_width="0",
                min_height="100vh",
                flex="1",
            ),
            spacing="0",
            align="stretch",
            width="100%",
            min_height="100vh",
            bg=COLOR_CANVAS,
            background=APP_BG_GRADIENT,
        ),
    )
