"""월별현금흐름 — 수입/지출 요약 + 누적 잉여금 차트 + 지출 도넛.

Sprint 4 표준 패턴:
- hero / section_label / metric_card 사용
- 차트는 정적 plotly figure (DATA 모듈 변수로부터 계산)
- 단일 Action Blue + Apple 톤 레이아웃
- TABULAR_NUMS_STYLE for 큰 숫자
- 항목별 정적 행은 data.json 키 순회로 렌더 (편집 UI 없음)
"""

from __future__ import annotations

import json
from pathlib import Path

import plotly.graph_objects as go
import reflex as rx

from ..components import hero, metric_card, section_label
from ..state import State
from ..styles import (
    APPLE_PALETTE,
    COLOR_CANVAS,
    COLOR_HAIRLINE,
    COLOR_INK,
    COLOR_INK_MUTED_48,
    COLOR_INK_MUTED_80,
    COLOR_PEARL,
    COLOR_PRIMARY,
    COLOR_PRIMARY_ON_DARK,
    TABULAR_NUMS_STYLE,
)


# ─── Static data (data.json 모듈 레벨 로드 — plotly figure 빌드용) ───
DATA_FILE = Path(__file__).parent.parent.parent.parent / "data.json"
DATA: dict = (
    json.loads(DATA_FILE.read_text(encoding="utf-8")) if DATA_FILE.exists() else {}
)
_CF: dict = DATA.get("cashflow", {"income": {}, "expense": {}})
_INCOME: dict = _CF.get("income", {})
_EXPENSE: dict = _CF.get("expense", {})


# ─── Plotly 공통 레이아웃 (Apple 톤) ───────────────────────────
def _apple_layout(fig: go.Figure, title: str = "") -> go.Figure:
    fig.update_layout(
        title=(
            dict(
                text=title,
                font=dict(
                    family="SF Pro Display, Inter, sans-serif",
                    size=15,
                    color=COLOR_INK,
                ),
                x=0,
                xanchor="left",
            )
            if title
            else dict()
        ),
        font=dict(
            family="SF Pro Text, Inter, sans-serif", size=12, color=COLOR_INK
        ),
        plot_bgcolor=COLOR_CANVAS,
        paper_bgcolor=COLOR_CANVAS,
        margin=dict(l=20, r=20, t=40 if title else 20, b=30),
        xaxis=dict(
            showgrid=False,
            linecolor=COLOR_HAIRLINE,
            tickcolor=COLOR_HAIRLINE,
            color=COLOR_INK_MUTED_48,
        ),
        yaxis=dict(
            gridcolor="#f0f0f0",
            linecolor=COLOR_HAIRLINE,
            tickcolor=COLOR_HAIRLINE,
            color=COLOR_INK_MUTED_48,
            zerolinecolor=COLOR_HAIRLINE,
        ),
        legend=dict(font=dict(size=11, color=COLOR_INK_MUTED_80)),
        colorway=APPLE_PALETTE,
    )
    return fig


# ─── 정적 차트 figures ─────────────────────────────────────────
def _cumulative_surplus_figure() -> go.Figure:
    """12개월 누적 잉여금 Bar — data.json 기반 정적 계산."""
    income_total = sum(int(v or 0) for v in _INCOME.values())
    expense_total = sum(int(v or 0) for v in _EXPENSE.values())
    surplus = income_total - expense_total

    months = [f"{m}월" for m in range(1, 13)]
    cumulative = [surplus * m for m in range(1, 13)]

    fig = go.Figure(
        data=[
            go.Bar(
                x=months,
                y=cumulative,
                marker_color=COLOR_PRIMARY,
                marker_line_width=0,
                hovertemplate="%{x}<br>누적 ₩%{y:,.0f}<extra></extra>",
            )
        ]
    )
    _apple_layout(fig, title="12개월 누적 잉여금")
    fig.update_layout(yaxis_tickformat=",.0f", bargap=0.35)
    return fig


def _expense_donut_figure() -> go.Figure:
    """지출 구성 Donut — data.json expense 키 기반."""
    labels = list(_EXPENSE.keys())
    values = [int(v or 0) for v in _EXPENSE.values()]

    fig = go.Figure(
        data=[
            go.Pie(
                labels=labels,
                values=values,
                hole=0.6,
                marker=dict(
                    colors=APPLE_PALETTE * ((len(labels) // len(APPLE_PALETTE)) + 1),
                    line=dict(color=COLOR_CANVAS, width=2),
                ),
                textposition="outside",
                textinfo="label+percent",
                textfont=dict(
                    family="SF Pro Text, Inter, sans-serif",
                    size=11,
                    color=COLOR_INK,
                ),
                hovertemplate="%{label}<br>₩%{value:,.0f} (%{percent})<extra></extra>",
            )
        ]
    )
    _apple_layout(fig, title="지출 구성")
    fig.update_layout(showlegend=False)
    return fig


# ─── Sub-components ────────────────────────────────────────────
def _flow_row(label: str, amount: int) -> rx.Component:
    """수입/지출 단일 행 — 라벨 + ₩금액 (tabular-nums)."""
    return rx.hstack(
        rx.text(
            label,
            color=COLOR_INK_MUTED_80,
            style={"font_size": "13px"},
            flex="1",
        ),
        rx.text(
            f"₩{amount:,}",
            color=COLOR_INK,
            style={
                "font_size": "14px",
                "font_weight": "600",
                "letter_spacing": "-0.01em",
                "text_decoration": "none",
                **TABULAR_NUMS_STYLE,
            },
        ),
        width="100%",
        align="center",
        padding="10px 0",
        border_bottom=f"1px solid {COLOR_HAIRLINE}",
        spacing="3",
    )


def _flow_card(eyebrow: str, total: int, items: dict, accent_color: str) -> rx.Component:
    """수입 또는 지출 카드 — eyebrow + 합계 + 항목 리스트."""
    rows = [_flow_row(label, int(amount or 0)) for label, amount in items.items()]
    return rx.box(
        rx.vstack(
            rx.hstack(
                rx.text(
                    eyebrow,
                    size="1",
                    weight="bold",
                    color=COLOR_INK_MUTED_48,
                    text_transform="uppercase",
                    letter_spacing="0.04em",
                ),
                rx.spacer(),
                rx.text(
                    f"₩{total:,}",
                    color=accent_color,
                    style={
                        "font_size": "20px",
                        "font_weight": "600",
                        "letter_spacing": "-0.01em",
                        "text_decoration": "none",
                        **TABULAR_NUMS_STYLE,
                    },
                ),
                width="100%",
                align="center",
            ),
            rx.box(height="12px"),
            *rows,
            spacing="0",
            align="stretch",
            width="100%",
        ),
        padding={"initial": "20px 22px", "md": "24px 28px"},
        bg=COLOR_PEARL,
        border=f"1px solid {COLOR_HAIRLINE}",
        border_radius="18px",
        width="100%",
        height="100%",
    )


def _chart_panel(fig: go.Figure) -> rx.Component:
    return rx.box(
        rx.plotly(data=fig, width="100%", height="320px"),
        width="100%",
        padding={"initial": "12px", "md": "16px"},
        bg=COLOR_CANVAS,
        border=f"1px solid {COLOR_HAIRLINE}",
        border_radius="18px",
    )


def page() -> rx.Component:
    income_total = sum(int(v or 0) for v in _INCOME.values())
    expense_total = sum(int(v or 0) for v in _EXPENSE.values())

    return rx.vstack(
        hero("Cash Flow", "월별 현금흐름", "들어오는 돈, 나가는 돈."),
        # ── 요약 (3 metric cards) ──────────────────────────────
        section_label("요약"),
        rx.grid(
            metric_card(
                "월 잉여금",
                State.won_monthly_surplus,
                rx.cond(
                    State.monthly_surplus >= 0,
                    "흑자",
                    "적자 — 지출 조정 필요",
                ),
                accent=True,
            ),
            metric_card(
                "연간 잉여금",
                State.won_annual_surplus,
                "월 잉여금 × 12",
            ),
            metric_card(
                "저축률",
                State.savings_rate_str,
                "잉여금 ÷ 총수입",
                accent=True,
            ),
            columns={"initial": "1", "sm": "2", "md": "3"},
            spacing={"initial": "3", "md": "4"},
            width="100%",
        ),
        # ── 수입 · 지출 (2-col md+ / 1-col xs) ──────────────────
        section_label("수입 · 지출"),
        rx.grid(
            _flow_card("수입", income_total, _INCOME, COLOR_PRIMARY),
            _flow_card("지출", expense_total, _EXPENSE, COLOR_INK),
            columns={"initial": "1", "md": "2"},
            spacing={"initial": "3", "md": "4"},
            width="100%",
        ),
        # ── 시각화 (2-col md+ / 1-col xs) ───────────────────────
        section_label("시각화"),
        rx.grid(
            _chart_panel(_cumulative_surplus_figure()),
            _chart_panel(_expense_donut_figure()),
            columns={"initial": "1", "md": "2"},
            spacing={"initial": "3", "md": "4"},
            width="100%",
        ),
        rx.text(
            "※ 차트는 data.json 초기값 기준 정적 시각화. 항목별 편집은 메인 앱에서.",
            size="1",
            color=COLOR_INK_MUTED_48,
            margin_top="0.75rem",
        ),
        width="100%",
        spacing="0",
        align="stretch",
    )
