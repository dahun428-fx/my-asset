"""Versioned prompt and policy assets for the harness AI layer."""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path


ASSETS_ROOT = Path(__file__).resolve().parent / "prompts"


@dataclass(frozen=True, slots=True)
class PromptAsset:
    name: str
    version: str
    system_prompt: str


def load_prompt_asset(name: str) -> PromptAsset:
    path = ASSETS_ROOT / f"{name}.json"
    raw = json.loads(path.read_text(encoding="utf-8"))
    return PromptAsset(
        name=raw["name"],
        version=raw["version"],
        system_prompt=raw["system_prompt"],
    )
