import { describe, expect, it } from "vitest";

import { samplePortfolioHistory, samplePortfolioSnapshot } from "@/tests/fixtures/portfolio";
import {
  buildDashboardViewModel,
  buildFinancePageView,
  formatPercent,
  formatWon,
  formatWonCompact,
} from "@/lib/portfolio-view-model";

describe("portfolio view model", () => {
  it("formats currency and percentages for Korean finance views", () => {
    expect(formatWon(1234567)).toBe("₩1,234,567");
    expect(formatWonCompact(476350000)).toBe("₩4.8억");
    expect(formatPercent(0.2743)).toBe("27.4%");
  });

  it("builds dashboard metrics from the live portfolio snapshot", () => {
    const model = buildDashboardViewModel(samplePortfolioSnapshot, samplePortfolioHistory);

    expect(model.heroValue).toBe("₩4.8억");
    expect(model.heroMetrics[0]).toMatchObject({
      label: "총 자산",
      value: "₩6.6억",
    });
    expect(model.heroMetrics[1]).toMatchObject({
      label: "총 부채",
      value: "₩1.8억",
    });
    expect(model.dashboardMetrics).toEqual(
      expect.arrayContaining([
        expect.objectContaining({
          label: "월 잉여금",
          value: "₩2,450,000",
        }),
      ]),
    );
    expect(model.projectionScenarios[0].value).toBe("₩9.6억");
  });

  it("prioritizes high-interest debt repayment when the snapshot includes expensive loans", () => {
    const snapshot = {
      ...samplePortfolioSnapshot,
      loans: samplePortfolioSnapshot.loans.map((loan, index) =>
        index === 0 ? { ...loan, interest_rate: 6.8 } : loan,
      ),
    };

    const model = buildDashboardViewModel(snapshot, samplePortfolioHistory);

    expect(model.problemSignals).toEqual(
      expect.arrayContaining([
        expect.objectContaining({
          title: "고금리 부채가 있어 우선 상환 검토가 필요합니다",
          severity: "high",
        }),
      ]),
    );
    expect(model.recommendedActions[0]).toMatchObject({
      title: "금리 6% 이상 부채부터 우선 상환하세요",
      priority: "primary",
    });
  });

  it("maps the savings page from snapshot rows instead of static placeholders", () => {
    const page = buildFinancePageView("savings", samplePortfolioSnapshot, samplePortfolioHistory);
    const editableSection = page.sections.find((section) => section.kind === "editable");

    expect(page.title).toBe("예적금 · 현금");
    expect(page.heroMetrics?.[0]).toMatchObject({
      label: "총 예치금액",
      value: "₩1,000,000",
    });
    expect(editableSection && "rows" in editableSection ? editableSection.rows[0] : undefined).toMatchObject({
      institution: "테스트은행",
      amount: "₩1,000,000",
    });
  });

  it("computes goals progress and history detail from live data", () => {
    const goalsPage = buildFinancePageView("goals", samplePortfolioSnapshot, samplePortfolioHistory);
    const historyPage = buildFinancePageView("history", samplePortfolioSnapshot, samplePortfolioHistory);
    const goalCards = goalsPage.sections.find((section) => section.kind === "cards");
    const historyMetrics = historyPage.sections.find((section) => section.kind === "metrics");

    expect(goalCards && "cards" in goalCards ? goalCards.cards[0].progress : undefined).toMatchObject({
      label: "목표 진행률",
      value: 3,
    });
    expect(historyMetrics && "metrics" in historyMetrics ? historyMetrics.metrics[0] : undefined).toMatchObject({
      label: "기준 연도",
      value: "2025",
    });
  });
});
