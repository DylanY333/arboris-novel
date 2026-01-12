import subprocess
from pathlib import Path


def _run(cmd: list[str], cwd: Path) -> subprocess.CompletedProcess:
    return subprocess.run(cmd, cwd=str(cwd), capture_output=True, text=True, check=False)


def test_make_patch_and_ready_v2_outputs_required_paths(tmp_path: Path) -> None:
    repo_root = tmp_path / "repo"
    repo_root.mkdir()
    _run(["git", "init"], repo_root)
    (repo_root / "sample.txt").write_text("hello\n", encoding="utf-8")
    _run(["git", "add", "sample.txt"], repo_root)
    _run(["git", "commit", "-m", "init"], repo_root)

    guards_dir = repo_root / "scripts" / "guards"
    guards_dir.mkdir(parents=True, exist_ok=True)
    (guards_dir / "mswea_gov_preflight_entry_v1_run_all.sh").write_text(
        "#!/usr/bin/env bash\n", encoding="utf-8"
    )
    (guards_dir / "mswea_factory_050_impl_001_v1_run_all.sh").write_text(
        "#!/usr/bin/env bash\n", encoding="utf-8"
    )

    factory_root = tmp_path / "factory"
    factory_root.mkdir()

    repo_root_path = Path(__file__).resolve().parents[4]
    tool_path = repo_root_path / "scripts" / "tools" / "mswea_factory_make_patch_and_ready_v2.py"
    result = _run(
        [
            "python3",
            str(tool_path),
            "--task-id",
            "FACTORY-050-IMPL-001",
            "--factory-root",
            str(factory_root),
            "--commit-message",
            "test",
            "--guards",
            "./scripts/guards/mswea_gov_preflight_entry_v1_run_all.sh",
            "--guards",
            "./scripts/guards/mswea_factory_050_impl_001_v1_run_all.sh",
            "--add-files",
            "sample.txt",
        ],
        repo_root,
    )

    assert result.returncode == 0
    assert "FACTORY_ROOT_RESOLVED=" in result.stdout
    assert "READY_JSON_PATH=" in result.stdout
    assert "PATCH_PATH=" in result.stdout
    assert "RESULT=PASS" in result.stdout
