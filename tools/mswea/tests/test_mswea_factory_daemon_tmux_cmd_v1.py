import importlib.util
import sys
from pathlib import Path


def _load_module():
    path = Path("scripts/tools/mswea_factory_daemon_tmux_cmd_v1.py")
    spec = importlib.util.spec_from_file_location("mswea_factory_daemon_tmux_cmd_v1", path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


def test_tmux_cmd_output(tmp_path: Path, capsys, monkeypatch) -> None:
    module = _load_module()
    factory_root = tmp_path / "factory"
    factory_root.mkdir()
    monkeypatch.setenv("FACTORY_ROOT", str(factory_root))
    monkeypatch.setenv("DAEMON_INTERVAL_SECONDS", "120")

    result = module.main()
    output = capsys.readouterr().out

    assert result == 0
    assert f"FACTORY_ROOT={factory_root}" in output
    assert "INTERVAL_SECONDS=120" in output
    assert "TMUX_START_CMD=tmux new-session" in output
