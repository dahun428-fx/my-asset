"""Run the deterministic financial harness and emit a JSON report."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from harness.contracts import evaluate_contract


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--contract",
        default="harness/fixtures/contracts/core-metrics.json",
        help="Path to the contract JSON file.",
    )
    parser.add_argument(
        "--fixtures-dir",
        default="harness/fixtures/profiles",
        help="Directory containing snapshot fixture JSON files.",
    )
    parser.add_argument(
        "--output",
        default="artifacts/harness/latest-report.json",
        help="Where to write the JSON report.",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    contract_path = Path(args.contract)
    fixtures_dir = Path(args.fixtures_dir)
    output_path = Path(args.output)

    report = evaluate_contract(contract_path, fixtures_dir)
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
