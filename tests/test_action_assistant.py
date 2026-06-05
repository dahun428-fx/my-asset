from pathlib import Path

from ai.action_assistant import ActionAssistant
from ai.persistence import ApprovalStore, JsonlTraceStore
from ai.proposals import apply_update_proposal, build_update_proposal
from ai.system import HarnessSystem


def test_build_update_proposal_parses_korean_currency():
    snapshot = {"cashflow": {"income": {"급여": 4000000}, "expense": {"저축": 800000}}}
    proposal = build_update_proposal(snapshot, "저축을 120만원으로 변경해")
    assert proposal is not None
    assert proposal.new_value == 1200000
    assert proposal.old_value == 800000


def test_apply_update_proposal_changes_snapshot_copy():
    snapshot = {"cashflow": {"income": {}, "expense": {"투자": 200000}}}
    proposal = build_update_proposal(snapshot, "투자를 50만원으로 수정해")
    updated = apply_update_proposal(snapshot, proposal)
    assert snapshot["cashflow"]["expense"]["투자"] == 200000
    assert updated["cashflow"]["expense"]["투자"] == 500000


def test_build_update_proposal_supports_simulation_percent():
    snapshot = {"simulation": {"investment_return": 7.0}}
    proposal = build_update_proposal(snapshot, "투자수익률을 8%로 변경해")
    assert proposal is not None
    assert proposal.path == ("simulation", "investment_return")
    assert proposal.old_value == 7.0
    assert proposal.new_value == 8.0


def test_build_update_proposal_supports_structured_path():
    snapshot = {"savings": [{"amount": 18000000}], "goals": [{"monthly_contribution": 500000}]}
    proposal = build_update_proposal(snapshot, "update goals[0].monthly_contribution 700000")
    assert proposal is not None
    assert proposal.path == ("goals", 0, "monthly_contribution")
    assert proposal.old_value == 500000
    assert proposal.new_value == 700000


def test_action_assistant_requires_approval(tmp_path: Path):
    snapshot = {
        "cashflow": {"income": {"급여": 4000000}, "expense": {"저축": 800000}},
        "savings": [],
        "real_estate": [],
        "investments": [],
        "pension": [],
        "loans": [],
        "simulation": {"years": 1},
    }
    assistant = ActionAssistant(
        trace_store=JsonlTraceStore(tmp_path / "trace.jsonl"),
        approval_store=ApprovalStore(tmp_path / "pending"),
    )
    pending = assistant.handle(snapshot, "저축을 120만원으로 변경해", session_id="s1", current_year=2030)
    assert pending.status == "proposal_pending"
    assert snapshot["cashflow"]["expense"]["저축"] == 800000
    applied = assistant.handle(snapshot, "승인", session_id="s1", current_year=2030)
    assert applied.status == "applied"
    assert applied.snapshot["cashflow"]["expense"]["저축"] == 1200000


def test_harness_system_routes_read_and_write(tmp_path: Path):
    snapshot = {
        "cashflow": {"income": {"급여": 1000000}, "expense": {"생활비": 500000}},
        "savings": [{"amount": 1000000}],
        "real_estate": [],
        "investments": [],
        "pension": [],
        "loans": [],
        "simulation": {"years": 1},
    }
    system = HarnessSystem(
        trace_store=JsonlTraceStore(tmp_path / "trace.jsonl"),
        approval_store=ApprovalStore(tmp_path / "pending"),
    )
    read = system.handle(snapshot, "내 순자산이 얼마야?", session_id="s2", current_year=2030)
    assert read.mode == "read"
    write = system.handle(snapshot, "생활비를 40만원으로 바꿔", session_id="s2", current_year=2030)
    assert write.mode == "write"
    assert write.metadata["status"] == "proposal_pending"


def test_trace_store_lists_recent_events(tmp_path: Path):
    store = JsonlTraceStore(tmp_path / "trace.jsonl")
    store.append("s3", "read_only_answer", {"intent": "snapshot_summary"})
    store.append("s3", "proposal_created", {"target_label": "저축"})
    recent = store.list_recent(session_id="s3")
    assert len(recent) == 2
    assert recent[-1]["event_type"] == "proposal_created"
