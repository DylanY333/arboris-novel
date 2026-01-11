import json
import subprocess
from pathlib import Path


def test_self_roadmap_import_supports_dry_run(tmp_path: Path) -> None:
    factory_root = tmp_path / "factory"
    factory_root.mkdir()
    repo_root = tmp_path / "repo"
    (repo_root / "scripts" / "guards").mkdir(parents=True, exist_ok=True)
    (repo_root / "scripts" / "guards" / "mswea_factory_041_impl_001_v1_run_all.sh").write_text(
        "#!/usr/bin/env bash\n", encoding="utf-8"
    )

    result = subprocess.run(
        [
            "python3",
            "scripts/tools/mswea_factory_self_roadmap_import_v1.py",
            "--factory-root",
            str(factory_root),
            "--repo-root",
            str(repo_root),
        ],
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode == 0
    assert "DRY_RUN=1" in result.stdout
    assert not (factory_root / "registry.json").exists()


def test_self_roadmap_import_applies_when_requested(tmp_path: Path) -> None:
    factory_root = tmp_path / "factory"
    factory_root.mkdir()
    repo_root = tmp_path / "repo"
    (repo_root / "scripts" / "guards").mkdir(parents=True, exist_ok=True)

    result = subprocess.run(
        [
            "python3",
            "scripts/tools/mswea_factory_self_roadmap_import_v1.py",
            "--factory-root",
            str(factory_root),
            "--repo-root",
            str(repo_root),
            "--apply",
        ],
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode == 0
    registry = json.loads((factory_root / "registry.json").read_text(encoding="utf-8"))
    assert registry["projects"][0]["project_id"] == "factory-self"
