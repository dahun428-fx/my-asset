"""Read-only assistant orchestration on top of the harness."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from .context_builder import build_context
from .llm import DeterministicAdapter, LLMAdapter
from .policy import apply_policy
from .prompt_assets import PromptAsset, load_prompt_asset
from .router import RouteDecision, route_message
from .tools import run_tool


@dataclass(slots=True)
class AssistantResponse:
    intent: str
    tool_name: str
    rationale: str
    response: str
    grounding: dict[str, Any]
    alerts: list[str]


class ReadOnlyAssistant:
    """Orchestrates routing, context building, tools, and policy for read-only chat."""

    def __init__(self, *, llm_adapter: LLMAdapter | None = None):
        self.llm_adapter = llm_adapter or DeterministicAdapter()
        self.prompt_asset: PromptAsset = load_prompt_asset("read_only_assistant")

    def answer(
        self,
        snapshot: dict[str, Any],
        message: str,
        *,
        current_year: int | None = None,
    ) -> AssistantResponse:
        route: RouteDecision = route_message(message)
        context = build_context(snapshot, current_year=current_year)
        tool_payload = run_tool(route.tool_name, context)
        draft_response = self._compose_response(tool_payload)
        response = self.llm_adapter.generate(
            prompt=self.prompt_asset.system_prompt,
            payload={
                "draft_response": draft_response,
                "intent": route.intent,
                "grounding": context["grounding"],
                "alerts": context["alerts"],
                "prompt_version": self.prompt_asset.version,
            },
        )
        response = apply_policy(route.intent, response)
        return AssistantResponse(
            intent=route.intent,
            tool_name=route.tool_name,
            rationale=route.rationale,
            response=response,
            grounding=context["grounding"],
            alerts=context["alerts"],
        )

    @staticmethod
    def _compose_response(tool_payload: dict[str, Any]) -> str:
        parts = [tool_payload["headline"]]
        details = tool_payload.get("details", [])
        if details:
            parts.append(" ".join(details))
        return "\n\n".join(parts)
