import json
import subprocess
from pathlib import Path


def _write_registry(factory_root: Path) -> None:
    payload = {"factory_root": str(factory_root), "projects": []}
    (factory_root / "registry.json").write_text(
        json.dumps(payload, indent=2) + "\n", encoding="utf-8"
    )


def test_daemon_once_exits_after_one_cycle(tmp_path: Path) -> None:
    factory_root = tmp_path / "factory"
    factory_root.mkdir()
    _write_registry(factory_root)

    result = subprocess.run(
        [
            "python3",
            "scripts/tools/mswea_factory_daemon_v1.py",
            "--factory-root",
            str(factory_root),
            "--once",
        ],
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode == 0
    assert "CYCLE_INDEX=1" in result.stdout
    assert "STOP_REASON=ONCE" in result.stdout


def test_daemon_stop_file_exits(tmp_path: Path) -> None:
    factory_root = tmp_path / "factory"
    factory_root.mkdir()
    _write_registry(factory_root)

    stop_file = factory_root / "stop.flag"
    stop_file.write_text("stop\n", encoding="utf-8")

    result = subprocess.run(
        [
            "python3",
            "scripts/tools/mswea_factory_daemon_v1.py",
            "--factory-root",
            str(factory_root),
            "--stop-file",
            str(stop_file),
        ],
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode == 0
    assert "STOP_REASON=STOP_FILE" in result.stdout
