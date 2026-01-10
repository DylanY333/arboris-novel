import importlib.util
import json
import sys
from pathlib import Path


def _load_module():
    path = Path("scripts/tools/mswea_descriptor_compile_v1.py")
    spec = importlib.util.spec_from_file_location("mswea_descriptor_compile_v1", path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


def _write_descriptor(path: Path, payload: dict) -> None:
    path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")


def test_descriptor_compile_deterministic(tmp_path: Path) -> None:
    module = _load_module()
    descriptor = {
        "descriptor_id": "desc-1",
        "source_agent": "codex",
        "task_id": "FACTORY-020",
        "intent_summary": "compile descriptor",
        "execution_class": "test",
        "risk_level": "low",
        "constraints": {"allowed_branches": ["task/next"], "apply_window": "utc"},
        "content_hash": "abc123",
    }
    descriptor_path = tmp_path / "descriptor.json"
    _write_descriptor(descriptor_path, descriptor)

    out_dir = tmp_path / "out"
    rc = module.main(["--descriptor", str(descriptor_path), "--out-dir", str(out_dir)])
    assert rc == 0

    first = (out_dir / "plan.json").read_bytes()
    rc = module.main(["--descriptor", str(descriptor_path), "--out-dir", str(out_dir)])
    assert rc == 0
    second = (out_dir / "plan.json").read_bytes()
    assert first == second


def test_descriptor_compile_rejects_commands(tmp_path: Path) -> None:
    module = _load_module()
    descriptor = {
        "descriptor_id": "desc-2",
        "source_agent": "codex",
        "task_id": "FACTORY-020",
        "intent_summary": "git merge",
        "execution_class": "test",
        "risk_level": "low",
        "constraints": {"allowed_branches": ["task/next"], "apply_window": "utc"},
        "content_hash": "abc123",
    }
    descriptor_path = tmp_path / "descriptor.json"
    _write_descriptor(descriptor_path, descriptor)

    out_dir = tmp_path / "out"
    rc = module.main(["--descriptor", str(descriptor_path), "--out-dir", str(out_dir)])
    assert rc == 1
