from pathlib import Path

import pytest

from tools.mswea.mswea_core.roadmap.roadmap_loader_v1 import load_roadmap


def _write(path: Path, payload: str) -> Path:
    path.write_text(payload, encoding="utf-8")
    return path


def test_load_roadmap_valid(tmp_path: Path) -> None:
    data = """
    {
      "schema_version": "roadmap_v1",
      "modules": [
        {"module_id": "core", "name": "Core"}
      ],
      "tasks": [
        {
          "task_id": "T-1",
          "module_id": "core",
          "title": "Task 1",
          "depends_on": ["T-0"],
          "dependencies": [],
          "status": "PLANNED"
        }
      ]
    }
    """
    path = _write(tmp_path / "roadmap_v1.json", data)
    model = load_roadmap(path)

    assert model.schema_version == "roadmap_v1"
    assert len(model.modules) == 1
    assert model.modules[0].module_id == "core"
    assert len(model.tasks) == 1
    assert model.tasks[0].task_id == "T-1"


def test_load_roadmap_missing_schema(tmp_path: Path) -> None:
    data = """
    {
      "modules": [],
      "tasks": []
    }
    """
    path = _write(tmp_path / "roadmap_v1.json", data)

    with pytest.raises(ValueError, match="schema_version"):
        load_roadmap(path)
