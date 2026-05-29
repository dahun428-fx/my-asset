"""Sparkline — 작은 라인 차트 (메트릭 카드 옆 / hero metric 측면용).

Plotly 정적 figure를 rx.plotly로 렌더. 데이터는 모듈 레벨에서 주입.
"""

from __future__ import annotations

import plotly.graph_objects as go
import reflex as rx

from ..styles import COLOR_CANVAS, COLOR_PRIMARY


def make_sparkline_figure(
    x_values: list,
    y_values: list,
    line_color: str = COLOR_PRIMARY,
    fill_color: str = "rgba(0, 102, 204, 0.08)",
) -> go.Figure:
    """sparkline용 미니 plotly figure. 축·라벨·격자 모두 제거."""
    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            x=x_values,
            y=y_values,
            mode="lines",
            line=dict(color=line_color, width=2.5, shape="spline"),
            fill="tozeroy",
            fillcolor=fill_color,
            hoverinfo="skip",
        )
    )
    fig.update_layout(
        plot_bgcolor="rgba(0,0,0,0)",
        paper_bgcolor="rgba(0,0,0,0)",
        margin=dict(l=0, r=0, t=0, b=0),
        xaxis=dict(visible=False, showgrid=False, zeroline=False),
        yaxis=dict(visible=False, showgrid=False, zeroline=False),
        showlegend=False,
        height=80,
    )
    return fig


def sparkline(
    x_values: list,
    y_values: list,
    line_color: str = COLOR_PRIMARY,
    fill_color: str = "rgba(0, 102, 204, 0.08)",
    width: str = "240px",
    height: str = "80px",
) -> rx.Component:
    """rx.Component sparkline."""
    fig = make_sparkline_figure(x_values, y_values, line_color, fill_color)
    return rx.box(
        rx.plotly(data=fig, width="100%", height="100%"),
        width=width,
        height=height,
    )
