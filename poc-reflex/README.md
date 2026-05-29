# Reflex PoC — 자산현황 페이지

Streamlit 버전과 시각적으로 비교하기 위한 1페이지 PoC.

## 실행

```bash
cd /Users/2302-n0214/Documents/workspaces8/my-asset/poc-reflex
uv run reflex init        # 최초 1회 — Node·Bun 자동 설치 (시간 좀 걸림)
uv run reflex run         # 개발 서버 시작 (포트 3000)
```

브라우저: http://localhost:3000

처음 `reflex init` 할 때:
- Bun (JS 런타임) 자동 설치
- React/Next 의존성 npm install (몇 분)
- 이후엔 `reflex run`만 하면 빠르게 부팅

## 무엇이 들어있나

`poc_reflex/poc_reflex.py` 한 파일 (350줄):

- **사이드바**: 4 그룹 (`OVERVIEW`/`ASSETS & LIABILITIES`/`CASH FLOW & PLAN`/`HISTORY`) + Lucide 아이콘 (`house`, `piggy-bank`, `building`, `trending-up`, `shield-check`, `credit-card`, `arrow-left-right`, `rocket`, `target`, `history`)
- **Sub-nav**: 진짜 sticky + backdrop-filter blur (Streamlit과 다르게 정상 작동)
- **Hero**: eyebrow + h1 + lead (Apple tight 트래킹)
- **메트릭 카드 4개**: 총자산/총부채/순자산/부채비율 — `border-left: 3px solid Action Blue` 액센트
- **차트 2개**: Recharts (React 차트 라이브러리) — 도넛 + 바
- **다른 페이지 클릭 시**: placeholder ("이 페이지는 PoC에 포함되지 않습니다")

데이터는 실제 `data.json` 값을 정적으로 박아둠. PoC 목적은 시각 비교.

## 코드 톤 비교

Streamlit:
```python
col1, col2, col3 = st.columns(3)
col1.metric("총 자산", won(285000000))
```

Reflex (이 PoC):
```python
rx.grid(
    metric_card("총 자산", won(285000000), "예적금·부동산·투자·연금"),
    metric_card("총 부채", won(220000000), "대출·마이너스통장"),
    metric_card("순자산", won(65000000), "자산 − 부채"),
    columns="3",
)
```

차이: Reflex는 함수 합성 기반 — 진짜 컴포넌트 트리. Streamlit은 순차 렌더링.

## 평가 기준

PoC 보고 평가:
1. 사이드바가 진짜 앱 같은가 (아이콘 hover, selected 상태)
2. sub-nav backdrop-blur가 실제 동작하는가
3. 메트릭 카드 디자인이 만족스러운가
4. 차트가 깔끔한가 (Plotly보다 Recharts가 모던)
5. 전체적으로 "Streamlit 티"가 사라졌는가

만족하면 → 풀 마이그레이션 (7~10일 예상). 모든 페이지 + db.py 연동 + 폼 처리.
불만족하면 → 다른 경로(NiceGUI 또는 FastAPI+Next.js) PoC.
