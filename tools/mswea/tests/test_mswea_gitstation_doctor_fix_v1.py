from pathlib import Path
import subprocess

def _git_top() -> Path:
    top = subprocess.check_output(
        ["git", "rev-parse", "--show-toplevel"],
        text=True,
    ).strip()
    return Path(top)

def _run(repo_root: Path):
    repo_top = _git_top()
    tool = repo_top / "scripts" / "tools" / "mswea_gitstation_doctor_fix_v1.py"
    assert tool.exists(), f"missing tool: {tool}"
    return subprocess.run(
        ["python3", str(tool), "--repo-root", str(repo_root)],
        cwd=str(repo_top),
        text=True,
        capture_output=True,
    )

def test_gitstation_doctor_detects_swap_and_untracked(tmp_path: Path) -> None:
    repo_root = tmp_path / "repo"
    repo_root.mkdir()

    (repo_root / ".git").mkdir()
    (repo_root / "note.swp").write_text("", encoding="utf-8")
    (repo_root / "untracked.txt").write_text("", encoding="utf-8")

    result = _run(repo_root)
    out = (result.stdout or "").strip()
    err = (result.stderr or "").strip()

    assert result.returncode == 0, f"rc={result.returncode}\nSTDOUT:\n{out}\nSTDERR:\n{err}"
    assert "REASON_CODE=SWAP_FILES_REMOVED" in out, f"STDOUT:\n{out}\nSTDERR:\n{err}"

    assert "CHECK_ITEM=untracked_files" in out, f"STDOUT:\n{out}\nSTDERR:\n{err}"
    assert "ACTION=BLOCKED" in out, f"STDOUT:\n{out}\nSTDERR:\n{err}"
    assert "REASON_CODE=BLOCKED" in out, f"STDOUT:\n{out}\nSTDERR:\n{err}"
