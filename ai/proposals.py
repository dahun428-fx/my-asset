"""Proposal generation for approval-gated write workflows."""

from __future__ import annotations

import re
from copy import deepcopy
from dataclasses import dataclass
from typing import Any


FIELD_MAP = {
    "예적금 수익률": ("simulation", None, "savings_return"),
    "투자수익률": ("simulation", None, "investment_return"),
    "부동산 상승률": ("simulation", None, "real_estate_appreciation"),
    "물가상승률": ("simulation", None, "inflation"),
    "시뮬레이션 기간": ("simulation", None, "years"),
    "급여": ("cashflow", "income", "급여"),
    "저축": ("cashflow", "expense", "저축"),
    "투자": ("cashflow", "expense", "투자"),
    "생활비": ("cashflow", "expense", "생활비"),
    "주거비": ("cashflow", "expense", "주거비"),
}


@dataclass(slots=True)
class UpdateProposal:
    target_label: str
    path: tuple[Any, ...]
    old_value: int | float
    new_value: int | float
    rationale: str

    def to_dict(self) -> dict[str, Any]:
        return {
            "target_label": self.target_label,
            "path": list(self.path),
            "old_value": self.old_value,
            "new_value": self.new_value,
            "rationale": self.rationale,
        }


def _parse_currency(message: str) -> int | None:
    normalized = message.replace(",", "")
    match = re.search(r"(\d+)\s*(만원|원)?", normalized)
    if not match:
        return None
    value = int(match.group(1))
    unit = match.group(2)
    if unit == "만원":
        return value * 10_000
    return value


def _parse_percent_or_year(message: str) -> int | float | None:
    normalized = message.replace(",", "")
    percent_match = re.search(r"(\d+(?:\.\d+)?)\s*%", normalized)
    if percent_match:
        return float(percent_match.group(1))
    year_match = re.search(r"(\d+)\s*년", normalized)
    if year_match:
        return int(year_match.group(1))
    return None


def _parse_structured_path(path_expr: str) -> tuple[Any, ...]:
    segments: list[Any] = []
    for part in path_expr.split("."):
        match = re.fullmatch(r"([a-zA-Z_][a-zA-Z0-9_]*)(?:\[(\d+)\])?", part)
        if not match:
            raise ValueError(f"invalid path expression: {path_expr}")
        segments.append(match.group(1))
        if match.group(2) is not None:
            segments.append(int(match.group(2)))
    return tuple(segments)


def _get_by_path(snapshot: dict[str, Any], path: tuple[Any, ...]) -> Any:
    current: Any = snapshot
    for segment in path:
        current = current[segment]
    return current


def _coerce_like_current(current_value: Any, raw_value: str) -> int | float | str:
    if isinstance(current_value, float):
        return float(raw_value)
    if isinstance(current_value, int):
        return int(float(raw_value))
    return raw_value


def _build_structured_update(snapshot: dict[str, Any], message: str) -> UpdateProposal | None:
    match = re.fullmatch(
        r"\s*(?:update|set|설정)\s+([a-zA-Z0-9_\[\]\.]+)\s+(?:to\s+)?([0-9]+(?:\.[0-9]+)?)\s*",
        message.strip(),
    )
    if not match:
        return None
    path = _parse_structured_path(match.group(1))
    current_value = _get_by_path(snapshot, path)
    new_value = _coerce_like_current(current_value, match.group(2))
    return UpdateProposal(
        target_label=match.group(1),
        path=path,
        old_value=current_value,
        new_value=new_value,
        rationale="구조화된 update 명령을 통해 생성된 변경 제안이다.",
    )


def build_update_proposal(snapshot: dict[str, Any], message: str) -> UpdateProposal | None:
    structured = _build_structured_update(snapshot, message)
    if structured is not None:
        return structured

    for label, path in FIELD_MAP.items():
        if label in message:
            top, group, key = path
            if top == "simulation":
                new_value = _parse_percent_or_year(message)
                if new_value is None:
                    return None
                old_value = snapshot.get(top, {}).get(key, 0) or 0
                full_path: tuple[Any, ...] = (top, key)
            else:
                new_value = _parse_currency(message)
                if new_value is None:
                    return None
                old_value = int(snapshot.get(top, {}).get(group, {}).get(key, 0) or 0)
                full_path = (top, group, key)
            return UpdateProposal(
                target_label=label,
                path=full_path,
                old_value=old_value,
                new_value=new_value,
                rationale=f"{label} 값을 사용자의 요청에 따라 변경하기 위한 제안이다.",
            )
    return None


def apply_update_proposal(snapshot: dict[str, Any], proposal: UpdateProposal | dict[str, Any]) -> dict[str, Any]:
    payload = proposal.to_dict() if isinstance(proposal, UpdateProposal) else proposal
    next_snapshot = deepcopy(snapshot)
    path = payload["path"]
    current: Any = next_snapshot
    for segment in path[:-1]:
        if isinstance(segment, int):
            current = current[segment]
            continue
        if segment not in current:
            current[segment] = {}
        current = current[segment]
    current[path[-1]] = payload["new_value"]
    return next_snapshot
