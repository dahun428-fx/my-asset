import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";

import { DashboardPage } from "@/components/dashboard/DashboardPage";
import { buildDashboardViewModel } from "@/lib/portfolio-view-model";
import { samplePortfolioHistory, samplePortfolioSnapshot } from "@/tests/fixtures/portfolio";

describe("DashboardPage", () => {
  it("explains the product role and information hierarchy at a glance", () => {
    const model = buildDashboardViewModel(samplePortfolioSnapshot, samplePortfolioHistory);

    render(<DashboardPage model={model} />);

    expect(screen.getByText("개인 자산 운영 보드")).toBeInTheDocument();
    expect(
      screen.getByText("순자산, 현금흐름, 부채를 한 화면에서 보고 다음 재무 행동을 결정합니다."),
    ).toBeInTheDocument();
    expect(screen.getByRole("heading", { level: 3, name: "현재 상태" })).toBeInTheDocument();
    expect(screen.getByRole("heading", { level: 3, name: "문제 신호" })).toBeInTheDocument();
    expect(screen.getByRole("heading", { level: 3, name: "지금 할 일" })).toBeInTheDocument();
    expect(screen.getByRole("heading", { level: 3, name: "판단 근거" })).toBeInTheDocument();
  });

  it("shows actionable problem signals and a primary recommended action", () => {
    const model = buildDashboardViewModel(samplePortfolioSnapshot, samplePortfolioHistory);

    render(<DashboardPage model={model} />);

    expect(
      screen.getByText("현금성 자산이 생활비 1개월 미만입니다"),
    ).toBeInTheDocument();
    expect(
      screen.getByText("비상금 버퍼를 먼저 확보하세요"),
    ).toBeInTheDocument();
    expect(
      screen.getByText("예상치 못한 지출에 대응할 현금성 자산이 부족합니다."),
    ).toBeInTheDocument();
  });
});
