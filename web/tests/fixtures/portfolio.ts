import type {
  PortfolioHistory,
  PortfolioLoadResponse,
  PortfolioSnapshot,
} from "@/lib/api/contracts";

export const samplePortfolioSnapshot: PortfolioSnapshot = {
  savings: [
    {
      type: "정기예금",
      institution: "테스트은행",
      product: "테스트 적금",
      amount: 1000000,
      interest_rate: 3.2,
      maturity_date: "2027-12-31",
      note: "",
      _meta: {},
    },
  ],
  real_estate: [
    {
      type: "아파트",
      location: "서울",
      acquired_date: "2020-01-01",
      purchase_price: 500000000,
      market_value: 650000000,
      deposit_received: 0,
      monthly_rent: 0,
      loan_balance: 120000000,
      note: "",
      _meta: {},
    },
  ],
  investments: [
    {
      type: "ETF",
      name: "KODEX 200",
      purchase_date: "2024-01-01",
      purchase_price: 32000,
      quantity: 10,
      current_price: 35000,
      annual_dividend: 12000,
      note: "",
      _meta: {},
    },
  ],
  pension: [
    {
      type: "개인형 IRP",
      institution: "테스트증권",
      product: "IRP",
      balance: 5000000,
      monthly_contribution: 300000,
      expected_payout_age: 65,
      note: "",
      _meta: {},
    },
  ],
  loans: [
    {
      type: "주택담보대출",
      institution: "테스트은행",
      principal: 200000000,
      balance: 180000000,
      interest_rate: 3.9,
      monthly_payment: 900000,
      repayment_type: "원리금균등",
      maturity_date: "2040-01-01",
      acquired_date: "2020-01-01",
      credit_limit: 0,
      is_owner_resident: true,
      maturity_years: 20,
      note: "",
      _meta: {},
    },
  ],
  cashflow: {
    income: {
      급여: 4000000,
      이자수입: 50000,
    },
    expense: {
      주거비: 900000,
      저축: 700000,
    },
  },
  simulation: {
    savings_return: 3.5,
    investment_return: 6.5,
    real_estate_appreciation: 2.5,
    inflation: 2.1,
    years: 25,
  },
  goals: [
    {
      name: "은퇴자금",
      target_amount: 1000000000,
      current_amount: 25000000,
      monthly_contribution: 700000,
      target_date: "2055-12-31",
      _meta: {},
    },
  ],
};

export const samplePortfolioHistory: PortfolioHistory = {
  "2025": {
    company: "테스트회사",
    period: "2025.01.01~2025.12.31",
    income: {
      salary: 50000000,
      bonus: 10000000,
      tax_free_meal: 1200000,
      total: 61200000,
    },
    deductions: {
      national_pension: 2000000,
      health_insurance: 1500000,
      employment_insurance: 250000,
    },
    spending: {
      credit_card: 10000000,
      debit_card: 2000000,
      cash_receipt: 500000,
      total: 12500000,
    },
    expenses: {
      insurance_premium: 800000,
      medical: 300000,
      donation: 100000,
    },
    tax: {
      determined: 700000,
      refund_amount: 120000,
      smb_youth_reduction: 0,
    },
    note: "",
  },
};

export const samplePortfolioLoadResponse: PortfolioLoadResponse = {
  snapshot: samplePortfolioSnapshot,
  history: samplePortfolioHistory,
};
