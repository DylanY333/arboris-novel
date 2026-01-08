import json
import os
from pathlib import Path

from tools.mswea.mswea_core.reports.weekly_report_builder_v1 import build_weekly_report


def _write(path: Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload), encoding="utf-8")


def _write_jsonl(path: Path, lines: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    payload = "\n".join(json.dumps(line) for line in lines) + "\n"
    path.write_text(payload, encoding="utf-8")


def test_weekly_report_builder_deterministic(tmp_path: Path) -> None:
    artifacts_root = tmp_path / "artifacts"

    snapshot = {
        "schema_version": "snapshot_v1",
        "modules": [
            {"module_id": "core", "name": "Core", "progress": {"done": 1, "total": 3}}
        ],
        "tasks": [
            {"task_id": "T-1", "module_id": "core", "title": "Task 1", "status": "BLOCKED"}
        ],
    }
    _write(artifacts_root / "mswea" / "roadmap" / "snapshot_v1.json", snapshot)

    ledger_lines = [
        {"task_id": "T-1", "event_type": "RUN_STARTED", "result": "PASS", "ts_utc": "2025-01-08T00:00:00Z"},
        {"task_id": "T-1", "event_type": "BLOCKED", "result": "BLOCKED", "ts_utc": "2025-01-08T01:00:00Z"},
    ]
    _write_jsonl(artifacts_root / "mswea" / "roadmap" / "ledger_v1.jsonl", ledger_lines)

    failure_patterns = {
        "patterns": [
            {"pattern": "timeout", "count": 3},
            {"pattern": "missing dep", "count": 1},
        ]
    }
    _write(artifacts_root / "mswea" / "evolution" / "failure_patterns_v1.json", failure_patterns)

    drift_report = {"issues": [{"message": "missing guard"}]}
    _write(artifacts_root / "mswea" / "evolution" / "drift_report_v1.json", drift_report)

    proposals = {"proposals": [{"status": "OPEN"}, {"status": "CLOSED"}]}
    _write(
        artifacts_root / "mswea" / "evolution" / "proposals" / "proposals_index_v1.json",
        proposals,
    )

    approvals = {"entries": [{"id": 1}, {"id": 2}]}
    _write(
        artifacts_root / "mswea" / "evolution" / "approvals" / "audit_log_v1.json",
        approvals,
    )

    first = build_weekly_report(artifacts_root=artifacts_root)
    second = build_weekly_report(artifacts_root=artifacts_root)

    report_json = artifacts_root / "mswea" / "reports" / "weekly_report_v1.json"
    report_md = artifacts_root / "mswea" / "reports" / "weekly_report_v1.md"

    assert report_json.exists()
    assert report_md.exists()
    assert first == second
    assert first["roadmap"]["status"] == "OK"
    assert first["ledger"]["status"] == "OK"
    assert first["evolution"]["failure_patterns"]["status"] == "OK"
    assert first["evolution"]["drift"]["status"] == "OK"
    assert first["evolution"]["proposals"]["status"] == "OK"
    assert first["evolution"]["approvals"]["status"] == "OK"


def test_weekly_report_builder_missing_evolution(tmp_path: Path) -> None:
    artifacts_root = tmp_path / "artifacts"

    snapshot = {
        "schema_version": "snapshot_v1",
        "modules": [],
        "tasks": [],
    }
    _write(artifacts_root / "mswea" / "roadmap" / "snapshot_v1.json", snapshot)

    ledger_lines = [
        {"task_id": "T-1", "event_type": "RUN_STARTED", "result": "PASS", "ts_utc": "2025-01-08T00:00:00Z"}
    ]
    _write_jsonl(artifacts_root / "mswea" / "roadmap" / "ledger_v1.jsonl", ledger_lines)

    report = build_weekly_report(artifacts_root=artifacts_root)

    assert report["evolution"]["failure_patterns"]["status"] == "MISSING"
    assert report["evolution"]["drift"]["status"] == "MISSING"
    assert report["evolution"]["proposals"]["status"] == "MISSING"
    assert report["evolution"]["approvals"]["status"] == "MISSING"
