import { describe, expect, it } from "vitest";

import {
  buildDashboardPolicyContext,
  evaluateProblemSignals,
  evaluateRecommendedActions,
} from "@/lib/dashboard-policy";
import { samplePortfolioSnapshot } from "@/tests/fixtures/portfolio";

function createPolicyContext(overrides?: {
  snapshot?: typeof samplePortfolioSnapshot;
  totals?: Partial<Parameters<typeof buildDashboardPolicyContext>[1]>;
}) {
  const snapshot = overrides?.snapshot ?? samplePortfolioSnapshot;
  const totals = {
    savings: 1_000_000,
    monthlyExpense: 1_600_000,
    monthlySurplus: 2_450_000,
    ...overrides?.totals,
  };

  return buildDashboardPolicyContext(snapshot, totals);
}

describe("dashboard policy", () => {
  it("flags low liquidity and recommends an emergency buffer for the sample snapshot", () => {
    const context = createPolicyContext();
    const signals = evaluateProblemSignals(context);
    const actions = evaluateRecommendedActions(context, signals);

    expect(signals).toEqual(
      expect.arrayContaining([
        expect.objectContaining({
          title: "현금성 자산이 생활비 1개월 미만입니다",
          severity: "high",
        }),
      ]),
    );
    expect(actions[0]).toMatchObject({
      title: "비상금 버퍼를 먼저 확보하세요",
      priority: "primary",
    });
  });

  it("prioritizes high-interest debt repayment ahead of liquidity when expensive debt exists", () => {
    const context = createPolicyContext({
      snapshot: {
        ...samplePortfolioSnapshot,
        loans: samplePortfolioSnapshot.loans.map((loan, index) =>
          index === 0 ? { ...loan, interest_rate: 6.8 } : loan,
        ),
      },
    });
    const signals = evaluateProblemSignals(context);
    const actions = evaluateRecommendedActions(context, signals);

    expect(signals).toEqual(
      expect.arrayContaining([
        expect.objectContaining({
          title: "고금리 부채가 있어 우선 상환 검토가 필요합니다",
        }),
      ]),
    );
    expect(actions[0]).toMatchObject({
      title: "금리 6% 이상 부채부터 우선 상환하세요",
      priority: "primary",
    });
  });

  it("falls back to maintenance and long-term allocation when there are no active warnings", () => {
    const context = createPolicyContext({
      totals: {
        savings: 9_000_000,
        monthlyExpense: 2_000_000,
        monthlySurplus: 1_200_000,
      },
    });
    const signals = evaluateProblemSignals(context);
    const actions = evaluateRecommendedActions(context, signals);

    expect(signals).toEqual([]);
    expect(actions[0]).toMatchObject({
      title: "현재 자산 운영 전략을 유지하세요",
      priority: "primary",
    });
    expect(actions[1]).toMatchObject({
      title: "남는 현금을 목표 자금이나 장기 투자로 배치하세요",
      priority: "secondary",
    });
  });
});
