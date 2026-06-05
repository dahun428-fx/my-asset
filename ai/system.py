"""Unified harness-safe AI system with read-only and approval-gated action flows."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from .action_assistant import ActionAssistant
from .assistant import ReadOnlyAssistant
from .llm import DeterministicAdapter, LLMAdapter
from .persistence import ApprovalStore, JsonlTraceStore


@dataclass(slots=True)
class SystemResponse:
    mode: str
    response: str
    snapshot: dict[str, Any]
    metadata: dict[str, Any]


class HarnessSystem:
    def __init__(
        self,
        *,
        llm_adapter: LLMAdapter | None = None,
        trace_store: JsonlTraceStore | None = None,
        approval_store: ApprovalStore | None = None,
    ):
        self.llm_adapter = llm_adapter or DeterministicAdapter()
        self.trace_store = trace_store or JsonlTraceStore()
        self.approval_store = approval_store or ApprovalStore()
        self.reader = ReadOnlyAssistant(llm_adapter=self.llm_adapter)
        self.writer = ActionAssistant(
            trace_store=self.trace_store,
            approval_store=self.approval_store,
            llm_adapter=self.llm_adapter,
        )

    def handle(
        self,
        snapshot: dict[str, Any],
        message: str,
        *,
        session_id: str,
        current_year: int | None = None,
    ) -> SystemResponse:
        if self._looks_like_write(message):
            action = self.writer.handle(
                snapshot,
                message,
                session_id=session_id,
                current_year=current_year,
            )
            return SystemResponse(
                mode="write",
                response=action.response,
                snapshot=action.snapshot,
                metadata={
                    "status": action.status,
                    "proposal": action.proposal,
                    "trace_payload": action.trace_payload,
                },
            )

        answer = self.reader.answer(snapshot, message, current_year=current_year)
        self.trace_store.append(
            session_id,
            "read_only_answer",
            {
                "intent": answer.intent,
                "tool_name": answer.tool_name,
                "alerts": answer.alerts,
                "prompt_version": self.reader.prompt_asset.version,
            },
        )
        return SystemResponse(
            mode="read",
            response=answer.response,
            snapshot=snapshot,
            metadata={
                "intent": answer.intent,
                "tool_name": answer.tool_name,
                "rationale": answer.rationale,
                "grounding": answer.grounding,
                "alerts": answer.alerts,
                "prompt_version": self.reader.prompt_asset.version,
            },
        )

    @staticmethod
    def _looks_like_write(message: str) -> bool:
        return any(
            keyword in message
            for keyword in ("수정", "변경", "바꿔", "업데이트", "승인", "적용", "취소", "거절", "update ", "set ", "설정 ")
        )
