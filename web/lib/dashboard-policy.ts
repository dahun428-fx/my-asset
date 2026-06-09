import type { PortfolioSnapshot } from "@/lib/api/contracts";

export type ProblemSignal = {
  title: string;
  detail: string;
  severity: "high" | "medium" | "low";
};

export type RecommendedAction = {
  title: string;
  detail: string;
  priority: "primary" | "secondary";
};

export type DashboardPolicyTotals = {
  savings: number;
  monthlyExpense: number;
  monthlySurplus: number;
};

export type DashboardPolicyContext = {
  snapshot: PortfolioSnapshot;
  totals: DashboardPolicyTotals;
  hasMonthlyDeficit: boolean;
  hasHighRateLoan: boolean;
  monthlyGoalContribution: number;
  liquidityMonths: number;
};

type SignalPolicy = {
  id: string;
  severity: ProblemSignal["severity"];
  matches: (context: DashboardPolicyContext) => boolean;
  create: () => Pick<ProblemSignal, "title" | "detail">;
};

type ActionPolicy = {
  id: string;
  priority: RecommendedAction["priority"];
  matches: (
    context: DashboardPolicyContext,
    signals: ProblemSignal[],
    selectedActions: RecommendedAction[],
  ) => boolean;
  create: () => Pick<RecommendedAction, "title" | "detail">;
};

export const DASHBOARD_SIGNAL_POLICY: SignalPolicy[] = [
  {
    id: "monthly-deficit",
    severity: "high",
    matches: (context) => context.hasMonthlyDeficit,
    create: () => ({
      title: "이번 달 지출이 수입을 초과하고 있습니다",
      detail: "현재는 자산 증식보다 현금흐름 정상화가 우선입니다.",
    }),
  },
  {
    id: "high-rate-debt",
    severity: "high",
    matches: (context) => context.hasHighRateLoan,
    create: () => ({
      title: "고금리 부채가 있어 우선 상환 검토가 필요합니다",
      detail: "금리 6% 이상 대출은 현금 보유보다 먼저 정리할 가능성이 큽니다.",
    }),
  },
  {
    id: "liquidity-critical",
    severity: "high",
    matches: (context) => context.liquidityMonths < 1,
    create: () => ({
      title: "현금성 자산이 생활비 1개월 미만입니다",
      detail: "예상치 못한 지출에 대응할 안전 버퍼가 부족합니다.",
    }),
  },
  {
    id: "liquidity-warning",
    severity: "medium",
    matches: (context) => context.liquidityMonths >= 1 && context.liquidityMonths < 3,
    create: () => ({
      title: "비상금 버퍼가 충분하지 않습니다",
      detail: "현금성 자산을 생활비 3개월 수준까지 늘리는 것이 좋습니다.",
    }),
  },
  {
    id: "goal-contribution-gap",
    severity: "high",
    matches: (context) =>
      context.totals.monthlySurplus > 0 && context.monthlyGoalContribution > context.totals.monthlySurplus,
    create: () => ({
      title: "현재 잉여금으로는 목표 납입을 유지하기 어렵습니다",
      detail: "목표 납입과 실제 월 여력이 맞지 않습니다.",
    }),
  },
];

export const DASHBOARD_ACTION_POLICY: ActionPolicy[] = [
  {
    id: "fix-monthly-deficit",
    priority: "primary",
    matches: (context) => context.hasMonthlyDeficit,
    create: () => ({
      title: "이번 달 지출 항목을 먼저 조정하세요",
      detail: "현재는 자산 증식보다 현금흐름 정상화가 우선입니다.",
    }),
  },
  {
    id: "repay-high-rate-debt",
    priority: "primary",
    matches: (context) => context.hasHighRateLoan,
    create: () => ({
      title: "금리 6% 이상 부채부터 우선 상환하세요",
      detail: "예적금 수익률보다 차입 비용이 높아 보유보다 상환이 유리합니다.",
    }),
  },
  {
    id: "build-emergency-buffer",
    priority: "primary",
    matches: (context) => context.liquidityMonths < 1,
    create: () => ({
      title: "비상금 버퍼를 먼저 확보하세요",
      detail: "예상치 못한 지출에 대응할 현금성 자산이 부족합니다.",
    }),
  },
  {
    id: "resize-goal-contributions",
    priority: "primary",
    matches: (context) =>
      context.monthlyGoalContribution > context.totals.monthlySurplus,
    create: () => ({
      title: "목표 납입액을 현재 잉여금 수준에 맞게 조정하세요",
      detail: "지금 구조로는 목표를 유지해도 실제 지속이 어렵습니다.",
    }),
  },
  {
    id: "maintain-plan",
    priority: "primary",
    matches: () => true,
    create: () => ({
      title: "현재 자산 운영 전략을 유지하세요",
      detail: "큰 이상 신호가 없어 현재 구조를 유지하며 세부 조정만 해도 됩니다.",
    }),
  },
  {
    id: "high-rate-debt-secondary",
    priority: "secondary",
    matches: (context, _signals, selectedActions) =>
      context.hasHighRateLoan &&
      !selectedActions.some((action) => action.title.includes("부채")),
    create: () => ({
      title: "고금리 부채 상환 우선순위를 다시 점검하세요",
      detail: "가장 비용이 높은 부채부터 상환 순서를 정하면 효율이 좋아집니다.",
    }),
  },
  {
    id: "liquidity-secondary",
    priority: "secondary",
    matches: (context) => context.liquidityMonths < 3,
    create: () => ({
      title: "현금성 자산 버퍼를 생활비 3개월 수준까지 늘리세요",
      detail: "유동성 부족은 다른 재무 판단보다 먼저 막아야 합니다.",
    }),
  },
  {
    id: "goal-secondary",
    priority: "secondary",
    matches: (context) =>
      context.monthlyGoalContribution > context.totals.monthlySurplus,
    create: () => ({
      title: "목표 납입 우선순위를 다시 정하세요",
      detail: "모든 목표를 동시에 유지하기보다 중요한 목표부터 남겨야 합니다.",
    }),
  },
  {
    id: "allocate-surplus",
    priority: "secondary",
    matches: (_context, signals) => signals.length === 0,
    create: () => ({
      title: "남는 현금을 목표 자금이나 장기 투자로 배치하세요",
      detail: "현재는 여유 현금이 남아 있어 운영 자금 이상은 전략 배치가 필요합니다.",
    }),
  },
];

export function buildDashboardPolicyContext(
  snapshot: PortfolioSnapshot,
  totals: DashboardPolicyTotals,
): DashboardPolicyContext {
  const monthlyGoalContribution = snapshot.goals.reduce(
    (sum, goal) => sum + goal.monthly_contribution,
    0,
  );
  const liquidityMonths = totals.monthlyExpense > 0 ? totals.savings / totals.monthlyExpense : 0;

  return {
    snapshot,
    totals,
    hasMonthlyDeficit: totals.monthlySurplus < 0,
    hasHighRateLoan: snapshot.loans.some((loan) => loan.interest_rate >= 6),
    monthlyGoalContribution,
    liquidityMonths,
  };
}

export function evaluateProblemSignals(context: DashboardPolicyContext): ProblemSignal[] {
  return DASHBOARD_SIGNAL_POLICY
    .filter((policy) => policy.matches(context))
    .map((policy) => ({
      severity: policy.severity,
      ...policy.create(),
    }))
    .slice(0, 3);
}

export function evaluateRecommendedActions(
  context: DashboardPolicyContext,
  signals: ProblemSignal[],
): RecommendedAction[] {
  const selectedActions: RecommendedAction[] = [];

  for (const policy of DASHBOARD_ACTION_POLICY) {
    if (!policy.matches(context, signals, selectedActions)) {
      continue;
    }

    selectedActions.push({
      priority: policy.priority,
      ...policy.create(),
    });

    if (selectedActions.length === 3) {
      break;
    }
  }

  return selectedActions;
}
