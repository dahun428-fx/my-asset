# Architecture

`app.py` 단일 파일 구조. 약 1,000줄. 페이지 라우팅은 사이드바 라디오 + `if/elif` 분기.

## 파일별 책임

| 파일 | 역할 | 변경 빈도 |
|------|------|---------|
| `app.py` | 모든 UI 로직 + 데이터 입출력 + 차트 렌더링 | 가끔 |
| `data.json` | 현재 자산 스냅샷 (사용자 입력) | 자주 |
| `history.json` | 연말정산 이력 (PDF에서 추출, 정적) | 거의 안 함 |
| `.streamlit/config.toml` | 테마 (베이스만; 디테일은 app.py 내 CSS) | 거의 안 함 |
| `DESIGN.md` | Apple 디자인 가이드 원본 (외부 출처) | 안 변경 |

## app.py 내부 구조 (순서대로)

```
1. imports (json, datetime, pathlib, pandas, plotly, streamlit)
2. DATA_FILE, HISTORY_FILE 경로 상수
3. DEFAULT_DATA dict — data.json이 없거나 키 누락 시 폴백
4. load_data() / save_data() / load_history() / won() 헬퍼
5. st.set_page_config() + 디자인 토큰 상수
   - COLOR_PRIMARY, COLOR_INK, COLOR_PARCHMENT 등
   - APPLE_PALETTE (Plotly colorway)
6. st.markdown(<style>...) 커스텀 CSS 일괄 주입
7. apple_plotly_layout(fig) 헬퍼 — Plotly 그림 통일 스타일
8. st.session_state.data 초기화
9. 사이드바 (제목 + 라디오 + 저장 버튼)
10. 합계 함수: total_savings(), total_real_estate_equity(),
   total_investments(), total_loans(), total_pension()
11. hero(eyebrow, title, lead) — 페이지 상단 3단 구조 헤더
12. editable_table(category, config, default, eyebrow, title, lead, key_prefix)
   — st.data_editor 기반 공통 CRUD UI
13. 페이지 라우팅 — if page == "자산현황": ... elif "예적금": ...
14. (마지막) 자동 저장 없음
```

## 데이터 흐름

```
사용자 액션
    ↓
st.data_editor / st.number_input
    ↓
in-memory: st.session_state.data
    ↓ (사이드바 "저장" 클릭 시에만)
data.json 파일
```

**중요**: 페이지 렌더링 끝에 자동 `save_data(data)` 호출이 **제거**되어 있음. 외부에서 `data.json`을 직접 편집해도 안전.

`history.json`은 **읽기 전용** — UI에서 편집 안 함. 새 연도 추가는 직접 파일 편집.

## 디자인 토큰 사용 흐름

1. `DESIGN.md`에서 Apple 디자인 시스템 가져옴 (`npx getdesign@latest add apple`)
2. `app.py` 상단에 `COLOR_*` 상수로 추출
3. `.streamlit/config.toml`에 베이스 테마 세팅
4. `st.markdown(<style>)`로 디테일 CSS 일괄 주입 (전역 CSS 오버라이드)
5. Plotly 차트는 `apple_plotly_layout(fig, title)` 헬퍼로 통일

## 페이지 라우팅 패턴

```python
elif page == "<페이지명>":
    # 1) hero 또는 editable_table로 페이지 헤더
    hero("Eyebrow", "한글 제목", "리드 카피")
    # 2) 데이터 편집 UI
    editable_table(...)  # or st.data_editor / st.number_input
    # 3) 합계 메트릭
    if data["xxx"]:
        st.columns + st.metric
    # 4) 차트 (옵션)
    fig = px.pie or go.Figure
    apple_plotly_layout(fig)
    st.plotly_chart(fig, use_container_width=True)
```

## 알려진 제약

- **단일 파일** — 페이지 수가 더 늘면 모듈 분리 권장 (`pages/` 디렉토리)
- **단일 사용자** — `data.json` 1개. 멀티 유저 안 됨
- **수동 저장** — 사용자가 "저장" 버튼 안 누르면 변경 사항 날아감
- **PDF 자동 파싱 없음** — `history.json`은 수동 채움
- **session_state 캐싱** — 외부에서 `data.json` 수정 시 브라우저 새로고침 필요
