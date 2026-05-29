# My Asset Manager

> ⚠️ **2026-05 이전 안내**: 프론트엔드가 **Streamlit → Reflex** 로 이전되었습니다.
> 실행/설정/구조의 최신 기준은 **[`poc-reflex/README.md`](../poc-reflex/README.md)** 입니다.
> 데이터는 `data.json` 파일 → **MongoDB(`db.py`)** 로 이전됨. 아래 `docs/` 문서 중
> Streamlit `app.py`·`data.json` 파일 기반 서술은 레거시 참조용입니다.

> 한 명을 위한 자산관리 · 현금흐름 시뮬레이션 · 6년 이력 추적 앱

## TL;DR for Agents

- **단일 사용자용** 로컬 자산관리 도구. 정다훈(1991생, 대웅 직장인)의 실제 데이터로 채워져 있음
- **Streamlit + Plotly** 기반, **uv**로 의존성 관리
- 데이터는 **`data.json`** (현재 자산 스냅샷) + **`history.json`** (연말정산 6년치) 두 파일
- Apple 디자인 가이드(`DESIGN.md`) 기반의 커스텀 CSS 적용
- **자동 저장 없음** — 사이드바 "저장" 버튼 누를 때만 `data.json`에 기록 (외부 편집 안전성 보장)

## 빠른 실행 (Reflex)

```bash
cd /Users/2302-n0214/Documents/workspaces8/my-asset/poc-reflex
uv sync
uv run reflex run        # http://localhost:3001
```

자세한 설정(.env / MongoDB)은 [`poc-reflex/README.md`](../poc-reflex/README.md) 참고.

## 현재 구조 (10개 페이지)

1. **자산현황** — 총자산/순자산 대시보드 + 도넛/막대 차트
2. **예적금** — 청년도약, 청약저축 등
3. **부동산** — 자가 아파트
4. **투자자산** — ETF/주식
5. **연금자산** — IRP, DC형 퇴직연금, 국민연금 예상수령
6. **대출/부채** — 주담대, 신용대출, 마이너스통장
7. **월별현금흐름** — 수입/지출 항목별 + 12개월 누적 + 지출 구성 차트
8. **자산시뮬레이션** — 최대 50년 자산 추이 (실질순자산 포함)
9. **목표관리** — 진행률·예상달성일 자동 계산
10. **연도별 이력** — 6년 연말정산 시계열 분석 + 자동 인사이트

## 기술 스택

| 영역 | 라이브러리/버전 |
|------|---------------|
| 언어 | Python 3.12 |
| 패키지 관리 | uv 0.9.3 |
| UI 프레임워크 | streamlit 1.57.0 |
| 차트 | plotly 6.x |
| 데이터 | pandas 2.x |
| 폰트 | SF Pro Display/Text (시스템) + Inter (웹폰트 fallback) |

## 파일 트리

```
my-asset/
├── app.py                    # 메인 Streamlit 앱 (모든 페이지 로직)
├── data.json                 # 현재 자산 스냅샷 (가변)
├── history.json              # 연말정산 6년치 이력 (정적)
├── pyproject.toml            # uv 의존성 명세
├── uv.lock                   # 잠금 파일
├── DESIGN.md                 # getdesign@latest add apple로 받은 Apple 디자인 가이드
├── .streamlit/
│   └── config.toml           # 테마 (primary #0066cc, parchment #f5f5f7)
└── docs/
    ├── README.md             # 이 파일
    ├── ARCHITECTURE.md       # 코드 구조 / 모듈 역할
    ├── DATA.md               # JSON 스키마 정의
    ├── FEATURES.md           # 페이지별 상세 기능
    ├── DESIGN.md             # Apple 디자인 토큰 적용 요약
    ├── USER_PROFILE.md       # 정다훈의 실제 데이터 컨텍스트
    └── TODO.md               # 미해결 항목 / 추정값 / 알려진 이슈
```

## 디자인 원칙 (Apple)

- Action Blue `#0066cc` 단일 인터랙티브 컬러 — 모든 CTA / 차트 주색
- Ink `#1d1d1f` 헤드라인 · 본문 (true black 아님)
- Parchment `#f5f5f7` 사이드바 / Pearl `#fafafc` 메트릭 카드
- 9999px pill 버튼 + 0.96 active scale 마이크로 인터랙션
- SF Pro Display 헤드라인 (-0.5px tracking — "Apple tight")
- **이모지 미사용** (DESIGN.md: "UI chrome recedes so the product can speak")

## 사용자 데이터 유의사항

본 앱은 **실제 사용자(정다훈, 주민번호 910429-*)의 데이터**가 채워져 있습니다.

- 금융 정보(자산·부채·대출 잔액·연봉)
- 회사명(주식회사 대웅), 입사일(2025.07.01)
- 6년치 연말정산 이력

`data.json`/`history.json` 외부 공개 금지. 코드를 공유할 땐 두 파일을 비워서 배포해야 합니다.
