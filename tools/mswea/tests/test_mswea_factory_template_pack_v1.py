import importlib.util
import json
import sys
from pathlib import Path


def _load_module():
    path = Path("scripts/tools/mswea_factory_template_pack_v1.py")
    spec = importlib.util.spec_from_file_location("mswea_factory_template_pack_v1", path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


def test_export_and_import_template_pack(tmp_path: Path) -> None:
    module = _load_module()
    out_dir = tmp_path / "pack"
    factory_root = tmp_path / "factory"

    result = module.main(["export", "--out", str(out_dir)])
    assert result == 0
    assert (out_dir / "registry_template_v2.json").exists()

    result = module.main(["import", "--in", str(out_dir), "--factory-root", str(factory_root)])
    assert result == 0
    registry_path = factory_root / "registry.json"
    assert registry_path.exists()

    custom_payload = {"factory_root": "custom", "projects": []}
    registry_path.write_text(json.dumps(custom_payload, indent=2) + "\n", encoding="utf-8")

    result = module.main(["import", "--in", str(out_dir), "--factory-root", str(factory_root)])
    assert result == 0
    payload = json.loads(registry_path.read_text(encoding="utf-8"))
    assert payload == custom_payload
