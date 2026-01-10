import importlib.util
import sys
from pathlib import Path


def _load_module():
    path = Path("scripts/tools/mswea_agent_output_lint_v1.py")
    spec = importlib.util.spec_from_file_location("mswea_agent_output_lint_v1", path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


def test_lint_detects_commands(tmp_path: Path) -> None:
    module = _load_module()
    rc = module.main(["--text", "git merge feature"])
    assert rc == 1


def test_lint_allows_descriptor(tmp_path: Path) -> None:
    module = _load_module()
    rc = module.main(["--text", "descriptor_id: desc-1"])
    assert rc == 0
