"""Persistence primitives for traces and approval-gated proposals."""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Any


ARTIFACTS_ROOT = Path("artifacts/harness")


@dataclass(slots=True)
class TraceEvent:
    session_id: str
    event_type: str
    payload: dict[str, Any]
    created_at: str


class JsonlTraceStore:
    def __init__(self, path: Path | None = None):
        self.path = path or ARTIFACTS_ROOT / "traces.jsonl"

    def append(self, session_id: str, event_type: str, payload: dict[str, Any]) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        event = TraceEvent(
            session_id=session_id,
            event_type=event_type,
            payload=payload,
            created_at=datetime.now(UTC).isoformat(),
        )
        with self.path.open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(asdict(event), ensure_ascii=False) + "\n")

    def list_recent(self, limit: int = 20, *, session_id: str | None = None) -> list[dict[str, Any]]:
        if not self.path.exists():
            return []
        rows: list[dict[str, Any]] = []
        with self.path.open("r", encoding="utf-8") as handle:
            for line in handle:
                if not line.strip():
                    continue
                row = json.loads(line)
                if session_id is not None and row.get("session_id") != session_id:
                    continue
                rows.append(row)
        return rows[-limit:]


class ApprovalStore:
    def __init__(self, root: Path | None = None):
        self.root = root or ARTIFACTS_ROOT / "pending_actions"

    def _path(self, session_id: str) -> Path:
        return self.root / f"{session_id}.json"

    def save(self, session_id: str, proposal: dict[str, Any]) -> None:
        path = self._path(session_id)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(proposal, ensure_ascii=False, indent=2), encoding="utf-8")

    def load(self, session_id: str) -> dict[str, Any] | None:
        path = self._path(session_id)
        if not path.exists():
            return None
        return json.loads(path.read_text(encoding="utf-8"))

    def clear(self, session_id: str) -> None:
        path = self._path(session_id)
        if path.exists():
            path.unlink()
