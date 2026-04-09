import json
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
AUDIT_ROOT = Path("/Users/dylanyeh/plane_import/audit/v3")
SCRIPT = REPO_ROOT / "scripts/tools/run_ns_cutover_hold_freshness_v1.py"


def load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def test_cutover_hold_freshness_report_contract():
    proc = subprocess.run([sys.executable, str(SCRIPT)], cwd=REPO_ROOT, capture_output=True, text=True)
    assert proc.returncode == 0, proc.stderr
    report = load_json(AUDIT_ROOT / "cutover_hold_freshness_report_v1.json")
    stability = load_json(AUDIT_ROOT / "stability_window_report_v1.json")
    evaluation = stability["evaluation"]

    assert report["schema"] == "cutover_hold_freshness_report_v1"
    assert report["target_task_id"] == "QA-NS-CUTOVER-HOLD-FRESHNESS-001-IMPL-v1"
    assert report["cutover_allowed"] is False
    if evaluation["result"] != "PASS":
        assert report["release_status"] == "HOLD"
        assert report["release_readiness"] == "NO_GO"
        assert report["blocking_condition"] == "RH-STAB-001"
        assert report["eligible_for_future_cutover_recert"] is False
    else:
        assert report["eligible_for_future_cutover_recert"] is True
