import importlib.util
import json
import sys
from pathlib import Path


def _load_module(name: str, path: str):
    spec = importlib.util.spec_from_file_location(name, Path(path))
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


def test_approval_packet_render_and_read(tmp_path: Path, capsys) -> None:
    render = _load_module(
        "mswea_factory_approval_packet_render_v1",
        "scripts/tools/mswea_factory_approval_packet_render_v1.py",
    )
    read = _load_module(
        "mswea_factory_approval_packet_read_v1",
        "scripts/tools/mswea_factory_approval_packet_read_v1.py",
    )

    factory_root = tmp_path / "factory"
    factory_root.mkdir()

    rc = render.main(
        [
            "--factory-root",
            str(factory_root),
            "--task-id",
            "FACTORY-025",
            "--descriptor-id",
            "desc-1",
            "--risk-level",
            "low",
            "--summary",
            "Review descriptor",
        ]
    )
    assert rc == 0

    packet_path = factory_root / "dashboards" / "approvals" / "FACTORY-025-desc-1.json"
    payload = json.loads(packet_path.read_text(encoding="utf-8"))
    assert payload["status"] == "DEFERRED"

    rc = read.main(["--packet", str(packet_path)])
    assert rc == 0
    out = capsys.readouterr().out
    assert "APPROVAL_STATUS=DEFERRED" in out
