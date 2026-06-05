"""Harness contract loading and evaluation."""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from .engine import build_snapshot_summary


@dataclass(slots=True)
class CaseResult:
    case_id: str
    passed: bool
    mismatches: list[str]


def load_json(path: Path) -> dict[str, Any]:
    with path.open("r", encoding="utf-8") as handle:
        return json.load(handle)


def evaluate_case(case: dict[str, Any], fixtures_dir: Path) -> CaseResult:
    fixture_path = fixtures_dir / case["fixture"]
    snapshot = load_json(fixture_path)
    summary = build_snapshot_summary(snapshot)
    mismatches: list[str] = []

    for metric_name, expected in case.get("expected_metrics", {}).items():
        actual = summary["metrics"].get(metric_name)
        if actual != expected:
            mismatches.append(
                f"metric {metric_name}: expected {expected!r}, got {actual!r}"
            )

    expected_alerts = case.get("expected_alerts")
    if expected_alerts is not None and summary["alerts"] != expected_alerts:
        mismatches.append(
            f"alerts: expected {expected_alerts!r}, got {summary['alerts']!r}"
        )

    projection_expectations = case.get("expected_projection", {})
    final_projection = summary["projection"]
    for projection_key, expected in projection_expectations.items():
        actual = final_projection.get(projection_key)
        if actual != expected:
            mismatches.append(
                f"projection {projection_key}: expected {expected!r}, got {actual!r}"
            )

    return CaseResult(
        case_id=case["id"],
        passed=not mismatches,
        mismatches=mismatches,
    )


def evaluate_contract(contract_path: Path, fixtures_dir: Path) -> dict[str, Any]:
    contract = load_json(contract_path)
    results = [evaluate_case(case, fixtures_dir) for case in contract.get("cases", [])]
    return {
        "contract": str(contract_path),
        "fixtures_dir": str(fixtures_dir),
        "passed": all(result.passed for result in results),
        "total_cases": len(results),
        "failed_cases": [result.case_id for result in results if not result.passed],
        "results": [
            {
                "case_id": result.case_id,
                "passed": result.passed,
                "mismatches": result.mismatches,
            }
            for result in results
        ],
    }
