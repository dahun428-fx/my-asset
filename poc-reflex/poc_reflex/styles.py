"""Editorial finance design tokens."""

# ─── Colors ───
COLOR_PRIMARY = "#0f766e"
COLOR_PRIMARY_FOCUS = "#0b8a81"
COLOR_PRIMARY_ON_DARK = "#58c7bb"
COLOR_INK = "#18161a"
COLOR_INK_MUTED_80 = "#5f5a62"
COLOR_INK_MUTED_48 = "#8b8289"
COLOR_HAIRLINE = "#ddd2c6"
COLOR_DIVIDER_SOFT = "#ebe1d7"
COLOR_CANVAS = "#f6efe7"
COLOR_PARCHMENT = "#f1e8dd"
COLOR_PEARL = "#fffaf4"
COLOR_TILE_DARK = "#242022"
COLOR_SURFACE_ALT = "#eadfd1"
COLOR_ACCENT_WARM = "#c58a3a"
APP_BG_GRADIENT = (
    "radial-gradient(circle at top left, rgba(197, 138, 58, 0.14), transparent 28%),"
    " radial-gradient(circle at top right, rgba(15, 118, 110, 0.16), transparent 24%),"
    " linear-gradient(180deg, #fbf6f0 0%, #f6efe7 42%, #f1e8dd 100%)"
)
PANEL_GRADIENT = "linear-gradient(180deg, rgba(255,255,255,0.92) 0%, rgba(255,250,244,0.98) 100%)"
HERO_GRADIENT = (
    "linear-gradient(135deg, rgba(18, 22, 24, 0.96) 0%, rgba(31, 41, 46, 0.93) 48%,"
    " rgba(15, 118, 110, 0.84) 100%)"
)
NAV_ACTIVE_GRADIENT = "linear-gradient(135deg, rgba(15,118,110,0.18) 0%, rgba(197,138,58,0.14) 100%)"
SHADOW_SM = "0 8px 24px rgba(50, 38, 28, 0.06)"
SHADOW_MD = "0 18px 48px rgba(42, 31, 24, 0.10)"
SHADOW_LG = "0 28px 80px rgba(30, 22, 17, 0.16)"

# ─── Layout / Spacing System ───
PAGE_CONTENT_MAX_WIDTH = "1240px"
PAGE_CONTENT_PADDING = {
    "initial": "1.25rem 1rem 4rem 1rem",
    "sm": "1.75rem 1.5rem 4.5rem 1.5rem",
    "md": "2.5rem 2.25rem 5rem 2.25rem",
}
SECTION_STACK_SPACING = {"initial": "3", "md": "4"}
GRID_SPACING = {"initial": "3", "md": "4"}
CARD_PADDING = {"initial": "18px 18px", "md": "22px 24px"}
CARD_PADDING_COMPACT = {"initial": "16px 18px", "md": "20px 22px"}
CARD_PADDING_LG = {"initial": "22px", "md": "26px"}
PANEL_RADIUS = "22px"
PANEL_RADIUS_SM = "18px"
PANEL_RADIUS_LG = "24px"
PANEL_RADIUS_XS = "14px"
HERO_MARGIN_BOTTOM = "2.75rem"
SECTION_LABEL_MARGIN_TOP = "3.25rem"
SECTION_LABEL_MARGIN_BOTTOM = "1.25rem"
SECTION_TEXT_MARGIN_TOP = "0.75rem"
TABLE_ROW_PADDING = "10px 12px"
TABLE_HEADER_PADDING = "8px 12px"
TABLE_MOBILE_CARD_PADDING = "16px"
BADGE_PADDING = "6px 10px"
SIDEBAR_WIDTH = {"initial": "64px", "md": "260px"}

# 손익 색 (AD-2: delta 텍스트 한정)
GAIN_GREEN = "#2e7d61"
LOSS_RED = "#b7493f"

# Plotly palette (editorial finance — teal/ink/gold)
EDITORIAL_PALETTE = ["#0f766e", "#18161a", "#8b8289", "#58c7bb", "#c58a3a", "#0b8a81"]
APPLE_PALETTE = EDITORIAL_PALETTE  # backwards-compat alias

# 자산 카테고리별 색 (spec 03 § 3 차트 시각 언어 — editorial palette)
ASSET_CATEGORY_COLORS = {
    "savings": COLOR_PRIMARY,        # 예적금 — Editorial Teal
    "real_estate": COLOR_INK,        # 부동산 — Ink
    "investments": COLOR_INK_MUTED_48,  # 투자 — Muted neutral
    "pension": COLOR_PRIMARY_ON_DARK,    # 연금 — Light teal accent
    "loans": "#b07868",              # 부채 — Muted terracotta
}

# 안전 영역 색 (gauge용 — muted 톤)
SAFE_GREEN = "#5e9b7b"   # 안전 (부채비율 <50%)
WARN_AMBER = "#c58a3a"   # 주의 (50-70%)
DANGER_RED = "#b7493f"   # 위험 (>70%)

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
    # 천 단위 콤마 (테스트 호환)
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
