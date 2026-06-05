import json
import subprocess
import sys
from pathlib import Path

from harness.contracts import evaluate_contract


ROOT = Path(__file__).resolve().parents[1]


def test_evaluate_contract_passes_core_metrics():
    report = evaluate_contract(
        ROOT / "harness/fixtures/contracts/core-metrics.json",
        ROOT / "harness/fixtures/profiles",
    )
    assert report["passed"] is True
    assert report["failed_cases"] == []
    assert report["total_cases"] == 3


def test_run_harness_cli_writes_report(tmp_path: Path):
    output = tmp_path / "report.json"
    result = subprocess.run(
        [
            sys.executable,
            str(ROOT / "scripts/run_harness.py"),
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
