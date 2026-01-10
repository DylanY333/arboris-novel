import importlib.util
import sys
from pathlib import Path


def _load_module():
    path = Path("tools/mswea/mswea_core/decoupling/descriptor_schema_v1.py")
    spec = importlib.util.spec_from_file_location("descriptor_schema_v1", path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


def _valid_descriptor():
    return {
        "descriptor_id": "desc-1",
        "source_agent": "codex",
        "task_id": "FACTORY-020",
        "intent_summary": "compile descriptor",
        "execution_class": "test",
        "risk_level": "low",
        "constraints": {"allowed_branches": ["task/next"], "apply_window": "utc"},
        "content_hash": "abc123",
    }


def test_descriptor_schema_valid() -> None:
    module = _load_module()
    ok, errors = module.validate_descriptor(_valid_descriptor())
    assert ok
    assert errors == []


def test_descriptor_schema_rejects_commands() -> None:
    module = _load_module()
    bad = _valid_descriptor()
    bad["intent_summary"] = "git merge"
    ok, errors = module.validate_descriptor(bad)
    assert not ok
    assert any("command_pattern_detected" == err for err in errors)
