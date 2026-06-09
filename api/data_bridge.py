from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

import db  # noqa: E402


def build_load_response() -> dict[str, Any]:
    return {
        "snapshot": db.get_data(),
        "history": db.get_history(),
    }


def load() -> None:
    print(json.dumps(build_load_response(), ensure_ascii=False))


def save() -> None:
    snapshot = json.loads(sys.stdin.read() or "{}")
    if not isinstance(snapshot, dict):
        raise ValueError("save payload must be an object")
    db.save_data(snapshot)
    print(json.dumps(build_load_response(), ensure_ascii=False))


def main() -> int:
    if len(sys.argv) != 2 or sys.argv[1] not in {"load", "save"}:
        print("usage: data_bridge.py [load|save]", file=sys.stderr)
        return 2

    command = sys.argv[1]
    try:
        if command == "load":
            load()
        else:
            save()
        return 0
    except Exception as exc:  # pragma: no cover - surface precise backend failures
        print(str(exc), file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
