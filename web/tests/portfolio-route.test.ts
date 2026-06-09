import { describe, expect, it, vi } from "vitest";

import {
  handlePortfolioGet,
  handlePortfolioPut,
} from "@/lib/server/portfolio-route";
import {
  samplePortfolioLoadResponse,
  samplePortfolioSnapshot,
} from "@/tests/fixtures/portfolio";

describe("portfolio route handlers", () => {
  it("returns the typed read contract on GET", async () => {
    const response = await handlePortfolioGet(
      new Request("http://localhost/api/portfolio"),
      {
        loadPortfolio: async () => samplePortfolioLoadResponse,
        savePortfolio: async () => {
          throw new Error("savePortfolio should not be called");
        },
        now: () => new Date("2026-06-08T00:00:00.000Z"),
      },
    );

    expect(response.status).toBe(200);
    expect(response.headers.get("content-type")).toContain("application/json");
    await expect(response.json()).resolves.toEqual(samplePortfolioLoadResponse);
  });

  it("validates request bodies before saving", async () => {
    const savePortfolio = vi.fn();

    const response = await handlePortfolioPut(
      new Request("http://localhost/api/portfolio", {
        method: "PUT",
        headers: {
          "content-type": "application/json",
        },
        body: JSON.stringify({
          snapshot: {
            ...samplePortfolioSnapshot,
            goals: "not-an-array",
          },
        }),
      }),
      {
        loadPortfolio: async () => samplePortfolioLoadResponse,
        savePortfolio,
        now: () => new Date("2026-06-08T00:00:00.000Z"),
      },
    );

    expect(savePortfolio).not.toHaveBeenCalled();
    expect(response.status).toBe(400);
    await expect(response.json()).resolves.toMatchObject({
      error: expect.stringMatching(/goals/i),
    });
  });

  it("persists the snapshot and returns save metadata", async () => {
    const savePortfolio = vi.fn(async () => samplePortfolioLoadResponse);

    const response = await handlePortfolioPut(
      new Request("http://localhost/api/portfolio", {
        method: "PUT",
        headers: {
          "content-type": "application/json",
        },
        body: JSON.stringify({
          snapshot: samplePortfolioSnapshot,
        }),
      }),
      {
        loadPortfolio: async () => samplePortfolioLoadResponse,
        savePortfolio,
        now: () => new Date("2026-06-08T12:34:56.000Z"),
      },
    );

    expect(savePortfolio).toHaveBeenCalledWith(samplePortfolioSnapshot);
    expect(response.status).toBe(200);
    await expect(response.json()).resolves.toEqual({
      snapshot: samplePortfolioSnapshot,
      history: samplePortfolioLoadResponse.history,
      savedAt: "2026-06-08T12:34:56.000Z",
    });
  });
});
