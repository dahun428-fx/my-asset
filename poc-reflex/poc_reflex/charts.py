"""순수 Plotly figure 빌더 (Apple 톤).

State의 @rx.var 들이 이 함수를 호출해 reactive figure를 만든다.
모듈 레벨 파일 I/O 없음 — 모든 데이터는 인자로 받는다.
"""

from __future__ import annotations

import plotly.graph_objects as go

from .styles import (
    APPLE_PALETTE,
    COLOR_CANVAS,
    COLOR_DIVIDER_SOFT,
    COLOR_HAIRLINE,
    COLOR_INK,
    COLOR_INK_MUTED_48,
    COLOR_INK_MUTED_80,
    COLOR_PRIMARY,
    COLOR_PRIMARY_ON_DARK,
)


def apple_layout(fig: go.Figure, title: str = "") -> go.Figure:
    fig.update_layout(
        title=(
            dict(
                text=title,
                font=dict(family="SF Pro Display, Inter, sans-serif", size=15, color=COLOR_INK),
                x=0,
                xanchor="left",
            )
            if title
            else dict()
        ),
        font=dict(family="SF Pro Text, Inter, sans-serif", size=12, color=COLOR_INK),
        plot_bgcolor=COLOR_CANVAS,
        paper_bgcolor=COLOR_CANVAS,
        margin=dict(l=20, r=20, t=40 if title else 20, b=30),
        xaxis=dict(showgrid=False, linecolor=COLOR_HAIRLINE, tickcolor=COLOR_HAIRLINE, color=COLOR_INK_MUTED_48),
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


# ─── Cash flow ───
def cumulative_surplus_figure(surplus: int) -> go.Figure:
    months = [f"{m}월" for m in range(1, 13)]
    cumulative = [surplus * m for m in range(1, 13)]
    fig = go.Figure(
        data=[
            go.Bar(
                x=months,
                y=cumulative,
                marker_color=COLOR_PRIMARY if surplus >= 0 else COLOR_INK,
                marker_line_width=0,
                hovertemplate="%{x}<br>누적 ₩%{y:,.0f}<extra></extra>",
            )
        ]
    )
    apple_layout(fig, title="12개월 누적 잉여금")
    fig.update_layout(yaxis_tickformat=",.0f", bargap=0.35)
    return fig


def expense_donut_figure(expense: dict) -> go.Figure:
    items = {k: int(v or 0) for k, v in expense.items() if int(v or 0) > 0}
    labels = list(items.keys())
    values = list(items.values())
    fig = go.Figure(
        data=[
            go.Pie(
                labels=labels,
                values=values,
                hole=0.6,
                marker=dict(
                    colors=APPLE_PALETTE * ((len(labels) // len(APPLE_PALETTE)) + 1) if labels else APPLE_PALETTE,
                    line=dict(color=COLOR_CANVAS, width=2),
                ),
                textposition="outside",
                textinfo="label+percent",
                textfont=dict(family="SF Pro Text, Inter, sans-serif", size=11, color=COLOR_INK),
                hovertemplate="%{label}<br>₩%{value:,.0f} (%{percent})<extra></extra>",
            )
        ]
    )
    apple_layout(fig, title="지출 구성")
    fig.update_layout(showlegend=False)
    return fig


def sparkline_figure(x_values: list, y_values: list) -> go.Figure:
    """미니 라인 차트 (축·격자 제거) — hero 순자산 추이용."""
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=x_values, y=y_values, mode="lines",
        line=dict(color=COLOR_PRIMARY, width=2.5, shape="spline"),
        fill="tozeroy", fillcolor="rgba(0, 102, 204, 0.08)", hoverinfo="skip",
    ))
    fig.update_layout(
        plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
        margin=dict(l=0, r=0, t=0, b=0),
        xaxis=dict(visible=False, showgrid=False, zeroline=False),
        yaxis=dict(visible=False, showgrid=False, zeroline=False),
        showlegend=False, height=80,
    )
    return fig


# ─── Simulation projection ───
ANNUAL_LOAN_PAYDOWN = 12_000_000  # 연 1,200만 원 상환 가정


def run_simulation(init: dict, sim: dict, current_year: int) -> list[dict]:
    """연 단위 복리 시뮬레이션. init: savings/invest/real_estate/loans/cf_savings/cf_invest."""
    s = float(init.get("savings", 0))
    i_assets = float(init.get("invest", 0))
    r = float(init.get("real_estate", 0))
    l = float(init.get("loans", 0))
    cf_savings = int(init.get("cf_savings", 0))
    cf_invest = int(init.get("cf_invest", 0))

    sr = float(sim.get("savings_return", 3.5)) / 100
    ir = float(sim.get("investment_return", 7.0)) / 100
    rr = float(sim.get("real_estate_appreciation", 3.0)) / 100
    inf = float(sim.get("inflation", 2.5)) / 100
    years = int(sim.get("years", 30))

    rows = [{
        "연도": current_year, "예적금": s, "투자합": i_assets, "부동산": r,
        "대출잔액": l, "순자산": s + i_assets + r - l, "실질순자산": s + i_assets + r - l,
    }]
    for y in range(1, years + 1):
        s = s * (1 + sr) + cf_savings * 12
        i_assets = i_assets * (1 + ir) + cf_invest * 12
        r = r * (1 + rr)
        l = max(0.0, l - ANNUAL_LOAN_PAYDOWN)
        net = s + i_assets + r - l
        rows.append({
            "연도": current_year + y, "예적금": s, "투자합": i_assets, "부동산": r,
            "대출잔액": l, "순자산": net, "실질순자산": net / ((1 + inf) ** y),
        })
    return rows


def projection_figure(rows: list[dict]) -> go.Figure:
    years = [row["연도"] for row in rows]
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=years, y=[r["예적금"] for r in rows], name="예적금", stackgroup="one",
                             line=dict(width=0), fillcolor="rgba(0, 102, 204, 0.22)",
                             hovertemplate="%{x}<br>예적금 ₩%{y:,.0f}<extra></extra>"))
    fig.add_trace(go.Scatter(x=years, y=[r["투자합"] for r in rows], name="투자합", stackgroup="one",
                             line=dict(width=0), fillcolor="rgba(41, 151, 255, 0.32)",
                             hovertemplate="%{x}<br>투자합 ₩%{y:,.0f}<extra></extra>"))
    fig.add_trace(go.Scatter(x=years, y=[r["부동산"] for r in rows], name="부동산", stackgroup="one",
                             line=dict(width=0), fillcolor="rgba(122, 122, 122, 0.28)",
                             hovertemplate="%{x}<br>부동산 ₩%{y:,.0f}<extra></extra>"))
    fig.add_trace(go.Scatter(x=years, y=[r["순자산"] for r in rows], name="순자산",
                             line=dict(color=COLOR_INK, width=2.5),
                             hovertemplate="%{x}<br>순자산 ₩%{y:,.0f}<extra></extra>"))
    fig.add_trace(go.Scatter(x=years, y=[r["실질순자산"] for r in rows], name="실질순자산",
                             line=dict(color=COLOR_INK_MUTED_48, width=2, dash="dot"),
                             hovertemplate="%{x}<br>실질 ₩%{y:,.0f}<extra></extra>"))
    apple_layout(fig, title="연도별 자산 추이")
    fig.update_layout(
        yaxis_tickformat=",.0f",
        hovermode="x unified",
        legend=dict(orientation="h", y=-0.18, x=0, font=dict(size=11, color=COLOR_INK_MUTED_80)),
    )
    return fig


# ─── History (연말정산 6년 이력) ───
def build_history_rows(history: dict) -> list[dict]:
    """history dict → 정렬된 연도별 row 리스트 (read-only 시계열)."""
    rows: list[dict] = []
    for y in sorted(history.keys()):
        r = history[y]
        inc = r.get("income", {})
        ded = r.get("deductions", {})
        spd = r.get("spending", {})
        exp = r.get("expenses", {})
        tax = r.get("tax", {})
        total_4ins = (
            ded.get("national_pension", 0)
            + ded.get("health_insurance", 0)
            + ded.get("employment_insurance", 0)
        )
        rows.append({
            "연도": int(y),
            "총급여": inc.get("salary", 0) + inc.get("bonus", 0),
            "비과세식대": inc.get("tax_free_meal", 0),
            "전체수입": inc.get("total", 0),
            "국민연금": ded.get("national_pension", 0),
            "건강보험": ded.get("health_insurance", 0),
            "고용보험": ded.get("employment_insurance", 0),
            "4대보험합계": total_4ins,
            "신용카드": spd.get("credit_card", 0),
            "직불카드": spd.get("debit_card", 0),
            "현금영수증": spd.get("cash_receipt", 0),
            "카드사용합계": spd.get("total", 0),
            "보장성보험료": exp.get("insurance_premium", 0),
            "의료비": exp.get("medical", 0),
            "기부금": exp.get("donation", 0),
            "결정세액": tax.get("determined", 0),
            "환급액": tax.get("refund_amount", 0),
            "청년감면": tax.get("smb_youth_reduction", 0),
        })
    return rows


def _hist_layout(fig: go.Figure, title: str) -> go.Figure:
    apple_layout(fig, title)
    fig.update_layout(yaxis_tickformat=",.0f")
    return fig


def history_salary_figure(rows: list[dict]) -> go.Figure:
    years = [r["연도"] for r in rows]
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=years, y=[r["총급여"] for r in rows], name="급여+상여",
                             line=dict(color=COLOR_PRIMARY, width=3), mode="lines+markers", marker=dict(size=8)))
    fig.add_trace(go.Scatter(x=years, y=[r["비과세식대"] for r in rows], name="비과세 식대",
                             line=dict(color=COLOR_INK_MUTED_48, width=2, dash="dot"), mode="lines+markers", marker=dict(size=6)))
    _hist_layout(fig, "연봉 추이")
    fig.update_layout(hovermode="x unified")
    return fig


def history_spending_figure(rows: list[dict]) -> go.Figure:
    years = [r["연도"] for r in rows]
    fig = go.Figure()
    fig.add_trace(go.Bar(x=years, y=[r["신용카드"] for r in rows], name="신용카드", marker_color=COLOR_PRIMARY))
    fig.add_trace(go.Bar(x=years, y=[r["직불카드"] for r in rows], name="직불카드", marker_color=COLOR_PRIMARY_ON_DARK))
    fig.add_trace(go.Bar(x=years, y=[r["현금영수증"] for r in rows], name="현금영수증", marker_color=COLOR_INK_MUTED_48))
    _hist_layout(fig, "카드 · 현금 사용 추이")
    fig.update_layout(barmode="stack", hovermode="x unified", bargap=0.35)
    return fig


def history_insurance_figure(rows: list[dict]) -> go.Figure:
    years = [r["연도"] for r in rows]
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=years, y=[r["보장성보험료"] for r in rows], name="보장성 보험료",
                             line=dict(color=COLOR_PRIMARY, width=2.5), mode="lines+markers",
                             fill="tozeroy", fillcolor="rgba(0, 102, 204, 0.12)"))
    _hist_layout(fig, "보장성 보험료")
    return fig


def history_medical_figure(rows: list[dict]) -> go.Figure:
    years = [r["연도"] for r in rows]
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=years, y=[r["의료비"] for r in rows], name="의료비",
                             line=dict(color=COLOR_INK, width=2.5), mode="lines+markers",
                             fill="tozeroy", fillcolor="rgba(29, 29, 31, 0.08)"))
    _hist_layout(fig, "의료비")
    return fig


def history_4ins_figure(rows: list[dict]) -> go.Figure:
    years = [r["연도"] for r in rows]
    fig = go.Figure()
    fig.add_trace(go.Bar(x=years, y=[r["국민연금"] for r in rows], name="국민연금", marker_color=COLOR_PRIMARY))
    fig.add_trace(go.Bar(x=years, y=[r["건강보험"] for r in rows], name="건강보험", marker_color=COLOR_INK_MUTED_48))
    fig.add_trace(go.Bar(x=years, y=[r["고용보험"] for r in rows], name="고용보험", marker_color=COLOR_PRIMARY_ON_DARK))
    _hist_layout(fig, "4대보험 본인 부담 추이")
    fig.update_layout(barmode="stack", hovermode="x unified", bargap=0.35)
    return fig


def history_tax_figure(rows: list[dict]) -> go.Figure:
    years = [r["연도"] for r in rows]
    fig = go.Figure()
    fig.add_trace(go.Bar(x=years, y=[r["환급액"] for r in rows], name="환급액", marker_color=COLOR_PRIMARY))
    fig.add_trace(go.Bar(x=years, y=[r["결정세액"] for r in rows], name="결정세액", marker_color=COLOR_INK))
    _hist_layout(fig, "결정세액 · 환급액")
    fig.update_layout(barmode="group", bargap=0.25)
    return fig
