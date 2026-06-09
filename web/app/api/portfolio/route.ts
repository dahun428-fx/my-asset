import { handlePortfolioGet, handlePortfolioPut } from "@/lib/server/portfolio-route";
import { loadPortfolio, savePortfolio } from "@/lib/server/portfolio-service";

const deps = {
  loadPortfolio,
  savePortfolio,
  now: () => new Date(),
};

export async function GET(request: Request): Promise<Response> {
  return handlePortfolioGet(request, deps);
}

export async function PUT(request: Request): Promise<Response> {
  return handlePortfolioPut(request, deps);
}
