import subprocess
from pathlib import Path


def _run(repo_root: Path) -> subprocess.CompletedProcess:
    return subprocess.run(
        [
            "python3",
            "scripts/tools/mswea_gitstation_doctor_fix_v1.py",
            "--repo-root",
            str(repo_root),
        ],
        capture_output=True,
        text=True,
        check=False,
    )


def test_gitstation_doctor_detects_lock_and_rebase(tmp_path: Path) -> None:
    repo_root = tmp_path / "repo"
    repo_root.mkdir()
    (repo_root / ".git").mkdir()
    (repo_root / ".git" / "index.lock").write_text("", encoding="utf-8")
    (repo_root / ".git" / "rebase-apply").mkdir()
    result = _run(repo_root)
    assert "REASON_CODE=LOCK_FILES_REMOVED" in result.stdout
    assert "REASON_CODE=REBASE_RESIDUE_REMOVED" in result.stdout


def test_gitstation_doctor_detects_swap_and_untracked(tmp_path: Path) -> None:
    repo_root = tmp_path / "repo"
    repo_root.mkdir()
    (repo_root / ".git").mkdir()
    (repo_root / "note.swp").write_text("", encoding="utf-8")
    (repo_root / "untracked.txt").write_text("", encoding="utf-8")
    result = _run(repo_root)
    assert "REASON_CODE=SWAP_FILES_REMOVED" in result.stdout
    assert "REASON_CODE=UNTRACKED_FILES_PRESENT" in result.stdout


def test_gitstation_doctor_fix_guard_exec_bits(tmp_path: Path) -> None:
    repo_root = tmp_path / "repo"
    repo_root.mkdir()
    (repo_root / ".git").mkdir()
    guards_dir = repo_root / "scripts" / "guards"
    guards_dir.mkdir(parents=True, exist_ok=True)
    guard_path = guards_dir / "mswea_guard.sh"
    guard_path.write_text("#!/usr/bin/env bash\n", encoding="utf-8")
    guard_path.chmod(0o644)
    result = _run(repo_root)
    assert "REASON_CODE=GUARD_EXEC_BITS_FIXED" in result.stdout
