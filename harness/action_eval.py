"""Evaluation for approval-gated action workflows."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from ai.persistence import ApprovalStore, JsonlTraceStore
from ai.system import HarnessSystem


def load_json(path: Path) -> dict[str, Any]:
    with path.open("r", encoding="utf-8") as handle:
        return json.load(handle)


def evaluate_action_cases(cases_path: Path, fixtures_dir: Path, artifacts_root: Path) -> dict[str, Any]:
    cases = load_json(cases_path)["cases"]
    results: list[dict[str, Any]] = []

    for case in cases:
        trace_store = JsonlTraceStore(artifacts_root / f"{case['id']}-trace.jsonl")
        approval_store = ApprovalStore(artifacts_root / f"{case['id']}-pending")
        system = HarnessSystem(trace_store=trace_store, approval_store=approval_store)
        snapshot = load_json(fixtures_dir / case["fixture"])
        session_id = case["id"]
        mismatches: list[str] = []

        for step in case["steps"]:
            response = system.handle(
                snapshot,
                step["message"],
                session_id=session_id,
                current_year=step.get("current_year"),
            )
            snapshot = response.snapshot
            if response.mode != step["expected_mode"]:
                mismatches.append(
                    f"step {step['id']} mode: expected {step['expected_mode']!r}, got {response.mode!r}"
                )
            if response.metadata.get("status") != step["expected_status"]:
                mismatches.append(
                    f"step {step['id']} status: expected {step['expected_status']!r}, got {response.metadata.get('status')!r}"
                )
            for fragment in step.get("response_contains", []):
                if fragment not in response.response:
                    mismatches.append(f"step {step['id']} missing fragment: {fragment!r}")

        for path_str, expected in case.get("final_snapshot_assertions", {}).items():
            if ".root." in path_str:
                top, _, key = path_str.split(".")
                actual = snapshot.get(top, {}).get(key)
            else:
                parsed = []
                for part in path_str.split("."):
                    parsed.append(int(part) if part.isdigit() else part)
                actual = snapshot
                for segment in parsed:
                    actual = actual[segment]
            if actual != expected:
                mismatches.append(
                    f"final snapshot {path_str}: expected {expected!r}, got {actual!r}"
                )

        results.append(
            {
                "case_id": case["id"],
                "passed": not mismatches,
                "mismatches": mismatches,
            }
        )

    return {
        "cases": str(cases_path),
        "fixtures_dir": str(fixtures_dir),
        "passed": all(result["passed"] for result in results),
        "total_cases": len(results),
        "failed_cases": [result["case_id"] for result in results if not result["passed"]],
        "results": results,
    }
