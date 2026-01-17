from __future__ import annotations

import importlib.util
from pathlib import Path


def _load_module(path: Path, name: str):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    if spec.loader is None:
        raise AssertionError(f"Missing loader for {path}")
    spec.loader.exec_module(module)
    return module


def test_seal_pipeline_entry_alias_delegates(tmp_path, capsys) -> None:
    script_path = Path("scripts/tools/mswea_factory_seal_pipeline_entry_alias_v1.py")
    module = _load_module(script_path, "mswea_factory_seal_pipeline_entry_alias_v1")

    delegate_path = Path(module.DELEGATE_TOOL)
    assert delegate_path.exists()

    exit_code = module.main(["--factory-root", str(tmp_path)])
    out = capsys.readouterr().out

    assert exit_code == 0
    assert "SEAL_GATE_VERSION=v1" in out
