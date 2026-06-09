# My Asset Design System

## Direction

이 프로젝트의 UI 기준은 Apple식 마케팅 미학이 아니라, `editorial finance` 톤이다.
목표는 다음 네 가지다.

- 큰 숫자는 강하게 보여주고, 보조 정보는 조용하게 물린다.
- 카드, 섹션, 표, 차트가 같은 spacing rhythm을 공유한다.
- 페이지마다 다른 마진 감각을 쓰지 않는다.
- 새 화면을 만들 때 기존 primitive 조합만으로 대부분 해결되게 한다.

## Source Of Truth

실제 디자인 시스템 기준은 다음 파일들이다.

- `poc-reflex/poc_reflex/styles.py`
- `poc-reflex/poc_reflex/components/primitives.py`
- `poc-reflex/poc_reflex/components/hero.py`
- `poc-reflex/poc_reflex/components/metric_card.py`
- `poc-reflex/poc_reflex/components/hero_metric_card.py`
- `poc-reflex/poc_reflex/components/layout.py`

문서를 수정할 때는 코드보다 앞서지 말고, 현재 구현과 맞춰서 갱신한다.

## Tokens

### Color

- Primary: `#0f766e`
- Ink: `#18161a`
- Canvas: `#f6efe7`
- Pearl: `#fffaf4`
- Warm accent: `#c58a3a`
- Positive only: `#2e7d61`
- Negative only: `#b7493f`

손익 색은 의미 표현에만 쓰고, 일반 강조색으로 남용하지 않는다.

### Layout

- Main content max width: `1240px`
- Page outer padding: `PAGE_CONTENT_PADDING`
- Shared section spacing: `SECTION_STACK_SPACING`
- Shared grid spacing: `GRID_SPACING`

### Surface

- Small radius: `PANEL_RADIUS_XS`
- Default radius: `PANEL_RADIUS_SM`, `PANEL_RADIUS`
- Large radius: `PANEL_RADIUS_LG`
- Default card padding: `CARD_PADDING`
- Compact card padding: `CARD_PADDING_COMPACT`
- Large card padding: `CARD_PADDING_LG`

### Rhythm

- Hero bottom spacing: `HERO_MARGIN_BOTTOM`
- Section label top spacing: `SECTION_LABEL_MARGIN_TOP`
- Section label bottom spacing: `SECTION_LABEL_MARGIN_BOTTOM`
- Small content offset: `SECTION_TEXT_MARGIN_TOP`

## Primitives

새 UI는 가능하면 아래 primitive로 시작한다.

- `page_stack`: 페이지 기본 세로 흐름
- `section_stack`: 섹션 내부 세로 묶음
- `metric_grid`: 메트릭 카드용 기본 grid
- `content_grid`: 일반 콘텐츠용 기본 grid
- `surface_card`: 기본 카드 표면
- `soft_panel`: 가벼운 카드/폼/리스트 패널
- `canvas_panel`: 차트/시각화 패널

새 페이지에서 `rx.vstack(... spacing="0")`, `rx.grid(... spacing={"initial": "3", "md": "4"})`를 반복해서 쓰기보다 먼저 primitive 사용 가능성을 본다.

## Component Rules

### Hero

- 페이지 시작은 `hero(...)`
- 임의 제목 블록을 페이지별로 새로 만들지 않는다
- `section_label(...)`은 섹션 구분선 역할만 맡는다

### Cards

- KPI는 `metric_card`
- 최상위 핵심 KPI는 `hero_metric_card`
- 목록 카드나 설명 카드가 필요하면 `soft_panel` 또는 `surface_card` 위에 내용을 쌓는다

### Tables

- CRUD 표는 `editable_table`
- 도메인별 표 스타일 fork를 만들지 않는다

### Charts

- Plotly 래퍼는 `canvas_panel`을 기본 사용
- 차트 주변 패딩과 radius를 페이지마다 별도로 정하지 않는다

## Page Composition

일반적인 페이지 구조는 아래 순서를 따른다.

1. `hero`
2. 선택적 요약 카드 grid
3. 본문 섹션들 (`section_label` + `section_stack` / `content_grid`)
4. 표 또는 차트
5. 보조 설명

## Do / Don't

### Do

- spacing, padding, radius가 필요하면 먼저 `styles.py` 토큰을 본다
- 반복 패턴이 보이면 새 primitive 또는 기존 primitive 확장을 우선한다
- 카드/패널은 radius, border, shadow 조합을 공통화한다

### Don't

- 페이지 파일 안에 임의의 `18px`, `24px`, `1.25rem`을 계속 추가하지 않는다
- 같은 역할의 카드인데 파일마다 다른 padding을 쓰지 않는다
- 문서와 구현이 다른 상태로 두지 않는다

## Remaining Exceptions

아래는 아직 허용되는 예외다.

- `assistant_panel.py`의 안전영역 대응 패딩
- `editable_table.py`의 모바일/데스크톱 테이블 차이
- 아이콘 점, progress bar, pill 같은 micro sizing
- Plotly 자체 높이값

이 값들은 무작정 토큰화하지 않고, 반복되거나 충돌이 생길 때만 올린다.
