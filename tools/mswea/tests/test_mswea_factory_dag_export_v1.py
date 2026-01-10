import importlib.util
import json
import sys
from pathlib import Path


def _load_module():
    path = Path("scripts/tools/mswea_factory_dag_export_v1.py")
    spec = importlib.util.spec_from_file_location("mswea_factory_dag_export_v1", path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


def test_dag_export(tmp_path: Path) -> None:
    module = _load_module()
    factory_root = tmp_path / "factory"
    factory_root.mkdir()
    snapshot = factory_root / "roadmap_snapshot_v1.json"
    snapshot.write_text(
        json.dumps(
            {
                "tasks": [
                    {"task_id": "FACTORY-019", "depends_on": []},
                    {"task_id": "FACTORY-020", "depends_on": ["FACTORY-019"]},
                ]
            },
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )

    rc = module.main(["--factory-root", str(factory_root), "--snapshot-path", str(snapshot)])
    assert rc == 0
    dag_path = factory_root / "dashboards" / "factory_dag_graph_v1.md"
    content = dag_path.read_text(encoding="utf-8")
    assert "graph TD" in content
    assert "FACTORY-019 --> FACTORY-020" in content
