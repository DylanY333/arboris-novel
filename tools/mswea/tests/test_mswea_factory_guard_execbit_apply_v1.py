import os
import stat
import subprocess
from pathlib import Path


def _repo_root() -> Path:
    here = Path(__file__).resolve()
    for parent in [here] + list(here.parents):
        if (parent / "scripts" / "tools").exists() and (parent / "AGENTS.md").exists():
            return parent
    raise RuntimeError("repo root not found")


def _run(cmd: list[str], cwd: Path) -> subprocess.CompletedProcess:
    return subprocess.run(cmd, cwd=str(cwd), capture_output=True, text=True, check=False)


def test_execbit_apply_dry_run(tmp_path: Path) -> None:
    repo_root = tmp_path / "repo"
    repo_root.mkdir()
    guard_path = repo_root / "scripts" / "guards" / "mswea_factory_074_impl_001_v1_run_all.sh"
    guard_path.parent.mkdir(parents=True, exist_ok=True)
    guard_path.write_text("#!/usr/bin/env bash\n", encoding="utf-8")
    os.chmod(guard_path, 0o644)

    tool_path = _repo_root() / "scripts" / "tools" / "mswea_factory_guard_execbit_apply_v1.py"
    assert tool_path.exists(), f"missing tool: {tool_path}"

    result = _run(["python3", str(tool_path), str(guard_path.relative_to(repo_root))], repo_root)

    assert result.returncode == 0, result.stdout + "\n" + result.stderr
    assert "RESULT=PASS" in result.stdout
    assert "DRY_RUN=1" in result.stdout
    assert (guard_path.stat().st_mode & stat.S_IXUSR) == 0


def test_execbit_apply_changes_mode(tmp_path: Path) -> None:
    repo_root = tmp_path / "repo"
    repo_root.mkdir()
    guard_path = repo_root / "scripts" / "guards" / "mswea_factory_074_impl_001_v1_run_all.sh"
    guard_path.parent.mkdir(parents=True, exist_ok=True)
    guard_path.write_text("#!/usr/bin/env bash\n", encoding="utf-8")
    os.chmod(guard_path, 0o644)

    tool_path = _repo_root() / "scripts" / "tools" / "mswea_factory_guard_execbit_apply_v1.py"
    assert tool_path.exists(), f"missing tool: {tool_path}"

    result = _run(
        ["python3", str(tool_path), "--apply", str(guard_path.relative_to(repo_root))],
        repo_root,
    )

    assert result.returncode == 0, result.stdout + "\n" + result.stderr
    assert "RESULT=PASS" in result.stdout
    assert "DRY_RUN=0" in result.stdout
    assert (guard_path.stat().st_mode & stat.S_IXUSR) != 0


def test_execbit_apply_rejects_non_factory_guard(tmp_path: Path) -> None:
    repo_root = tmp_path / "repo"
    repo_root.mkdir()
    guard_path = repo_root / "scripts" / "guards" / "not_factory.sh"
    guard_path.parent.mkdir(parents=True, exist_ok=True)
    guard_path.write_text("#!/usr/bin/env bash\n", encoding="utf-8")

    tool_path = _repo_root() / "scripts" / "tools" / "mswea_factory_guard_execbit_apply_v1.py"
    assert tool_path.exists(), f"missing tool: {tool_path}"

    result = _run(["python3", str(tool_path), str(guard_path.relative_to(repo_root))], repo_root)

    assert result.returncode != 0
    assert "RESULT=FAIL" in result.stdout
    assert "REASON_CODE=NON_FACTORY_GUARD" in result.stdout
