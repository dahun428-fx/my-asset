"""Run a single read-only assistant query against a fixture."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from ai.assistant import ReadOnlyAssistant


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fixture", required=True, help="Snapshot fixture JSON path.")
    parser.add_argument("--message", required=True, help="User message to ask.")
    parser.add_argument("--current-year", type=int, default=None, help="Base year for projections.")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    snapshot = json.loads(Path(args.fixture).read_text(encoding="utf-8"))
    assistant = ReadOnlyAssistant()
    answer = assistant.answer(snapshot, args.message, current_year=args.current_year)
    print(
        json.dumps(
            {
                "intent": answer.intent,
                "tool_name": answer.tool_name,
                "rationale": answer.rationale,
                "alerts": answer.alerts,
                "grounding": answer.grounding,
                "response": answer.response,
            },
            ensure_ascii=False,
            indent=2,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
