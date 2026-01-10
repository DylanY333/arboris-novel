import importlib.util
import sys
from datetime import datetime, timezone
from pathlib import Path


def _load_module():
    path = Path("scripts/tools/mswea_factory_delayed_apply_window_v1.py")
    spec = importlib.util.spec_from_file_location("mswea_factory_delayed_apply_window_v1", path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


def test_delayed_window_open(tmp_path: Path, monkeypatch) -> None:
    module = _load_module()
    fixed_now = datetime(2024, 1, 1, 12, 0, 0, tzinfo=timezone.utc)
    monkeypatch.setattr(module, "_now", lambda tz: fixed_now)

    factory_root = tmp_path / "factory"
    factory_root.mkdir()

    rc = module.main(
        [
            "--factory-root",
            str(factory_root),
            "--target-id",
            "demo",
            "--window-start",
            "2024-01-01T00:00:00+00:00",
            "--window-end",
            "2024-01-02T00:00:00+00:00",
            "--timezone",
            "UTC",
        ]
    )
    assert rc == 0
    plan_path = factory_root / "dashboards" / "delayed_apply_window_plan_v1.json"
    content = plan_path.read_text(encoding="utf-8")
    assert "\"window_status\": \"OPEN\"" in content


def test_delayed_window_closed(tmp_path: Path, monkeypatch) -> None:
    module = _load_module()
    fixed_now = datetime(2024, 1, 3, 12, 0, 0, tzinfo=timezone.utc)
    monkeypatch.setattr(module, "_now", lambda tz: fixed_now)

    factory_root = tmp_path / "factory"
    factory_root.mkdir()

    rc = module.main(
        [
            "--factory-root",
            str(factory_root),
            "--target-id",
            "demo",
            "--window-start",
            "2024-01-01T00:00:00+00:00",
            "--window-end",
            "2024-01-02T00:00:00+00:00",
            "--timezone",
            "UTC",
        ]
    )
    assert rc == 0
    plan_path = factory_root / "dashboards" / "delayed_apply_window_plan_v1.json"
    content = plan_path.read_text(encoding="utf-8")
    assert "\"window_status\": \"CLOSED\"" in content
