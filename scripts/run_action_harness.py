"""Run approval-gated action harness scenarios and emit a JSON report."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from harness.action_eval import evaluate_action_cases


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--cases",
        default="harness/fixtures/contracts/chat-actions.json",
        help="Path to the action cases JSON file.",
    )
    parser.add_argument(
        "--fixtures-dir",
        default="harness/fixtures/profiles",
        help="Directory containing snapshot fixture JSON files.",
    )
    parser.add_argument(
        "--artifacts-root",
        default="artifacts/harness/action-eval",
        help="Directory used for traces and approval artifacts during evaluation.",
    )
    parser.add_argument(
        "--output",
        default="artifacts/harness/action-report.json",
        help="Where to write the JSON report.",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    report = evaluate_action_cases(
        Path(args.cases),
        Path(args.fixtures_dir),
        Path(args.artifacts_root),
    )
    output_path = Path(args.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(
        json.dumps(report, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    print(output_path)
    print("PASS" if report["passed"] else "FAIL")
    return 0 if report["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
