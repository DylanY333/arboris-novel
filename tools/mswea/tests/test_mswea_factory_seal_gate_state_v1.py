import importlib.util
import sys
from pathlib import Path


def _load_module():
    path = Path("scripts/tools/mswea_factory_seal_state_models_v1.py")
    spec = importlib.util.spec_from_file_location("mswea_factory_seal_state_models_v1", path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


def test_state_write_and_load(tmp_path: Path) -> None:
    module = _load_module()
    seal_state_dir = tmp_path / "seal_state"
    payload = module.build_state("REQ-STATE", "WAIT", ["REASON"], include_next_check=True)
    path = module.write_state(seal_state_dir, "REQ-STATE", payload)
    assert path.exists()

    loaded = module.load_state(path)
    assert loaded["request_id"] == "REQ-STATE"
    assert loaded["state"] == "WAIT"
    assert "next_check_at" in loaded
