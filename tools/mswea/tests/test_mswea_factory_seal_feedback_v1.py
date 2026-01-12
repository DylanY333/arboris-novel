import json
import subprocess
from pathlib import Path


def test_seal_feedback_outputs_dashboard(tmp_path: Path) -> None:
    factory_root = tmp_path / "factory"
    audit_dir = factory_root / "artifacts" / "audit"
    audit_dir.mkdir(parents=True, exist_ok=True)
    (factory_root / "decision_inbox" / "seal_requests").mkdir(parents=True, exist_ok=True)
    (factory_root / "decision_inbox" / "seal_requests_done").mkdir(parents=True, exist_ok=True)
    (factory_root / "decision_inbox" / "seal_requests_failed").mkdir(parents=True, exist_ok=True)

    audit_path = audit_dir / "seal_worker_v1.jsonl"
    audit_path.write_text(
        "\n".join(
            [
                json.dumps(
                    {
                        "request_id": "REQ-1",
                        "decision": "done",
                        "timestamp": "2025-01-01T00:00:00Z",
                        "reason_code": "ok",
                    }
                ),
                json.dumps(
                    {
                        "request_id": "REQ-2",
                        "decision": "failed",
                        "timestamp": "2025-01-01T00:01:00Z",
                        "reason_code": "patch_apply_fail",
                    }
                ),
            ]
        )
        + "\n",
        encoding="utf-8",
    )

    result = subprocess.run(
        [
            "python3",
            "scripts/tools/mswea_factory_seal_feedback_v1.py",
            "--factory-root",
            str(factory_root),
        ],
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode == 0
    dashboard_json = factory_root / "dashboards" / "factory_seal_status_v1.json"
    dashboard_md = factory_root / "dashboards" / "factory_seal_status_v1.md"
    assert dashboard_json.exists()
    assert dashboard_md.exists()
    payload = json.loads(dashboard_json.read_text(encoding="utf-8"))
    assert "total_ready" in payload
    assert "total_done" in payload
    assert "total_failed" in payload
    assert "latest_events" in payload
