"""HeroMetricCard — 풀폭 큰 메트릭. 순자산 같은 1순위 지표용.

spec 02 § 2.1 + redesign-spec § 6.4
구조: eyebrow + 큰 숫자 + delta + sparkline (옵션)
"""

from __future__ import annotations

import reflex as rx

from ..styles import (
    COLOR_PRIMARY_ON_DARK,
    HERO_MARGIN_BOTTOM,
    HERO_GRADIENT,
    PANEL_RADIUS,
    SECTION_TEXT_MARGIN_TOP,
    SHADOW_LG,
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
            # WCAG AA 대비비 4.5:1 확보 (0.72 → 0.88)
            color="rgba(255, 250, 244, 0.88)",
            style={
                "font_size": "12px",
                "font_weight": "700",
                "letter_spacing": "0.14em",
                "text_transform": "uppercase",
            },
        ),
        rx.text(
            value,
            color="#fffaf4",
            style={
                "font_family": '"Iowan Old Style", "Palatino Linotype", "Book Antiqua", serif',
                # clamp 최소값 ↓ (32px → mobile 큰 금액 overflow 해소)
                "font_size": "clamp(32px, 7vw, 64px)",
                "font_weight": "700",
                "line_height": "0.96",
                "letter_spacing": "-0.05em",
                "margin_top": SECTION_TEXT_MARGIN_TOP,
                "font_feature_settings": '"tnum" 1, "kern" 1',
                "font_variant_numeric": "tabular-nums",
                "text_decoration": "none",
                "overflow_wrap": "anywhere",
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
            # WCAG AA 대비비 강화 (0.78 → 0.92)
            color="rgba(255, 250, 244, 0.92)",
            margin_top=SECTION_TEXT_MARGIN_TOP,
            style={"font_size": "14px", "line_height": "1.6"},
        )
        if description is not None
        else rx.fragment()
    )

    return rx.box(
        rx.box(
            width="72px",
            height="1px",
            background="rgba(255, 250, 244, 0.28)",
            margin_bottom="24px",
        ),
        rx.flex(
            rx.vstack(
                top_row_left,
                description_block,
                delta_block,
                spacing="3",
                align="start",
                flex="1",
            ),
            sparkline if sparkline is not None else rx.fragment(),
            direction={"initial": "column", "md": "row"},
            align="start",
            justify="between",
            gap="5",
            width="100%",
        ),
        padding={"initial": "24px 22px", "md": "34px 34px"},
        background=HERO_GRADIENT,
        # border 알파 0.08 → 0.16 (visible inner ring)
        border=f"1px solid rgba(255, 250, 244, 0.16)",
        border_radius=PANEL_RADIUS,
        width="100%",
        box_shadow=SHADOW_LG,
        margin_bottom=HERO_MARGIN_BOTTOM,
        position="relative",
        overflow="hidden",
        transition="transform 0.2s ease, box-shadow 0.2s ease",
        _before={
            "content": '""',
            "position": "absolute",
            "inset": "0",
            "background": (
                "radial-gradient(circle at top right, rgba(88, 199, 187, 0.30), transparent 24%),"
                " radial-gradient(circle at bottom left, rgba(197, 138, 58, 0.18), transparent 26%)"
            ),
            "pointer_events": "none",
        },
        _after={
            "content": '""',
            "position": "absolute",
            "top": "20px",
            "right": "24px",
            "width": "64px",
            "height": "64px",
            "border": f"1px solid {COLOR_PRIMARY_ON_DARK}33",
            "border_radius": "9999px",
            "pointer_events": "none",
        },
        _hover={"transform": "translateY(-2px)", "box_shadow": SHADOW_LG},
        style={
            "@media (prefers-reduced-motion: reduce)": {
                "transition": "none",
                "transform": "none",
            },
        },
    )
