"""Central State — 자산·부채·현금흐름·시뮬·목표 + history. MongoDB(db.py) 백엔드."""

from __future__ import annotations

from datetime import datetime
from typing import Any

import plotly.graph_objects as go
import reflex as rx

from . import backend, charts, trust
from .styles import won
from ai.llm import OpenAICompatibleAdapter
from ai.persistence import JsonlTraceStore
from ai.system import HarnessSystem

# 시뮬레이션 기본 가정값 (DB에 값이 없을 때 fallback)
_DEFAULT_SIMULATION = {
    "savings_return": 3.5,
    "investment_return": 7.0,
    "real_estate_appreciation": 3.0,
    "inflation": 2.5,
    "years": 30,
}

# 시뮬레이션 시나리오 프리셋 (app.py와 동일)
_SCENARIO_PRESETS = {
    "보수": {"savings_return": 2.0, "investment_return": 5.0, "real_estate_appreciation": 1.5, "inflation": 3.0},
    "기본": {"savings_return": 3.5, "investment_return": 7.0, "real_estate_appreciation": 3.0, "inflation": 2.5},
    "낙관": {"savings_return": 4.5, "investment_return": 10.0, "real_estate_appreciation": 5.0, "inflation": 2.0},
}

# 신규 행 기본값 (app.py 컬럼과 일치)
_DEFAULT_ROWS = {
    "savings": {"type": "정기예금", "institution": "", "product": "", "amount": 0, "interest_rate": 0.0, "maturity_date": "", "note": ""},
    "real_estate": {"type": "아파트", "location": "", "acquired_date": "", "purchase_price": 0, "market_value": 0, "deposit_received": 0, "monthly_rent": 0, "loan_balance": 0, "note": ""},
    "investments": {"type": "주식", "name": "", "purchase_date": "", "purchase_price": 0, "quantity": 0, "current_price": 0, "annual_dividend": 0, "note": ""},
    "pension": {"type": "개인형 IRP", "institution": "", "product": "", "balance": 0, "monthly_contribution": 0, "expected_payout_age": 65, "note": ""},
    "loans": {"type": "신용대출", "institution": "", "principal": 0, "balance": 0, "interest_rate": 0.0, "monthly_payment": 0, "repayment_type": "원리금균등", "maturity_date": "", "note": ""},
    "goals": {"name": "", "target_amount": 0, "current_amount": 0, "monthly_contribution": 0, "target_date": ""},
}

# 도메인별 숫자 필드 타입 (입력값 coercion용; 미지정 필드는 문자열로 보존)
_FIELD_TYPES = {
    "savings": {"amount": int, "interest_rate": float},
    "real_estate": {"purchase_price": int, "market_value": int, "deposit_received": int, "monthly_rent": int, "loan_balance": int},
    "investments": {"purchase_price": int, "quantity": int, "current_price": int, "annual_dividend": int},
    "pension": {"balance": int, "monthly_contribution": int, "expected_payout_age": int},
    "loans": {"principal": int, "balance": int, "interest_rate": float, "monthly_payment": int, "credit_limit": int, "maturity_years": int},
    "goals": {"target_amount": int, "current_amount": int, "monthly_contribution": int},
}


_HARNESS_SYSTEM = HarnessSystem(llm_adapter=OpenAICompatibleAdapter.from_env())
_TRACE_STORE = JsonlTraceStore()


def _to_int(value) -> int:
    if value in ("", None):
        return 0
    try:
        return int(float(value))
    except (ValueError, TypeError):
        return 0


def _to_float(value) -> float:
    if value in ("", None):
        return 0.0
    try:
        return float(value)
    except (ValueError, TypeError):
        return 0.0


def _coerce(domain: str, field: str, value):
    """편집 입력값을 도메인/필드 타입에 맞게 변환. 숫자 아닌 필드는 문자열 보존."""
    t = _FIELD_TYPES.get(domain, {}).get(field)
    if t is int:
        return _to_int(value)
    if t is float:
        return _to_float(value)
    return value


def _today_str() -> str:
    """오늘 날짜 ``YYYY-MM-DD`` (신뢰도 스탬프용). 테스트에서 monkeypatch 가능."""
    return datetime.now().strftime("%Y-%m-%d")


# 신뢰도 요약에서 스캔하는 자산·부채 도메인 (목표는 제외 — 자산/부채 신뢰에 집중)
_TRUST_DOMAIN_LABELS = {
    "savings": "예적금",
    "real_estate": "부동산",
    "investments": "투자자산",
    "pension": "연금자산",
    "loans": "대출",
}


def _edit_row(rows: list, domain: str, idx: int, field: str, value) -> bool:
    """한 행의 필드를 편집하고 사용자 편집을 '확인됨'으로 스탬프한다.

    반환값은 편집 성공 여부(범위 내 idx). 6개 도메인 update_* 가 공유한다.
    """
    if 0 <= idx < len(rows):
        rows[idx][field] = _coerce(domain, field, value)
        trust.stamp_field_meta(rows[idx], field, trust.CONFIRMED, _today_str())
        return True
    return False


class State(rx.State):
    """앱 전역 상태. 데이터는 load_from_db()로 MongoDB에서 지연 로드."""

    # ─── 데이터 (초기엔 빈 값; load_from_db에서 채움) ───
    savings: list[dict] = []
    real_estate: list[dict] = []
    investments: list[dict] = []
    pension: list[dict] = []
    loans: list[dict] = []
    cashflow: dict = {"income": {}, "expense": {}}
    simulation: dict = dict(_DEFAULT_SIMULATION)
    goals: list[dict] = []
    history_data: dict = {}

    # ─── 로드 상태 ───
    loaded: bool = False
    connection_error: str = ""

    # ─── UI 상태 ───
    unsaved: bool = False
    last_saved_seconds_ago: int = 0
    sim_scenario: str = "사용자 정의"
    theme_mode: str = "light"  # light | dark | system
    onboarding_dismissed: bool = False
    drawer_open: bool = False  # xs/sm 햄버거 drawer
    assistant_open: bool = False
    assistant_input: str = ""
    assistant_session_id: str = "portfolio-main"
    assistant_messages: list[dict] = []
    assistant_pending_proposal: dict = {}

    @rx.event
    def cycle_theme(self):
        order = {"light": "dark", "dark": "system", "system": "light"}
        self.theme_mode = order.get(self.theme_mode, "light")

    @rx.event
    def dismiss_onboarding(self):
        self.onboarding_dismissed = True

    @rx.event
    def show_onboarding(self):
        self.onboarding_dismissed = False

    @rx.event
    def toggle_drawer(self):
        self.drawer_open = not self.drawer_open

    @rx.event
    def close_drawer(self):
        self.drawer_open = False

    @rx.event
    def toggle_assistant(self):
        self.assistant_open = not self.assistant_open

    @rx.event
    def close_assistant(self):
        self.assistant_open = False

    @rx.event
    def set_assistant_input(self, value: str):
        self.assistant_input = value

    def _snapshot_payload(self) -> dict[str, Any]:
        return {
            "savings": self.savings,
            "real_estate": self.real_estate,
            "investments": self.investments,
            "pension": self.pension,
            "loans": self.loans,
            "cashflow": self.cashflow,
            "simulation": self.simulation,
            "goals": self.goals,
            "history_data": self.history_data,
        }

    def _apply_snapshot_payload(self, snapshot: dict[str, Any]) -> None:
        self.savings = snapshot.get("savings", self.savings)
        self.real_estate = snapshot.get("real_estate", self.real_estate)
        self.investments = snapshot.get("investments", self.investments)
        self.pension = snapshot.get("pension", self.pension)
        self.loans = snapshot.get("loans", self.loans)
        self.cashflow = snapshot.get("cashflow", self.cashflow)
        self.simulation = snapshot.get("simulation", self.simulation)
        self.goals = snapshot.get("goals", self.goals)

    def _append_assistant_message(self, role: str, content: str, kind: str, status: str = "") -> None:
        self.assistant_messages.append(
            {
                "role": role,
                "content": content,
                "kind": kind,
                "status": status,
            }
        )

    def _run_assistant_message(self, message: str) -> None:
        if not message.strip():
            return
        self._append_assistant_message("user", message, "message")
        result = _HARNESS_SYSTEM.handle(
            self._snapshot_payload(),
            message,
            session_id=self.assistant_session_id,
            current_year=datetime.now().year,
        )
        if result.mode == "write":
            self.assistant_pending_proposal = result.metadata.get("proposal") or {}
            if result.metadata.get("status") == "applied":
                self._apply_snapshot_payload(result.snapshot)
                self.assistant_pending_proposal = {}
                self.unsaved = True
            elif result.metadata.get("status") == "rejected":
                self.assistant_pending_proposal = {}
        self._append_assistant_message(
            "assistant",
            result.response,
            result.mode,
            result.metadata.get("status", ""),
        )
        self.assistant_open = True

    @rx.event
    def send_assistant_message(self):
        message = self.assistant_input.strip()
        if not message:
            return
        self.assistant_input = ""
        self._run_assistant_message(message)

    @rx.event
    def assistant_quick_prompt(self, message: str):
        self._run_assistant_message(message)

    @rx.event
    def assistant_approve(self):
        self._run_assistant_message("승인")

    @rx.event
    def assistant_reject(self):
        self._run_assistant_message("취소")

    # ─── 데이터 로드/저장 (MongoDB) ───
    @rx.event
    def load_from_db(self):
        """페이지 진입 시 1회 MongoDB에서 데이터 로드. 실패해도 앱은 빈 상태로 렌더."""
        if self.loaded:
            return
        try:
            data = backend.get_data()
            seed = _today_str()
            self.savings = trust.normalize_meta(data.get("savings", []), seed)
            self.real_estate = trust.normalize_meta(data.get("real_estate", []), seed)
            self.investments = trust.normalize_meta(data.get("investments", []), seed)
            self.pension = trust.normalize_meta(data.get("pension", []), seed)
            self.loans = trust.normalize_meta(data.get("loans", []), seed)
            self.cashflow = data.get("cashflow", {"income": {}, "expense": {}})
            self.simulation = {**_DEFAULT_SIMULATION, **data.get("simulation", {})}
            self.goals = data.get("goals", [])
            self.history_data = backend.get_history()
            self.loaded = True
            self.connection_error = ""
        except Exception as e:  # noqa: BLE001 — 연결 실패 등 모든 예외를 배너로 surface
            self.connection_error = f"데이터를 불러오지 못했습니다: {e}"

    @rx.event
    def reload_from_db(self):
        """DB에서 강제로 다시 읽기."""
        self.loaded = False
        return State.load_from_db

    @rx.event
    def save(self):
        """현재 상태를 MongoDB에 저장."""
        data = {
            "savings": self.savings,
            "real_estate": self.real_estate,
            "investments": self.investments,
            "pension": self.pension,
            "loans": self.loans,
            "cashflow": self.cashflow,
            "simulation": self.simulation,
            "goals": self.goals,
        }
        try:
            backend.save_data(data)
            self.unsaved = False
            self.last_saved_seconds_ago = 0
            return rx.toast.success("저장 완료")
        except Exception as e:  # noqa: BLE001
            return rx.toast.error(f"저장 실패: {e}")

    @rx.event
    def mark_dirty(self):
        self.unsaved = True

    # ─── CRUD: 자산/부채/목표 (도메인별 행 추가·수정·삭제) ───
    @rx.event
    def add_savings(self):
        self.savings.append(dict(_DEFAULT_ROWS["savings"]))
        self.unsaved = True

    @rx.event
    def update_savings(self, idx: int, field: str, value):
        if _edit_row(self.savings, "savings", idx, field, value):
            self.unsaved = True

    @rx.event
    def delete_savings(self, idx: int):
        if 0 <= idx < len(self.savings):
            del self.savings[idx]
            self.unsaved = True

    @rx.event
    def add_real_estate(self):
        self.real_estate.append(dict(_DEFAULT_ROWS["real_estate"]))
        self.unsaved = True

    @rx.event
    def update_real_estate(self, idx: int, field: str, value):
        if _edit_row(self.real_estate, "real_estate", idx, field, value):
            self.unsaved = True

    @rx.event
    def delete_real_estate(self, idx: int):
        if 0 <= idx < len(self.real_estate):
            del self.real_estate[idx]
            self.unsaved = True

    @rx.event
    def add_investments(self):
        self.investments.append(dict(_DEFAULT_ROWS["investments"]))
        self.unsaved = True

    @rx.event
    def update_investments(self, idx: int, field: str, value):
        if _edit_row(self.investments, "investments", idx, field, value):
            self.unsaved = True

    @rx.event
    def delete_investments(self, idx: int):
        if 0 <= idx < len(self.investments):
            del self.investments[idx]
            self.unsaved = True

    @rx.event
    def add_pension(self):
        self.pension.append(dict(_DEFAULT_ROWS["pension"]))
        self.unsaved = True

    @rx.event
    def update_pension(self, idx: int, field: str, value):
        if _edit_row(self.pension, "pension", idx, field, value):
            self.unsaved = True

    @rx.event
    def delete_pension(self, idx: int):
        if 0 <= idx < len(self.pension):
            del self.pension[idx]
            self.unsaved = True

    @rx.event
    def add_loans(self):
        self.loans.append(dict(_DEFAULT_ROWS["loans"]))
        self.unsaved = True

    @rx.event
    def update_loans(self, idx: int, field: str, value):
        if _edit_row(self.loans, "loans", idx, field, value):
            self.unsaved = True

    @rx.event
    def delete_loans(self, idx: int):
        if 0 <= idx < len(self.loans):
            del self.loans[idx]
            self.unsaved = True

    @rx.event
    def add_goals(self):
        self.goals.append(dict(_DEFAULT_ROWS["goals"]))
        self.unsaved = True

    @rx.event
    def update_goals(self, idx: int, field: str, value):
        if _edit_row(self.goals, "goals", idx, field, value):
            self.unsaved = True

    @rx.event
    def delete_goals(self, idx: int):
        if 0 <= idx < len(self.goals):
            del self.goals[idx]
            self.unsaved = True

    # ─── 신뢰도 요약 (오늘 화면 신뢰도 패널 소비용) ───
    @rx.var
    def trust_issues(self) -> list[dict]:
        """자산·부채 전반의 누락/오래됨/미확인 필드를 도메인·필드·상태·라벨로 수집."""
        today = _today_str()
        issues: list[dict] = []
        for domain in _TRUST_DOMAIN_LABELS:  # 단일 출처 + 안정 순서
            rows = getattr(self, domain)
            for row in rows:
                fields = set(trust.REQUIRED_FIELDS.get(domain, [])) | set(
                    row.get("_meta", {}).keys()
                )
                for field in sorted(fields):  # set 순회 비결정성 제거
                    status = trust.field_status(domain, row, field, today)
                    if status in (trust.MISSING, trust.STALE, trust.UNCONFIRMED):
                        issues.append(
                            {
                                "domain": domain,
                                "field": field,
                                "status": status,
                                "label": f"{_TRUST_DOMAIN_LABELS.get(domain, domain)}·{field}",
                            }
                        )
        return issues

    @rx.var
    def trust_missing_count(self) -> int:
        return sum(1 for x in self.trust_issues if x["status"] == trust.MISSING)

    @rx.var
    def trust_stale_count(self) -> int:
        return sum(1 for x in self.trust_issues if x["status"] == trust.STALE)

    @rx.var
    def trust_unconfirmed_count(self) -> int:
        return sum(1 for x in self.trust_issues if x["status"] == trust.UNCONFIRMED)

    # ─── 현금흐름 입력 (key별 수입/지출 금액) ───
    @rx.event
    def set_income(self, key: str, value):
        self.cashflow["income"][key] = _to_int(value)
        self.unsaved = True

    @rx.event
    def set_expense(self, key: str, value):
        self.cashflow["expense"][key] = _to_int(value)
        self.unsaved = True

    # ─── 시뮬레이션 가정값 + 시나리오 프리셋 ───
    @rx.event
    def set_sim(self, field: str, value):
        if field == "years":
            self.simulation[field] = _to_int(value)
        else:
            self.simulation[field] = _to_float(value)
        self.sim_scenario = "사용자 정의"
        self.unsaved = True

    @rx.event
    def set_scenario(self, name: str):
        preset = _SCENARIO_PRESETS.get(name)
        self.sim_scenario = name
        if preset:
            self.simulation = {**self.simulation, **preset}
            self.unsaved = True

    # ─── 합계 ───
    @rx.var
    def total_savings(self) -> int:
        return sum(int(s.get("amount", 0) or 0) for s in self.savings)

    @rx.var
    def total_real_estate_value(self) -> int:
        return sum(int(r.get("market_value", 0) or 0) for r in self.real_estate)

    @rx.var
    def total_real_estate_equity(self) -> int:
        return sum(
            int(r.get("market_value", 0) or 0) - int(r.get("loan_balance", 0) or 0)
            for r in self.real_estate
        )

    @rx.var
    def total_investments(self) -> int:
        return sum(
            int(i.get("quantity", 0) or 0) * int(i.get("current_price", 0) or 0)
            for i in self.investments
        )

    @rx.var
    def total_pension(self) -> int:
        return sum(int(p.get("balance", 0) or 0) for p in self.pension)

    @rx.var
    def total_loans(self) -> int:
        return sum(int(l.get("balance", 0) or 0) for l in self.loans)

    @rx.var
    def total_assets_gross(self) -> int:
        return (
            self.total_savings
            + self.total_real_estate_value
            + self.total_investments
            + self.total_pension
        )

    @rx.var
    def net_worth(self) -> int:
        return self.total_assets_gross - self.total_loans

    @rx.var
    def debt_ratio_pct(self) -> float:
        if self.total_assets_gross == 0:
            return 0.0
        return self.total_loans / self.total_assets_gross * 100

    @rx.var
    def total_income(self) -> int:
        return sum(int(v or 0) for v in self.cashflow.get("income", {}).values())

    @rx.var
    def total_expense(self) -> int:
        return sum(int(v or 0) for v in self.cashflow.get("expense", {}).values())

    @rx.var
    def monthly_surplus(self) -> int:
        return self.total_income - self.total_expense

    @rx.var
    def savings_rate_pct(self) -> float:
        if self.total_income == 0:
            return 0.0
        return self.monthly_surplus / self.total_income * 100

    # ─── 포맷된 ₩ 문자열 (Reflex Var는 int() 캐스팅이 안 되므로 State에서 포맷) ───
    @rx.var
    def won_total_savings(self) -> str:
        return f"₩{self.total_savings:,}"

    @rx.var
    def won_total_real_estate_value(self) -> str:
        return f"₩{self.total_real_estate_value:,}"

    @rx.var
    def won_total_real_estate_equity(self) -> str:
        return f"₩{self.total_real_estate_equity:,}"

    @rx.var
    def won_total_investments(self) -> str:
        return f"₩{self.total_investments:,}"

    @rx.var
    def won_total_pension(self) -> str:
        return f"₩{self.total_pension:,}"

    @rx.var
    def won_total_loans(self) -> str:
        return f"₩{self.total_loans:,}"

    @rx.var
    def won_total_assets_gross(self) -> str:
        return f"₩{self.total_assets_gross:,}"

    @rx.var
    def won_net_worth(self) -> str:
        return f"₩{self.net_worth:,}"

    @rx.var
    def won_total_income(self) -> str:
        return f"₩{self.total_income:,}"

    @rx.var
    def won_total_expense(self) -> str:
        return f"₩{self.total_expense:,}"

    @rx.var
    def won_monthly_surplus(self) -> str:
        return f"₩{self.monthly_surplus:,}"

    @rx.var
    def won_annual_surplus(self) -> str:
        return f"₩{self.monthly_surplus * 12:,}"

    @rx.var
    def debt_ratio_str(self) -> str:
        return f"{self.debt_ratio_pct:.1f}%"

    @rx.var
    def savings_rate_str(self) -> str:
        return f"{self.savings_rate_pct:.1f}%"

    # ─── M단위 축약 vars (큰 숫자 가독성 — Hero metric용) ───
    @staticmethod
    def _short_won(n: int) -> str:
        """₩XXX,XXX → ₩XXX.XM 형식. 1억(₩100M) 이상부터 축약."""
        if abs(n) >= 100_000_000:
            return f"₩{n / 100_000_000:.1f}억"
        if abs(n) >= 10_000_000:
            return f"₩{n / 10_000_000:.1f}천만"
        return f"₩{n:,}"

    @rx.var
    def won_total_assets_gross_short(self) -> str:
        return State._short_won(self.total_assets_gross)

    @rx.var
    def won_total_loans_short(self) -> str:
        return State._short_won(self.total_loans)

    @rx.var
    def won_net_worth_short(self) -> str:
        return State._short_won(self.net_worth)

    # ─── 마이너스통장 사용률 (R03/R04 알림 기반) ───
    @rx.var
    def credit_line_usage_pct(self) -> float:
        for loan in self.loans:
            if loan.get("type") == "마이너스통장":
                limit = loan.get("credit_limit", 0) or 0
                balance = loan.get("balance", 0) or 0
                if limit > 0:
                    return balance / limit * 100
        return 0.0

    @rx.var
    def credit_line_usage_str(self) -> str:
        if self.credit_line_usage_pct == 0:
            return "—"
        return f"{self.credit_line_usage_pct:.0f}%"

    # ─── 가중평균 이자율 ───
    @rx.var
    def weighted_avg_loan_rate(self) -> float:
        total = self.total_loans
        if total == 0:
            return 0.0
        weighted = sum(
            (l.get("balance", 0) or 0) * (l.get("interest_rate", 0) or 0)
            for l in self.loans
        )
        return weighted / total

    @rx.var
    def weighted_avg_loan_rate_str(self) -> str:
        return f"{self.weighted_avg_loan_rate:.2f}%"

    # ─── 월 총 상환액 ───
    @rx.var
    def monthly_loan_payment(self) -> int:
        return sum(int(l.get("monthly_payment", 0) or 0) for l in self.loans)

    @rx.var
    def won_monthly_loan_payment(self) -> str:
        return f"₩{self.monthly_loan_payment:,}"

    # ─── 월 이자수입 추정 (적금 기반) ───
    @rx.var
    def estimated_monthly_interest(self) -> int:
        return int(sum(
            (s.get("amount", 0) or 0) * (s.get("interest_rate", 0) or 0) / 100 / 12
            for s in self.savings
        ))

    @rx.var
    def won_estimated_monthly_interest(self) -> str:
        return f"₩{self.estimated_monthly_interest:,}"

    # ─── 월 임대수입 합계 ───
    @rx.var
    def total_monthly_rent(self) -> int:
        return sum(int(r.get("monthly_rent", 0) or 0) for r in self.real_estate)

    @rx.var
    def won_total_monthly_rent(self) -> str:
        return f"₩{self.total_monthly_rent:,}"

    # ─── 부동산 평가차익 ───
    @rx.var
    def real_estate_appreciation(self) -> int:
        return sum(
            int(r.get("market_value", 0) or 0) - int(r.get("purchase_price", 0) or 0)
            for r in self.real_estate
        )

    @rx.var
    def won_real_estate_appreciation(self) -> str:
        return f"₩{self.real_estate_appreciation:,}"

    # ─── 투자 매수금액·손익·수익률 ───
    @rx.var
    def total_investment_cost(self) -> int:
        return sum(
            int(i.get("quantity", 0) or 0) * int(i.get("purchase_price", 0) or 0)
            for i in self.investments
        )

    @rx.var
    def won_total_investment_cost(self) -> str:
        return f"₩{self.total_investment_cost:,}"

    @rx.var
    def investment_profit(self) -> int:
        return self.total_investments - self.total_investment_cost

    @rx.var
    def won_investment_profit(self) -> str:
        return f"₩{self.investment_profit:,}"

    @rx.var
    def investment_return_rate(self) -> float:
        if self.total_investment_cost == 0:
            return 0.0
        return self.investment_profit / self.total_investment_cost * 100

    @rx.var
    def investment_return_rate_str(self) -> str:
        return f"{self.investment_return_rate:+.2f}%"

    # ─── 연간 배당 ───
    @rx.var
    def annual_dividend(self) -> int:
        return sum(int(i.get("annual_dividend", 0) or 0) for i in self.investments)

    @rx.var
    def won_annual_dividend(self) -> str:
        return f"₩{self.annual_dividend:,}"

    # ─── 연금 월 납입 합계 ───
    @rx.var
    def monthly_pension_contribution(self) -> int:
        return sum(int(p.get("monthly_contribution", 0) or 0) for p in self.pension)

    @rx.var
    def won_monthly_pension_contribution(self) -> str:
        return f"₩{self.monthly_pension_contribution:,}"

    @rx.var
    def annual_pension_contribution(self) -> int:
        return self.monthly_pension_contribution * 12

    @rx.var
    def won_annual_pension_contribution(self) -> str:
        return f"₩{self.annual_pension_contribution:,}"

    # ─── 알림 (R03/R04/R15 기반 critical 카운트) ───
    @rx.var
    def alert_count(self) -> int:
        n = 0
        # R03: 마이너스통장 70% 이상
        if self.credit_line_usage_pct >= 70:
            n += 1
        # R15: 주담대 본인명의·세대주·만기15+ 충족 시 정보 알림
        for loan in self.loans:
            if loan.get("type") == "주택담보대출" and loan.get("is_owner_resident"):
                n += 1
                break
        # 부채비율 50% 초과
        if self.debt_ratio_pct > 50:
            n += 1
        # 저축률 10% 미만
        if 0 < self.savings_rate_pct < 10:
            n += 1
        return n

    # ─── History (read-only) ───
    @rx.var
    def history(self) -> dict:
        return self.history_data

    @rx.var
    def has_assistant_messages(self) -> bool:
        return len(self.assistant_messages) > 0

    @rx.var
    def has_assistant_pending_proposal(self) -> bool:
        return bool(self.assistant_pending_proposal)

    @rx.var
    def assistant_provider_status(self) -> str:
        return _HARNESS_SYSTEM.llm_adapter.adapter_name()

    @rx.var
    def assistant_provider_health(self) -> str:
        return _HARNESS_SYSTEM.llm_adapter.health_status()

    @rx.var
    def assistant_prompt_versions(self) -> str:
        return (
            f"read:{_HARNESS_SYSTEM.reader.prompt_asset.version} / "
            f"write:{_HARNESS_SYSTEM.writer.prompt_asset.version}"
        )

    @rx.var
    def assistant_pending_summary(self) -> str:
        if not self.assistant_pending_proposal:
            return ""
        label = self.assistant_pending_proposal.get("target_label", "항목")
        old_raw = self.assistant_pending_proposal.get("old_value", 0)
        new_raw = self.assistant_pending_proposal.get("new_value", 0)
        if isinstance(old_raw, float):
            if "기간" in label:
                old_value = f"{int(old_raw)}년"
            else:
                old_value = f"{old_raw:.1f}%"
        else:
            old_value = won(int(old_raw or 0))
        if isinstance(new_raw, float):
            if "기간" in label:
                new_value = f"{int(new_raw)}년"
            else:
                new_value = f"{new_raw:.1f}%"
        else:
            new_value = won(int(new_raw or 0))
        return f"{label}: {old_value} -> {new_value}"

    @rx.var
    def assistant_trace_items(self) -> list[dict]:
        rows = _TRACE_STORE.list_recent(limit=8, session_id=self.assistant_session_id)
        return [
            {
                "event_type": row.get("event_type", ""),
                "created_at": row.get("created_at", ""),
                "summary": str(row.get("payload", {}))[:140],
            }
            for row in reversed(rows)
        ]

    # ─── 순자산 proxy 추이 (history 기반, dashboard hero sparkline) ───
    @rx.var
    def _net_worth_proxy(self) -> tuple[list[int], list[int]]:
        h = self.history_data
        cum, xs, ys = 0, [], []
        for y in sorted(h.keys()):
            d = h[y]
            income = d.get("income", {}).get("total", 0)
            spending = d.get("spending", {}).get("total", 0)
            tax = d.get("tax", {}).get("determined", 0)
            cum += max(0, income - spending - tax)
            xs.append(int(y))
            ys.append(cum)
        return xs, ys

    @rx.var
    def has_net_worth_proxy(self) -> bool:
        return len(self._net_worth_proxy[0]) > 1

    @rx.var
    def net_worth_sparkline_figure(self) -> go.Figure:
        xs, ys = self._net_worth_proxy
        return charts.sparkline_figure(xs, ys)

    @rx.var
    def net_worth_delta_label(self) -> str:
        xs, ys = self._net_worth_proxy
        if len(ys) < 2 or ys[0] == 0:
            return "자산 − 부채 합계"
        return f"누적 흑자 +₩{ys[-1] - ys[0]:,} (지난 {len(ys)}년)"

    # ─── 현금흐름 항목 (foreach용 타입 명시 list) ───
    @rx.var
    def income_items(self) -> list[tuple[str, int]]:
        return [(k, int(v or 0)) for k, v in self.cashflow.get("income", {}).items()]

    @rx.var
    def expense_items(self) -> list[tuple[str, int]]:
        return [(k, int(v or 0)) for k, v in self.cashflow.get("expense", {}).items()]

    # ─── 카드 display (콤마 포맷 + 플래그 사전 계산) ───
    @rx.var
    def loans_display(self) -> list[dict]:
        rows = []
        for l in self.loans:
            bal = int(l.get("balance", 0) or 0)
            mp = int(l.get("monthly_payment", 0) or 0)
            rate = l.get("interest_rate", 0) or 0
            cl = int(l.get("credit_limit", 0) or 0)
            ltype = l.get("type", "")
            rows.append({
                **l,
                "won_balance": won(bal),
                "meta_line": f"이자율 {rate}% · 월 {won(mp)} · {l.get('repayment_type', '')}",
                "credit_line_text": f"한도 {won(cl)} · 사용 {self.credit_line_usage_str} (R03/R04)",
                "is_high_rate": rate >= 6,
                "is_credit_line": ltype == "마이너스통장",
                "has_credit_limit": ltype == "마이너스통장" and cl > 0,
                "is_mortgage_resident": ltype == "주택담보대출" and bool(l.get("is_owner_resident")),
            })
        return rows

    @rx.var
    def pension_display(self) -> list[dict]:
        rows = []
        for p in self.pension:
            mc = int(p.get("monthly_contribution", 0) or 0)
            rows.append({
                **p,
                "won_balance": won(int(p.get("balance", 0) or 0)),
                "meta_line": f"월 납입 {won(mc)} · 예상수령 연령 {p.get('expected_payout_age', 65)}세",
                "is_nps": p.get("type") == "국민연금(예상수령)",
            })
        return rows

    @rx.var
    def goals_display(self) -> list[dict]:
        rows = []
        for g in self.goals:
            t = int(g.get("target_amount", 0) or 0)
            c = int(g.get("current_amount", 0) or 0)
            pct = (c / t * 100) if t > 0 else 0.0
            td = g.get("target_date", "") or ""
            rows.append({
                **g,
                "won_target": won(t),
                "current_target": f"{won(c)}  /  {won(t)}",
                "pct_int": int(pct),
                "pct_width": f"{min(100.0, max(0.0, pct)):.1f}%",
                "achieved": pct >= 100,
                "has_date": bool(td),
                "date_label": f"목표일 {td}" if td else "",
            })
        return rows

    # ─── 자산 배분 비율 (반올림 문자열) ───
    @rx.var
    def _alloc_denom(self) -> int:
        d = self.total_savings + self.total_real_estate_equity + self.total_investments + self.total_pension
        return d or 1

    @rx.var
    def alloc_pct(self) -> dict[str, str]:
        d = self._alloc_denom
        return {
            "savings": f"{self.total_savings / d * 100:.1f}%",
            "real_estate": f"{self.total_real_estate_equity / d * 100:.1f}%",
            "investments": f"{self.total_investments / d * 100:.1f}%",
            "pension": f"{self.total_pension / d * 100:.1f}%",
        }

    # ─── 현금흐름 차트 (reactive) ───
    @rx.var
    def cashflow_cumulative_figure(self) -> go.Figure:
        return charts.cumulative_surplus_figure(self.monthly_surplus)

    @rx.var
    def expense_donut_figure(self) -> go.Figure:
        return charts.expense_donut_figure(dict(self.cashflow.get("expense", {})))

    # ─── 시뮬레이션 (reactive) ───
    @rx.var
    def _sim_rows(self) -> list[dict]:
        expense = self.cashflow.get("expense", {})
        init = {
            "savings": self.total_savings,
            "invest": self.total_investments + self.total_pension,
            "real_estate": self.total_real_estate_value,
            "loans": self.total_loans,
            "cf_savings": int(expense.get("저축", 0) or 0),
            "cf_invest": int(expense.get("투자", 0) or 0),
        }
        return charts.run_simulation(init, self.simulation, datetime.now().year)

    @rx.var
    def simulation_figure(self) -> go.Figure:
        return charts.projection_figure(self._sim_rows)

    @rx.var
    def sim_final_year(self) -> int:
        return int(self._sim_rows[-1]["연도"])

    @rx.var
    def won_sim_final_savings(self) -> str:
        return won(self._sim_rows[-1]["예적금"])

    @rx.var
    def won_sim_final_invest(self) -> str:
        return won(self._sim_rows[-1]["투자합"])

    @rx.var
    def won_sim_final_real_estate(self) -> str:
        return won(self._sim_rows[-1]["부동산"])

    @rx.var
    def won_sim_final_net_worth(self) -> str:
        return won(self._sim_rows[-1]["순자산"])

    @rx.var
    def won_sim_final_real_net(self) -> str:
        return won(self._sim_rows[-1]["실질순자산"])

    # ─── 연도별 이력 (reactive, read-only) ───
    @rx.var
    def _history_rows(self) -> list[dict]:
        return charts.build_history_rows(self.history_data)

    @rx.var
    def has_history(self) -> bool:
        return len(self._history_rows) > 0

    @rx.var
    def history_salary_figure(self) -> go.Figure:
        return charts.history_salary_figure(self._history_rows)

    @rx.var
    def history_spending_figure(self) -> go.Figure:
        return charts.history_spending_figure(self._history_rows)

    @rx.var
    def history_insurance_figure(self) -> go.Figure:
        return charts.history_insurance_figure(self._history_rows)

    @rx.var
    def history_medical_figure(self) -> go.Figure:
        return charts.history_medical_figure(self._history_rows)

    @rx.var
    def history_4ins_figure(self) -> go.Figure:
        return charts.history_4ins_figure(self._history_rows)

    @rx.var
    def history_tax_figure(self) -> go.Figure:
        return charts.history_tax_figure(self._history_rows)

    @rx.var
    def history_metrics(self) -> dict[str, str]:
        rows = self._history_rows
        if not rows:
            return {}
        first, latest = rows[0], rows[-1]

        def pct(c, b):
            return 0.0 if not b else (c / b - 1) * 100

        def total(key):
            return sum(r[key] for r in rows)

        return {
            "latest_year": str(latest["연도"]),
            "base_year": str(first["연도"]),
            "years_span": str(len(rows)),
            "income": won(latest["전체수입"]),
            "income_growth": f'{pct(latest["전체수입"], first["전체수입"]):+.0f}% vs {first["연도"]}',
            "spending": won(latest["카드사용합계"]),
            "spending_growth": f'{pct(latest["카드사용합계"], first["카드사용합계"]):+.0f}% vs {first["연도"]}',
            "ins4": won(latest["4대보험합계"]),
            "tax": won(latest["결정세액"]),
            "cum_income": won(total("전체수입")),
            "cum_spending": won(total("카드사용합계")),
            "cum_nps": won(total("국민연금")),
            "cum_health": won(total("건강보험")),
            "cum_insur": won(total("보장성보험료")),
            "cum_medical": won(total("의료비")),
            "cum_refund": won(total("환급액")),
            "cum_youth": won(total("청년감면")),
        }
