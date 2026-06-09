from __future__ import annotations

import reflex as rx

from ..styles import (
    CARD_PADDING,
    CARD_PADDING_COMPACT,
    COLOR_CANVAS,
    COLOR_HAIRLINE,
    COLOR_PEARL,
    GRID_SPACING,
    PANEL_GRADIENT,
    PANEL_RADIUS,
    PANEL_RADIUS_SM,
    SECTION_STACK_SPACING,
    SHADOW_SM,
)


def page_stack(*children: rx.Component, **props) -> rx.Component:
    return rx.vstack(
        *children,
        width="100%",
        spacing="0",
        align="stretch",
        **props,
    )


def section_stack(*children: rx.Component, spacing="3", **props) -> rx.Component:
    return rx.vstack(
        *children,
        spacing=spacing,
        align="stretch",
        width="100%",
        **props,
    )


def metric_grid(*children: rx.Component, columns, spacing=GRID_SPACING, **props) -> rx.Component:
    return rx.grid(
        *children,
        columns=columns,
        spacing=spacing,
        width="100%",
        **props,
    )


def content_grid(*children: rx.Component, columns, spacing=GRID_SPACING, **props) -> rx.Component:
    return rx.grid(
        *children,
        columns=columns,
        spacing=spacing,
        width="100%",
        **props,
    )


def surface_card(
    *children: rx.Component,
    padding=CARD_PADDING,
    background=PANEL_GRADIENT,
    radius=PANEL_RADIUS,
    border_color=COLOR_HAIRLINE,
    shadow=SHADOW_SM,
    **props,
) -> rx.Component:
    padding = props.pop("padding", padding)
    background = props.pop("background", props.pop("bg", background))
    radius = props.pop("border_radius", radius)
    border = props.pop("border", f"1px solid {border_color}")
    width = props.pop("width", "100%")
    shadow = props.pop("box_shadow", shadow)
    return rx.box(
        *children,
        padding=padding,
        background=background,
        border=border,
        border_radius=radius,
        width=width,
        box_shadow=shadow,
        **props,
    )


def soft_panel(*children: rx.Component, padding=CARD_PADDING_COMPACT, **props) -> rx.Component:
    padding = props.pop("padding", padding)
    background = props.pop("background", props.pop("bg", COLOR_PEARL))
    border = props.pop("border", f"1px solid {COLOR_HAIRLINE}")
    radius = props.pop("border_radius", PANEL_RADIUS_SM)
    width = props.pop("width", "100%")
    return rx.box(
        *children,
        padding=padding,
        background=background,
        border=border,
        border_radius=radius,
        width=width,
        **props,
    )


def canvas_panel(*children: rx.Component, padding=CARD_PADDING_COMPACT, **props) -> rx.Component:
    padding = props.pop("padding", padding)
    background = props.pop("background", props.pop("bg", COLOR_CANVAS))
    border = props.pop("border", f"1px solid {COLOR_HAIRLINE}")
    radius = props.pop("border_radius", PANEL_RADIUS_SM)
    width = props.pop("width", "100%")
    return rx.box(
        *children,
        padding=padding,
        background=background,
        border=border,
        border_radius=radius,
        width=width,
        **props,
    )
