"""연도별 이력 — 연말정산 영수증 시계열 (읽기 전용).

원본: app.py lines 1409~끝 (Streamlit + Plotly).

History 데이터는 정적 JSON에서 로드되므로, module-import 시점에 한 번 dict를
계산해서 plotly figure를 **정적으로** 빌드한다. State.history는 reactive var여서
rx.foreach 등으로 iterate 하기 어렵기 때문 (dict + dynamic keys).

차트는 `rx.plotly()` 로 렌더하고, 핵심 지표/누적 통계는 정적 값으로 metric_card에
주입한다.
"""

from __future__ import annotations

import json
from pathlib import Path

import plotly.graph_objects as go
import reflex as rx

from ..components import empty_state, hero, metric_card, section_label
from ..styles import (
    APPLE_PALETTE,
    COLOR_CANVAS,
    COLOR_DIVIDER_SOFT,
    COLOR_HAIRLINE,
    COLOR_INK,
    COLOR_INK_MUTED_48,
    COLOR_INK_MUTED_80,
    COLOR_PEARL,
    COLOR_PRIMARY,
    COLOR_PRIMARY_ON_DARK,
    won,
)

# ────────────────────────────────────────────
# 데이터 로드 (module-level, 한 번만)
# ────────────────────────────────────────────
HISTORY_FILE = Path(__file__).parent.parent.parent.parent / "history.json"


def _load_history() -> dict:
    if HISTORY_FILE.exists():
        with open(HISTORY_FILE, encoding="utf-8") as f:
            return json.load(f)
    return {}


HISTORY_DATA: dict = _load_history()


# ────────────────────────────────────────────
# 시계열 → row 리스트 (원본 로직 그대로)
# ────────────────────────────────────────────
def _build_rows(history: dict) -> list[dict]:
    rows: list[dict] = []
    for y in sorted(history.keys()):
        r = history[y]
        inc = r.get("income", {})
        ded = r.get("deductions", {})
        spd = r.get("spending", {})
        exp = r.get("expenses", {})
        tax = r.get("tax", {})
        total_salary = inc.get("total", 0)
        total_4ins = (
            ded.get("national_pension", 0)
            + ded.get("health_insurance", 0)
            + ded.get("employment_insurance", 0)
        )
        rows.append(
            {
                "연도": int(y),
                "총급여": inc.get("salary", 0) + inc.get("bonus", 0),
                "비과세식대": inc.get("tax_free_meal", 0),
                "전체수입": total_salary,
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
            }
        )
    return rows


ROWS: list[dict] = _build_rows(HISTORY_DATA)


# ────────────────────────────────────────────
# Plotly 레이아웃 (Apple-tuned)
# ────────────────────────────────────────────
def _apple_layout(fig: go.Figure, title: str | None = None) -> go.Figure:
    fig.update_layout(
        title=(
            dict(
                text=title or "",
                font=dict(family="SF Pro Display, Inter, sans-serif", size=18, color=COLOR_INK),
                x=0,
            )
            if title
            else dict()
        ),
        font=dict(family="SF Pro Text, Inter, sans-serif", size=12, color=COLOR_INK),
        plot_bgcolor=COLOR_CANVAS,
        paper_bgcolor=COLOR_CANVAS,
        margin=dict(l=20, r=20, t=44 if title else 16, b=36),
        xaxis=dict(
            showgrid=False,
            linecolor=COLOR_HAIRLINE,
            tickcolor=COLOR_HAIRLINE,
            color=COLOR_INK_MUTED_48,
        ),
        yaxis=dict(
            gridcolor=COLOR_DIVIDER_SOFT,
            linecolor=COLOR_HAIRLINE,
            tickcolor=COLOR_HAIRLINE,
            color=COLOR_INK_MUTED_48,
            zerolinecolor=COLOR_HAIRLINE,
            tickformat=",.0f",
        ),
        legend=dict(font=dict(size=12, color=COLOR_INK_MUTED_80)),
        colorway=list(APPLE_PALETTE),
    )
    return fig


# ────────────────────────────────────────────
# 정적 figure 빌더들
# ────────────────────────────────────────────
def _fig_salary_trend() -> go.Figure:
    years = [r["연도"] for r in ROWS]
    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            x=years,
            y=[r["총급여"] for r in ROWS],
            name="급여+상여",
            line=dict(color=COLOR_PRIMARY, width=3),
            mode="lines+markers",
            marker=dict(size=8),
        )
    )
    fig.add_trace(
        go.Scatter(
            x=years,
            y=[r["비과세식대"] for r in ROWS],
            name="비과세 식대",
            line=dict(color=COLOR_INK_MUTED_48, width=2, dash="dot"),
            mode="lines+markers",
            marker=dict(size=6),
        )
    )
    _apple_layout(fig, title="연봉 추이")
    fig.update_layout(height=320, hovermode="x unified")
    return fig


def _fig_spending_stack() -> go.Figure:
    years = [r["연도"] for r in ROWS]
    fig = go.Figure()
    fig.add_trace(
        go.Bar(
            x=years,
            y=[r["신용카드"] for r in ROWS],
            name="신용카드",
            marker_color=COLOR_PRIMARY,
        )
    )
    fig.add_trace(
        go.Bar(
            x=years,
            y=[r["직불카드"] for r in ROWS],
            name="직불카드",
            marker_color=COLOR_PRIMARY_ON_DARK,
        )
    )
    fig.add_trace(
        go.Bar(
            x=years,
            y=[r["현금영수증"] for r in ROWS],
            name="현금영수증",
            marker_color=COLOR_INK_MUTED_48,
        )
    )
    _apple_layout(fig, title="카드 · 현금 사용 추이")
    fig.update_layout(barmode="stack", height=320, hovermode="x unified", bargap=0.35)
    return fig


def _fig_insurance_premium() -> go.Figure:
    years = [r["연도"] for r in ROWS]
    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            x=years,
            y=[r["보장성보험료"] for r in ROWS],
            name="보장성 보험료",
            line=dict(color=COLOR_PRIMARY, width=2.5),
            mode="lines+markers",
            fill="tozeroy",
            fillcolor="rgba(0, 102, 204, 0.12)",
        )
    )
    _apple_layout(fig, title="보장성 보험료")
    fig.update_layout(height=280)
    return fig


def _fig_medical() -> go.Figure:
    years = [r["연도"] for r in ROWS]
    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            x=years,
            y=[r["의료비"] for r in ROWS],
            name="의료비",
            line=dict(color=COLOR_INK, width=2.5),
            mode="lines+markers",
            fill="tozeroy",
            fillcolor="rgba(29, 29, 31, 0.08)",
        )
    )
    _apple_layout(fig, title="의료비")
    fig.update_layout(height=280)
    return fig


def _fig_4ins_stack() -> go.Figure:
    years = [r["연도"] for r in ROWS]
    fig = go.Figure()
    fig.add_trace(
        go.Bar(
            x=years,
            y=[r["국민연금"] for r in ROWS],
            name="국민연금",
            marker_color=COLOR_PRIMARY,
        )
    )
    fig.add_trace(
        go.Bar(
            x=years,
            y=[r["건강보험"] for r in ROWS],
            name="건강보험",
            marker_color=COLOR_INK_MUTED_48,
        )
    )
    fig.add_trace(
        go.Bar(
            x=years,
            y=[r["고용보험"] for r in ROWS],
            name="고용보험",
            marker_color=COLOR_PRIMARY_ON_DARK,
        )
    )
    _apple_layout(fig, title="4대보험 본인 부담 추이")
    fig.update_layout(barmode="stack", height=320, hovermode="x unified", bargap=0.35)
    return fig


def _fig_tax_group() -> go.Figure:
    years = [r["연도"] for r in ROWS]
    fig = go.Figure()
    fig.add_trace(
        go.Bar(
            x=years,
            y=[r["환급액"] for r in ROWS],
            name="환급액",
            marker_color=COLOR_PRIMARY,
        )
    )
    fig.add_trace(
        go.Bar(
            x=years,
            y=[r["결정세액"] for r in ROWS],
            name="결정세액",
            marker_color=COLOR_INK,
        )
    )
    _apple_layout(fig, title="결정세액 · 환급액")
    fig.update_layout(barmode="group", height=300, bargap=0.25)
    return fig


# ────────────────────────────────────────────
# 핵심 지표/누적 (정적 계산)
# ────────────────────────────────────────────
def _safe_pct(curr: float, base: float) -> float:
    if base == 0:
        return 0.0
    return (curr / base - 1) * 100


def _chart_box(figure: go.Figure) -> rx.Component:
    return rx.box(
        rx.plotly(data=figure, width="100%", height="100%"),
        padding={"initial": "12px", "md": "16px"},
        bg=COLOR_CANVAS,
        border=f"1px solid {COLOR_HAIRLINE}",
        border_radius="18px",
        width="100%",
        overflow="hidden",
    )


def _empty_page() -> rx.Component:
    return rx.vstack(
        hero("History", "연도별 이력", "5년의 흐름 속에 진짜 변화가 보인다."),
        empty_state(
            "이력 데이터가 없습니다",
            "history.json 에 연도별 데이터를 추가하면 여기에 차트가 표시됩니다.",
        ),
        width="100%",
        spacing="0",
        align="stretch",
    )


def page() -> rx.Component:
    if not ROWS:
        return _empty_page()

    first = ROWS[0]
    latest = ROWS[-1]
    salary_growth = _safe_pct(latest["전체수입"], first["전체수입"])
    spending_growth = _safe_pct(latest["카드사용합계"], first["카드사용합계"])

    # 누적
    cum_income = sum(r["전체수입"] for r in ROWS)
    cum_spending = sum(r["카드사용합계"] for r in ROWS)
    cum_nps = sum(r["국민연금"] for r in ROWS)
    cum_health = sum(r["건강보험"] for r in ROWS)
    cum_insur = sum(r["보장성보험료"] for r in ROWS)
    cum_medical = sum(r["의료비"] for r in ROWS)
    cum_refund = sum(r["환급액"] for r in ROWS)
    cum_youth = sum(r["청년감면"] for r in ROWS)

    base_year = first["연도"]
    latest_year = latest["연도"]
    years_span = len(ROWS)

    return rx.vstack(
        hero("History", "연도별 이력", "5년의 흐름 속에 진짜 변화가 보인다."),
        # ── 최신 연도 핵심 지표 ──
        section_label(f"{latest_year}년 핵심 지표"),
        rx.grid(
            metric_card(
                "총수입",
                won(latest["전체수입"]),
                f"{salary_growth:+.0f}% vs {base_year}",
                accent=True,
            ),
            metric_card(
                "카드사용",
                won(latest["카드사용합계"]),
                f"{spending_growth:+.0f}% vs {base_year}",
            ),
            metric_card(
                "4대보험 부담",
                won(latest["4대보험합계"]),
                "국민연금·건강·고용",
            ),
            metric_card(
                "결정세액",
                won(latest["결정세액"]),
                "연말정산 후 산출",
            ),
            columns={"initial": "1", "xs": "2", "md": "4"},
            spacing={"initial": "3", "md": "4"},
            width="100%",
        ),
        # ── 수입 추이 ──
        section_label("수입 추이"),
        _chart_box(_fig_salary_trend()),
        # ── 카드·현금 사용 ──
        section_label("카드 · 현금 사용"),
        _chart_box(_fig_spending_stack()),
        # ── 보험·세금 상세 ──
        section_label("보험 · 세금 상세"),
        rx.grid(
            _chart_box(_fig_insurance_premium()),
            _chart_box(_fig_medical()),
            columns={"initial": "1", "md": "2"},
            spacing={"initial": "3", "md": "4"},
            width="100%",
        ),
        rx.box(height="1rem"),
        _chart_box(_fig_4ins_stack()),
        rx.box(height="1rem"),
        _chart_box(_fig_tax_group()),
        # ── 누적 통계 ──
        section_label(f"{years_span}년 누적"),
        rx.grid(
            metric_card("총수입 누적", won(cum_income), f"{base_year}–{latest_year}", accent=True),
            metric_card("카드사용 누적", won(cum_spending), "신용+직불+현금영수증"),
            metric_card("국민연금 본인 누적", won(cum_nps), "본인 부담분"),
            metric_card("건강보험 누적", won(cum_health), "본인 부담분"),
            metric_card("보장성보험료 누적", won(cum_insur), "세액공제 한도 100만"),
            metric_card("의료비 누적", won(cum_medical), "총소득 3% 초과분 공제"),
            metric_card("환급액 누적", won(cum_refund), "원천징수 환급"),
            metric_card("청년감면 누적", won(cum_youth), "중소기업 청년 소득세 감면"),
            columns={"initial": "1", "xs": "2", "md": "4"},
            spacing={"initial": "3", "md": "4"},
            width="100%",
        ),
        width="100%",
        spacing="0",
        align="stretch",
    )
