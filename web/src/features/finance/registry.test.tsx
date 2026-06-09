import { renderToStaticMarkup } from "react-dom/server";
import { describe, expect, it } from "vitest";

import { FinancePageRenderer } from "../../components/finance/finance-page";
import { financePageRegistry, financePageSlugs, getFinancePage } from "./registry";

describe("finance registry", () => {
  it("exposes every migrated domain slug", () => {
    expect(financePageSlugs).toEqual([
      "savings",
      "real-estate",
      "investments",
      "pension",
      "loans",
      "cashflow",
      "simulation",
      "goals",
      "history",
    ]);

    expect(Object.keys(financePageRegistry)).toHaveLength(9);
  });

  it("renders a title and at least one section for every page", () => {
    for (const slug of financePageSlugs) {
      const page = getFinancePage(slug);
      const markup = renderToStaticMarkup(<FinancePageRenderer page={page} />);

      expect(page.title.length).toBeGreaterThan(0);
      expect(page.sections.length).toBeGreaterThan(0);
      expect(markup).toMatch(new RegExp(page.title));
    }
  });

  it("preserves key domain cues from the Reflex screens", () => {
    const loanMarkup = renderToStaticMarkup(<FinancePageRenderer page={getFinancePage("loans")} />);
    const goalMarkup = renderToStaticMarkup(<FinancePageRenderer page={getFinancePage("goals")} />);

    expect(loanMarkup).toMatch(/고금리/);
    expect(loanMarkup).toMatch(/세대주 · 공제 가능성 점검/);
    expect(goalMarkup).toMatch(/목표 진행률/);
    expect(goalMarkup).toMatch(/목표 편집/);
  });
});
