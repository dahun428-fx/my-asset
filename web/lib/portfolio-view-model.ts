import type {
  Cashflow,
  GoalEntry,
  HistoryYear,
  LoanEntry,
  PortfolioHistory,
  PortfolioSnapshot,
  RealEstateEntry,
  SimulationAssumptions,
} from "@/lib/api/contracts";
import type {
  FinanceCard,
  FinanceMetric,
  FinancePage,
  FinanceRow,
  FinanceSection,
} from "@/src/components/finance/finance-page";
import type { FinancePageSlug } from "@/src/features/finance/registry";
import {
  buildDashboardPolicyContext,
  evaluateProblemSignals,
  evaluateRecommendedActions,
  type ProblemSignal,
  type RecommendedAction,
} from "@/lib/dashboard-policy";

export type DashboardMetricItem = {
  label: string;
  value: string;
  caption: string;
  delta: string;
  tone: "positive" | "neutral" | "negative";
  icon: "up" | "down" | "flat";
};

export type DashboardPriorityItem = {
  tag: string;
  window: string;
  title: string;
  description: string;
};

export type DashboardRunwayItem = {
  label: string;
  value: string;
  width: string;
};

export type DashboardScenarioItem = {
  label: string;
  assumption: string;
  value: string;
  delta: string;
  tone: "positive" | "neutral" | "negative";
};

export type DashboardViewModel = {
  heroValue: string;
  heroLead: string;
  heroMeta: string[];
  heroMetrics: FinanceMetric[];
  debtRatioLabel: string;
  debtRatioValue: string;
  liquidityText: string;
  problemSignals: ProblemSignal[];
  recommendedActions: RecommendedAction[];
  dashboardMetrics: DashboardMetricItem[];
  priorities: DashboardPriorityItem[];
  monthlyRunway: DashboardRunwayItem[];
  projectionScenarios: DashboardScenarioItem[];
  allocation: Array<{ label: string; value: string; amount: string; color: string }>;
};

function sum(values: number[]): number {
  return values.reduce((total, value) => total + value, 0);
}

function round(value: number, digits = 1): number {
  const factor = 10 ** digits;
  return Math.round(value * factor) / factor;
}

function asPercent(value: number): number {
  return round(value * 100, 1);
}

export function formatWon(value: number): string {
  return `₩${Math.round(value).toLocaleString("en-US")}`;
}

export function formatWonCompact(value: number): string {
  const abs = Math.abs(value);
  if (abs >= 100_000_000) {
    return `₩${(value / 100_000_000).toFixed(1)}억`;
  }
  if (abs >= 10_000_000) {
    return `₩${(value / 10_000_000).toFixed(1)}천만`;
  }
  return formatWon(value);
}

export function formatPercent(value: number): string {
  return `${round(value * 100, 1)}%`;
}

function computeTotals(snapshot: PortfolioSnapshot) {
  const savings = sum(snapshot.savings.map((item) => item.amount));
  const realEstateMarket = sum(snapshot.real_estate.map((item) => item.market_value));
  const realEstateEquity = sum(
    snapshot.real_estate.map(
      (item) => item.market_value - item.loan_balance - item.deposit_received,
    ),
  );
  const investments = sum(
    snapshot.investments.map((item) => item.current_price * item.quantity),
  );
  const pension = sum(snapshot.pension.map((item) => item.balance));
  const loans = sum(snapshot.loans.map((item) => item.balance));
  const assets = savings + realEstateMarket + investments + pension;
  const netWorth = assets - loans;
  const monthlyIncome = sum(Object.values(snapshot.cashflow.income));
  const monthlyExpense = sum(Object.values(snapshot.cashflow.expense));
  const monthlySurplus = monthlyIncome - monthlyExpense;
  const weightedLoanRate =
    loans > 0
      ? sum(snapshot.loans.map((item) => item.balance * item.interest_rate)) / loans
      : 0;

  return {
    savings,
    realEstateMarket,
    realEstateEquity,
    investments,
    pension,
    loans,
    assets,
    netWorth,
    monthlyIncome,
    monthlyExpense,
    monthlySurplus,
    weightedLoanRate,
  };
}

function buildHistoryMetrics(history: PortfolioHistory): FinanceMetric[] {
  const years = Object.keys(history).sort();
  const latestYear = years.at(-1);
  const latest = latestYear ? history[latestYear] : undefined;

  if (!latestYear || !latest) {
    return [
      { label: "기준 연도", value: "—", detail: "세무 이력 데이터 없음" },
      { label: "총급여", value: "—", detail: "history 연결 대기" },
    ];
  }

  return [
    {
      label: "기준 연도",
      value: latestYear,
      detail: latest.period,
    },
    {
      label: "총급여",
      value: formatWon(Number(latest.income.total ?? 0)),
      detail: latest.company,
    },
    {
      label: "환급액",
      value: formatWon(Number(latest.tax.refund_amount ?? 0)),
      detail: "연말정산 환급 기준",
      tone: "positive",
    },
  ];
}

function buildGoalCards(goals: GoalEntry[]): FinanceCard[] {
  return goals.map((goal) => {
    const pct =
      goal.target_amount > 0
        ? Math.min(100, Math.round((goal.current_amount / goal.target_amount) * 100))
        : 0;
    return {
      eyebrow: "Goal",
      title: goal.name || "이름 없는 목표",
      value: formatWonCompact(goal.target_amount),
      detail: `${formatWon(goal.current_amount)} / ${formatWon(goal.target_amount)}`,
      progress: {
        label: "목표 진행률",
        value: pct,
      },
      chips: goal.target_date ? [`목표일 ${goal.target_date}`] : undefined,
      note: `월 납입 ${formatWon(goal.monthly_contribution)}`,
    };
  });
}

function buildLoanCards(loans: LoanEntry[]): FinanceCard[] {
  return loans.map((loan) => {
    const chips: string[] = [];
    if (loan.interest_rate >= 6) {
      chips.push("고금리");
    }
    if (loan.type === "주택담보대출" && loan.is_owner_resident) {
      chips.push("세대주 · 공제 가능성 점검 (R15)");
    }
    if (loan.type === "마이너스통장" && loan.credit_limit) {
      const usage = loan.balance / loan.credit_limit;
      if (usage >= 0.7) {
        chips.push("R03 사용률 70%↑");
      }
    }

    return {
      eyebrow: loan.type,
      title: loan.institution || "금융기관 미입력",
      value: formatWon(loan.balance),
      detail: `이자율 ${loan.interest_rate.toFixed(2)}% · 월상환 ${formatWon(loan.monthly_payment)}`,
      chips: chips.length ? chips : undefined,
      note: loan.repayment_type,
    };
  });
}

function buildSimulationScenarios(
  simulation: SimulationAssumptions,
  netWorth: number,
  monthlyContribution: number,
): DashboardScenarioItem[] {
  const annualContribution = monthlyContribution * 12;
  const years = Math.max(1, simulation.years);
  const scenarios = [
    {
      label: "기준 시나리오",
      rate: simulation.investment_return / 100,
      assumption: `투자 ${simulation.investment_return}% / 부동산 ${simulation.real_estate_appreciation}% / 물가 ${simulation.inflation}%`,
    },
    {
      label: "보수 시나리오",
      rate: Math.max(0, simulation.investment_return - 2) / 100,
      assumption: `투자 ${Math.max(0, simulation.investment_return - 2)}% / 부동산 ${Math.max(0, simulation.real_estate_appreciation - 1)}% / 물가 ${round(simulation.inflation + 0.4, 1)}%`,
    },
    {
      label: "긴축 시나리오",
      rate: Math.max(0, simulation.investment_return - 3.5) / 100,
      assumption: `투자 ${Math.max(0, round(simulation.investment_return - 3.5, 1))}% / 부동산 ${round(simulation.real_estate_appreciation - 1.5, 1)}% / 물가 ${round(simulation.inflation + 0.9, 1)}%`,
    },
  ];

  return scenarios.map((scenario, index) => {
    const futureValue =
      netWorth * (1 + scenario.rate * years * 0.35) +
      annualContribution * years * (1 + scenario.rate * 0.2);
    const growth = netWorth > 0 ? futureValue / netWorth - 1 : 0;
    return {
      label: scenario.label,
      assumption: scenario.assumption,
      value: formatWonCompact(futureValue),
      delta: `${growth >= 0 ? "+" : ""}${round(growth * 100)}%`,
      tone: index === 0 ? "positive" : index === 1 ? "neutral" : "negative",
    };
  });
}

export function buildDashboardViewModel(
  snapshot: PortfolioSnapshot,
  history: PortfolioHistory,
): DashboardViewModel {
  const totals = computeTotals(snapshot);
  const debtRatio = totals.assets > 0 ? totals.loans / totals.assets : 0;
  const liquidityMonths = totals.monthlyExpense > 0 ? totals.savings / totals.monthlyExpense : 0;
  const latestYear = Object.keys(history).sort().at(-1);
  const latestHistory = latestYear ? history[latestYear] : undefined;
  const policyContext = buildDashboardPolicyContext(snapshot, {
    savings: totals.savings,
    monthlyExpense: totals.monthlyExpense,
    monthlySurplus: totals.monthlySurplus,
  });
  const problemSignals = evaluateProblemSignals(policyContext);
  const recommendedActions = evaluateRecommendedActions(policyContext, problemSignals);

  return {
    heroValue: formatWonCompact(totals.netWorth),
    heroLead:
      "MongoDB에 저장된 현재 자산 스냅샷을 기준으로 순자산, 상환 압력, 목표 납입 여력을 같은 화면에서 읽도록 재구성했습니다.",
    heroMeta: [
      `최근 기준 연도 ${latestYear ?? "없음"}`,
      `월 잉여금 ${formatWon(totals.monthlySurplus)}`,
    ],
    heroMetrics: [
      { label: "총 자산", value: formatWonCompact(totals.assets), detail: "예적금, 부동산, 투자, 연금 자산 합계" },
      { label: "총 부채", value: formatWonCompact(totals.loans), detail: "대출 잔액 합계", tone: "warning" },
    ],
    debtRatioLabel: totals.loans > 0 ? "총자산 대비 부채 비중" : "부채 없음",
    debtRatioValue: formatPercent(debtRatio),
    liquidityText: `생활비 기준 현금성 자산 ${round(liquidityMonths, 1)}개월`,
    problemSignals,
    recommendedActions,
    dashboardMetrics: [
      {
        label: "유동성 자산",
        value: formatWonCompact(totals.savings),
        caption: "즉시 활용 가능한 예적금과 현금성 자산",
        delta: `${formatPercent(totals.assets > 0 ? totals.savings / totals.assets : 0)}`,
        tone: "positive",
        icon: "up",
      },
      {
        label: "월 잉여금",
        value: formatWon(totals.monthlySurplus),
        caption: "수입에서 지출을 뺀 실질 여력",
        delta: `${formatPercent(totals.monthlyIncome > 0 ? totals.monthlySurplus / totals.monthlyIncome : 0)}`,
        tone: totals.monthlySurplus >= 0 ? "positive" : "negative",
        icon: totals.monthlySurplus >= 0 ? "up" : "down",
      },
      {
        label: "가중 평균 금리",
        value: `${round(totals.weightedLoanRate, 2)}%`,
        caption: "대출 포트폴리오 평균 차입 비용",
        delta: `${snapshot.loans.length}건`,
        tone: totals.weightedLoanRate >= 6 ? "negative" : "positive",
        icon: totals.weightedLoanRate >= 6 ? "down" : "up",
      },
      {
        label: "연간 총급여",
        value: latestHistory ? formatWon(Number(latestHistory.income.total ?? 0)) : "—",
        caption: "최근 세무 이력 기준",
        delta: latestYear ?? "이력 없음",
        tone: "neutral",
        icon: "flat",
      },
    ],
    priorities: [
      {
        tag: "Debt",
        window: "즉시",
        title:
          totals.weightedLoanRate >= 6
            ? "고금리 부채 상환 우선"
            : "주담대와 신용대출 비중 점검",
        description:
          totals.weightedLoanRate >= 6
            ? "이자율 6% 이상 부채가 있어 잉여금의 우선 배치 대상입니다."
            : "가중 평균 금리가 낮더라도 월 상환 부담과 목표 납입률을 함께 봐야 합니다.",
      },
      {
        tag: "Goals",
        window: "이번 달",
        title: "목표 납입금과 잉여금 정렬",
        description: `현재 목표 납입 합계는 ${formatWon(sum(snapshot.goals.map((goal) => goal.monthly_contribution)))} 입니다.`,
      },
      {
        tag: "History",
        window: latestYear ?? "추후",
        title: "세무 이력과 현금흐름 연결",
        description:
          latestHistory
            ? `${latestYear}년 환급액 ${formatWon(Number(latestHistory.tax.refund_amount ?? 0))} 기준으로 연말 지출 구조를 점검합니다.`
            : "세무 이력이 들어오면 환급과 지출 구조를 함께 보게 할 수 있습니다.",
      },
    ],
    monthlyRunway: [
      {
        label: "총수입",
        value: formatWon(totals.monthlyIncome),
        width: "100%",
      },
      {
        label: "총지출",
        value: formatWon(totals.monthlyExpense),
        width: `${Math.min(100, Math.max(8, asPercent(totals.monthlyIncome > 0 ? totals.monthlyExpense / totals.monthlyIncome : 0)))}%`,
      },
      {
        label: "저축 + 투자",
        value: formatWon((snapshot.cashflow.expense.저축 ?? 0) + (snapshot.cashflow.expense.투자 ?? 0)),
        width: `${Math.min(100, Math.max(8, asPercent(totals.monthlyIncome > 0 ? ((snapshot.cashflow.expense.저축 ?? 0) + (snapshot.cashflow.expense.투자 ?? 0)) / totals.monthlyIncome : 0)))}%`,
      },
      {
        label: "자유 현금흐름",
        value: formatWon(totals.monthlySurplus),
        width: `${Math.min(100, Math.max(8, asPercent(totals.monthlyIncome > 0 ? Math.max(0, totals.monthlySurplus) / totals.monthlyIncome : 0)))}%`,
      },
    ],
    projectionScenarios: buildSimulationScenarios(
      snapshot.simulation,
      totals.netWorth,
      (snapshot.cashflow.expense.저축 ?? 0) + (snapshot.cashflow.expense.투자 ?? 0),
    ),
    allocation: [
      {
        label: "예적금 / 현금",
        value: formatPercent(totals.assets > 0 ? totals.savings / totals.assets : 0),
        amount: formatWonCompact(totals.savings),
        color: "#2563eb",
      },
      {
        label: "부동산 순자산",
        value: formatPercent(totals.assets > 0 ? totals.realEstateEquity / totals.assets : 0),
        amount: formatWonCompact(totals.realEstateEquity),
        color: "#0f766e",
      },
      {
        label: "투자자산",
        value: formatPercent(totals.assets > 0 ? totals.investments / totals.assets : 0),
        amount: formatWonCompact(totals.investments),
        color: "#7c3aed",
      },
      {
        label: "연금자산",
        value: formatPercent(totals.assets > 0 ? totals.pension / totals.assets : 0),
        amount: formatWonCompact(totals.pension),
        color: "#d97706",
      },
    ],
  };
}

function rowsFromSavings(snapshot: PortfolioSnapshot): FinanceRow[] {
  return snapshot.savings.map((item, index) => ({
    id: `savings-${index}`,
    type: item.type,
    institution: item.institution,
    product: item.product,
    amount: formatWon(item.amount),
    interestRate: item.interest_rate.toFixed(2),
    maturityDate: item.maturity_date || "상시",
  }));
}

function rowsFromRealEstate(snapshot: PortfolioSnapshot): FinanceRow[] {
  return snapshot.real_estate.map((item, index) => ({
    id: `real-estate-${index}`,
    type: item.type,
    location: item.location,
    purchasePrice: formatWon(item.purchase_price),
    marketValue: formatWon(item.market_value),
    loanBalance: formatWon(item.loan_balance),
    monthlyRent: formatWon(item.monthly_rent),
  }));
}

function rowsFromInvestments(snapshot: PortfolioSnapshot): FinanceRow[] {
  return snapshot.investments.map((item, index) => ({
    id: `investment-${index}`,
    type: item.type,
    name: item.name,
    purchasePrice: formatWon(item.purchase_price),
    quantity: String(item.quantity),
    currentPrice: formatWon(item.current_price),
    annualDividend: formatWon(item.annual_dividend),
  }));
}

function rowsFromPension(snapshot: PortfolioSnapshot): FinanceRow[] {
  return snapshot.pension.map((item, index) => ({
    id: `pension-${index}`,
    type: item.type,
    institution: item.institution,
    product: item.product,
    balance: formatWon(item.balance),
    monthlyContribution: formatWon(item.monthly_contribution),
    expectedPayoutAge: `${item.expected_payout_age}`,
  }));
}

function rowsFromLoans(snapshot: PortfolioSnapshot): FinanceRow[] {
  return snapshot.loans.map((item, index) => ({
    id: `loan-${index}`,
    type: item.type,
    institution: item.institution,
    balance: formatWon(item.balance),
    interestRate: item.interest_rate.toFixed(2),
    monthlyPayment: formatWon(item.monthly_payment),
    repaymentType: item.repayment_type,
  }));
}

function rowsFromGoals(snapshot: PortfolioSnapshot): FinanceRow[] {
  return snapshot.goals.map((item, index) => ({
    id: `goal-${index}`,
    name: item.name,
    targetAmount: formatWon(item.target_amount),
    currentAmount: formatWon(item.current_amount),
    monthlyContribution: formatWon(item.monthly_contribution),
    targetDate: item.target_date,
  }));
}

function buildCashflowCards(cashflow: Cashflow): FinanceCard[] {
  const income = sum(Object.values(cashflow.income));
  const expense = sum(Object.values(cashflow.expense));
  return [
    {
      eyebrow: "수입",
      title: "월 총수입",
      value: formatWon(income),
      detail: "현재 월 스냅샷 기준",
      chips: Object.keys(cashflow.income),
    },
    {
      eyebrow: "지출",
      title: "월 총지출",
      value: formatWon(expense),
      detail: "현재 월 스냅샷 기준",
      chips: Object.keys(cashflow.expense),
    },
  ];
}

function buildHistoryCharts(history: PortfolioHistory) {
  const years = Object.keys(history).sort();
  if (!years.length) {
    return [
      {
        title: "연도별 자산 추이",
        description: "세무 이력 데이터가 연결되면 연도별 흐름 차트를 표시합니다.",
      },
    ];
  }
  const latestYear = years.at(-1)!;
  return [
    {
      title: "총급여 추이",
      description: `${years.join(", ")} 연도 데이터 기반 차트 자리`,
    },
    {
      title: "환급 / 결정세액",
      description: `${latestYear}년 환급 ${formatWon(Number(history[latestYear].tax.refund_amount ?? 0))}`,
    },
  ];
}

function buildSimulationControls(simulation: SimulationAssumptions): Extract<FinanceSection, { kind: "simulation-controls" }> {
  return {
    kind: "simulation-controls",
    title: "시뮬레이션 가정값",
    description: "현재 저장된 가정값을 그대로 읽어 와 시나리오 편집 슬롯에 넣었습니다.",
    scenarios: ["보수", "기본", "낙관", "사용자 정의"],
    activeScenario: "사용자 정의",
    assumptions: [
      { label: "예적금 수익률", value: `${simulation.savings_return}`, unit: "%" },
      { label: "투자자산 수익률", value: `${simulation.investment_return}`, unit: "%" },
      { label: "부동산 상승률", value: `${simulation.real_estate_appreciation}`, unit: "%" },
      { label: "물가상승률", value: `${simulation.inflation}`, unit: "%" },
      { label: "기간", value: `${simulation.years}`, unit: "년" },
    ],
  };
}

export function buildFinancePageView(
  slug: FinancePageSlug,
  snapshot: PortfolioSnapshot,
  history: PortfolioHistory,
): FinancePage {
  const totals = computeTotals(snapshot);

  switch (slug) {
    case "savings":
      return {
        slug,
        eyebrow: "Savings",
        title: "예적금 · 현금",
        description: "MongoDB에 저장된 예적금과 현금성 자산을 편집 중심 화면으로 재구성했습니다.",
        badges: [
          { label: `총 예치금액 ${formatWon(totals.savings)}` },
          { label: `평균 금리 ${round(snapshot.savings.reduce((acc, item) => acc + item.interest_rate, 0) / Math.max(1, snapshot.savings.length), 2)}%`, tone: "positive" },
        ],
        heroMetrics: [
          { label: "총 예치금액", value: formatWon(totals.savings), detail: `${snapshot.savings.length}개 상품` },
          { label: "유동성", value: formatPercent(totals.assets > 0 ? totals.savings / totals.assets : 0), detail: "총 자산 대비 비중", tone: "positive" },
        ],
        sections: [
          {
            kind: "editable",
            title: "보유 상품",
            description: "Reflex의 인라인 편집 표를 React 화면으로 이관한 구조입니다.",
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
            rows: rowsFromSavings(snapshot),
            summaryMetrics: [
              { label: "총 예치금액", value: formatWon(totals.savings), detail: "실데이터 기준" },
            ],
          },
        ],
      };
    case "real-estate":
      return {
        slug,
        eyebrow: "Real Estate",
        title: "부동산",
        description: "시가와 대출잔액, 보증금, 임대료를 같은 표에서 읽도록 정리했습니다.",
        badges: [
          { label: `총 시가 ${formatWonCompact(totals.realEstateMarket)}` },
          { label: `순자산 ${formatWonCompact(totals.realEstateEquity)}`, tone: "positive" },
        ],
        heroMetrics: [
          { label: "총 시가", value: formatWonCompact(totals.realEstateMarket), detail: `${snapshot.real_estate.length}개 자산` },
          { label: "순자산가치", value: formatWonCompact(totals.realEstateEquity), detail: "대출과 보증금 차감 후", tone: "positive" },
        ],
        sections: [
          {
            kind: "editable",
            title: "보유 부동산",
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
            rows: rowsFromRealEstate(snapshot),
          },
        ],
      };
    case "investments":
      return {
        slug,
        eyebrow: "Investments",
        title: "투자자산",
        description: "평가금액, 수량, 배당을 한 번에 편집하는 화면입니다.",
        badges: [{ label: `평가금액 ${formatWonCompact(totals.investments)}` }],
        heroMetrics: [
          { label: "평가금액", value: formatWonCompact(totals.investments), detail: `${snapshot.investments.length}개 종목` },
          { label: "연간 배당", value: formatWon(sum(snapshot.investments.map((item) => item.annual_dividend))), detail: "보유 종목 기준", tone: "positive" },
        ],
        sections: [
          {
            kind: "editable",
            title: "보유 종목",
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
            rows: rowsFromInvestments(snapshot),
          },
        ],
      };
    case "pension":
      return {
        slug,
        eyebrow: "Pension",
        title: "연금자산",
        description: "연금은 카드와 편집 표를 같이 배치해 은퇴 현금흐름 관점을 먼저 보여 줍니다.",
        badges: [{ label: `총 연금자산 ${formatWonCompact(totals.pension)}` }],
        heroMetrics: [
          { label: "총 연금자산", value: formatWonCompact(totals.pension), detail: "IRP · 퇴직연금 합계" },
          { label: "월 총 납입액", value: formatWon(sum(snapshot.pension.map((item) => item.monthly_contribution))), detail: "실데이터 기준", tone: "positive" },
        ],
        sections: [
          {
            kind: "cards",
            title: "연금 포지션",
            cards: snapshot.pension.map((item) => ({
              eyebrow: item.type,
              title: item.product || item.institution,
              value: formatWon(item.balance),
              detail: `월 납입 ${formatWon(item.monthly_contribution)} · 수령 ${item.expected_payout_age}세`,
              chips: item.type.includes("국민연금") ? ["자산 합산 제외"] : undefined,
            })),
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
            rows: rowsFromPension(snapshot),
          },
        ],
      };
    case "loans":
      return {
        slug,
        eyebrow: "Loans",
        title: "대출 · 부채",
        description: "위험 신호를 카드에 먼저 끌어올리고, 아래 표에서 금리와 상환방식을 정리합니다.",
        badges: [{ label: `총 대출잔액 ${formatWonCompact(totals.loans)}`, tone: "warning" }],
        heroMetrics: [
          { label: "총 대출잔액", value: formatWonCompact(totals.loans), detail: `${snapshot.loans.length}건`, tone: "warning" },
          { label: "가중평균 이자율", value: `${round(totals.weightedLoanRate, 2)}%`, detail: "잔액 가중 평균" },
        ],
        sections: [
          {
            kind: "cards",
            title: "부채 포지션",
            cards: buildLoanCards(snapshot.loans),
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
            rows: rowsFromLoans(snapshot),
          },
        ],
      };
    case "cashflow":
      return {
        slug,
        eyebrow: "Cashflow",
        title: "월별 현금흐름",
        description: "월 스냅샷을 기반으로 수입, 지출, 잉여금 구조를 나눠서 보여 줍니다.",
        badges: [{ label: `월 잉여금 ${formatWon(totals.monthlySurplus)}`, tone: "positive" }],
        heroMetrics: [
          { label: "월 총수입", value: formatWon(totals.monthlyIncome), detail: "현재 월 기준" },
          { label: "월 총지출", value: formatWon(totals.monthlyExpense), detail: "현재 월 기준" },
          { label: "월 잉여금", value: formatWon(totals.monthlySurplus), detail: "수입 − 지출", tone: "positive" },
        ],
        sections: [
          {
            kind: "cards",
            title: "수입 · 지출",
            cards: buildCashflowCards(snapshot.cashflow),
          },
          {
            kind: "chart-grid",
            title: "시각화",
            charts: [
              { title: "누적 현금흐름", description: `월 잉여금 ${formatWon(totals.monthlySurplus)} 기준 차트 자리` },
              { title: "지출 비중", description: `지출 카테고리 ${Object.keys(snapshot.cashflow.expense).length}개`, tone: "accent" },
            ],
          },
        ],
      };
    case "simulation":
      return {
        slug,
        eyebrow: "Simulation",
        title: "자산 성장 시뮬레이션",
        description: "저장된 가정값을 시뮬레이션 컨트롤과 결과 슬롯에 그대로 반영했습니다.",
        badges: [{ label: "사용자 정의" }],
        heroMetrics: buildSimulationScenarios(
          snapshot.simulation,
          totals.netWorth,
          (snapshot.cashflow.expense.저축 ?? 0) + (snapshot.cashflow.expense.투자 ?? 0),
        ).map((scenario) => ({
          label: scenario.label,
          value: scenario.value,
          detail: scenario.assumption,
          tone: scenario.tone === "positive" ? "positive" : undefined,
        })),
        sections: [
          buildSimulationControls(snapshot.simulation),
          {
            kind: "chart-grid",
            title: "연도별 자산 추이",
            charts: [
              { title: "자산 성장 곡선", description: `${snapshot.simulation.years}년 시뮬레이션 결과 자리`, tone: "accent" },
            ],
          },
        ],
      };
    case "goals":
      return {
        slug,
        eyebrow: "Goals",
        title: "목표관리",
        description: "목표 진행률 카드와 편집 표를 분리해, 상태 확인과 수정 작업을 나눴습니다.",
        badges: [{ label: `${snapshot.goals.length}개 목표` }],
        heroMetrics: [
          { label: "월 목표 납입액", value: formatWon(sum(snapshot.goals.map((item) => item.monthly_contribution))), detail: "모든 목표 합산", tone: "positive" },
        ],
        sections: [
          {
            kind: "cards",
            title: "목표 진행률",
            cards: buildGoalCards(snapshot.goals),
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
            rows: rowsFromGoals(snapshot),
          },
        ],
      };
    case "history":
      return {
        slug,
        eyebrow: "History",
        title: "연도별 이력",
        description: "세무 이력은 metrics와 차트 슬롯으로 분리해 연도별 비교에 맞춘 화면으로 옮겼습니다.",
        badges: [{ label: `${Object.keys(history).length}개 연도` }],
        sections: [
          {
            kind: "metrics",
            title: "최근 세무 요약",
            metrics: buildHistoryMetrics(history),
          },
          {
            kind: "chart-grid",
            title: "연도별 흐름",
            charts: buildHistoryCharts(history),
          },
        ],
      };
    default:
      return {
        slug,
        eyebrow: "Portfolio",
        title: slug,
        description: "데이터를 화면으로 변환하지 못했습니다.",
        sections: [],
      };
  }
}
