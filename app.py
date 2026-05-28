"""자산관리 + 현금흐름 시뮬레이션 대시보드"""

import json
from datetime import date, datetime
from pathlib import Path

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

DATA_FILE = Path(__file__).parent / "data.json"
HISTORY_FILE = Path(__file__).parent / "history.json"

DEFAULT_DATA = {
    "savings": [],
    "real_estate": [],
    "investments": [],
    "loans": [],
    "pension": [],
    "cashflow": {
        "income": {"급여": 0, "부업/사업소득": 0, "이자수입": 0, "배당수입": 0, "월세수입": 0, "기타수입": 0},
        "expense": {"주거비": 0, "식비": 0, "교통비": 0, "통신비": 0, "보험료": 0, "부모님 용돈": 0, "교육/자기계발": 0, "대출상환": 0, "투자": 0, "저축": 0, "기타지출": 0},
    },
    "simulation": {
        "savings_return": 3.5,
        "investment_return": 7.0,
        "real_estate_appreciation": 3.0,
        "inflation": 2.5,
        "years": 20,
    },
    "goals": [],
}


def load_data():
    if DATA_FILE.exists():
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
        # 누락된 키 보완
        for k, v in DEFAULT_DATA.items():
            data.setdefault(k, v)
        return data
    return json.loads(json.dumps(DEFAULT_DATA))


def save_data(data):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2, default=str)


def load_history():
    if HISTORY_FILE.exists():
        with open(HISTORY_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return {}


def won(n):
    return f"₩{int(n):,}"


# ────────────────────────────────────────────
# 앱 설정
# ────────────────────────────────────────────
st.set_page_config(page_title="My Asset", page_icon="◐", layout="wide", initial_sidebar_state="expanded")

# ── Apple-inspired design tokens ──
COLOR_PRIMARY = "#0066cc"
COLOR_PRIMARY_FOCUS = "#0071e3"
COLOR_INK = "#1d1d1f"
COLOR_INK_MUTED_80 = "#333333"
COLOR_INK_MUTED_48 = "#7a7a7a"
COLOR_HAIRLINE = "#e0e0e0"
COLOR_DIVIDER_SOFT = "#f0f0f0"
COLOR_CANVAS = "#ffffff"
COLOR_PARCHMENT = "#f5f5f7"
COLOR_PEARL = "#fafafc"
COLOR_TILE_DARK = "#272729"

# Plotly palette (Apple muted)
APPLE_PALETTE = ["#0066cc", "#1d1d1f", "#7a7a7a", "#2997ff", "#86868b", "#0071e3"]
APPLE_PALETTE_ACCENT = ["#7FB3D5", "#52BE80", "#F5B041", "#C0392B"]

st.markdown(
    f"""
    <style>
    /* ── Apple-inspired Streamlit theme ── */

    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');

    html, body, [class*="css"], .stApp, [data-testid="stAppViewContainer"] {{
        font-family: -apple-system, BlinkMacSystemFont, "SF Pro Text", "Inter", system-ui, sans-serif !important;
        color: {COLOR_INK};
        -webkit-font-smoothing: antialiased;
    }}

    .stApp {{
        background-color: {COLOR_CANVAS};
    }}

    /* Main content padding (Apple section rhythm) */
    .block-container {{
        padding-top: 4rem !important;
        padding-bottom: 5rem !important;
        max-width: 1240px !important;
    }}

    /* ── Sidebar: parchment surface ── */
    section[data-testid="stSidebar"] {{
        background-color: {COLOR_PARCHMENT} !important;
        border-right: 1px solid {COLOR_HAIRLINE};
    }}
    section[data-testid="stSidebar"] > div:first-child {{
        padding-top: 2rem;
    }}
    section[data-testid="stSidebar"] h1 {{
        font-size: 21px !important;
        font-weight: 600 !important;
        letter-spacing: -0.231px !important;
        margin-bottom: 1.5rem !important;
        color: {COLOR_INK} !important;
    }}
    section[data-testid="stSidebar"] .stRadio label {{
        font-size: 15px !important;
        padding: 6px 0;
        color: {COLOR_INK} !important;
    }}
    section[data-testid="stSidebar"] [role="radiogroup"] label {{
        padding: 4px 0;
    }}

    /* ── Headlines: Apple tight tracking ── */
    h1 {{
        font-family: -apple-system, BlinkMacSystemFont, "SF Pro Display", "Inter", sans-serif !important;
        font-size: 48px !important;
        font-weight: 600 !important;
        letter-spacing: -0.5px !important;
        line-height: 1.07 !important;
        color: {COLOR_INK} !important;
        margin-bottom: 1.5rem !important;
    }}
    h2 {{
        font-family: -apple-system, BlinkMacSystemFont, "SF Pro Display", "Inter", sans-serif !important;
        font-size: 32px !important;
        font-weight: 600 !important;
        letter-spacing: -0.374px !important;
        line-height: 1.1 !important;
        color: {COLOR_INK} !important;
        margin-top: 2.5rem !important;
        margin-bottom: 1.25rem !important;
    }}
    h3 {{
        font-size: 21px !important;
        font-weight: 600 !important;
        letter-spacing: -0.231px !important;
        color: {COLOR_INK} !important;
        margin-top: 1.75rem !important;
    }}
    p, .stMarkdown, label, span {{
        font-size: 16px;
        line-height: 1.47;
        letter-spacing: -0.224px;
    }}

    /* ── Primary buttons: Action Blue pill ── */
    .stButton > button, .stDownloadButton > button {{
        background-color: {COLOR_PRIMARY} !important;
        color: {COLOR_CANVAS} !important;
        border: none !important;
        border-radius: 9999px !important;
        padding: 10px 22px !important;
        font-size: 15px !important;
        font-weight: 400 !important;
        letter-spacing: -0.224px !important;
        transition: transform 0.12s ease, background-color 0.12s ease !important;
        box-shadow: none !important;
    }}
    .stButton > button:hover, .stDownloadButton > button:hover {{
        background-color: {COLOR_PRIMARY_FOCUS} !important;
        color: {COLOR_CANVAS} !important;
    }}
    .stButton > button:active, .stDownloadButton > button:active {{
        transform: scale(0.96) !important;
    }}
    .stButton > button:focus {{
        outline: 2px solid {COLOR_PRIMARY_FOCUS} !important;
        outline-offset: 2px !important;
    }}

    /* Sidebar save button → secondary pill (ghost) */
    section[data-testid="stSidebar"] .stButton > button {{
        background-color: transparent !important;
        color: {COLOR_PRIMARY} !important;
        border: 1px solid {COLOR_HAIRLINE} !important;
        font-size: 14px !important;
    }}
    section[data-testid="stSidebar"] .stButton > button:hover {{
        background-color: {COLOR_PEARL} !important;
        border-color: {COLOR_PRIMARY} !important;
    }}

    /* ── Metric cards: utility tiles ── */
    div[data-testid="stMetric"] {{
        background-color: {COLOR_PEARL};
        border: 1px solid {COLOR_HAIRLINE};
        border-radius: 18px;
        padding: 24px 20px !important;
    }}
    div[data-testid="stMetricLabel"], div[data-testid="stMetricLabel"] p {{
        font-size: 13px !important;
        color: {COLOR_INK_MUTED_48} !important;
        font-weight: 600 !important;
        letter-spacing: -0.08px !important;
        text-transform: uppercase;
    }}
    div[data-testid="stMetricValue"] {{
        font-family: -apple-system, BlinkMacSystemFont, "SF Pro Display", "Inter", sans-serif !important;
        font-size: 32px !important;
        font-weight: 600 !important;
        color: {COLOR_INK} !important;
        letter-spacing: -0.5px !important;
        line-height: 1.1 !important;
    }}
    div[data-testid="stMetricDelta"] {{
        font-size: 13px !important;
        font-weight: 400 !important;
    }}

    /* ── Inputs: pill radius, hairline border ── */
    input[type="text"], input[type="number"], textarea, .stSelectbox > div > div, .stDateInput input {{
        border-radius: 11px !important;
        border: 1px solid {COLOR_HAIRLINE} !important;
        font-size: 15px !important;
        background-color: {COLOR_CANVAS} !important;
    }}
    input:focus, textarea:focus {{
        border-color: {COLOR_PRIMARY} !important;
        outline: none !important;
        box-shadow: 0 0 0 3px rgba(0, 102, 204, 0.12) !important;
    }}

    /* ── Container with border (Apple utility card) ── */
    div[data-testid="stVerticalBlockBorderWrapper"] {{
        border: 1px solid {COLOR_HAIRLINE} !important;
        border-radius: 18px !important;
        padding: 20px !important;
        background-color: {COLOR_CANVAS};
    }}

    /* ── Data editor / tables ── */
    div[data-testid="stDataFrame"], div[data-testid="stDataEditor"] {{
        border-radius: 18px !important;
        overflow: hidden;
        border: 1px solid {COLOR_HAIRLINE} !important;
    }}

    /* ── Alerts (st.info / success) ── */
    div[data-testid="stAlert"] {{
        border-radius: 11px !important;
        border: 1px solid {COLOR_HAIRLINE} !important;
        background-color: {COLOR_PEARL} !important;
        padding: 14px 18px !important;
    }}

    /* ── Expander ── */
    div[data-testid="stExpander"] {{
        border: 1px solid {COLOR_HAIRLINE} !important;
        border-radius: 18px !important;
        background-color: {COLOR_PEARL};
    }}
    div[data-testid="stExpander"] summary {{
        font-size: 15px !important;
        font-weight: 600 !important;
        letter-spacing: -0.224px !important;
    }}

    /* ── Progress bar ── */
    div[data-testid="stProgress"] > div > div > div {{
        background-color: {COLOR_PRIMARY} !important;
    }}
    div[data-testid="stProgress"] > div > div {{
        background-color: {COLOR_DIVIDER_SOFT} !important;
        border-radius: 9999px !important;
        height: 6px !important;
    }}

    /* ── Dividers ── */
    hr {{
        border-color: {COLOR_DIVIDER_SOFT} !important;
        margin: 2rem 0 !important;
    }}

    /* ── Captions / muted text ── */
    .stCaption, [data-testid="stCaptionContainer"] {{
        color: {COLOR_INK_MUTED_48} !important;
        font-size: 13px !important;
        letter-spacing: -0.08px !important;
    }}

    /* Hide Streamlit default chrome */
    #MainMenu, footer, header[data-testid="stHeader"] {{
        visibility: hidden;
        height: 0;
    }}

    /* Tighten number input arrows */
    div[data-testid="stNumberInput"] button {{
        background-color: transparent !important;
        color: {COLOR_INK_MUTED_48} !important;
        border-radius: 0 !important;
        padding: 0 8px !important;
    }}
    div[data-testid="stNumberInput"] button:hover {{
        background-color: {COLOR_DIVIDER_SOFT} !important;
    }}
    </style>
    """,
    unsafe_allow_html=True,
)


def apple_plotly_layout(fig, title=None):
    """Apply Apple-inspired layout to a Plotly figure."""
    fig.update_layout(
        title=dict(text=title or "", font=dict(family="SF Pro Display, Inter, sans-serif", size=21, color=COLOR_INK), x=0)
        if title
        else dict(),
        font=dict(family="SF Pro Text, Inter, sans-serif", size=13, color=COLOR_INK),
        plot_bgcolor=COLOR_CANVAS,
        paper_bgcolor=COLOR_CANVAS,
        margin=dict(l=20, r=20, t=40 if title else 20, b=40),
        xaxis=dict(showgrid=False, linecolor=COLOR_HAIRLINE, tickcolor=COLOR_HAIRLINE, color=COLOR_INK_MUTED_48),
        yaxis=dict(
            gridcolor=COLOR_DIVIDER_SOFT,
            linecolor=COLOR_HAIRLINE,
            tickcolor=COLOR_HAIRLINE,
            color=COLOR_INK_MUTED_48,
            zerolinecolor=COLOR_HAIRLINE,
        ),
        legend=dict(font=dict(size=12, color=COLOR_INK_MUTED_80)),
        colorway=APPLE_PALETTE,
    )
    return fig


if "data" not in st.session_state:
    st.session_state.data = load_data()

data = st.session_state.data

with st.sidebar:
    st.markdown(f"<h1 style='margin-top:0;'>◐ My Asset</h1>", unsafe_allow_html=True)
    st.markdown(
        f"<p style='color:{COLOR_INK_MUTED_48}; font-size:13px; margin-top:-1rem; margin-bottom:1.5rem;'>Personal wealth, beautifully tracked.</p>",
        unsafe_allow_html=True,
    )
    page = st.radio(
        "메뉴",
        ["자산현황", "예적금", "부동산", "투자자산", "연금자산", "대출/부채", "월별현금흐름", "자산시뮬레이션", "목표관리", "연도별 이력"],
        label_visibility="collapsed",
    )
    st.markdown("<div style='height:1.5rem;'></div>", unsafe_allow_html=True)
    if st.button("저장", use_container_width=True):
        save_data(data)
        st.success("저장 완료")


# ────────────────────────────────────────────
# 자산현황 (대시보드)
# ────────────────────────────────────────────
def total_savings():
    return sum(s.get("amount", 0) for s in data["savings"])


def total_real_estate_equity():
    return sum(r.get("market_value", 0) - r.get("loan_balance", 0) for r in data["real_estate"])


def total_investments():
    return sum(i.get("quantity", 0) * i.get("current_price", 0) for i in data["investments"])


def total_loans():
    return sum(l.get("balance", 0) for l in data["loans"])


def total_pension():
    return sum(p.get("balance", 0) for p in data["pension"])


# ────────────────────────────────────────────
# 공통: hero + 테이블 편집
# ────────────────────────────────────────────
def hero(eyebrow, title, lead=None):
    st.markdown(
        f"<p style='color:{COLOR_INK_MUTED_48}; font-size:14px; font-weight:600; "
        f"letter-spacing:-0.08px; text-transform:uppercase; margin-bottom:0.25rem;'>{eyebrow}</p>",
        unsafe_allow_html=True,
    )
    st.markdown(
        f"<h1 style='margin-bottom:{'0.5rem' if lead else '1.5rem'};'>{title}</h1>",
        unsafe_allow_html=True,
    )
    if lead:
        st.markdown(
            f"<p style='color:{COLOR_INK_MUTED_80}; font-size:21px; font-weight:400; "
            f"letter-spacing:-0.231px; line-height:1.19; margin-top:-0.5rem; margin-bottom:2rem;'>{lead}</p>",
            unsafe_allow_html=True,
        )


def editable_table(category, columns_config, default_row, eyebrow, title, lead, key_prefix):
    if title:
        hero(eyebrow, title, lead)

    items = data[category]

    if items:
        df = pd.DataFrame(items)
        for col in default_row.keys():
            if col not in df.columns:
                df[col] = default_row[col]
        df = df[list(default_row.keys())]

        edited = st.data_editor(
            df,
            num_rows="dynamic",
            use_container_width=True,
            column_config=columns_config,
            key=f"{key_prefix}_editor",
        )
        data[category] = edited.to_dict("records")
    else:
        st.info("아직 등록된 항목이 없습니다. 아래 '항목 추가' 버튼으로 시작하세요.")

    if st.button("➕ 항목 추가", key=f"{key_prefix}_add"):
        data[category].append(dict(default_row))
        save_data(data)
        st.rerun()


# ────────────────────────────────────────────
# 자산현황 (대시보드)
# ────────────────────────────────────────────
if page == "자산현황":
    hero("Overview", "종합 자산현황", "자산, 부채, 순자산을 한눈에.")

    savings = total_savings()
    re_equity = total_real_estate_equity()
    invest = total_investments()
    pension = total_pension()
    loans = total_loans()
    real_estate_value = sum(r.get("market_value", 0) for r in data["real_estate"])
    total_assets_gross = savings + real_estate_value + invest + pension
    net_worth = total_assets_gross - loans

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("총 자산", won(total_assets_gross))
    col2.metric("총 부채", won(loans))
    col3.metric("순자산", won(net_worth))
    col4.metric(
        "부채 비율",
        f"{(loans / total_assets_gross * 100) if total_assets_gross else 0:.1f}%",
    )

    st.markdown("<div style='height:3rem;'></div>", unsafe_allow_html=True)

    col_left, col_right = st.columns([1, 1], gap="large")

    with col_left:
        st.subheader("자산 배분")
        breakdown = {
            "예적금/현금": savings,
            "부동산(순자산)": re_equity,
            "주식/펀드/ETF": invest,
            "연금자산": pension,
        }
        breakdown = {k: v for k, v in breakdown.items() if v > 0}
        if breakdown:
            fig = px.pie(
                values=list(breakdown.values()),
                names=list(breakdown.keys()),
                hole=0.6,
                color_discrete_sequence=APPLE_PALETTE,
            )
            fig.update_traces(
                textposition="outside",
                textinfo="label+percent",
                marker=dict(line=dict(color=COLOR_CANVAS, width=2)),
                textfont=dict(family="SF Pro Text, Inter, sans-serif", size=13, color=COLOR_INK),
            )
            apple_plotly_layout(fig)
            fig.update_layout(showlegend=False, height=340)
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("자산 데이터를 먼저 입력해주세요.")

    with col_right:
        st.subheader("자산 · 부채 · 순자산")
        fig = go.Figure(
            data=[
                go.Bar(
                    x=["총 자산", "총 부채", "순자산"],
                    y=[total_assets_gross, loans, net_worth],
                    marker_color=[COLOR_PRIMARY, COLOR_INK_MUTED_48, COLOR_INK],
                    text=[won(total_assets_gross), won(loans), won(net_worth)],
                    textposition="outside",
                    textfont=dict(family="SF Pro Text, Inter, sans-serif", size=13, color=COLOR_INK),
                )
            ]
        )
        apple_plotly_layout(fig)
        fig.update_layout(showlegend=False, yaxis_tickformat=",.0f", height=340, bargap=0.4)
        st.plotly_chart(fig, use_container_width=True)


# ────────────────────────────────────────────
# 예적금
# ────────────────────────────────────────────
elif page == "예적금":
    default = {
        "type": "정기예금",
        "institution": "",
        "product": "",
        "amount": 0,
        "interest_rate": 0.0,
        "maturity_date": str(date.today()),
        "note": "",
    }
    config = {
        "type": st.column_config.SelectboxColumn("구분", options=["보통예금", "정기예금", "적금", "CMA", "외화예금"]),
        "institution": st.column_config.TextColumn("금융기관"),
        "product": st.column_config.TextColumn("상품명"),
        "amount": st.column_config.NumberColumn("예치금액(₩)", format="%d", step=10000),
        "interest_rate": st.column_config.NumberColumn("이자율(%)", format="%.2f", step=0.1),
        "maturity_date": st.column_config.TextColumn("만기일"),
        "note": st.column_config.TextColumn("메모"),
    }
    editable_table("savings", config, default, "Savings", "예적금 · 현금", "안전한 저축의 현황을 한눈에.", "savings")

    if data["savings"]:
        total = sum(s.get("amount", 0) for s in data["savings"])
        monthly_interest = sum(
            s.get("amount", 0) * s.get("interest_rate", 0) / 100 / 12 for s in data["savings"]
        )
        c1, c2 = st.columns(2)
        c1.metric("총 예치금액", won(total))
        c2.metric("월 이자수입(추정)", won(monthly_interest))


# ────────────────────────────────────────────
# 부동산
# ────────────────────────────────────────────
elif page == "부동산":
    default = {
        "type": "아파트",
        "location": "",
        "acquired_date": str(date.today()),
        "purchase_price": 0,
        "market_value": 0,
        "deposit_received": 0,
        "monthly_rent": 0,
        "loan_balance": 0,
        "note": "",
    }
    config = {
        "type": st.column_config.SelectboxColumn("구분", options=["아파트", "오피스텔", "단독주택", "상가", "토지", "기타"]),
        "location": st.column_config.TextColumn("소재지"),
        "acquired_date": st.column_config.TextColumn("취득일"),
        "purchase_price": st.column_config.NumberColumn("취득가(₩)", format="%d", step=1000000),
        "market_value": st.column_config.NumberColumn("현재시가(₩)", format="%d", step=1000000),
        "deposit_received": st.column_config.NumberColumn("받은보증금(₩)", format="%d", step=1000000),
        "monthly_rent": st.column_config.NumberColumn("월세수입(₩)", format="%d", step=10000),
        "loan_balance": st.column_config.NumberColumn("관련대출잔액(₩)", format="%d", step=1000000),
        "note": st.column_config.TextColumn("메모"),
    }
    editable_table("real_estate", config, default, "Real estate", "부동산", "보유 부동산의 시가와 순자산.", "real_estate")

    if data["real_estate"]:
        total_value = sum(r.get("market_value", 0) for r in data["real_estate"])
        total_equity = sum(r.get("market_value", 0) - r.get("loan_balance", 0) for r in data["real_estate"])
        total_rent = sum(r.get("monthly_rent", 0) for r in data["real_estate"])
        c1, c2, c3 = st.columns(3)
        c1.metric("총 부동산 시가", won(total_value))
        c2.metric("순자산가치", won(total_equity))
        c3.metric("월 임대수입", won(total_rent))


# ────────────────────────────────────────────
# 투자자산
# ────────────────────────────────────────────
elif page == "투자자산":
    default = {
        "type": "주식",
        "name": "",
        "purchase_date": str(date.today()),
        "purchase_price": 0,
        "quantity": 0,
        "current_price": 0,
        "annual_dividend": 0,
        "note": "",
    }
    config = {
        "type": st.column_config.SelectboxColumn("구분", options=["주식", "ETF", "펀드", "채권", "암호화폐", "기타"]),
        "name": st.column_config.TextColumn("종목명"),
        "purchase_date": st.column_config.TextColumn("매수일"),
        "purchase_price": st.column_config.NumberColumn("매수단가(₩)", format="%d", step=100),
        "quantity": st.column_config.NumberColumn("수량", format="%d", step=1),
        "current_price": st.column_config.NumberColumn("현재가(₩)", format="%d", step=100),
        "annual_dividend": st.column_config.NumberColumn("연간배당(₩)", format="%d", step=1000),
        "note": st.column_config.TextColumn("메모"),
    }
    editable_table("investments", config, default, "Investments", "투자자산", "주식 · ETF · 펀드의 평가손익.", "investments")

    if data["investments"]:
        cost = sum(i.get("purchase_price", 0) * i.get("quantity", 0) for i in data["investments"])
        value = sum(i.get("current_price", 0) * i.get("quantity", 0) for i in data["investments"])
        dividend = sum(i.get("annual_dividend", 0) for i in data["investments"])
        profit = value - cost
        return_rate = (profit / cost * 100) if cost > 0 else 0
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("총 매수금액", won(cost))
        c2.metric("현재 평가금액", won(value))
        c3.metric("평가손익", won(profit), f"{return_rate:.2f}%")
        c4.metric("연간 배당수익", won(dividend))


# ────────────────────────────────────────────
# 대출/부채
# ────────────────────────────────────────────
elif page == "연금자산":
    default = {
        "type": "개인형 IRP",
        "institution": "",
        "product": "",
        "balance": 0,
        "monthly_contribution": 0,
        "expected_payout_age": 65,
        "note": "",
    }
    config = {
        "type": st.column_config.SelectboxColumn(
            "구분",
            options=["회사 퇴직연금(DC)", "회사 퇴직연금(DB)", "개인형 IRP", "연금저축펀드", "연금저축보험", "국민연금(예상수령)", "기타"],
        ),
        "institution": st.column_config.TextColumn("금융기관/운용사"),
        "product": st.column_config.TextColumn("상품/운용현황"),
        "balance": st.column_config.NumberColumn("현재 평가금액(₩)", format="%d", step=100000),
        "monthly_contribution": st.column_config.NumberColumn("월 납입액(₩)", format="%d", step=10000),
        "expected_payout_age": st.column_config.NumberColumn("수령 예정 나이", format="%d", step=1),
        "note": st.column_config.TextColumn("메모"),
    }
    editable_table("pension", config, default, "Pension", "연금자산", "은퇴 후 현금흐름의 기둥.", "pension")

    if data["pension"]:
        total = sum(p.get("balance", 0) for p in data["pension"])
        monthly = sum(p.get("monthly_contribution", 0) for p in data["pension"])
        c1, c2, c3 = st.columns(3)
        c1.metric("총 연금자산", won(total))
        c2.metric("월 총 납입액", won(monthly))
        c3.metric("연간 납입액", won(monthly * 12))

elif page == "대출/부채":
    default = {
        "type": "신용대출",
        "institution": "",
        "principal": 0,
        "balance": 0,
        "interest_rate": 0.0,
        "monthly_payment": 0,
        "repayment_type": "원리금균등",
        "maturity_date": str(date.today()),
        "note": "",
    }
    config = {
        "type": st.column_config.SelectboxColumn("구분", options=["주택담보대출", "신용대출", "전세대출", "마이너스통장", "카드론", "기타"]),
        "institution": st.column_config.TextColumn("금융기관"),
        "principal": st.column_config.NumberColumn("대출원금(₩)", format="%d", step=1000000),
        "balance": st.column_config.NumberColumn("잔액(₩)", format="%d", step=1000000),
        "interest_rate": st.column_config.NumberColumn("이자율(%)", format="%.2f", step=0.1),
        "monthly_payment": st.column_config.NumberColumn("월상환액(₩)", format="%d", step=10000),
        "repayment_type": st.column_config.SelectboxColumn("상환방식", options=["원리금균등", "원금균등", "만기일시", "거치식"]),
        "maturity_date": st.column_config.TextColumn("만기일"),
        "note": st.column_config.TextColumn("메모"),
    }
    editable_table("loans", config, default, "Liabilities", "대출 · 부채", "갚아야 할 빚, 명확하게 파악하기.", "loans")

    if data["loans"]:
        total_balance = sum(l.get("balance", 0) for l in data["loans"])
        total_monthly = sum(l.get("monthly_payment", 0) for l in data["loans"])
        avg_rate = (
            sum(l.get("balance", 0) * l.get("interest_rate", 0) for l in data["loans"]) / total_balance
            if total_balance
            else 0
        )
        c1, c2, c3 = st.columns(3)
        c1.metric("총 대출잔액", won(total_balance))
        c2.metric("월 총 상환액", won(total_monthly))
        c3.metric("가중평균 이자율", f"{avg_rate:.2f}%")


# ────────────────────────────────────────────
# 월별 현금흐름
# ────────────────────────────────────────────
elif page == "월별현금흐름":
    hero("Cash Flow", "월별 현금흐름", "들어오는 돈, 나가는 돈.")

    cf = data["cashflow"]

    col1, col2 = st.columns(2, gap="large")

    with col1:
        st.subheader("수입")
        for k in list(cf["income"].keys()):
            cf["income"][k] = st.number_input(k, value=int(cf["income"][k]), step=10000, key=f"in_{k}")
        total_income = sum(cf["income"].values())
        st.metric("월 총 수입", won(total_income))

    with col2:
        st.subheader("지출")
        for k in list(cf["expense"].keys()):
            cf["expense"][k] = st.number_input(k, value=int(cf["expense"][k]), step=10000, key=f"ex_{k}")
        total_expense = sum(cf["expense"].values())
        st.metric("월 총 지출", won(total_expense))

    st.markdown("<div style='height:2rem;'></div>", unsafe_allow_html=True)

    surplus = total_income - total_expense
    c1, c2, c3 = st.columns(3)
    c1.metric("월별 잉여금", won(surplus), delta_color="normal" if surplus >= 0 else "inverse")
    c2.metric("연간 잉여금", won(surplus * 12))
    c3.metric("저축률", f"{(surplus / total_income * 100) if total_income else 0:.1f}%")

    st.markdown("<div style='height:2rem;'></div>", unsafe_allow_html=True)

    # 12개월 누적 차트
    months = [f"{m}월" for m in range(1, 13)]
    cumulative = [surplus * m for m in range(1, 13)]
    fig = go.Figure(
        data=[
            go.Bar(
                x=months,
                y=cumulative,
                marker_color=COLOR_PRIMARY if surplus >= 0 else COLOR_INK,
                marker_line_width=0,
            )
        ]
    )
    apple_plotly_layout(fig, title="12개월 누적 잉여금")
    fig.update_layout(yaxis_tickformat=",.0f", height=340, bargap=0.35)
    st.plotly_chart(fig, use_container_width=True)

    expense_breakdown = {k: v for k, v in cf["expense"].items() if v > 0}
    if expense_breakdown:
        st.subheader("지출 구성")
        fig = px.pie(
            values=list(expense_breakdown.values()),
            names=list(expense_breakdown.keys()),
            hole=0.6,
            color_discrete_sequence=APPLE_PALETTE,
        )
        fig.update_traces(
            textposition="outside",
            textinfo="label+percent",
            marker=dict(line=dict(color=COLOR_CANVAS, width=2)),
            textfont=dict(family="SF Pro Text, Inter, sans-serif", size=13, color=COLOR_INK),
        )
        apple_plotly_layout(fig)
        fig.update_layout(showlegend=False, height=380)
        st.plotly_chart(fig, use_container_width=True)


# ────────────────────────────────────────────
# 자산 시뮬레이션
# ────────────────────────────────────────────
elif page == "자산시뮬레이션":
    hero("Projection", "자산 성장 시뮬레이션", "지금부터 20년, 어디까지 갈 수 있을까.")

    sim = data["simulation"]

    with st.expander("⚙️ 시뮬레이션 가정값", expanded=True):
        c1, c2, c3, c4, c5 = st.columns(5)
        sim["savings_return"] = c1.number_input("예적금 수익률(%)", value=float(sim["savings_return"]), step=0.1)
        sim["investment_return"] = c2.number_input("투자자산 수익률(%)", value=float(sim["investment_return"]), step=0.1)
        sim["real_estate_appreciation"] = c3.number_input(
            "부동산 상승률(%)", value=float(sim["real_estate_appreciation"]), step=0.1
        )
        sim["inflation"] = c4.number_input("물가상승률(%)", value=float(sim["inflation"]), step=0.1)
        sim["years"] = c5.number_input("시뮬레이션 기간(년)", value=int(sim["years"]), step=1, min_value=1, max_value=50)

    # 현재값
    savings_now = total_savings()
    re_now = sum(r.get("market_value", 0) for r in data["real_estate"])
    invest_now = total_investments() + total_pension()  # 연금은 투자성격으로 합산
    loans_now = total_loans()

    cf = data["cashflow"]
    monthly_income = sum(cf["income"].values())
    monthly_expense = sum(cf["expense"].values())
    monthly_surplus = monthly_income - monthly_expense

    # 잉여금을 저축/투자 배분 (월별현금흐름의 저축/투자 항목 비율)
    cf_savings = cf["expense"].get("저축", 0)
    cf_invest = cf["expense"].get("투자", 0)
    cf_loan = cf["expense"].get("대출상환", 0)

    st.info(
        f"현재 월 잉여금 **{won(monthly_surplus)}** | 월 저축 **{won(cf_savings)}** | 월 투자 **{won(cf_invest)}** | 월 대출상환 **{won(cf_loan)}**"
    )

    # 연도별 시뮬레이션
    rows = []
    s = savings_now
    i_assets = invest_now
    r = re_now
    l = loans_now
    sr = sim["savings_return"] / 100
    ir = sim["investment_return"] / 100
    rr = sim["real_estate_appreciation"] / 100
    inf = sim["inflation"] / 100

    annual_savings_contribution = (cf_savings + max(0, monthly_surplus)) * 12
    annual_invest_contribution = cf_invest * 12
    annual_loan_paydown = cf_loan * 12 * 0.7  # 대출 상환액 중 70%가 원금 가정

    current_year = datetime.now().year
    rows.append(
        {
            "연도": current_year,
            "예적금": s,
            "투자자산": i_assets,
            "부동산": r,
            "총자산": s + i_assets + r,
            "대출잔액": l,
            "순자산": s + i_assets + r - l,
            "실질순자산(현재가치)": s + i_assets + r - l,
        }
    )

    for y in range(1, sim["years"] + 1):
        s = s * (1 + sr) + annual_savings_contribution
        i_assets = i_assets * (1 + ir) + annual_invest_contribution
        r = r * (1 + rr)
        l = max(0, l - annual_loan_paydown)
        total = s + i_assets + r
        net = total - l
        real_net = net / ((1 + inf) ** y)
        rows.append(
            {
                "연도": current_year + y,
                "예적금": s,
                "투자자산": i_assets,
                "부동산": r,
                "총자산": total,
                "대출잔액": l,
                "순자산": net,
                "실질순자산(현재가치)": real_net,
            }
        )

    df_sim = pd.DataFrame(rows)

    # 차트 (Apple muted stack)
    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            x=df_sim["연도"], y=df_sim["예적금"], name="예적금", stackgroup="one",
            line=dict(width=0), fillcolor="rgba(0, 102, 204, 0.22)",
        )
    )
    fig.add_trace(
        go.Scatter(
            x=df_sim["연도"], y=df_sim["투자자산"], name="투자자산", stackgroup="one",
            line=dict(width=0), fillcolor="rgba(41, 151, 255, 0.32)",
        )
    )
    fig.add_trace(
        go.Scatter(
            x=df_sim["연도"], y=df_sim["부동산"], name="부동산", stackgroup="one",
            line=dict(width=0), fillcolor="rgba(122, 122, 122, 0.28)",
        )
    )
    fig.add_trace(
        go.Scatter(
            x=df_sim["연도"], y=df_sim["순자산"], name="순자산",
            line=dict(color=COLOR_INK, width=2.5),
        )
    )
    fig.add_trace(
        go.Scatter(
            x=df_sim["연도"], y=df_sim["실질순자산(현재가치)"], name="실질순자산",
            line=dict(color=COLOR_INK_MUTED_48, width=2, dash="dot"),
        )
    )
    apple_plotly_layout(fig, title="연도별 자산 추이")
    fig.update_layout(yaxis_tickformat=",.0f", height=440, hovermode="x unified")
    st.plotly_chart(fig, use_container_width=True)

    st.dataframe(
        df_sim.style.format({c: "{:,.0f}" for c in df_sim.columns if c != "연도"}),
        use_container_width=True,
        hide_index=True,
    )

    # 핵심 마일스톤
    final = df_sim.iloc[-1]
    c1, c2, c3 = st.columns(3)
    c1.metric(f"{int(final['연도'])}년 총자산", won(final["총자산"]))
    c2.metric(f"{int(final['연도'])}년 순자산", won(final["순자산"]))
    c3.metric(
        f"{int(final['연도'])}년 실질순자산",
        won(final["실질순자산(현재가치)"]),
        f"인플레 {sim['inflation']}% 반영",
    )


# ────────────────────────────────────────────
# 목표관리
# ────────────────────────────────────────────
elif page == "목표관리":
    hero("Goals", "재무 목표 관리", "목표가 있을 때, 돈은 일을 한다.")

    default = {
        "name": "",
        "target_amount": 0,
        "current_amount": 0,
        "monthly_contribution": 0,
        "target_date": str(date.today()),
    }
    config = {
        "name": st.column_config.TextColumn("목표명"),
        "target_amount": st.column_config.NumberColumn("목표금액(₩)", format="%d", step=1000000),
        "current_amount": st.column_config.NumberColumn("현재금액(₩)", format="%d", step=100000),
        "monthly_contribution": st.column_config.NumberColumn("월저축액(₩)", format="%d", step=10000),
        "target_date": st.column_config.TextColumn("목표일(YYYY-MM-DD)"),
    }

    editable_table("goals", config, default, "", "", "", "goals")

    if data["goals"]:
        st.divider()
        st.subheader("목표별 진행 현황")
        for g in data["goals"]:
            if not g.get("name"):
                continue
            target = g.get("target_amount", 0) or 0
            current = g.get("current_amount", 0) or 0
            monthly = g.get("monthly_contribution", 0) or 0
            pct = (current / target * 100) if target > 0 else 0
            remaining = max(0, target - current)
            months_needed = (remaining / monthly) if monthly > 0 else None

            with st.container(border=True):
                cols = st.columns([2, 1, 1, 1])
                cols[0].markdown(f"**{g['name']}**")
                cols[1].metric("달성률", f"{pct:.1f}%")
                cols[2].metric("남은 금액", won(remaining))
                if months_needed is not None:
                    eta = pd.Timestamp.today() + pd.DateOffset(months=int(months_needed))
                    cols[3].metric("예상 달성", eta.strftime("%Y-%m"))
                else:
                    cols[3].metric("예상 달성", "—")
                st.progress(min(1.0, pct / 100))


# ────────────────────────────────────────────
# 연도별 이력 (연말정산 영수증 시계열)
# ────────────────────────────────────────────
elif page == "연도별 이력":
    hero("History", "연도별 이력", "5년의 흐름 속에 진짜 변화가 보인다.")

    history = load_history()

    if not history:
        st.info("history.json에 연도별 이력 데이터가 없습니다.")
    else:
        years = sorted(history.keys())

        # ── 시계열 DataFrame 만들기 ──
        rows = []
        for y in years:
            r = history[y]
            inc = r.get("income", {})
            ded = r.get("deductions", {})
            spd = r.get("spending", {})
            exp = r.get("expenses", {})
            tax = r.get("tax", {})
            total_salary = inc.get("total", 0)
            total_4ins = ded.get("national_pension", 0) + ded.get("health_insurance", 0) + ded.get("employment_insurance", 0)
            net_take_home = total_salary - total_4ins - tax.get("determined", 0)
            saving_rate = ((total_salary - spd.get("total", 0)) / total_salary * 100) if total_salary else 0
            rows.append({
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
                "실수령(추정)": net_take_home,
                "저축률(%)": round(saving_rate, 1),
            })

        df = pd.DataFrame(rows)

        # ── 최신 연도 핵심 지표 ──
        latest = df.iloc[-1]
        first = df.iloc[0]
        salary_growth = (latest["전체수입"] / first["전체수입"] - 1) * 100 if first["전체수입"] else 0
        spending_growth = (latest["카드사용합계"] / first["카드사용합계"] - 1) * 100 if first["카드사용합계"] else 0

        st.subheader(f"{int(latest['연도'])}년 핵심 지표")
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("총수입", won(latest["전체수입"]), f"{salary_growth:+.0f}% vs {int(first['연도'])}")
        c2.metric("카드사용", won(latest["카드사용합계"]), f"{spending_growth:+.0f}% vs {int(first['연도'])}")
        c3.metric("4대보험 부담", won(latest["4대보험합계"]))
        c4.metric("결정세액", won(latest["결정세액"]))

        st.markdown("<div style='height:2rem;'></div>", unsafe_allow_html=True)

        # ── 차트 1: 연봉 추이 ──
        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=df["연도"], y=df["총급여"], name="급여+상여",
            line=dict(color=COLOR_PRIMARY, width=3),
            mode="lines+markers", marker=dict(size=8),
        ))
        fig.add_trace(go.Scatter(
            x=df["연도"], y=df["비과세식대"], name="비과세 식대",
            line=dict(color=COLOR_INK_MUTED_48, width=2, dash="dot"),
            mode="lines+markers", marker=dict(size=6),
        ))
        apple_plotly_layout(fig, title="연봉 추이 (6년)")
        fig.update_layout(yaxis_tickformat=",.0f", height=320, hovermode="x unified")
        st.plotly_chart(fig, use_container_width=True)

        # ── 차트 2: 카드 사용 추이 (스택) ──
        fig = go.Figure()
        fig.add_trace(go.Bar(x=df["연도"], y=df["신용카드"], name="신용카드", marker_color=COLOR_PRIMARY))
        fig.add_trace(go.Bar(x=df["연도"], y=df["직불카드"], name="직불카드", marker_color="#2997ff"))
        fig.add_trace(go.Bar(x=df["연도"], y=df["현금영수증"], name="현금영수증", marker_color=COLOR_INK_MUTED_48))
        apple_plotly_layout(fig, title="카드 · 현금 사용 추이")
        fig.update_layout(barmode="stack", yaxis_tickformat=",.0f", height=320, hovermode="x unified", bargap=0.35)
        st.plotly_chart(fig, use_container_width=True)

        # ── 차트 3: 보험료/의료비 추이 ──
        col_a, col_b = st.columns(2, gap="large")
        with col_a:
            fig = go.Figure()
            fig.add_trace(go.Scatter(
                x=df["연도"], y=df["보장성보험료"], name="보장성 보험료",
                line=dict(color=COLOR_PRIMARY, width=2.5), mode="lines+markers",
                fill="tozeroy", fillcolor="rgba(0, 102, 204, 0.12)",
            ))
            apple_plotly_layout(fig, title="보장성 보험료 (연간)")
            fig.update_layout(yaxis_tickformat=",.0f", height=280)
            st.plotly_chart(fig, use_container_width=True)
        with col_b:
            fig = go.Figure()
            fig.add_trace(go.Scatter(
                x=df["연도"], y=df["의료비"], name="의료비",
                line=dict(color=COLOR_INK, width=2.5), mode="lines+markers",
                fill="tozeroy", fillcolor="rgba(29, 29, 31, 0.08)",
            ))
            apple_plotly_layout(fig, title="의료비 (연간)")
            fig.update_layout(yaxis_tickformat=",.0f", height=280)
            st.plotly_chart(fig, use_container_width=True)

        # ── 차트 4: 4대보험 적립 ──
        fig = go.Figure()
        fig.add_trace(go.Bar(x=df["연도"], y=df["국민연금"], name="국민연금", marker_color=COLOR_PRIMARY))
        fig.add_trace(go.Bar(x=df["연도"], y=df["건강보험"], name="건강보험", marker_color=COLOR_INK_MUTED_48))
        fig.add_trace(go.Bar(x=df["연도"], y=df["고용보험"], name="고용보험", marker_color="#2997ff"))
        apple_plotly_layout(fig, title="4대보험 본인 부담 추이")
        fig.update_layout(barmode="stack", yaxis_tickformat=",.0f", height=320, hovermode="x unified", bargap=0.35)
        st.plotly_chart(fig, use_container_width=True)

        # ── 차트 5: 환급액 & 결정세액 ──
        fig = go.Figure()
        fig.add_trace(go.Bar(x=df["연도"], y=df["환급액"], name="환급액", marker_color=COLOR_PRIMARY))
        fig.add_trace(go.Bar(x=df["연도"], y=df["결정세액"], name="결정세액", marker_color=COLOR_INK))
        apple_plotly_layout(fig, title="결정세액 · 환급액 (대웅 이직 후 결정세액 발생)")
        fig.update_layout(barmode="group", yaxis_tickformat=",.0f", height=300, bargap=0.25)
        st.plotly_chart(fig, use_container_width=True)

        # ── 누적 통계 ──
        st.subheader("6년 누적")
        cumulative = {
            "총수입 누적": df["전체수입"].sum(),
            "카드사용 누적": df["카드사용합계"].sum(),
            "국민연금 본인 누적": df["국민연금"].sum(),
            "건강보험 누적": df["건강보험"].sum(),
            "보장성보험료 누적": df["보장성보험료"].sum(),
            "의료비 누적": df["의료비"].sum(),
            "환급액 누적": df["환급액"].sum(),
            "청년감면 누적": df["청년감면"].sum(),
        }
        cols = st.columns(4)
        for idx, (label, value) in enumerate(cumulative.items()):
            cols[idx % 4].metric(label, won(value))

        # ── 상세 테이블 ──
        st.markdown("<div style='height:1.5rem;'></div>", unsafe_allow_html=True)
        st.subheader("연도별 상세")
        display_df = df.copy()
        format_cols = {c: "{:,.0f}" for c in display_df.columns if c not in ["연도", "저축률(%)"]}
        format_cols["저축률(%)"] = "{:.1f}"
        st.dataframe(
            display_df.style.format(format_cols),
            use_container_width=True,
            hide_index=True,
        )

        # ── 인사이트 ──
        st.markdown("<div style='height:1.5rem;'></div>", unsafe_allow_html=True)
        st.subheader("📌 자동 분석")
        insights = []
        # 연봉 성장률
        if salary_growth > 0:
            yrs = int(latest["연도"]) - int(first["연도"])
            cagr = ((latest["전체수입"] / first["전체수입"]) ** (1/yrs) - 1) * 100 if yrs > 0 and first["전체수입"] else 0
            insights.append(f"💼 **연봉 성장**: {yrs}년간 {salary_growth:+.0f}% (CAGR {cagr:.1f}%/년)")
        # 카드 사용 변화
        if spending_growth > 0:
            insights.append(f"💳 **카드 사용 증가**: {spending_growth:+.0f}% — 라이프스타일 인플레이션 모니터링 필요")
        # 청년감면 종료
        if df["청년감면"].iloc[-1] == 0 and df["청년감면"].iloc[-2] > 0:
            insights.append(f"⚠️ **중소기업 청년감면 종료**: 누적 {won(df['청년감면'].sum())} 절세 효과. 이제 대웅에서는 미적용")
        # 연금저축 미활용
        insights.append("💡 **연금저축 미활용**: 6년간 연금저축/IRP 세액공제 받은 적 없음. 결정세액 발생한 2025년부터 가입 시 즉시 효과")
        # 의료비 증가
        if df["의료비"].iloc[-1] > df["의료비"].iloc[-3]:
            insights.append("🏥 **의료비 증가 추세**: 실비보험 환급 청구 가능성 확인 필요")
        for ins in insights:
            st.markdown(f"- {ins}")


# 자동 저장 제거 — 사이드바 '저장' 버튼으로 명시적 저장
