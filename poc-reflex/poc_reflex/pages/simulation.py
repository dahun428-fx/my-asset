"""자산 시뮬레이션 — 30년 자산 추이 + 마일스톤.

Sprint 4 표준 패턴:
- hero / section_label / metric_card 사용
- 시나리오 segmented (rx.button × 4 가로 grid — 표시 전용)
- 가정값은 read-only 정적 표시 (State.simulation 또는 DATA)
- 차트는 정적 plotly figure (DATA 모듈 변수로부터 계산)
- 마일스톤은 시뮬 결과를 won(int) 포맷한 문자열로 직접 전달

시뮬레이션 식 (연 단위):
    s = s * (1 + sr) + cf_savings * 12
    i = i * (1 + ir) + cf_invest * 12
    r = r * (1 + rr)
    l = max(0, l - 12,000,000)        # 연 1200만 상환 가정
    net = s + i + r - l
    real_net = net / (1 + inf) ** y
"""

from __future__ import annotations

import json
from datetime import datetime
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
    won,
)


# ─── Static data (data.json 모듈 레벨 로드) ─────────────────────
DATA_FILE = Path(__file__).parent.parent.parent.parent / "data.json"
DATA: dict = (
    json.loads(DATA_FILE.read_text(encoding="utf-8")) if DATA_FILE.exists() else {}
)

_SIM = DATA.get(
    "simulation",
    {
        "savings_return": 3.5,
        "investment_return": 7.0,
        "real_estate_appreciation": 3.0,
        "inflation": 2.5,
        "years": 30,
    },
)


def _init_assets() -> dict:
    """data.json에서 초기 자산값 계산."""
    savings_now = sum(int(s.get("amount", 0) or 0) for s in DATA.get("savings", []))
    re_now = sum(
        int(r.get("market_value", 0) or 0) for r in DATA.get("real_estate", [])
    )
    invest_now = sum(
        int(i.get("quantity", 0) or 0) * int(i.get("current_price", 0) or 0)
        for i in DATA.get("investments", [])
    ) + sum(int(p.get("balance", 0) or 0) for p in DATA.get("pension", []))
    loans_now = sum(int(l.get("balance", 0) or 0) for l in DATA.get("loans", []))

    expense = DATA.get("cashflow", {}).get("expense", {})
    cf_savings = int(expense.get("저축", 0) or 0)
    cf_invest = int(expense.get("투자", 0) or 0)

    return dict(
        savings=savings_now,
        invest=invest_now,
        real_estate=re_now,
        loans=loans_now,
        cf_savings=cf_savings,
        cf_invest=cf_invest,
    )


# ─── Plotly 공통 레이아웃 ──────────────────────────────────────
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


# ─── 시뮬레이션 (정적) ─────────────────────────────────────────
_ANNUAL_LOAN_PAYDOWN = 12_000_000  # 가이드: 연 1200만 상환 가정


def _run_simulation() -> list[dict]:
    init = _init_assets()
    s = float(init["savings"])
    i_assets = float(init["invest"])
    r = float(init["real_estate"])
    l = float(init["loans"])
    cf_savings = init["cf_savings"]
    cf_invest = init["cf_invest"]

    sr = float(_SIM.get("savings_return", 3.5)) / 100
    ir = float(_SIM.get("investment_return", 7.0)) / 100
    rr = float(_SIM.get("real_estate_appreciation", 3.0)) / 100
    inf = float(_SIM.get("inflation", 2.5)) / 100
    years = int(_SIM.get("years", 30))

    current_year = datetime.now().year

    rows = [
        {
            "연도": current_year,
            "예적금": s,
            "투자합": i_assets,
            "부동산": r,
            "대출잔액": l,
            "순자산": s + i_assets + r - l,
            "실질순자산": s + i_assets + r - l,
        }
    ]
    for y in range(1, years + 1):
        s = s * (1 + sr) + cf_savings * 12
        i_assets = i_assets * (1 + ir) + cf_invest * 12
        r = r * (1 + rr)
        l = max(0.0, l - _ANNUAL_LOAN_PAYDOWN)
        net = s + i_assets + r - l
        real_net = net / ((1 + inf) ** y)
        rows.append(
            {
                "연도": current_year + y,
                "예적금": s,
                "투자합": i_assets,
                "부동산": r,
                "대출잔액": l,
                "순자산": net,
                "실질순자산": real_net,
            }
        )
    return rows


def _projection_figure(rows: list[dict]) -> go.Figure:
    years = [row["연도"] for row in rows]
    savings = [row["예적금"] for row in rows]
    invest = [row["투자합"] for row in rows]
    real_estate = [row["부동산"] for row in rows]
    net_worth = [row["순자산"] for row in rows]
    real_net = [row["실질순자산"] for row in rows]

    fig = go.Figure()
    # Stacked area
    fig.add_trace(
        go.Scatter(
            x=years,
            y=savings,
            name="예적금",
            stackgroup="one",
            line=dict(width=0),
            fillcolor="rgba(0, 102, 204, 0.22)",
            hovertemplate="%{x}<br>예적금 ₩%{y:,.0f}<extra></extra>",
        )
    )
    fig.add_trace(
        go.Scatter(
            x=years,
            y=invest,
            name="투자합",
            stackgroup="one",
            line=dict(width=0),
            fillcolor="rgba(41, 151, 255, 0.32)",
            hovertemplate="%{x}<br>투자합 ₩%{y:,.0f}<extra></extra>",
        )
    )
    fig.add_trace(
        go.Scatter(
            x=years,
            y=real_estate,
            name="부동산",
            stackgroup="one",
            line=dict(width=0),
            fillcolor="rgba(122, 122, 122, 0.28)",
            hovertemplate="%{x}<br>부동산 ₩%{y:,.0f}<extra></extra>",
        )
    )
    # 순자산 line
    fig.add_trace(
        go.Scatter(
            x=years,
            y=net_worth,
            name="순자산",
            line=dict(color=COLOR_INK, width=2.5),
            hovertemplate="%{x}<br>순자산 ₩%{y:,.0f}<extra></extra>",
        )
    )
    # 실질순자산 dotted
    fig.add_trace(
        go.Scatter(
            x=years,
            y=real_net,
            name="실질순자산",
            line=dict(color=COLOR_INK_MUTED_48, width=2, dash="dot"),
            hovertemplate="%{x}<br>실질 ₩%{y:,.0f}<extra></extra>",
        )
    )
    _apple_layout(fig, title="연도별 자산 추이")
    fig.update_layout(
        yaxis_tickformat=",.0f",
        hovermode="x unified",
        legend=dict(
            orientation="h",
            y=-0.18,
            x=0,
            font=dict(size=11, color=COLOR_INK_MUTED_80),
        ),
    )
    return fig


# ─── Sub-components ────────────────────────────────────────────
def _scenario_button(label: str) -> rx.Component:
    """시나리오 버튼 — sim_scenario와 일치 시 강조 (표시 전용)."""
    is_active = State.sim_scenario == label
    return rx.box(
        rx.text(
            label,
            color=rx.cond(is_active, COLOR_PRIMARY, COLOR_INK_MUTED_80),
            style={
                "font_size": "13px",
                "font_weight": "600",
                "letter_spacing": "-0.01em",
                "text_align": "center",
                "text_decoration": "none",
            },
        ),
        padding="10px 12px",
        bg=rx.cond(is_active, COLOR_CANVAS, COLOR_PEARL),
        border=rx.cond(
            is_active,
            f"1px solid {COLOR_PRIMARY}",
            f"1px solid {COLOR_HAIRLINE}",
        ),
        border_radius="10px",
        width="100%",
        cursor="default",
        transition="all 0.18s ease",
    )


def _assumption_tile(label: str, value, unit: str = "") -> rx.Component:
    return rx.box(
        rx.vstack(
            rx.text(
                label,
                size="1",
                weight="bold",
                color=COLOR_INK_MUTED_48,
                text_transform="uppercase",
                letter_spacing="0.04em",
            ),
            rx.hstack(
                rx.text(
                    value,
                    color=COLOR_INK,
                    style={
                        "font_size": "22px",
                        "font_weight": "600",
                        "letter_spacing": "-0.01em",
                        "text_decoration": "none",
                        **TABULAR_NUMS_STYLE,
                    },
                ),
                rx.cond(
                    unit != "",
                    rx.text(
                        unit,
                        color=COLOR_INK_MUTED_80,
                        style={"font_size": "13px", "margin_left": "4px"},
                    ),
                    rx.fragment(),
                ),
                spacing="0",
                align="baseline",
                margin_top="6px",
            ),
            spacing="0",
            align="start",
        ),
        padding={"initial": "14px 16px", "md": "18px 20px"},
        bg=COLOR_PEARL,
        border=f"1px solid {COLOR_HAIRLINE}",
        border_radius="14px",
        width="100%",
    )


def page() -> rx.Component:
    sim_rows = _run_simulation()
    final = sim_rows[-1]
    final_year = int(final["연도"])

    return rx.vstack(
        hero(
            "Projection",
            "자산 성장 시뮬레이션",
            "지금부터 30년, 어디까지 갈 수 있을까.",
        ),
        # ── 시나리오 segmented (표시 전용) ────────────────────
        rx.grid(
            _scenario_button("보수"),
            _scenario_button("기본"),
            _scenario_button("낙관"),
            _scenario_button("사용자 정의"),
            columns={"initial": "2", "sm": "4"},
            spacing="2",
            width="100%",
        ),
        # ── 시뮬레이션 가정값 (read-only 5 tile) ──────────────
        section_label("시뮬레이션 가정값"),
        rx.grid(
            _assumption_tile(
                "예적금 수익률",
                State.simulation["savings_return"].to_string(),
                "%",
            ),
            _assumption_tile(
                "투자자산 수익률",
                State.simulation["investment_return"].to_string(),
                "%",
            ),
            _assumption_tile(
                "부동산 상승률",
                State.simulation["real_estate_appreciation"].to_string(),
                "%",
            ),
            _assumption_tile(
                "물가상승률",
                State.simulation["inflation"].to_string(),
                "%",
            ),
            _assumption_tile(
                "기간",
                State.simulation["years"].to_string(),
                "년",
            ),
            columns={"initial": "1", "xs": "2", "sm": "3", "md": "5"},
            spacing="3",
            width="100%",
        ),
        # ── 연도별 자산 추이 차트 ─────────────────────────────
        section_label("연도별 자산 추이"),
        rx.box(
            rx.plotly(
                data=_projection_figure(sim_rows),
                width="100%",
                height="460px",
            ),
            width="100%",
            padding={"initial": "12px", "md": "16px"},
            bg=COLOR_CANVAS,
            border=f"1px solid {COLOR_HAIRLINE}",
            border_radius="18px",
        ),
        rx.text(
            "※ 차트는 data.json 초기값 기준 정적 시뮬레이션 예시 (연 1,200만 원 대출 상환 가정).",
            size="1",
            color=COLOR_INK_MUTED_48,
            margin_top="0.75rem",
        ),
        # ── 마일스톤 (마지막 연도 4 metric_card — 정적값) ─────
        section_label(f"{final_year}년 마일스톤"),
        rx.grid(
            metric_card(
                "30년 후 예적금",
                won(int(final["예적금"])),
                "원리금 + 정기 저축",
            ),
            metric_card(
                "30년 후 투자합",
                won(int(final["투자합"])),
                "투자자산 + 연금",
            ),
            metric_card(
                "30년 후 부동산",
                won(int(final["부동산"])),
                "시세 상승 누적",
            ),
            metric_card(
                "30년 후 순자산 (실질)",
                won(int(final["실질순자산"])),
                f"명목 {won(int(final['순자산']))} (인플레 반영)",
                accent=True,
            ),
            columns={"initial": "1", "xs": "2", "md": "4"},
            spacing={"initial": "3", "md": "4"},
            width="100%",
        ),
        width="100%",
        spacing="0",
        align="stretch",
    )
