"""Run the full harness suite: deterministic, read-only chat, and action workflows."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def _run(cmd: list[str]) -> dict[str, object]:
    result = subprocess.run(
        cmd,
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    return {
        "command": cmd,
        "returncode": result.returncode,
        "stdout": result.stdout.strip(),
        "stderr": result.stderr.strip(),
        "passed": result.returncode == 0,
    }


def main() -> int:
    steps = [
        _run([sys.executable, "scripts/run_harness.py"]),
        _run([sys.executable, "scripts/run_chat_harness.py"]),
        _run([sys.executable, "scripts/run_action_harness.py"]),
        _run([sys.executable, "scripts/run_replay_harness.py"]),
    ]
    report = {
        "passed": all(step["passed"] for step in steps),
        "steps": steps,
    }
    output_path = ROOT / "artifacts/harness/full-report.json"
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(output_path)
    print("PASS" if report["passed"] else "FAIL")
    return 0 if report["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
