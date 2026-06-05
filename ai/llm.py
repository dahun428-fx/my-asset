"""LLM adapter boundary for harness-safe response polishing."""

from __future__ import annotations

import json
import os
from dataclasses import dataclass
from typing import Protocol
from urllib import request


class LLMAdapter(Protocol):
    def generate(self, *, prompt: str, payload: dict) -> str: ...
    def adapter_name(self) -> str: ...
    def health_status(self) -> str: ...


@dataclass(slots=True)
class DeterministicAdapter:
    """Default adapter that keeps responses fully deterministic."""

    def generate(self, *, prompt: str, payload: dict) -> str:
        del prompt
        return payload["draft_response"]

    def adapter_name(self) -> str:
        return "deterministic"

    def health_status(self) -> str:
        return "fallback"


@dataclass(slots=True)
class OpenAICompatibleAdapter:
    """Optional adapter for model-based polishing via a Chat Completions-compatible API.

    This adapter is intentionally optional. The harness remains functional without
    any external model call.
    """

    api_key: str
    model: str
    base_url: str = "https://api.openai.com/v1/chat/completions"

    @classmethod
    def from_env(cls) -> "OpenAICompatibleAdapter | None":
        api_key = os.getenv("OPENAI_API_KEY")
        model = os.getenv("OPENAI_MODEL", "gpt-4.1-mini")
        if not api_key:
            return None
        return cls(api_key=api_key, model=model)

    def generate(self, *, prompt: str, payload: dict) -> str:
        body = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": prompt},
                {"role": "user", "content": json.dumps(payload, ensure_ascii=False)},
            ],
            "temperature": 0.2,
        }
        req = request.Request(
            self.base_url,
            data=json.dumps(body).encode("utf-8"),
            headers={
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json",
            },
            method="POST",
        )
        with request.urlopen(req, timeout=30) as response:
            raw = json.loads(response.read().decode("utf-8"))
        return raw["choices"][0]["message"]["content"].strip()

    def adapter_name(self) -> str:
        return f"openai:{self.model}"

    def health_status(self) -> str:
        return "configured"
