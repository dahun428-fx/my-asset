# Changelog (역순)

## Session 1 (2026-05-28) — 초기 구축

### 인프라
- `uv init` + Streamlit/Plotly/Pandas 설치
- `.streamlit/config.toml` Apple 베이스 테마
- 포트 8520에서 실행 (8501 충돌 회피)

### 디자인 시스템
- `npx getdesign@latest add apple` → `DESIGN.md` 생성
- `app.py`에 Apple 토큰 상수화 + 전역 CSS 주입
- 이모지 모두 제거 ("UI chrome recedes" 원칙)
- Plotly `apple_plotly_layout()` 헬퍼로 차트 통일

### 데이터 구조
- `data.json` 7개 카테고리로 시작 (savings/real_estate/investments/loans/cashflow/simulation/goals)
- 자동 저장 → 명시적 저장으로 변경 (외부 편집 안전성)

### 카테고리 추가
- `pension` 카테고리 신설 (IRP/DC/연금저축/국민연금 통합)
- 자산현황 페이지에 연금 포함
- 자산 시뮬레이션에 연금을 투자성 자산으로 합산

### 사용자 데이터 채움
1. 1차 추정값으로 디폴트 채움 (30대 직장인 평균)
2. 사용자 실제 데이터로 점진적 교체
   - 신한 청년도약 11,200,000
   - 주택청약 6,620,000
   - 개인형 IRP 13,351,541
   - 부동산 시가 4.8억 / 취득가 2.7억(2019)
   - 주담대 187,917,517 / 3.8% / 월 770,594
   - 신용대출 33,567,057
   - 마이너스통장 2,815,461
   - 회사 DC형 약 350만 (입사 11개월차)
   - 국민연금 예상 월 117만 (60세부터)

### 월별 현금흐름 정교화
- 주거비, 교통비, 통신비, 구독료, 보험료, 부모님 용돈, 교육/AI, 대출상환 → 정확값으로 입력
- `cashflow.expense` 키를 사용자 라이프스타일에 맞게 자유 변경

### 6년 이력 페이지 추가
- PDF 11개 분석 (연말정산 영수증 6년 + 홈택스 자료 5년)
- `history.json` 신설 (2020~2025)
- "연도별 이력" 페이지 라우팅 추가:
  - 5개 시계열 차트 (연봉/카드/보험/4대보험/세금)
  - 6년 누적 메트릭 8개
  - 17개 컬럼 상세 테이블
  - 자동 인사이트 5개

### docs/ 폴더 신설
- README.md (개요 + 빠른 실행)
- ARCHITECTURE.md (코드 구조)
- DATA.md (JSON 스키마)
- FEATURES.md (페이지별 기능)
- DESIGN.md (디자인 적용 요약)
- USER_PROFILE.md (정다훈 컨텍스트)
- TODO.md (미해결 항목)
- CHANGELOG.md (이 파일)

## 향후 세션을 위한 시작점

1. 다음 세션 시작 시 `docs/README.md`부터 읽기
2. 사용자 컨텍스트가 필요하면 `docs/USER_PROFILE.md` 참조
3. 데이터 수정 작업이면 `docs/DATA.md` 스키마 확인 후 진행
4. 새 기능 추가 시 `docs/FEATURES.md`와 `docs/ARCHITECTURE.md`에 반영
5. 마무리 시 `docs/CHANGELOG.md`에 변경사항 기록
