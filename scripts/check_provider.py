"""Inspect the current harness LLM adapter mode."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from ai.llm import OpenAICompatibleAdapter


def main() -> int:
    adapter = OpenAICompatibleAdapter.from_env()
    if adapter is None:
        payload = {
            "adapter": "deterministic",
            "health": "fallback",
        }
    else:
        payload = {
            "adapter": adapter.adapter_name(),
            "health": adapter.health_status(),
        }
    print(json.dumps(payload, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
