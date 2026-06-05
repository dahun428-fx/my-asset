"""Scenario replay runner for mixed read/write assistant transcripts."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from ai.persistence import ApprovalStore, JsonlTraceStore
from ai.system import HarnessSystem


def load_json(path: Path) -> dict[str, Any]:
    with path.open("r", encoding="utf-8") as handle:
        return json.load(handle)


def replay_scenarios(cases_path: Path, fixtures_dir: Path, artifacts_root: Path) -> dict[str, Any]:
    cases = load_json(cases_path)["cases"]
    results: list[dict[str, Any]] = []

    for case in cases:
        trace_store = JsonlTraceStore(artifacts_root / f"{case['id']}-trace.jsonl")
        approval_store = ApprovalStore(artifacts_root / f"{case['id']}-pending")
        system = HarnessSystem(trace_store=trace_store, approval_store=approval_store)
        snapshot = load_json(fixtures_dir / case["fixture"])
        mismatches: list[str] = []

        for step in case["steps"]:
            response = system.handle(
                snapshot,
                step["message"],
                session_id=case["id"],
                current_year=step.get("current_year"),
            )
            snapshot = response.snapshot
            if response.mode != step["expected_mode"]:
                mismatches.append(
                    f"step {step['id']} mode: expected {step['expected_mode']!r}, got {response.mode!r}"
                )
            expected_status = step.get("expected_status")
            actual_status = response.metadata.get("status")
            if expected_status is not None and actual_status != expected_status:
                mismatches.append(
                    f"step {step['id']} status: expected {expected_status!r}, got {actual_status!r}"
                )
            for fragment in step.get("response_contains", []):
                if fragment not in response.response:
                    mismatches.append(f"step {step['id']} missing fragment: {fragment!r}")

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
