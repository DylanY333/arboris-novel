import json
import subprocess
from datetime import datetime, timedelta, timezone
from pathlib import Path


def test_decision_aging_outputs_md_and_json(tmp_path: Path) -> None:
    factory_root = tmp_path / "factory"
    decisions_dir = factory_root / "decision_inbox" / "decisions"
    decisions_dir.mkdir(parents=True, exist_ok=True)

    old_time = (datetime.now(timezone.utc) - timedelta(days=10)).isoformat()
    payload = {"decision_id": "DEC-1", "created_at": old_time, "status": "PENDING"}
    (decisions_dir / "DEC-1.json").write_text(
        json.dumps(payload, indent=2) + "\n", encoding="utf-8"
    )

    result = subprocess.run(
        [
            "python3",
            "scripts/tools/mswea_factory_decision_aging_v1.py",
            "--factory-root",
            str(factory_root),
            "--threshold-days",
            "3",
        ],
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode == 0
    dashboards = factory_root / "dashboards"
    assert (dashboards / "decision_reminders_v1.json").exists()
    assert (dashboards / "decision_reminders_v1.md").exists()
