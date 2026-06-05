import json
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def test_run_full_harness_cli_writes_report(tmp_path: Path):
    env_output = tmp_path / "unused.json"
    del env_output
    result = subprocess.run(
        [
            sys.executable,
            str(ROOT / "scripts/run_full_harness.py"),
        ],
        check=False,
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0, result.stderr
    report_path = ROOT / "artifacts/harness/full-report.json"
    assert report_path.exists()
    report = json.loads(report_path.read_text(encoding="utf-8"))
    assert report["passed"] is True
    assert len(report["steps"]) == 4
