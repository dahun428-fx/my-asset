import type { FinancePage } from "../../components/finance/finance-page";

export const financePageSlugs = [
  "savings",
  "real-estate",
  "investments",
  "pension",
  "loans",
  "cashflow",
  "simulation",
  "goals",
  "history",
] as const;

export type FinancePageSlug = (typeof financePageSlugs)[number];

export const financePageRegistry: Record<FinancePageSlug, FinancePage> = {
  savings: {
    slug: "savings",
    eyebrow: "Savings",
    title: "예적금 · 현금",
    description: "안전한 저축과 유동성 자산을 같은 편집 흐름 안에서 관리하도록 재배치한 Next 화면 초안입니다.",
    badges: [{ label: "총 예치금액 ₩358M" }, { label: "월 이자수입 ₩890K", tone: "positive" }],
    heroMetrics: [
      { label: "총 예치금액", value: "₩358M", detail: "보통예금, 정기예금, CMA 합산" },
      { label: "월 이자수입", value: "₩890K", detail: "세전 추정", tone: "positive" },
    ],
    sections: [
      {
        kind: "editable",
        title: "보유 상품",
        description: "기존 Reflex 편집 테이블 구조를 그대로 옮기되, 모바일에서도 열 구조가 읽히도록 최소 컬럼 폭을 고정했습니다.",
        addLabel: "+ 예적금 추가",
        rowLabel: "예적금",
        columns: [
          { key: "type", label: "구분" },
          { key: "institution", label: "금융기관" },
          { key: "product", label: "상품명" },
          { key: "amount", label: "예치금액(₩)", align: "right" },
          { key: "interestRate", label: "이자율(%)", align: "right" },
          { key: "maturityDate", label: "만기일" },
        ],
        rows: [
          { id: "sav-1", type: "정기예금", institution: "카카오뱅크", product: "26주 적금", amount: "₩80,000,000", interestRate: "3.40", maturityDate: "2027-03-10" },
          { id: "sav-2", type: "CMA", institution: "한국투자", product: "RP형 CMA", amount: "₩12,000,000", interestRate: "2.65", maturityDate: "상시" },
        ],
        summaryMetrics: [
          { label: "총 예치금액", value: "₩92,000,000", detail: "2개 상품" },
          { label: "월 이자수입", value: "₩218,000", detail: "잔액 × 금리 ÷ 12", tone: "positive" },
        ],
      },
    ],
  },
  "real-estate": {
    slug: "real-estate",
    eyebrow: "Real Estate",
    title: "부동산",
    description: "시가, 대출잔액, 보증금, 월세를 한 표로 묶어 순자산 관점으로 읽히게 재정리한 화면입니다.",
    badges: [{ label: "순자산 ₩436M", tone: "positive" }, { label: "월 임대수입 ₩1.8M" }],
    heroMetrics: [
      { label: "총 시가", value: "₩620M", detail: "시장가 기준" },
      { label: "순자산가치", value: "₩436M", detail: "시가 − 대출잔액", tone: "positive" },
      { label: "월 임대수입", value: "₩1.8M", detail: "월세 합계" },
    ],
    sections: [
      {
        kind: "editable",
        title: "보유 부동산",
        description: "구분, 취득가, 현재시가, 대출잔액을 표 우선으로 보여 주고 하단 요약에서 임대 수익성을 다시 읽습니다.",
        addLabel: "+ 부동산 추가",
        rowLabel: "부동산",
        columns: [
          { key: "type", label: "구분" },
          { key: "location", label: "소재지" },
          { key: "purchasePrice", label: "취득가(₩)", align: "right" },
          { key: "marketValue", label: "현재시가(₩)", align: "right" },
          { key: "loanBalance", label: "대출잔액(₩)", align: "right" },
          { key: "monthlyRent", label: "월세(₩)", align: "right" },
        ],
        rows: [
          { id: "re-1", type: "아파트", location: "마포구 공덕동", purchasePrice: "₩520,000,000", marketValue: "₩690,000,000", loanBalance: "₩220,000,000", monthlyRent: "₩0" },
          { id: "re-2", type: "오피스텔", location: "영등포구 문래동", purchasePrice: "₩180,000,000", marketValue: "₩210,000,000", loanBalance: "₩44,000,000", monthlyRent: "₩1,800,000" },
        ],
        summaryMetrics: [
          { label: "총 시가", value: "₩900,000,000", detail: "2개 자산" },
          { label: "순자산가치", value: "₩646,000,000", detail: "대출 차감 후", tone: "positive" },
          { label: "월 임대수입", value: "₩1,800,000", detail: "공실 제외" },
        ],
      },
    ],
  },
  investments: {
    slug: "investments",
    eyebrow: "Investments",
    title: "투자자산",
    description: "포트폴리오 성과를 표와 요약 카드로 분리해 평가손익과 배당 흐름을 한 화면에서 확인하는 구조입니다.",
    badges: [{ label: "평가금액 ₩308M" }, { label: "수익률 +12.8%", tone: "positive" }],
    heroMetrics: [
      { label: "매수금액", value: "₩274M", detail: "원금 합계" },
      { label: "평가금액", value: "₩308M", detail: "시가 × 수량", tone: "positive" },
      { label: "연간 배당", value: "₩6.4M", detail: "배당 합계" },
    ],
    sections: [
      {
        kind: "editable",
        title: "보유 종목",
        description: "종목명과 가격, 수량, 배당을 최소 표로 옮겨 두고 정렬·필터는 추후 데이터 계층 연결 때 붙일 수 있게 설계했습니다.",
        addLabel: "+ 종목 추가",
        rowLabel: "종목",
        columns: [
          { key: "type", label: "구분" },
          { key: "name", label: "종목명" },
          { key: "purchasePrice", label: "매수단가(₩)", align: "right" },
          { key: "quantity", label: "수량", align: "right" },
          { key: "currentPrice", label: "현재가(₩)", align: "right" },
          { key: "annualDividend", label: "연간배당(₩)", align: "right" },
        ],
        rows: [
          { id: "inv-1", type: "ETF", name: "KODEX 미국S&P500", purchasePrice: "₩15,400", quantity: "4,500", currentPrice: "₩18,260", annualDividend: "₩2,140,000" },
          { id: "inv-2", type: "주식", name: "삼성전자", purchasePrice: "₩62,800", quantity: "1,200", currentPrice: "₩71,000", annualDividend: "₩1,728,000" },
        ],
        summaryMetrics: [
          { label: "평가손익", value: "₩34,400,000", detail: "+12.8%", tone: "positive" },
          { label: "연간 배당", value: "₩3,868,000", detail: "표본 2종목 기준" },
        ],
      },
    ],
  },
  pension: {
    slug: "pension",
    eyebrow: "Pension",
    title: "연금자산",
    description: "IRP, 퇴직연금, 국민연금을 카드 우선으로 재배치해 은퇴 현금흐름 계층이 먼저 읽히도록 바꿨습니다.",
    badges: [{ label: "총 연금자산 ₩182M" }, { label: "월 총 납입액 ₩1.3M", tone: "positive" }],
    heroMetrics: [
      { label: "총 연금자산", value: "₩182M", detail: "국민연금 예상수령 제외" },
      { label: "월 총 납입액", value: "₩1.3M", detail: "개인 + 회사 부담금" },
      { label: "연간 납입액", value: "₩15.6M", detail: "세액공제 한도 점검용" },
    ],
    sections: [
      {
        kind: "cards",
        title: "연금 포지션",
        description: "읽기 전용 카드로 먼저 구조를 잡고, 하단 편집 표는 원본 Reflex 흐름을 유지합니다.",
        cards: [
          { eyebrow: "IRP", title: "미래에셋 IRP", value: "₩84,000,000", detail: "월 납입 ₩700,000 · 수령나이 60세", chips: ["세액공제 추적"], note: "퇴직금 이전분 포함" },
          { eyebrow: "퇴직연금", title: "회사 DC", value: "₩61,000,000", detail: "월 납입 ₩350,000 · 수령나이 60세" },
          { eyebrow: "국민연금", title: "예상수령", value: "₩1,280,000 / 월", detail: "예상 수령액 시뮬레이션", chips: ["자산 합산 제외"] },
        ],
        summaryMetrics: [
          { label: "총 연금자산", value: "₩145,000,000", detail: "IRP + DC" },
          { label: "월 총 납입액", value: "₩1,050,000", detail: "개인 + 회사" },
        ],
      },
      {
        kind: "editable",
        title: "항목 편집",
        addLabel: "+ 연금 추가",
        rowLabel: "연금",
        columns: [
          { key: "type", label: "구분" },
          { key: "institution", label: "운용사" },
          { key: "product", label: "상품/운용" },
          { key: "balance", label: "평가금액(₩)", align: "right" },
          { key: "monthlyContribution", label: "월 납입(₩)", align: "right" },
          { key: "expectedPayoutAge", label: "수령나이", align: "right" },
        ],
        rows: [
          { id: "pen-1", type: "개인형 IRP", institution: "미래에셋", product: "글로벌 자산배분", balance: "₩84,000,000", monthlyContribution: "₩700,000", expectedPayoutAge: "60" },
          { id: "pen-2", type: "회사 퇴직연금(DC)", institution: "삼성생명", product: "TDF 2045", balance: "₩61,000,000", monthlyContribution: "₩350,000", expectedPayoutAge: "60" },
        ],
      },
    ],
  },
  loans: {
    slug: "loans",
    eyebrow: "Loans",
    title: "대출 · 부채",
    description: "대출은 카드로 위험 신호를 먼저 보여 주고, 아래 편집 표에서 상세 조건을 정리하는 방식으로 나눴습니다.",
    badges: [{ label: "총 대출잔액 ₩398M", tone: "warning" }, { label: "가중 평균 금리 3.84%" }],
    heroMetrics: [
      { label: "총 대출잔액", value: "₩398M", detail: "현재 잔액 합계", tone: "warning" },
      { label: "월 총 상환액", value: "₩1.4M", detail: "원리금 합계" },
      { label: "가중평균 이자율", value: "3.84%", detail: "잔액 가중 평균" },
    ],
    sections: [
      {
        kind: "cards",
        title: "부채 포지션",
        description: "고금리, 마이너스통장 사용률, 세대주 공제 가능성 같은 도메인 단서를 카드 안에서 바로 읽게 했습니다.",
        cards: [
          { eyebrow: "주택담보대출", title: "우리은행 주담대", value: "₩312,000,000", detail: "이자율 3.15% · 월상환 ₩980,000", chips: ["세대주 · 공제 가능성 점검 (R15)"] },
          { eyebrow: "신용대출", title: "토스뱅크 비상금", value: "₩18,000,000", detail: "이자율 6.80% · 월상환 ₩260,000", chips: ["고금리"] },
          { eyebrow: "마이너스통장", title: "신한 마이너스통장", value: "₩11,000,000", detail: "한도 ₩15,000,000 · 사용률 73%", chips: ["R03 사용률 70%↑"] },
        ],
        summaryMetrics: [
          { label: "총 대출잔액", value: "₩341,000,000", detail: "표본 3건 기준", tone: "warning" },
          { label: "월 총 상환액", value: "₩1,240,000", detail: "주요 부채 합계" },
        ],
      },
      {
        kind: "editable",
        title: "항목 편집",
        addLabel: "+ 대출 추가",
        rowLabel: "대출",
        columns: [
          { key: "type", label: "구분" },
          { key: "institution", label: "금융기관" },
          { key: "balance", label: "잔액(₩)", align: "right" },
          { key: "interestRate", label: "이자율(%)", align: "right" },
          { key: "monthlyPayment", label: "월상환(₩)", align: "right" },
          { key: "repaymentType", label: "상환방식" },
        ],
        rows: [
          { id: "loan-1", type: "주택담보대출", institution: "우리은행", balance: "₩312,000,000", interestRate: "3.15", monthlyPayment: "₩980,000", repaymentType: "원리금균등" },
          { id: "loan-2", type: "신용대출", institution: "토스뱅크", balance: "₩18,000,000", interestRate: "6.80", monthlyPayment: "₩260,000", repaymentType: "원금균등" },
        ],
      },
    ],
  },
  cashflow: {
    slug: "cashflow",
    eyebrow: "Cashflow",
    title: "월별 현금흐름",
    description: "수입·지출 편집을 카드 두 장으로 나누고, 차트 자리와 요약 KPI를 별도 섹션으로 분리한 구조입니다.",
    badges: [{ label: "월 잉여금 ₩4.2M", tone: "positive" }, { label: "저축률 28%" }],
    heroMetrics: [
      { label: "월 잉여금", value: "₩4.2M", detail: "흑자", tone: "positive" },
      { label: "연간 잉여금", value: "₩50.4M", detail: "월 잉여금 × 12" },
      { label: "저축률", value: "28%", detail: "잉여금 ÷ 총수입", tone: "positive" },
    ],
    sections: [
      {
        kind: "cards",
        title: "수입 · 지출 편집 구조",
        description: "실제 입력 연결 전에는 항목 그룹과 시각적 우선순위부터 고정합니다.",
        cards: [
          { eyebrow: "수입", title: "월 총수입", value: "₩15,200,000", detail: "급여, 부수입, 임대수입", chips: ["급여", "배당", "임대료"] },
          { eyebrow: "지출", title: "월 총지출", value: "₩11,000,000", detail: "고정비, 대출상환, 투자, 세금", chips: ["생활비", "대출", "투자"] },
        ],
      },
      {
        kind: "chart-grid",
        title: "시각화",
        charts: [
          { title: "누적 현금흐름", description: "월별 누적 잉여금 라인 차트 자리" },
          { title: "지출 도넛", description: "카테고리별 지출 비중 도넛 차트 자리", tone: "accent" },
        ],
        footnote: "실데이터 연결 시 React 차트 라이브러리로 교체할 예정입니다.",
      },
    ],
  },
  simulation: {
    slug: "simulation",
    eyebrow: "Simulation",
    title: "자산 성장 시뮬레이션",
    description: "30년 자산 추이를 시나리오와 가정값 편집으로 나눈 페이지 초안입니다.",
    badges: [{ label: "기본 시나리오" }, { label: "최종 순자산 ₩1.84B", tone: "positive" }],
    heroMetrics: [
      { label: "최종 예적금", value: "₩420M", detail: "원리금 + 정기 저축" },
      { label: "최종 투자합", value: "₩812M", detail: "투자자산 + 연금", tone: "positive" },
      { label: "최종 순자산", value: "₩1.84B", detail: "실질 순자산 기준", tone: "positive" },
    ],
    sections: [
      {
        kind: "simulation-controls",
        title: "시뮬레이션 가정값 (직접 편집)",
        description: "시나리오 프리셋과 사용자 정의 가정값을 분리해 이후 form state로 옮기기 쉽게 설계했습니다.",
        scenarios: ["보수", "기본", "낙관", "사용자 정의"],
        activeScenario: "기본",
        assumptions: [
          { label: "예적금 수익률", value: "2.4", unit: "%" },
          { label: "투자자산 수익률", value: "5.5", unit: "%" },
          { label: "부동산 상승률", value: "2.2", unit: "%" },
          { label: "물가상승률", value: "2.0", unit: "%" },
          { label: "기간", value: "30", unit: "년" },
        ],
      },
      {
        kind: "chart-grid",
        title: "연도별 자산 추이",
        charts: [{ title: "자산 성장 추이", description: "예적금, 투자합, 부동산, 순자산 스택/라인 차트 자리" }],
        footnote: "현재 자산 + 월 저축·투자 기준 복리 추정 로직을 Next 상태 계층에 연결할 예정입니다.",
      },
    ],
  },
  goals: {
    slug: "goals",
    eyebrow: "Goals",
    title: "목표관리",
    description: "목표 카드를 상단에 두고 진행률과 편집 흐름을 한 화면에 묶은 구성입니다.",
    badges: [{ label: "활성 목표 3개" }, { label: "평균 진행률 54%", tone: "positive" }],
    heroMetrics: [
      { label: "등록된 목표 수", value: "3개", detail: "활성 재무 목표" },
      { label: "월 총 납입액", value: "₩2.1M", detail: "목표 전용 저축 합계" },
    ],
    sections: [
      {
        kind: "cards",
        title: "목표 진행률",
        description: "진행률 카드와 하단 편집 표를 분리해 목표 확인과 수정의 역할을 나눴습니다.",
        cards: [
          { eyebrow: "Goal", title: "주택 계약금", value: "72%", detail: "현재 ₩72,000,000 / 목표 ₩100,000,000", progress: { label: "목표 진행률", value: 72 }, note: "목표일 2027-12" },
          { eyebrow: "Goal", title: "비상금 12개월", value: "100%", detail: "현재 ₩36,000,000 / 목표 ₩36,000,000", progress: { label: "목표 진행률", value: 100 }, chips: ["달성"] },
          { eyebrow: "Goal", title: "장기 투자 종잣돈", value: "38%", detail: "현재 ₩19,000,000 / 목표 ₩50,000,000", progress: { label: "목표 진행률", value: 38 } },
        ],
        summaryMetrics: [{ label: "평균 진행률", value: "70%", detail: "표본 3개 목표 기준", tone: "positive" }],
      },
      {
        kind: "editable",
        title: "목표 편집",
        addLabel: "+ 목표 추가",
        rowLabel: "목표",
        columns: [
          { key: "name", label: "목표명" },
          { key: "targetAmount", label: "목표금액(₩)", align: "right" },
          { key: "currentAmount", label: "현재금액(₩)", align: "right" },
          { key: "monthlyContribution", label: "월저축액(₩)", align: "right" },
          { key: "targetDate", label: "목표일" },
        ],
        rows: [
          { id: "goal-1", name: "주택 계약금", targetAmount: "₩100,000,000", currentAmount: "₩72,000,000", monthlyContribution: "₩1,200,000", targetDate: "2027-12" },
          { id: "goal-2", name: "비상금 12개월", targetAmount: "₩36,000,000", currentAmount: "₩36,000,000", monthlyContribution: "₩0", targetDate: "달성" },
        ],
      },
    ],
  },
  history: {
    slug: "history",
    eyebrow: "History",
    title: "연도별 이력",
    description: "연말정산·소득·카드사용 흐름을 읽기 위한 시계열 대시보드 초안입니다.",
    badges: [{ label: "최신 연도 2025" }, { label: "총수입 +8.2%", tone: "positive" }],
    heroMetrics: [
      { label: "총수입", value: "₩124M", detail: "전년 대비 +8.2%", tone: "positive" },
      { label: "카드사용", value: "₩32M", detail: "신용+직불+현금" },
      { label: "결정세액", value: "₩6.4M", detail: "연말정산 후 산출" },
    ],
    sections: [
      {
        kind: "chart-grid",
        title: "연도별 추이",
        description: "Reflex 차트 슬롯을 Next 시계열 컴포넌트로 대체하기 전에 정보 구조를 먼저 고정합니다.",
        charts: [
          { title: "수입 추이", description: "연도별 총수입, 성장률" },
          { title: "카드 · 현금 사용", description: "카드/현금영수증 지출 트렌드" },
          { title: "보험 · 의료비", description: "공제 항목별 누적 변화" },
          { title: "4대보험 · 세금", description: "국민연금, 건강보험, 결정세액 비교" },
        ],
      },
      {
        kind: "metrics",
        title: "연도별 누적",
        metrics: [
          { label: "총수입 누적", value: "₩628M", detail: "전 기간 합계" },
          { label: "카드사용 누적", value: "₩166M", detail: "신용+직불+현금영수증" },
          { label: "국민연금 누적", value: "₩24M", detail: "본인 부담분" },
          { label: "환급액 누적", value: "₩11.8M", detail: "원천징수 환급", tone: "positive" },
        ],
      },
    ],
  },
};

export function getFinancePage(slug: FinancePageSlug): FinancePage {
  return financePageRegistry[slug];
}
