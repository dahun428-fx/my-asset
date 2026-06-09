import {
  type PortfolioLoadResponse,
  type PortfolioSaveResponse,
  type PortfolioSnapshot,
  parsePortfolioLoadResponse,
  parsePortfolioSaveRequest,
} from "@/lib/api/contracts";

export type PortfolioRouteDeps = {
  loadPortfolio: () => Promise<PortfolioLoadResponse>;
  savePortfolio: (snapshot: PortfolioSnapshot) => Promise<PortfolioLoadResponse>;
  now: () => Date;
};

function json(body: unknown, init?: ResponseInit): Response {
  return new Response(JSON.stringify(body), {
    ...init,
    headers: {
      "content-type": "application/json",
      ...init?.headers,
    },
  });
}

export async function handlePortfolioGet(
  _request: Request,
  deps: PortfolioRouteDeps,
): Promise<Response> {
  const payload = parsePortfolioLoadResponse(await deps.loadPortfolio());
  return json(payload, { status: 200 });
}

export async function handlePortfolioPut(
  request: Request,
  deps: PortfolioRouteDeps,
): Promise<Response> {
  try {
    const body = parsePortfolioSaveRequest(await request.json());
    const persisted = parsePortfolioLoadResponse(await deps.savePortfolio(body.snapshot));
    const response: PortfolioSaveResponse = {
      ...persisted,
      savedAt: deps.now().toISOString(),
    };
    return json(response, { status: 200 });
  } catch (error) {
    const message = error instanceof Error ? error.message : "Invalid request";
    return json({ error: message }, { status: 400 });
  }
}
