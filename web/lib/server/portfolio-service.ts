import { type PortfolioLoadResponse, type PortfolioSnapshot } from "@/lib/api/contracts";
import {
  loadPortfolioFromPython,
  savePortfolioToPython,
} from "@/lib/server/python-bridge";

export async function loadPortfolio(): Promise<PortfolioLoadResponse> {
  return loadPortfolioFromPython();
}

export async function savePortfolio(snapshot: PortfolioSnapshot): Promise<PortfolioLoadResponse> {
  return savePortfolioToPython(snapshot);
}
