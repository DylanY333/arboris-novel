import importlib.util
import json
import os
from pathlib import Path


def _load_module():
    path = Path("scripts/tools/mswea_doctor_v1.py")
    spec = importlib.util.spec_from_file_location("mswea_doctor_v1", path)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


def _write_settings(path: Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")


def test_settings_check_pass_fail_skip(tmp_path: Path) -> None:
    module = _load_module()
    settings = dict(module.REQUIRED_SETTINGS)
    good_path = tmp_path / "good.json"
    bad_path = tmp_path / "bad.json"

    _write_settings(good_path, settings)
    _write_settings(bad_path, {"terminal.integrated.shellIntegration.enabled": True})

    assert module._check_settings_file(good_path) == "PASS"
    assert module._check_settings_file(bad_path) == "FAIL"
    assert module._check_settings_file(tmp_path / "missing.json") == "SKIP"


def test_user_settings_aggregate(tmp_path: Path) -> None:
    module = _load_module()
    settings = dict(module.REQUIRED_SETTINGS)
    good_path = tmp_path / "good.json"
    bad_path = tmp_path / "bad.json"
    _write_settings(good_path, settings)
    _write_settings(bad_path, {"terminal.integrated.shellIntegration.enabled": True})

    assert module._check_settings_files([good_path, tmp_path / "missing.json"]) == "PASS"
    assert module._check_settings_files([good_path, bad_path]) == "FAIL"
    assert module._check_settings_files([tmp_path / "missing.json"]) == "SKIP"


def test_shell_injection_detection() -> None:
    module = _load_module()
    assert module._shell_injected({}) == 0
    assert module._shell_injected({"TERM_PROGRAM": "vscode"}) == 1
    assert module._shell_injected({"TERM_PROGRAM": "Terminal", "VSCODE_TEST": "1"}) == 1


def test_git_lock_checks(tmp_path: Path) -> None:
    module = _load_module()
    git_dir = tmp_path / ".git"
    git_dir.mkdir()

    assert module._check_git_lock_writable(git_dir) is True
    assert not (git_dir / "index.lock").exists()
    assert not (git_dir / "ORIG_HEAD.lock").exists()

    os.chmod(git_dir, 0o555)
    try:
        assert module._check_git_lock_writable(git_dir) is False
    finally:
        os.chmod(git_dir, 0o755)

    assert not (git_dir / "index.lock").exists()
    assert not (git_dir / "ORIG_HEAD.lock").exists()


def test_station_root_resolution(tmp_path: Path, monkeypatch) -> None:
    module = _load_module()
    home_root = tmp_path / "home"
    home_root.mkdir()

    monkeypatch.setenv("HOME", str(home_root))
    monkeypatch.delenv("GIT_STATION_ROOT", raising=False)
    default_root = module._resolve_git_station_root(os.environ)
    assert str(default_root).endswith("Dev/GitStation/arboris-novel-gitstation")

    override = tmp_path / "override"
    monkeypatch.setenv("GIT_STATION_ROOT", str(override))
    assert module._resolve_git_station_root(os.environ) == override.resolve(strict=False)
