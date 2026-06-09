export type SavingsEntry = {
  type: string;
  institution: string;
  product: string;
  amount: number;
  interest_rate: number;
  maturity_date: string;
  note: string;
  _meta?: Record<string, unknown>;
};

export type RealEstateEntry = {
  type: string;
  location: string;
  acquired_date: string;
  purchase_price: number;
  market_value: number;
  deposit_received: number;
  monthly_rent: number;
  loan_balance: number;
  note: string;
  _meta?: Record<string, unknown>;
};

export type InvestmentEntry = {
  type: string;
  name: string;
  purchase_date: string;
  purchase_price: number;
  quantity: number;
  current_price: number;
  annual_dividend: number;
  note: string;
  _meta?: Record<string, unknown>;
};

export type PensionEntry = {
  type: string;
  institution: string;
  product: string;
  balance: number;
  monthly_contribution: number;
  expected_payout_age: number;
  note: string;
  _meta?: Record<string, unknown>;
};

export type LoanEntry = {
  type: string;
  institution: string;
  principal: number;
  balance: number;
  interest_rate: number;
  monthly_payment: number;
  repayment_type: string;
  maturity_date: string;
  acquired_date?: string;
  credit_limit?: number;
  is_owner_resident?: boolean;
  maturity_years?: number | null;
  note: string;
  _meta?: Record<string, unknown>;
};

export type GoalEntry = {
  name: string;
  target_amount: number;
  current_amount: number;
  monthly_contribution: number;
  target_date: string;
  _meta?: Record<string, unknown>;
};

export type Cashflow = {
  income: Record<string, number>;
  expense: Record<string, number>;
};

export type SimulationAssumptions = {
  savings_return: number;
  investment_return: number;
  real_estate_appreciation: number;
  inflation: number;
  years: number;
};

export type PortfolioSnapshot = {
  savings: SavingsEntry[];
  real_estate: RealEstateEntry[];
  investments: InvestmentEntry[];
  pension: PensionEntry[];
  loans: LoanEntry[];
  cashflow: Cashflow;
  simulation: SimulationAssumptions;
  goals: GoalEntry[];
};

export type HistoryYear = {
  company: string;
  period: string;
  income: Record<string, number>;
  deductions: Record<string, number>;
  spending: Record<string, number>;
  expenses: Record<string, number>;
  tax: Record<string, number>;
  note: string;
};

export type PortfolioHistory = Record<string, HistoryYear>;

export type PortfolioLoadResponse = {
  snapshot: PortfolioSnapshot;
  history: PortfolioHistory;
};

export type PortfolioSaveRequest = {
  snapshot: PortfolioSnapshot;
};

export type PortfolioSaveResponse = PortfolioLoadResponse & {
  savedAt: string;
};

function fail(path: string, message: string): never {
  throw new Error(`${path}: ${message}`);
}

function isRecord(value: unknown): value is Record<string, unknown> {
  return typeof value === "object" && value !== null && !Array.isArray(value);
}

function expectRecord(value: unknown, path: string): Record<string, unknown> {
  if (!isRecord(value)) {
    fail(path, "expected object");
  }
  return value;
}

function expectString(value: unknown, path: string): string {
  if (typeof value !== "string") {
    fail(path, "expected string");
  }
  return value;
}

function expectNumber(value: unknown, path: string): number {
  if (typeof value !== "number" || Number.isNaN(value)) {
    fail(path, "expected number");
  }
  return value;
}

function expectBoolean(value: unknown, path: string): boolean {
  if (typeof value !== "boolean") {
    fail(path, "expected boolean");
  }
  return value;
}

function expectOptionalNumber(value: unknown, path: string): number | undefined {
  if (value === undefined) {
    return undefined;
  }
  return expectNumber(value, path);
}

function expectOptionalBoolean(value: unknown, path: string): boolean | undefined {
  if (value === undefined) {
    return undefined;
  }
  return expectBoolean(value, path);
}

function expectOptionalString(value: unknown, path: string): string | undefined {
  if (value === undefined) {
    return undefined;
  }
  return expectString(value, path);
}

function expectMeta(value: unknown, path: string): Record<string, unknown> | undefined {
  if (value === undefined) {
    return undefined;
  }
  return expectRecord(value, path);
}

function expectArray<T>(
  value: unknown,
  path: string,
  parser: (entry: unknown, index: number) => T,
): T[] {
  if (!Array.isArray(value)) {
    fail(path, "expected array");
  }
  return value.map((entry, index) => parser(entry, index));
}

function expectNumberRecord(value: unknown, path: string): Record<string, number> {
  const record = expectRecord(value, path);
  return Object.fromEntries(
    Object.entries(record).map(([key, entryValue]) => {
      if (typeof entryValue !== "number" || Number.isNaN(entryValue)) {
        fail(`${path}.${key}`, "expected number");
      }
      return [key, entryValue];
    }),
  );
}

function parseSavingsEntry(value: unknown, index: number): SavingsEntry {
  const entry = expectRecord(value, `snapshot.savings[${index}]`);
  return {
    type: expectString(entry.type, `snapshot.savings[${index}].type`),
    institution: expectString(entry.institution, `snapshot.savings[${index}].institution`),
    product: expectString(entry.product, `snapshot.savings[${index}].product`),
    amount: expectNumber(entry.amount, `snapshot.savings[${index}].amount`),
    interest_rate: expectNumber(entry.interest_rate, `snapshot.savings[${index}].interest_rate`),
    maturity_date: expectString(entry.maturity_date, `snapshot.savings[${index}].maturity_date`),
    note: expectString(entry.note, `snapshot.savings[${index}].note`),
    _meta: expectMeta(entry._meta, `snapshot.savings[${index}]._meta`),
  };
}

function parseRealEstateEntry(value: unknown, index: number): RealEstateEntry {
  const entry = expectRecord(value, `snapshot.real_estate[${index}]`);
  return {
    type: expectString(entry.type, `snapshot.real_estate[${index}].type`),
    location: expectString(entry.location, `snapshot.real_estate[${index}].location`),
    acquired_date: expectString(entry.acquired_date, `snapshot.real_estate[${index}].acquired_date`),
    purchase_price: expectNumber(entry.purchase_price, `snapshot.real_estate[${index}].purchase_price`),
    market_value: expectNumber(entry.market_value, `snapshot.real_estate[${index}].market_value`),
    deposit_received: expectNumber(entry.deposit_received, `snapshot.real_estate[${index}].deposit_received`),
    monthly_rent: expectNumber(entry.monthly_rent, `snapshot.real_estate[${index}].monthly_rent`),
    loan_balance: expectNumber(entry.loan_balance, `snapshot.real_estate[${index}].loan_balance`),
    note: expectString(entry.note, `snapshot.real_estate[${index}].note`),
    _meta: expectMeta(entry._meta, `snapshot.real_estate[${index}]._meta`),
  };
}

function parseInvestmentEntry(value: unknown, index: number): InvestmentEntry {
  const entry = expectRecord(value, `snapshot.investments[${index}]`);
  return {
    type: expectString(entry.type, `snapshot.investments[${index}].type`),
    name: expectString(entry.name, `snapshot.investments[${index}].name`),
    purchase_date: expectString(entry.purchase_date, `snapshot.investments[${index}].purchase_date`),
    purchase_price: expectNumber(entry.purchase_price, `snapshot.investments[${index}].purchase_price`),
    quantity: expectNumber(entry.quantity, `snapshot.investments[${index}].quantity`),
    current_price: expectNumber(entry.current_price, `snapshot.investments[${index}].current_price`),
    annual_dividend: expectNumber(entry.annual_dividend, `snapshot.investments[${index}].annual_dividend`),
    note: expectString(entry.note, `snapshot.investments[${index}].note`),
    _meta: expectMeta(entry._meta, `snapshot.investments[${index}]._meta`),
  };
}

function parsePensionEntry(value: unknown, index: number): PensionEntry {
  const entry = expectRecord(value, `snapshot.pension[${index}]`);
  return {
    type: expectString(entry.type, `snapshot.pension[${index}].type`),
    institution: expectString(entry.institution, `snapshot.pension[${index}].institution`),
    product: expectString(entry.product, `snapshot.pension[${index}].product`),
    balance: expectNumber(entry.balance, `snapshot.pension[${index}].balance`),
    monthly_contribution: expectNumber(entry.monthly_contribution, `snapshot.pension[${index}].monthly_contribution`),
    expected_payout_age: expectNumber(entry.expected_payout_age, `snapshot.pension[${index}].expected_payout_age`),
    note: expectString(entry.note, `snapshot.pension[${index}].note`),
    _meta: expectMeta(entry._meta, `snapshot.pension[${index}]._meta`),
  };
}

function parseLoanEntry(value: unknown, index: number): LoanEntry {
  const entry = expectRecord(value, `snapshot.loans[${index}]`);
  return {
    type: expectString(entry.type, `snapshot.loans[${index}].type`),
    institution: expectString(entry.institution, `snapshot.loans[${index}].institution`),
    principal: expectNumber(entry.principal, `snapshot.loans[${index}].principal`),
    balance: expectNumber(entry.balance, `snapshot.loans[${index}].balance`),
    interest_rate: expectNumber(entry.interest_rate, `snapshot.loans[${index}].interest_rate`),
    monthly_payment: expectNumber(entry.monthly_payment, `snapshot.loans[${index}].monthly_payment`),
    repayment_type: expectString(entry.repayment_type, `snapshot.loans[${index}].repayment_type`),
    maturity_date: expectString(entry.maturity_date, `snapshot.loans[${index}].maturity_date`),
    acquired_date: expectOptionalString(entry.acquired_date, `snapshot.loans[${index}].acquired_date`),
    credit_limit: expectOptionalNumber(entry.credit_limit, `snapshot.loans[${index}].credit_limit`),
    is_owner_resident: expectOptionalBoolean(
      entry.is_owner_resident,
      `snapshot.loans[${index}].is_owner_resident`,
    ),
    maturity_years:
      entry.maturity_years === null
        ? null
        : expectOptionalNumber(entry.maturity_years, `snapshot.loans[${index}].maturity_years`),
    note: expectString(entry.note, `snapshot.loans[${index}].note`),
    _meta: expectMeta(entry._meta, `snapshot.loans[${index}]._meta`),
  };
}

function parseGoalEntry(value: unknown, index: number): GoalEntry {
  const entry = expectRecord(value, `snapshot.goals[${index}]`);
  return {
    name: expectString(entry.name, `snapshot.goals[${index}].name`),
    target_amount: expectNumber(entry.target_amount, `snapshot.goals[${index}].target_amount`),
    current_amount: expectNumber(entry.current_amount, `snapshot.goals[${index}].current_amount`),
    monthly_contribution: expectNumber(entry.monthly_contribution, `snapshot.goals[${index}].monthly_contribution`),
    target_date: expectString(entry.target_date, `snapshot.goals[${index}].target_date`),
    _meta: expectMeta(entry._meta, `snapshot.goals[${index}]._meta`),
  };
}

function parseCashflow(value: unknown, path: string): Cashflow {
  const cashflow = expectRecord(value, path);
  return {
    income: expectNumberRecord(cashflow.income, `${path}.income`),
    expense: expectNumberRecord(cashflow.expense, `${path}.expense`),
  };
}

function parseSimulation(value: unknown, path: string): SimulationAssumptions {
  const simulation = expectRecord(value, path);
  return {
    savings_return: expectNumber(simulation.savings_return, `${path}.savings_return`),
    investment_return: expectNumber(simulation.investment_return, `${path}.investment_return`),
    real_estate_appreciation: expectNumber(
      simulation.real_estate_appreciation,
      `${path}.real_estate_appreciation`,
    ),
    inflation: expectNumber(simulation.inflation, `${path}.inflation`),
    years: expectNumber(simulation.years, `${path}.years`),
  };
}

function parseHistoryYear(value: unknown, year: string): HistoryYear {
  const entry = expectRecord(value, `history.${year}`);
  return {
    company: expectString(entry.company, `history.${year}.company`),
    period: expectString(entry.period, `history.${year}.period`),
    income: expectNumberRecord(entry.income, `history.${year}.income`),
    deductions: expectNumberRecord(entry.deductions, `history.${year}.deductions`),
    spending: expectNumberRecord(entry.spending, `history.${year}.spending`),
    expenses: expectNumberRecord(entry.expenses, `history.${year}.expenses`),
    tax: expectNumberRecord(entry.tax, `history.${year}.tax`),
    note: expectString(entry.note, `history.${year}.note`),
  };
}

export function parsePortfolioSnapshot(value: unknown): PortfolioSnapshot {
  const snapshot = expectRecord(value, "snapshot");
  return {
    savings: expectArray(snapshot.savings, "snapshot.savings", parseSavingsEntry),
    real_estate: expectArray(snapshot.real_estate, "snapshot.real_estate", parseRealEstateEntry),
    investments: expectArray(snapshot.investments, "snapshot.investments", parseInvestmentEntry),
    pension: expectArray(snapshot.pension, "snapshot.pension", parsePensionEntry),
    loans: expectArray(snapshot.loans, "snapshot.loans", parseLoanEntry),
    cashflow: parseCashflow(snapshot.cashflow, "snapshot.cashflow"),
    simulation: parseSimulation(snapshot.simulation, "snapshot.simulation"),
    goals: expectArray(snapshot.goals, "snapshot.goals", parseGoalEntry),
  };
}

export function parsePortfolioHistory(value: unknown): PortfolioHistory {
  const history = expectRecord(value, "history");
  return Object.fromEntries(
    Object.entries(history).map(([year, entry]) => [year, parseHistoryYear(entry, year)]),
  );
}

export function parsePortfolioLoadResponse(value: unknown): PortfolioLoadResponse {
  const response = expectRecord(value, "response");
  return {
    snapshot: parsePortfolioSnapshot(response.snapshot),
    history: parsePortfolioHistory(response.history),
  };
}

export function parsePortfolioSaveRequest(value: unknown): PortfolioSaveRequest {
  const request = expectRecord(value, "request");
  if ("history" in request) {
    fail("request.history", "history is read-only");
  }
  return {
    snapshot: parsePortfolioSnapshot(request.snapshot),
  };
}
