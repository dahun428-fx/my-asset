"""Floating AI assistant panel backed by the harness system."""

from __future__ import annotations

import reflex as rx

from ..state import State
from ..styles import (
    COLOR_ACCENT_WARM,
    COLOR_CANVAS,
    COLOR_HAIRLINE,
    COLOR_INK,
    COLOR_INK_MUTED_48,
    COLOR_PARCHMENT,
    COLOR_PEARL,
    COLOR_PRIMARY,
    PANEL_GRADIENT,
    SHADOW_LG,
    SHADOW_SM,
)


def _message_bubble(message) -> rx.Component:
    is_user = message["role"] == "user"
    return rx.vstack(
        rx.text(
            rx.cond(is_user, "나", "AI 도우미"),
            # Reflex Var는 Python if/else 불가 → rx.cond 사용
            color=rx.cond(is_user, COLOR_INK_MUTED_48, COLOR_ACCENT_WARM),
            style={"font_size": "10px", "font_weight": "700", "letter_spacing": "0.12em", "text_transform": "uppercase"},
        ),
        rx.box(
            rx.text(
                message["content"],
                color=rx.cond(is_user, COLOR_CANVAS, COLOR_INK),
                style={"font_size": "13px", "line_height": "1.6", "white_space": "pre-wrap"},
            ),
            padding="12px 14px",
            border_radius="18px",
            background=rx.cond(
                is_user,
                "linear-gradient(135deg, #18161a 0%, #0f766e 100%)",
                PANEL_GRADIENT,
            ),
            border=rx.cond(
                is_user,
                "none",
                f"1px solid {COLOR_HAIRLINE}",
            ),
            box_shadow=SHADOW_SM,
            width="100%",
        ),
        spacing="1",
        align=rx.cond(is_user, "end", "start"),
        width="100%",
    )


def _empty_panel() -> rx.Component:
    return rx.vstack(
        rx.box(
            rx.icon("sparkles", size=28, color=COLOR_PRIMARY),
            width="60px",
            height="60px",
            border_radius="18px",
            background="rgba(15,118,110,0.12)",
            display="flex",
            align_items="center",
            justify_content="center",
        ),
        rx.text(
            "AI 도우미",
            color=COLOR_INK,
            style={
                "font_family": '"Iowan Old Style", "Palatino Linotype", "Book Antiqua", serif',
                "font_size": "24px",
                "font_weight": "700",
                "letter_spacing": "-0.04em",
            },
        ),
        rx.text(
            "현재 데이터 위에서만 읽고, 변경은 제안과 승인을 거쳐 처리합니다.",
            color=COLOR_INK_MUTED_48,
            text_align="center",
            style={"font_size": "13px", "line_height": "1.6"},
        ),
        rx.vstack(
            rx.button(
                "내 순자산이 얼마야?",
                on_click=State.assistant_quick_prompt("내 순자산이 얼마야?"),
                variant="soft",
                radius="full",
                width="100%",
            ),
            rx.button(
                "저축률이 왜 낮아?",
                on_click=State.assistant_quick_prompt("저축률이 왜 낮아?"),
                variant="soft",
                radius="full",
                width="100%",
            ),
            rx.button(
                "저축을 120만원으로 변경해",
                on_click=State.assistant_quick_prompt("저축을 120만원으로 변경해"),
                variant="soft",
                radius="full",
                width="100%",
            ),
            rx.button(
                "투자수익률을 8%로 변경해",
                on_click=State.assistant_quick_prompt("투자수익률을 8%로 변경해"),
                variant="soft",
                radius="full",
                width="100%",
            ),
            spacing="2",
            width="100%",
        ),
        spacing="3",
        align="center",
        justify="center",
        width="100%",
        height="100%",
        padding="1rem",
    )


def assistant_panel() -> rx.Component:
    panel = rx.box(
        rx.vstack(
            rx.hstack(
                rx.vstack(
                    rx.text(
                        "AI 도우미",
                        color=COLOR_ACCENT_WARM,
                        style={"font_size": "10px", "font_weight": "700", "letter_spacing": "0.16em", "text_transform": "uppercase"},
                    ),
                    rx.text(
                        "포트폴리오 보조 패널",
                        color=COLOR_INK,
                        style={
                            "font_family": '"Iowan Old Style", "Palatino Linotype", "Book Antiqua", serif',
                            "font_size": "24px",
                            "font_weight": "700",
                            "letter_spacing": "-0.04em",
                        },
                    ),
                    spacing="0",
                    align="start",
                ),
                rx.box(
                    rx.vstack(
                        rx.text(
                            State.assistant_provider_status,
                            color=COLOR_PRIMARY,
                            style={"font_size": "11px", "font_weight": "700"},
                        ),
                        rx.text(
                            State.assistant_provider_health,
                            color=COLOR_INK_MUTED_48,
                            style={"font_size": "10px"},
                        ),
                        rx.text(
                            State.assistant_prompt_versions,
                            color=COLOR_INK_MUTED_48,
                            style={"font_size": "9px"},
                        ),
                        spacing="0",
                        align="start",
                    ),
                    padding="6px 10px",
                    border_radius="9999px",
                    background="rgba(15,118,110,0.08)",
                ),
                rx.spacer(),
                rx.button(
                    rx.icon("x", size=18, color=COLOR_INK_MUTED_48),
                    on_click=State.close_assistant,
                    padding="8px",
                    border_radius="12px",
                    variant="ghost",
                    aria_label="AI 도우미 닫기",
                    _hover={"background": "rgba(24,22,26,0.04)"},
                ),
                width="100%",
                align="center",
            ),
            rx.cond(
                State.has_assistant_pending_proposal,
                rx.box(
                    rx.vstack(
                        rx.text(
                        "승인 필요",
                            color=COLOR_ACCENT_WARM,
                            style={"font_size": "10px", "font_weight": "700", "letter_spacing": "0.14em", "text_transform": "uppercase"},
                        ),
                        rx.text(
                            State.assistant_pending_summary,
                            color=COLOR_INK,
                            style={"font_size": "13px", "font_weight": "600"},
                        ),
                        rx.hstack(
                            rx.button("승인", on_click=State.assistant_approve, radius="full", size="2"),
                            rx.button("취소", on_click=State.assistant_reject, radius="full", size="2", variant="soft"),
                            spacing="2",
                        ),
                        spacing="2",
                        align="start",
                    ),
                    padding="14px",
                    border_radius="18px",
                    background="rgba(197,138,58,0.10)",
                    border=f"1px solid {COLOR_HAIRLINE}",
                    width="100%",
                ),
                rx.fragment(),
            ),
            rx.box(
                rx.cond(
                    State.has_assistant_messages,
                    rx.vstack(
                        rx.foreach(State.assistant_messages, _message_bubble),
                        spacing="3",
                        align="stretch",
                        width="100%",
                    ),
                    _empty_panel(),
                ),
                flex="1",
                width="100%",
                overflow_y="auto",
                padding_right="4px",
            ),
            rx.box(
                rx.vstack(
                    rx.text(
                        "최근 작업 기록",
                        color=COLOR_ACCENT_WARM,
                        style={"font_size": "10px", "font_weight": "700", "letter_spacing": "0.14em", "text_transform": "uppercase"},
                    ),
                    rx.cond(
                        State.assistant_trace_items.length() > 0,
                        rx.vstack(
                            rx.foreach(
                                State.assistant_trace_items,
                                lambda item: rx.box(
                                    rx.vstack(
                                        rx.text(item["event_type"], color=COLOR_INK, style={"font_size": "12px", "font_weight": "700"}),
                                        rx.text(item["summary"], color=COLOR_INK_MUTED_48, style={"font_size": "11px", "line_height": "1.5"}),
                                        spacing="1",
                                        align="start",
                                    ),
                                    padding="10px 12px",
                                    border_radius="14px",
                                    background=COLOR_PEARL,
                                    border=f"1px solid {COLOR_HAIRLINE}",
                                    width="100%",
                                ),
                            ),
                            spacing="2",
                            width="100%",
                        ),
                        rx.text("아직 기록된 trace가 없습니다.", color=COLOR_INK_MUTED_48, style={"font_size": "12px"}),
                    ),
                    spacing="2",
                    align="stretch",
                    width="100%",
                ),
                width="100%",
            ),
            rx.hstack(
                rx.input(
                    value=State.assistant_input,
                    on_change=State.set_assistant_input,
                    placeholder="질문하거나 변경을 제안하세요…",
                    radius="full",
                    size="3",
                    flex="1",
                    aria_label="AI 도우미 입력",
                    name="assistant_prompt",
                ),
                rx.button(
                    "전송",
                    on_click=State.send_assistant_message,
                    radius="full",
                    size="3",
                    style={"background": "linear-gradient(135deg, #18161a 0%, #0f766e 100%)"},
                ),
                width="100%",
                align="center",
                spacing="2",
            ),
            spacing="3",
            align="stretch",
            width="100%",
            height="100%",
        ),
        position="fixed",
        right={"initial": "12px", "md": "24px"},
        bottom={"initial": "12px", "md": "24px"},
        width={"initial": "calc(100vw - 24px)", "sm": "420px"},
        height={"initial": "72vh", "sm": "680px"},
        max_height="calc(100vh - 24px)",
        padding={"initial": "18px 18px calc(18px + env(safe-area-inset-bottom)) 18px", "sm": "18px"},
        border_radius="28px",
        background=PANEL_GRADIENT,
        border=f"1px solid {COLOR_HAIRLINE}",
        box_shadow=SHADOW_LG,
        z_index="1200",
        display=rx.cond(State.assistant_open, "block", "none"),
        style={
            "overscrollBehavior": "contain",
        },
    )

    launcher = rx.button(
        rx.hstack(
            rx.icon("sparkles", size=18, color=COLOR_CANVAS),
            rx.text(
                "AI 도우미",
                color=COLOR_CANVAS,
                display={"initial": "none", "sm": "inline"},
                style={"font_size": "13px", "font_weight": "700"},
            ),
            spacing="2",
            align="center",
        ),
        on_click=State.toggle_assistant,
        position="fixed",
        right={"initial": "12px", "md": "24px"},
        bottom={"initial": "12px", "md": "24px"},
        padding="14px 16px",
        border_radius="9999px",
        background="linear-gradient(135deg, #18161a 0%, #0f766e 100%)",
        box_shadow=SHADOW_LG,
        z_index="1190",
        display=rx.cond(State.assistant_open, "none", "block"),
        variant="ghost",
        aria_label="AI 도우미 열기",
    )

    return rx.fragment(launcher, panel)
