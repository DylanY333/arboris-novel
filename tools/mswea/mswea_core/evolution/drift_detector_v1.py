#!/usr/bin/env python3
from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List, Optional


def _load_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def _sorted_list(values: List[str]) -> List[str]:
    return sorted(set(values))


def detect_drift(
    manifest_path: Path,
    guards_dir: Path,
    output_dir: Path,
) -> Dict[str, Any]:
    output_dir.mkdir(parents=True, exist_ok=True)

    manifest = _load_json(manifest_path)
    manifest_paths = [entry.get("guard_path", "") for entry in manifest]
    manifest_paths = [path for path in manifest_paths if isinstance(path, str)]

    missing_on_disk: List[str] = []
    non_executable: List[str] = []

    repo_root = guards_dir.parent.parent
    for guard_path in manifest_paths:
        guard_file = repo_root / guard_path
        if not guard_file.is_file():
            missing_on_disk.append(guard_path)
            continue
        if guard_file.suffix == ".sh" and not guard_file.stat().st_mode & 0o111:
            non_executable.append(guard_path)

    disk_guards = []
    for path in guards_dir.glob("mswea_*.sh"):
        disk_guards.append(str(path.relative_to(repo_root)))

    manifest_set = set(manifest_paths)
    missing_in_manifest = [path for path in disk_guards if path not in manifest_set]

    report = {
        "schema_version": "drift_report_v1",
        "missing_on_disk": _sorted_list(missing_on_disk),
        "missing_in_manifest": _sorted_list(missing_in_manifest),
        "non_executable": _sorted_list(non_executable),
    }

    (output_dir / "drift_report_v1.json").write_text(
        json.dumps(report, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )

    lines = ["# Drift Report v1", ""]
    lines.append("## Missing on Disk")
    if report["missing_on_disk"]:
        for item in report["missing_on_disk"]:
            lines.append(f"- {item}")
    else:
        lines.append("- (none)")

    lines.append("")
    lines.append("## Missing in Manifest")
    if report["missing_in_manifest"]:
        for item in report["missing_in_manifest"]:
            lines.append(f"- {item}")
    else:
        lines.append("- (none)")

    lines.append("")
    lines.append("## Non-Executable Guards")
    if report["non_executable"]:
        for item in report["non_executable"]:
            lines.append(f"- {item}")
    else:
        lines.append("- (none)")

    (output_dir / "drift_report_v1.md").write_text("\n".join(lines) + "\n", encoding="utf-8")

    return report


def detect_repo_drift(repo_root: Optional[Path] = None) -> Dict[str, Any]:
    root = repo_root or Path(__file__).resolve().parents[4]
    manifest_path = root / "docs" / "mswea" / "contracts" / "guard_manifest_v1.json"
    guards_dir = root / "scripts" / "guards"
    output_dir = root / "artifacts" / "mswea" / "evolution"
    return detect_drift(manifest_path, guards_dir, output_dir)


if __name__ == "__main__":
    detect_repo_drift()
