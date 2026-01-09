import os
from pathlib import Path

from tools.mswea.mswea_core.runner import preflight_v1


def _noop(*_args, **_kwargs):
    return None


def test_preflight_git_write_writable(tmp_path: Path, monkeypatch, capsys) -> None:
    repo_root = tmp_path
    git_dir = repo_root / ".git"
    git_dir.mkdir()

    monkeypatch.setattr(preflight_v1, "_check_git_status", _noop)
    monkeypatch.setattr(preflight_v1, "_check_toolchain", _noop)

    result = preflight_v1.run_preflight(str(repo_root))
    output = capsys.readouterr().out

    assert "GIT_DIR_WRITABLE=1" in output
    assert "GIT_INDEX_LOCK_WRITABLE=1" in output
    assert "GIT_ORIG_HEAD_LOCK_WRITABLE=1" in output
    assert "BLOCKED_BY_GIT_WRITE=1" not in output
    assert result["ok"] is True

    assert not (git_dir / "index.lock").exists()
    assert not (git_dir / "ORIG_HEAD.lock").exists()


def test_preflight_git_write_blocked(tmp_path: Path, monkeypatch, capsys) -> None:
    repo_root = tmp_path
    git_dir = repo_root / ".git"
    git_dir.mkdir()

    monkeypatch.setattr(preflight_v1, "_check_git_status", _noop)
    monkeypatch.setattr(preflight_v1, "_check_toolchain", _noop)

    os.chmod(git_dir, 0o555)
    try:
        result = preflight_v1.run_preflight(str(repo_root))
    finally:
        os.chmod(git_dir, 0o755)

    output = capsys.readouterr().out

    assert "GIT_INDEX_LOCK_WRITABLE=0" in output
    assert "GIT_ORIG_HEAD_LOCK_WRITABLE=0" in output
    assert "BLOCKED_BY_GIT_WRITE=1" in output
    assert "NEXT_STEP=run_git_write_fix_pack_v1" in output
    assert result["ok"] is False
    assert "BLOCKED_BY_GIT_WRITE" in result["blockers"]

    assert not (git_dir / "index.lock").exists()
    assert not (git_dir / "ORIG_HEAD.lock").exists()
