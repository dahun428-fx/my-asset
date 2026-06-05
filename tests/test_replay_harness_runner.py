import json
import subprocess
import sys
from pathlib import Path

from harness.replay import replay_scenarios


ROOT = Path(__file__).resolve().parents[1]


def test_replay_scenarios_pass(tmp_path: Path):
    report = replay_scenarios(
        ROOT / "harness/fixtures/contracts/scenario-replay.json",
        ROOT / "harness/fixtures/profiles",
        tmp_path / "replay-artifacts",
    )
    assert report["passed"] is True
    assert report["failed_cases"] == []
    assert report["total_cases"] == 2


def test_run_replay_harness_cli_writes_report(tmp_path: Path):
    output = tmp_path / "replay-report.json"
    artifacts_root = tmp_path / "replay-artifacts"
    result = subprocess.run(
        [
            sys.executable,
            str(ROOT / "scripts/run_replay_harness.py"),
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
