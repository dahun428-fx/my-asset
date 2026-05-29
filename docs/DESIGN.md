# Design System Application

원본 가이드: `/Users/2302-n0214/Documents/workspaces8/my-asset/DESIGN.md` (`npx getdesign@latest add apple`로 받음).

이 문서는 그 가이드를 **Streamlit에 어떻게 적용했는지** 요약.

## 사용된 디자인 토큰

```python
# app.py 상단 상수
COLOR_PRIMARY        = "#0066cc"   # Action Blue — 모든 CTA / 차트 주색
COLOR_PRIMARY_FOCUS  = "#0071e3"   # Focus ring
COLOR_INK            = "#1d1d1f"   # 헤드라인 / 본문 (true black 아님)
COLOR_INK_MUTED_80   = "#333333"
COLOR_INK_MUTED_48   = "#7a7a7a"   # 메트릭 라벨, 캡션
COLOR_HAIRLINE       = "#e0e0e0"   # 1px 보더
COLOR_DIVIDER_SOFT   = "#f0f0f0"
COLOR_CANVAS         = "#ffffff"   # 메인 배경
COLOR_PARCHMENT      = "#f5f5f7"   # 사이드바
COLOR_PEARL          = "#fafafc"   # 메트릭 카드 / 알럿
COLOR_TILE_DARK      = "#272729"   # (예약)

APPLE_PALETTE = ["#0066cc", "#1d1d1f", "#7a7a7a", "#2997ff", "#86868b", "#0071e3"]
```

## 적용 영역

### 1. 글로벌 폰트
```css
font-family: -apple-system, BlinkMacSystemFont,
             "SF Pro Text", "Inter", system-ui, sans-serif;
```
- mac → SF Pro 자동 적용
- 비-mac → Inter Google Font fallback

### 2. 헤드라인 (Apple tight)
- H1: 48px / 600 / `letter-spacing: -0.5px` / `line-height: 1.07`
- H2: 32px / 600 / `-0.374px`
- H3: 21px / 600 / `-0.231px`

### 3. Pill 버튼
```css
.stButton > button {
  background-color: #0066cc;
  color: #fff;
  border-radius: 9999px;
  padding: 10px 22px;
  transition: transform 0.12s;
}
.stButton > button:active { transform: scale(0.96); }
```
사이드바의 "저장" 버튼은 ghost pill (transparent + 1px hairline).

### 4. 메트릭 카드 (utility card)
- Pearl 배경 + 1px hairline + 18px radius + 24px padding
- 라벨: 13px uppercase 600 muted (#7a7a7a)
- 값: 32px SF Pro Display 600 -0.5px tracking

### 5. 입력 필드
- 11px radius
- Focus 시 Action Blue 보더 + 0.12 alpha 3px ring

### 6. Plotly 차트 통일 (`apple_plotly_layout()`)
- 폰트: SF Pro Text/Display
- 배경: Canvas white
- X축: gridline 제거, 1px hairline
- Y축: divider-soft gridline
- Colorway: APPLE_PALETTE (Action Blue 우선)
- 도넛 hole 0.6, 외곽선 흰색 2px
- 막대: marker_line_width 0 (테두리 없음)

### 7. 사이드바
- Parchment 배경 + 우측 1px hairline
- 라디오 라벨 15px (메뉴 항목)
- 제목 21px 600

### 8. Streamlit 기본 chrome 숨김
```css
#MainMenu, footer, header[data-testid="stHeader"] {
  visibility: hidden; height: 0;
}
```

## DESIGN.md 원칙 준수 체크

| Apple 원칙 | 적용 여부 |
|----------|---------|
| 단일 Action Blue 인터랙티브 컬러 | ✅ |
| 9999px pill 1차 CTA | ✅ |
| 0.96 active scale 마이크로 인터랙션 | ✅ |
| SF Pro Display 헤드라인 + 음수 트래킹 | ✅ |
| 본문 17px (Apple 표준) | ⚠️ 16px (Streamlit 기본 호환) |
| 카드/버튼/텍스트 그림자 없음 | ✅ |
| Gradient 데코 없음 | ✅ |
| **이모지 미사용** (chrome 최소화) | ✅ 모든 페이지 제목에서 제거 |
| Light tile ↔ Dark tile 대비 | ⚠️ Dark tile 미사용 (Streamlit 단일 배경) |

## 추가 안 한 것 / 의도적 생략

- **Dark tile 섹션** — Streamlit 단일 페이지 구조라 광고용 색 대비가 안 어울림
- **Backdrop blur sticky bar** — 사용 케이스 없음
- **Frosted sub-nav** — 사이드바로 갈음
- **Product photography** — 자산관리 도구라 사진 없음

## 디자인 적용 절차

```bash
# 1. Apple 가이드 받기
cd /Users/2302-n0214/Documents/workspaces8/my-asset
npx getdesign@latest add apple
# → DESIGN.md 생성

# 2. .streamlit/config.toml에 베이스 테마
# primaryColor=#0066cc / background=#fff / secondaryBg=#f5f5f7

# 3. app.py에 디자인 토큰 상수 + st.markdown(<style>) CSS 일괄 주입
```
