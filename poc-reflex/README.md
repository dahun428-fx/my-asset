# My Asset — Reflex 앱

정다훈 1인용 **자산관리 · 현금흐름 · 6년 이력** 앱의 **production 프론트엔드**.
(기존 Streamlit `app.py` 는 기능 레퍼런스/레거시이며, 이 Reflex 앱이 정식 버전이다.)

데이터 백엔드는 리포 루트의 **`db.py` (MongoDB Atlas)** 를 Streamlit 앱과 공유한다.

## 빠른 시작

```bash
cd /Users/2302-n0214/Documents/workspaces8/my-asset/poc-reflex
uv sync                  # 의존성 설치 (최초 1회)
uv run reflex run        # 개발 서버 — http://localhost:3001
```

자주 쓰는 명령:

```bash
uv run pytest -q                          # 테스트 (27 cases)
pkill -f "reflex run" ; lsof -ti :3001 | xargs -r kill -9   # 포트 강제 정리
rm -rf .web/.react-router .web/node_modules/.cache          # 빌드 캐시 초기화
```

> 처음 `reflex run` 시 Bun/Node 의존성 자동 설치 (수 분). 이후 재실행은 빠름.
> MongoDB URI 미설정 시 앱은 빈 상태로 뜨고 상단 경고 배너 + "다시 시도" 버튼.

## 요구 사항

- Python 3.12+
- [uv](https://docs.astral.sh/uv/) 0.9+
- MongoDB Atlas 클러스터 (또는 호환 MongoDB) + 연결 URI
- 최초 실행 시 Reflex가 Bun/Node 프론트엔드 의존성을 자동 설치

## 설정

1. 환경변수 — 리포 루트에 `.env` 생성 (`.env.example` 복사):

   ```bash
   cp ../.env.example ../.env   # 리포 루트 .env
   # MONGODB_URI / MONGODB_DB / USER_NAME 채우기
   ```

   `db.py` 가 리포 루트의 `.env` 를 자동 로드한다. poc-reflex 디렉터리에서
   독립 실행할 경우에만 `poc-reflex/.env.example` 을 `.env` 로 복사해 쓴다.

2. 의존성 설치:

   ```bash
   uv sync
   ```

## 실행

```bash
cd poc-reflex
uv run reflex run        # 개발 서버 (frontend 포트 3001)
```

브라우저: <http://localhost:3001>

> MongoDB에 연결되지 않으면 앱은 빈 상태로 뜨고 상단에 경고 배너 + "다시 시도"
> 버튼이 표시된다 (크래시하지 않음).

## 테스트

```bash
uv run pytest -q
```

- `tests/test_db.py` — `db.py` dict↔doc 매퍼 라운드트립 (대출 필드 회귀 방지 포함)
- `tests/test_state.py` — State 계산 var / 입력 coercion / CRUD 이벤트

## 구조

```
poc_reflex/
├── poc_reflex.py     # 앱 엔트리 — 10개 페이지 라우팅 + on_load=State.load_from_db
├── state.py          # 전역 State: 데이터 로드/저장(MongoDB) + 계산 var + CRUD 이벤트
├── backend.py        # 리포 루트 db.py 를 패키지에서 import 하는 shim
├── charts.py         # 순수 Plotly figure 빌더 (현금흐름·시뮬·sparkline)
├── styles.py         # Editorial 디자인 토큰 (teal·ink·gold)
├── components/       # sidebar, sub_nav, layout(연결 배너), editable_table, metric_card …
└── pages/            # dashboard, savings, real_estate, investments, pension,
                      # loans, cashflow, simulation, goals, history
```

데이터 흐름: 페이지 진입 → `State.load_from_db()` → `db.get_data()/get_history()` →
편집은 State CRUD 이벤트(`add_*`/`update_*`/`delete_*`, `set_income/expense`,
`set_sim/set_scenario`) → 상단 **저장** 버튼이 `db.save_data()` 호출.

## 데이터 스키마 (편집 폼 계약)

`db.get_data()` 가 돌려주는 dict (app.py·state.py 공통):

| 컬렉션 | 주요 필드 |
|--------|-----------|
| `savings[]` | type, institution, product, amount(int), interest_rate(float), maturity_date, note |
| `real_estate[]` | type, location, acquired_date, purchase_price, market_value, deposit_received, monthly_rent, loan_balance, note |
| `investments[]` | type, name, purchase_date, purchase_price, quantity, current_price, annual_dividend, note |
| `pension[]` | type, institution, product, balance, monthly_contribution, expected_payout_age, note |
| `loans[]` | type, institution, principal, balance, interest_rate(float), monthly_payment, repayment_type, maturity_date, acquired_date, credit_limit, is_owner_resident(bool), maturity_years, note |
| `goals[]` | name, target_amount, current_amount, monthly_contribution, target_date |
| `cashflow` | `{income: {라벨: int}, expense: {라벨: int}}` |
| `simulation` | savings_return, investment_return, real_estate_appreciation, inflation, years |

## 디자인 원칙

- **Editorial 톤** — Teal `#0f766e` 단일 액센트, Ink `#18161a`, Parchment `#f1e8dd` / Pearl `#fffaf4` 표면, Warm gold `#c58a3a` eyebrow
- 헤드라인 serif (`"Iowan Old Style"`), 본문 sans (`"SF Pro Text"`, `"IBM Plex Sans KR"`, `"Pretendard"`)
- **이모지 미사용** (UI chrome)
- 손익(±)에 한해 muted green `#2e7d61` / red `#b7493f` 허용
- 9999px pill 버튼, `font-variant-numeric: tabular-nums` 큰 숫자
- Reflex `accent_color="jade" gray_color="sand"` (Radix 토큰 정합)
- 접근성: `prefers-reduced-motion` 일관 존중, heading 위계 `role="heading" aria_level`
