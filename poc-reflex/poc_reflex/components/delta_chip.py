"""DeltaChip — ▲/▼ + 절대값/비율 + 방향성 색 (direction 메타).

spec 01 § 7.2 + spec 03 § 2.7 — direction이 lower_is_better면 색 반전
(예: 부채 감소는 ▼이지만 green).
"""

from __future__ import annotations

import reflex as rx

from ..styles import GAIN_GREEN, LOSS_RED, COLOR_INK_MUTED_48


def delta_chip(
    delta_str: str | rx.Var,
    *,
    is_positive: bool | rx.Var,
    direction: str = "higher_is_better",  # "higher_is_better" | "lower_is_better"
    size: str = "sm",  # "sm" | "md"
) -> rx.Component:
    """delta 값을 시각화. is_positive=값이 양수인지, direction=좋은 방향."""
    # 좋은 방향이면 green, 나쁜 방향이면 red
    # higher_is_better + positive → good (green)
    # higher_is_better + negative → bad (red)
    # lower_is_better + positive → bad (red)
    # lower_is_better + negative → good (green)
    if direction == "higher_is_better":
        good_color = GAIN_GREEN
        bad_color = LOSS_RED
    else:
        good_color = LOSS_RED  # 값 증가 = 나쁨
        bad_color = GAIN_GREEN

    if isinstance(is_positive, rx.Var):
        color = rx.cond(is_positive, good_color, bad_color)
        glyph = rx.cond(is_positive, "▲", "▼")
    else:
        color = good_color if is_positive else bad_color
        glyph = "▲" if is_positive else "▼"

    font_size = "11px" if size == "sm" else "13px"
    padding = "2px 8px" if size == "sm" else "4px 10px"

    # sr-only 텍스트 (스크린리더 — 시각 글리프는 aria_hidden)
    sr_label = (
        rx.cond(is_positive, "증가 ", "감소 ")
        if isinstance(is_positive, rx.Var)
        else ("증가 " if is_positive else "감소 ")
    )
    return rx.hstack(
        # 시각 전용 글리프 (스크린리더 무시)
        rx.text(
            glyph,
            color=color,
            aria_hidden="true",
            style={"font_size": font_size, "font_weight": "600", "line_height": "1"},
        ),
        # sr-only — 시각적으로 숨기되 스크린리더는 읽음
        rx.text(
            sr_label,
            style={
                "position": "absolute",
                "width": "1px",
                "height": "1px",
                "padding": "0",
                "margin": "-1px",
                "overflow": "hidden",
                "clip": "rect(0,0,0,0)",
                "white_space": "nowrap",
                "border": "0",
            },
        ),
        rx.text(
            delta_str,
            color=color,
            style={
                "font_size": font_size,
                "font_weight": "600",
                "line_height": "1",
                "font_variant_numeric": "tabular-nums",
            },
        ),
        spacing="1",
        align="center",
        padding=padding,
        border_radius="9999px",
        bg="transparent",
    )


def neutral_chip(label: str | rx.Var, size: str = "sm") -> rx.Component:
    """변화 없거나 N/A 상태."""
    font_size = "11px" if size == "sm" else "13px"
    padding = "2px 8px" if size == "sm" else "4px 10px"
    return rx.text(
        label,
        color=COLOR_INK_MUTED_48,
        padding=padding,
        style={"font_size": font_size, "font_weight": "500"},
    )
