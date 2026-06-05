"""Approval-gated action workflow built on top of the harness."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from harness.engine import build_snapshot_summary

from .llm import DeterministicAdapter, LLMAdapter
from .persistence import ApprovalStore, JsonlTraceStore
from .prompt_assets import PromptAsset, load_prompt_asset
from .proposals import apply_update_proposal, build_update_proposal


APPROVE_WORDS = ("승인", "적용", "저장해", "반영해")
REJECT_WORDS = ("취소", "거절", "버려", "하지마")


def _format_proposal_value(label: str, value: Any) -> str:
    if "기간" in label:
        return f"{int(value)}년"
    if "수익률" in label or "상승률" in label or "물가" in label:
        return f"{float(value):.1f}%"
    return f"₩{int(value):,}"


@dataclass(slots=True)
class ActionResponse:
    status: str
    response: str
    snapshot: dict[str, Any]
    proposal: dict[str, Any] | None
    trace_payload: dict[str, Any]


class ActionAssistant:
    def __init__(
        self,
        *,
        trace_store: JsonlTraceStore | None = None,
        approval_store: ApprovalStore | None = None,
        llm_adapter: LLMAdapter | None = None,
    ):
        self.trace_store = trace_store or JsonlTraceStore()
        self.approval_store = approval_store or ApprovalStore()
        self.llm_adapter = llm_adapter or DeterministicAdapter()
        self.prompt_asset: PromptAsset = load_prompt_asset("action_assistant")

    def handle(
        self,
        snapshot: dict[str, Any],
        message: str,
        *,
        session_id: str,
        current_year: int | None = None,
    ) -> ActionResponse:
        if any(word in message for word in APPROVE_WORDS):
            return self._approve(snapshot, session_id=session_id, current_year=current_year)
        if any(word in message for word in REJECT_WORDS):
            return self._reject(snapshot, session_id=session_id)
        return self._propose(snapshot, message, session_id=session_id, current_year=current_year)

    def _propose(
        self,
        snapshot: dict[str, Any],
        message: str,
        *,
        session_id: str,
        current_year: int | None,
    ) -> ActionResponse:
        proposal = build_update_proposal(snapshot, message)
        if proposal is None:
            payload = {
                "draft_response": "변경 요청을 이해하지 못했습니다. 현재는 현금흐름 항목과 시뮬레이션 가정값 변경만 제안할 수 있습니다."
            }
            response = self.llm_adapter.generate(
                prompt=self.prompt_asset.system_prompt,
                payload=payload | {"prompt_version": self.prompt_asset.version},
            )
            self.trace_store.append(session_id, "proposal_parse_failed", {"message": message})
            return ActionResponse(
                status="parse_failed",
                response=response,
                snapshot=snapshot,
                proposal=None,
                trace_payload={"message": message},
            )

        next_snapshot = apply_update_proposal(snapshot, proposal)
        summary = build_snapshot_summary(next_snapshot, current_year=current_year)
        proposal_payload = proposal.to_dict() | {
            "source_message": message,
            "preview_net_worth": summary["metrics"]["net_worth"],
            "preview_monthly_surplus": summary["metrics"]["monthly_surplus"],
        }
        self.approval_store.save(session_id, proposal_payload)
        self.trace_store.append(session_id, "proposal_created", proposal_payload)

        draft = (
            f"{proposal.target_label}을(를) {_format_proposal_value(proposal.target_label, proposal.new_value)}으로 변경하는 제안을 만들었습니다. "
            f"기존 값은 {_format_proposal_value(proposal.target_label, proposal.old_value)}입니다. "
            f"이 변경을 적용하면 예상 월 잉여금은 ₩{summary['metrics']['monthly_surplus']:,}입니다. "
            "적용하려면 '승인'이라고 답하세요."
        )
        response = self.llm_adapter.generate(
            prompt=self.prompt_asset.system_prompt,
            payload={"draft_response": draft, "proposal": proposal_payload, "prompt_version": self.prompt_asset.version},
        )
        return ActionResponse(
            status="proposal_pending",
            response=response,
            snapshot=snapshot,
            proposal=proposal_payload,
            trace_payload=proposal_payload,
        )

    def _approve(
        self,
        snapshot: dict[str, Any],
        *,
        session_id: str,
        current_year: int | None,
    ) -> ActionResponse:
        proposal = self.approval_store.load(session_id)
        if proposal is None:
            response = "현재 승인 대기 중인 변경 제안이 없습니다."
            self.trace_store.append(session_id, "approve_without_proposal", {})
            return ActionResponse(
                status="no_pending_proposal",
                response=response,
                snapshot=snapshot,
                proposal=None,
                trace_payload={},
            )

        next_snapshot = apply_update_proposal(snapshot, proposal)
        summary = build_snapshot_summary(next_snapshot, current_year=current_year)
        self.approval_store.clear(session_id)
        trace_payload = proposal | {
            "applied": True,
            "net_worth": summary["metrics"]["net_worth"],
            "monthly_surplus": summary["metrics"]["monthly_surplus"],
        }
        self.trace_store.append(session_id, "proposal_applied", trace_payload)
        draft = (
            f"{proposal['target_label']} 변경을 적용했습니다. "
            f"새 값은 {_format_proposal_value(proposal['target_label'], proposal['new_value'])}이며 현재 월 잉여금은 ₩{summary['metrics']['monthly_surplus']:,}입니다."
        )
        response = self.llm_adapter.generate(
            prompt=self.prompt_asset.system_prompt,
            payload={"draft_response": draft, "proposal": proposal, "prompt_version": self.prompt_asset.version},
        )
        return ActionResponse(
            status="applied",
            response=response,
            snapshot=next_snapshot,
            proposal=proposal,
            trace_payload=trace_payload,
        )

    def _reject(self, snapshot: dict[str, Any], *, session_id: str) -> ActionResponse:
        proposal = self.approval_store.load(session_id)
        if proposal is not None:
            self.approval_store.clear(session_id)
            self.trace_store.append(session_id, "proposal_rejected", proposal)
        return ActionResponse(
            status="rejected",
            response="대기 중이던 변경 제안을 취소했습니다.",
            snapshot=snapshot,
            proposal=proposal,
            trace_payload=proposal or {},
        )
