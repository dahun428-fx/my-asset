"""HeroMetricCard — 풀폭 큰 메트릭. 순자산 같은 1순위 지표용.

spec 02 § 2.1 + redesign-spec § 6.4
구조: eyebrow + 큰 숫자 + delta + sparkline (옵션)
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
    GAIN_GREEN,
    LOSS_RED,
)


def hero_metric_card(
    eyebrow: str,
    value: str | rx.Var,
    description: str | rx.Var | None = None,
    delta_label: str | rx.Var | None = None,
    delta_positive: bool | rx.Var = True,
    sparkline: rx.Component | None = None,
) -> rx.Component:
    """대시보드 hero용 풀폭 큰 메트릭 카드."""

    # delta 색
    if isinstance(delta_positive, rx.Var):
        delta_color = rx.cond(delta_positive, GAIN_GREEN, LOSS_RED)
        delta_glyph = rx.cond(delta_positive, "▲", "▼")
    else:
        delta_color = GAIN_GREEN if delta_positive else LOSS_RED
        delta_glyph = "▲" if delta_positive else "▼"

    top_row_left = rx.vstack(
        rx.text(
            eyebrow,
            color=COLOR_INK_MUTED_48,
            style={
                "font_size": "12px",
                "font_weight": "600",
                "letter_spacing": "0.04em",
                "text_transform": "uppercase",
            },
        ),
        rx.text(
            value,
            color=COLOR_INK,
            style={
                "font_size": "44px",
                "font_weight": "600",
                "line_height": "1.07",
                "letter_spacing": "-0.02em",
                "margin_top": "4px",
                "font_feature_settings": '"tnum" 1, "kern" 1',
                "font_variant_numeric": "tabular-nums",
                "text_decoration": "none",
                "white_space": "nowrap",
            },
        ),
        spacing="0",
        align="start",
    )

    delta_block = (
        rx.hstack(
            rx.text(
                delta_glyph,
                color=delta_color,
                style={"font_size": "14px", "font_weight": "700", "line_height": "1"},
            ),
            rx.text(
                delta_label,
                color=delta_color,
                style={
                    "font_size": "14px",
                    "font_weight": "600",
                    "line_height": "1",
                    "font_variant_numeric": "tabular-nums",
                },
            ),
            spacing="1",
            align="center",
        )
        if delta_label is not None
        else rx.fragment()
    )

    description_block = (
        rx.text(
            description,
            color=COLOR_INK_MUTED_48,
            margin_top="6px",
            style={"font_size": "13px"},
        )
        if description is not None
        else rx.fragment()
    )

    return rx.box(
        rx.flex(
            rx.vstack(
                top_row_left,
                description_block,
                delta_block,
                spacing="2",
                align="start",
                flex="1",
            ),
            sparkline if sparkline is not None else rx.fragment(),
            direction={"initial": "column", "md": "row"},
            align="start",
            justify="between",
            gap="4",
            width="100%",
        ),
        padding=rx.breakpoints(initial="20px 22px", md="28px 32px"),
        bg=COLOR_PEARL,
        border=f"1px solid {COLOR_HAIRLINE}",
        border_left=f"3px solid {COLOR_PRIMARY}",
        border_radius="20px",
        width="100%",
        transition="all 0.2s ease",
        _hover={"background_color": COLOR_CANVAS, "transform": "translateY(-1px)"},
        overflow="hidden",
    )
