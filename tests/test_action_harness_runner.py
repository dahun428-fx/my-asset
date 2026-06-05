import json
import subprocess
import sys
from pathlib import Path

from harness.action_eval import evaluate_action_cases


ROOT = Path(__file__).resolve().parents[1]


def test_evaluate_action_cases_passes(tmp_path: Path):
    report = evaluate_action_cases(
        ROOT / "harness/fixtures/contracts/chat-actions.json",
        ROOT / "harness/fixtures/profiles",
        tmp_path / "artifacts",
    )
    assert report["passed"] is True
    assert report["failed_cases"] == []
    assert report["total_cases"] == 5


def test_run_action_harness_cli_writes_report(tmp_path: Path):
    output = tmp_path / "action-report.json"
    artifacts_root = tmp_path / "action-artifacts"
    result = subprocess.run(
        [
            sys.executable,
            str(ROOT / "scripts/run_action_harness.py"),
            "--output",
            str(output),
            "--artifacts-root",
            str(artifacts_root),
        ],
        check=False,
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0, result.stderr
    assert output.exists()
    report = json.loads(output.read_text(encoding="utf-8"))
    assert report["passed"] is True
