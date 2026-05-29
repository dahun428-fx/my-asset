"""Apple-inspired design tokens (DESIGN.md 기반)."""

# ─── Colors ───
COLOR_PRIMARY = "#0066cc"
COLOR_PRIMARY_FOCUS = "#0071e3"
COLOR_PRIMARY_ON_DARK = "#2997ff"
COLOR_INK = "#1d1d1f"
COLOR_INK_MUTED_80 = "#333333"
COLOR_INK_MUTED_48 = "#7a7a7a"
COLOR_HAIRLINE = "#e0e0e0"
COLOR_DIVIDER_SOFT = "#f0f0f0"
COLOR_CANVAS = "#ffffff"
COLOR_PARCHMENT = "#f5f5f7"
COLOR_PEARL = "#fafafc"
COLOR_TILE_DARK = "#272729"

# 손익 색 (AD-2: delta 텍스트 한정)
GAIN_GREEN = "#2e8b57"
LOSS_RED = "#c0392b"

# Plotly palette
APPLE_PALETTE = ["#0066cc", "#1d1d1f", "#7a7a7a", "#2997ff", "#86868b", "#0071e3"]

# 자산 카테고리별 색 (spec 03 § 3 차트 시각 언어)
ASSET_CATEGORY_COLORS = {
    "savings": COLOR_PRIMARY,        # 예적금 — Action Blue
    "real_estate": COLOR_INK,        # 부동산 — Ink
    "investments": COLOR_INK_MUTED_48,  # 투자 — Muted 48
    "pension": COLOR_PRIMARY_ON_DARK,    # 연금 — Sky Link Blue
    "loans": "#a06060",              # 부채 — Muted red-brown (gauge용)
}

# 안전 영역 색 (gauge용 — muted 톤)
SAFE_GREEN = "#5a9b73"   # 안전 (부채비율 <50%)
WARN_AMBER = "#c7a464"   # 주의 (50-70%)
DANGER_RED = "#c0392b"   # 위험 (>70%)

# Common font-feature-settings for tabular numbers
TABULAR_NUMS_STYLE = {
    "font_feature_settings": '"tnum" 1, "kern" 1',
    "font_variant_numeric": "tabular-nums",
}


# ─── Responsive Breakpoints (Radix) ───
# initial: 0+
# xs: 520px+
# sm: 768px+
# md: 1024px+
# lg: 1280px+
# xl: 1640px+


# ─── Helpers ───
def won(n: int | float) -> str:
    return f"₩{int(n):,}"


def relative_time_str(seconds: int) -> str:
    if seconds < 5:
        return "방금"
    if seconds < 60:
        return f"{seconds}초 전"
    if seconds < 3600:
        return f"{seconds // 60}분 전"
    if seconds < 86400:
        return f"{seconds // 3600}시간 전"
    return f"{seconds // 86400}일 전"
