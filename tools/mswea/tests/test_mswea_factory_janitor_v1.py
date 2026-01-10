import importlib.util
import json
import os
import sys
import time
from pathlib import Path


def _load_module():
    path = Path("scripts/tools/mswea_factory_janitor_v1.py")
    spec = importlib.util.spec_from_file_location("mswea_factory_janitor_v1", path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


def _write_registry(factory_root: Path, artifacts_root: Path) -> None:
    payload = {
        "factory_root": str(factory_root),
        "projects": [
            {
                "project_id": "novel-system",
                "repo_root": "/tmp/repo",
                "git_station_root": "/tmp/station",
                "artifacts_root": str(artifacts_root),
                "remote": "bshare",
                "default_branch": "main",
                "status": "active",
            }
        ],
    }
    (factory_root / "registry.json").write_text(
        json.dumps(payload, indent=2) + "\n", encoding="utf-8"
    )


def _touch_old(path: Path, days: int) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("old", encoding="utf-8")
    old_time = time.time() - days * 86400
    os.utime(path, (old_time, old_time))


def test_janitor_print_only(tmp_path: Path, monkeypatch, capsys) -> None:
    module = _load_module()
    factory_root = tmp_path / "factory"
    factory_root.mkdir()
    artifacts_root = tmp_path / "artifacts" / "novel-system"
    _write_registry(factory_root, artifacts_root)

    _touch_old(artifacts_root / "mswea" / "local_exec" / "inbox" / "job.json", 120)
    _touch_old(artifacts_root / "mswea" / "local_exec" / "applied" / "job.json", 120)
    _touch_old(artifacts_root / "mswea" / "local_exec" / "failed" / "job.json", 120)

    monkeypatch.delenv("APPLY", raising=False)
    result = module.main(["--factory-root", str(factory_root)])
    output = capsys.readouterr().out

    assert result == 0
    assert "JANITOR_MODE=PRINT_ONLY" in output
    assert "RETENTION_DAYS=90" in output
    assert "CANDIDATES=3" in output
    assert "DELETED=0" in output

    report_md = factory_root / "dashboards" / "janitor_report_v1.md"
    report_json = factory_root / "dashboards" / "janitor_report_v1.json"
    assert report_md.exists()
    assert report_json.exists()
