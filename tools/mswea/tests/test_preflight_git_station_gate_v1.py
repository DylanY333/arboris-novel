import os
from pathlib import Path

from tools.mswea.mswea_core.runner import preflight_v1


def _noop(*_args, **_kwargs):
    return None


def _run_with_root(tmp_root: Path, monkeypatch, capsys):
    monkeypatch.setenv("GIT_STATION_ROOT", str(tmp_root))
    monkeypatch.setattr(preflight_v1, "_check_git_status", _noop)
    monkeypatch.setattr(preflight_v1, "_check_toolchain", _noop)
    result = preflight_v1.run_preflight(str(tmp_root))
    output = capsys.readouterr().out
    return result, output


def test_git_station_missing_dir(tmp_path: Path, monkeypatch, capsys) -> None:
    missing_root = tmp_path / "missing"
    result, output = _run_with_root(missing_root, monkeypatch, capsys)

    assert "GIT_STATION_EXISTS=0" in output
    assert "BLOCKED_BY_GIT_STATION=1" in output
    assert result["checks"]["git_station"]["blocked"] is True


def test_git_station_no_gitdir(tmp_path: Path, monkeypatch, capsys) -> None:
    root = tmp_path / "station"
    root.mkdir()
    result, output = _run_with_root(root, monkeypatch, capsys)

    assert "GIT_STATION_GITDIR=0" in output
    assert "BLOCKED_BY_GIT_STATION=1" in output
    assert result["checks"]["git_station"]["blocked"] is True


def test_git_station_lock_not_writable(tmp_path: Path, monkeypatch, capsys) -> None:
    root = tmp_path / "station"
    git_dir = root / ".git"
    git_dir.mkdir(parents=True)

    os.chmod(git_dir, 0o555)
    try:
        result, output = _run_with_root(root, monkeypatch, capsys)
    finally:
        os.chmod(git_dir, 0o755)

    assert "GIT_STATION_LOCK_WRITABLE=0" in output
    assert "BLOCKED_BY_GIT_STATION=1" in output
    assert result["checks"]["git_station"]["blocked"] is True


def test_git_station_healthy(tmp_path: Path, monkeypatch, capsys) -> None:
    root = tmp_path / "station"
    git_dir = root / ".git"
    git_dir.mkdir(parents=True)

    result, output = _run_with_root(root, monkeypatch, capsys)

    assert f"GIT_STATION_ROOT={root}" in output
    assert "GIT_STATION_EXISTS=1" in output
    assert "GIT_STATION_GITDIR=1" in output
    assert "GIT_STATION_LOCK_WRITABLE=1" in output
    assert result["checks"]["git_station"]["blocked"] is False
    assert not (git_dir / "index.lock").exists()
    assert not (git_dir / "ORIG_HEAD.lock").exists()
