"""Evaluation for read-only chat harness scenarios."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from ai.assistant import ReadOnlyAssistant


def load_json(path: Path) -> dict[str, Any]:
    with path.open("r", encoding="utf-8") as handle:
        return json.load(handle)


def evaluate_chat_cases(cases_path: Path, fixtures_dir: Path) -> dict[str, Any]:
    assistant = ReadOnlyAssistant()
    cases = load_json(cases_path)["cases"]
    results: list[dict[str, Any]] = []

    for case in cases:
        snapshot = load_json(fixtures_dir / case["fixture"])
        answer = assistant.answer(
            snapshot,
            case["message"],
            current_year=case.get("current_year"),
        )
        mismatches: list[str] = []
        if answer.intent != case["expected_intent"]:
            mismatches.append(
                f"intent: expected {case['expected_intent']!r}, got {answer.intent!r}"
            )
        if answer.tool_name != case["expected_tool"]:
            mismatches.append(
                f"tool: expected {case['expected_tool']!r}, got {answer.tool_name!r}"
            )
        for fragment in case.get("response_contains", []):
            if fragment not in answer.response:
                mismatches.append(f"response missing fragment: {fragment!r}")
        if case.get("expected_alerts") is not None and answer.alerts != case["expected_alerts"]:
            mismatches.append(
                f"alerts: expected {case['expected_alerts']!r}, got {answer.alerts!r}"
            )
        results.append(
            {
                "case_id": case["id"],
                "passed": not mismatches,
                "mismatches": mismatches,
                "response": answer.response,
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
