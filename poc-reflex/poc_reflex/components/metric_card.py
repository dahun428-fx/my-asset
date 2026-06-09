"""Metric card — title + value + description.

스크린샷 진단(2026-05-29): rx.heading + 한글 폰트 weight 600 조합이 strikethrough처럼
보이는 시각 깨짐 발생. → rx.text + 명시적 font-size/weight + text_decoration: none
+ tabular-nums (font-feature-settings) 로 교체.
"""

from __future__ import annotations

import reflex as rx

from ..styles import (
    COLOR_CANVAS,
    COLOR_DIVIDER_SOFT,
    COLOR_INK,
    COLOR_INK_MUTED_48,
    COLOR_PRIMARY,
    SECTION_TEXT_MARGIN_TOP,
)
from .primitives import surface_card


def metric_card(
    title: str,
    value: str | rx.Var,
    description: str | rx.Var | None = None,
    accent: bool = False,
) -> rx.Component:
    body = [
        rx.text(
            title,
            color=COLOR_INK_MUTED_48,
            style={
                "font_size": "11px",
                "font_weight": "700",
                "letter_spacing": "0.12em",
                "text_transform": "uppercase",
            },
        ),
        rx.text(
            value,
            color=COLOR_INK,
            style={
                # fluid font — mobile에서 큰 금액 (예: ₩1,234,567,890) overflow 방지
                "font_size": "clamp(22px, 5vw, 30px)",
                "font_weight": "600",
                "line_height": "1.02",
                "letter_spacing": "-0.03em",
                "margin_top": SECTION_TEXT_MARGIN_TOP,
                "font_feature_settings": '"tnum" 1, "kern" 1',
                "text_decoration": "none",
                "font_variant_numeric": "tabular-nums",
                # nowrap 제거 — 너무 큰 값은 wrap 허용
                "overflow_wrap": "anywhere",
            },
        ),
    ]
    if description is not None:
        body.append(
            rx.text(
                description,
                color=COLOR_INK_MUTED_48,
                margin_top="0.5rem",
                style={"font_size": "13px", "line_height": "1.55"},
            )
        )

    return surface_card(
        rx.box(
            width="44px",
            height="4px",
            border_radius="9999px",
            background=COLOR_PRIMARY if accent else COLOR_DIVIDER_SOFT,
            margin_bottom="18px",
        ),
        rx.vstack(*body, spacing="0", align="start"),
        transition="background-color 0.18s ease, transform 0.18s ease",
        _hover={"background_color": COLOR_CANVAS, "transform": "translateY(-3px)"},
        overflow="hidden",
        style={
            "@media (prefers-reduced-motion: reduce)": {
                "transition": "none",
                "transform": "none",
            },
        },
    )
