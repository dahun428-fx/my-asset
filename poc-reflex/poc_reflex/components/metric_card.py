"""Metric card — title + value + description.

스크린샷 진단(2026-05-29): rx.heading + 한글 폰트 weight 600 조합이 strikethrough처럼
보이는 시각 깨짐 발생. → rx.text + 명시적 font-size/weight + text_decoration: none
+ tabular-nums (font-feature-settings) 로 교체.
"""

from __future__ import annotations

import reflex as rx

from ..styles import (
    COLOR_CANVAS,
    COLOR_HAIRLINE,
    COLOR_INK,
    COLOR_INK_MUTED_48,
    COLOR_PEARL,
    COLOR_PRIMARY,
)


def metric_card(
    title: str,
    value: str | rx.Var,
    description: str | rx.Var | None = None,
    accent: bool = False,
) -> rx.Component:
    body = [
        rx.text(
            title,
            size="1",
            weight="bold",
            color=COLOR_INK_MUTED_48,
            text_transform="uppercase",
            letter_spacing="0.04em",
        ),
        rx.text(
            value,
            color=COLOR_INK,
            style={
                "font_size": "28px",
                "font_weight": "600",
                "line_height": "1.1",
                "letter_spacing": "-0.02em",
                "margin_top": "8px",
                "font_feature_settings": '"tnum" 1, "kern" 1',  # tabular-nums + kerning
                "text_decoration": "none",
                "font_variant_numeric": "tabular-nums",
                "white_space": "nowrap",
            },
        ),
    ]
    if description is not None:
        body.append(
            rx.text(
                description,
                size="1",
                color=COLOR_INK_MUTED_48,
                margin_top="4px",
            )
        )

    return rx.box(
        rx.vstack(*body, spacing="0", align="start"),
        padding=rx.breakpoints(initial="16px 18px", md="20px 24px"),
        bg=COLOR_PEARL,
        border=f"1px solid {COLOR_HAIRLINE}",
        border_left=f"3px solid {COLOR_PRIMARY}" if accent else f"1px solid {COLOR_HAIRLINE}",
        border_radius="18px",
        width="100%",
        transition="all 0.18s ease",
        _hover={"background_color": COLOR_CANVAS, "transform": "translateY(-1px)"},
        overflow="hidden",
    )
