import json
import subprocess
import sys
from pathlib import Path

from harness.chat_eval import evaluate_chat_cases


ROOT = Path(__file__).resolve().parents[1]


def test_evaluate_chat_cases_passes():
    report = evaluate_chat_cases(
        ROOT / "harness/fixtures/contracts/chat-read-only.json",
        ROOT / "harness/fixtures/profiles",
    )
    assert report["passed"] is True
    assert report["failed_cases"] == []
    assert report["total_cases"] == 5


def test_run_chat_harness_cli_writes_report(tmp_path: Path):
    output = tmp_path / "chat-report.json"
    result = subprocess.run(
        [
            sys.executable,
            str(ROOT / "scripts/run_chat_harness.py"),
            "--output",
            str(output),
        ],
        check=False,
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0, result.stderr
    assert output.exists()
    report = json.loads(output.read_text(encoding="utf-8"))
    assert report["passed"] is True
