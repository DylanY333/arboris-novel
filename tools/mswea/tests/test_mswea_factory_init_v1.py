import json
import subprocess
import sys
from pathlib import Path


def _run_init(factory_root: Path) -> subprocess.CompletedProcess:
    script = Path("scripts/tools/mswea_factory_init_v1.py")
    return subprocess.run(
        [sys.executable, str(script), "--root", str(factory_root)],
        cwd=Path.cwd(),
        capture_output=True,
        text=True,
    )


def test_factory_init_creates_scaffold(tmp_path: Path) -> None:
    factory_root = tmp_path / "factory"
    result = _run_init(factory_root)

    assert result.returncode == 0
    assert (factory_root / "registry.json").is_file()
    assert (factory_root / "projects").is_dir()
    assert (factory_root / "git_stations").is_dir()
    assert (factory_root / "artifacts").is_dir()
    assert (factory_root / "dashboards").is_dir()

    payload = json.loads((factory_root / "registry.json").read_text(encoding="utf-8"))
    assert payload["factory_root"] == str(factory_root.resolve())
    assert payload["projects"] == []
