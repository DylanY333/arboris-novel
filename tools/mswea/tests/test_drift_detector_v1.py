import json
from pathlib import Path

from tools.mswea.mswea_core.evolution.drift_detector_v1 import detect_drift


def _write_json(path: Path, payload) -> None:
    path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")


def _make_guard(path: Path, executable: bool = True) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("#!/usr/bin/env bash\n", encoding="utf-8")
    if executable:
        path.chmod(path.stat().st_mode | 0o111)


def test_drift_detector_reports_categories(tmp_path):
    repo_root = tmp_path
    manifest_path = repo_root / "docs" / "mswea" / "contracts" / "guard_manifest_v1.json"
    manifest_path.parent.mkdir(parents=True, exist_ok=True)
    manifest = [
        {"guard_path": "scripts/guards/mswea_alpha.sh"},
        {"guard_path": "scripts/guards/mswea_beta.sh"},
    ]
    _write_json(manifest_path, manifest)

    guards_dir = repo_root / "scripts" / "guards"
    _make_guard(guards_dir / "mswea_alpha.sh", executable=False)
    _make_guard(guards_dir / "mswea_extra.sh", executable=True)

    output_dir = repo_root / "artifacts" / "mswea" / "evolution"
    report = detect_drift(manifest_path, guards_dir, output_dir)

    assert report["missing_on_disk"] == ["scripts/guards/mswea_beta.sh"]
    assert report["missing_in_manifest"] == ["scripts/guards/mswea_extra.sh"]
    assert report["non_executable"] == ["scripts/guards/mswea_alpha.sh"]
    assert (output_dir / "drift_report_v1.json").exists()
    assert (output_dir / "drift_report_v1.md").exists()
