import importlib.util
import sys
from pathlib import Path


def _load_module():
    path = Path("scripts/tools/mswea_agent_boundary_check_v1.py")
    spec = importlib.util.spec_from_file_location("mswea_agent_boundary_check_v1", path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


def test_boundary_check_text(tmp_path: Path) -> None:
    module = _load_module()
    ok = module.main(["--text", "descriptor: safe text"])
    assert ok == 0

    bad = module.main(["--text", "git merge feature"])
    assert bad == 1


def test_boundary_check_path(tmp_path: Path) -> None:
    module = _load_module()
    sample = tmp_path / "sample.txt"
    sample.write_text("rm -rf /tmp", encoding="utf-8")
    rc = module.main(["--path", str(sample)])
    assert rc == 1
