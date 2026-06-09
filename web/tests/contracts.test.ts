import { describe, expect, it } from "vitest";

import {
  parsePortfolioLoadResponse,
  parsePortfolioSaveRequest,
} from "@/lib/api/contracts";
import {
  samplePortfolioHistory,
  samplePortfolioLoadResponse,
  samplePortfolioSnapshot,
} from "@/tests/fixtures/portfolio";

describe("portfolio contracts", () => {
  it("accepts the full read contract including history", () => {
    const parsed = parsePortfolioLoadResponse(samplePortfolioLoadResponse);

    expect(parsed.snapshot).toEqual(samplePortfolioSnapshot);
    expect(parsed.history).toEqual(samplePortfolioHistory);
  });

  it("accepts the mutable snapshot only for save", () => {
    const parsed = parsePortfolioSaveRequest({
      snapshot: samplePortfolioSnapshot,
    });

    expect(parsed.snapshot.simulation.years).toBe(25);
    expect(parsed.snapshot.loans[0]?.balance).toBe(180000000);
  });

  it("rejects payloads that try to write history", () => {
    expect(() =>
      parsePortfolioSaveRequest({
        snapshot: samplePortfolioSnapshot,
        history: samplePortfolioHistory,
      }),
    ).toThrow(/history/i);
  });

  it("rejects malformed cashflow records", () => {
    expect(() =>
      parsePortfolioLoadResponse({
        snapshot: {
          ...samplePortfolioSnapshot,
          cashflow: {
            income: { 급여: "4000000" },
            expense: {},
          },
        },
        history: samplePortfolioHistory,
      }),
    ).toThrow(/cashflow/i);
  });
});
