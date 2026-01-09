from tools.mswea.mswea_core.roadmap.dag_validator_v1 import validate_dag


def test_validate_dag_ok() -> None:
    roadmap = {
        "tasks": [
            {"task_id": "A", "depends_on": []},
            {"task_id": "B", "depends_on": ["A"]},
        ]
    }
    result = validate_dag(roadmap)
    assert result["ok"] is True
    assert result["errors"] == []


def test_validate_dag_missing_dep() -> None:
    roadmap = {"tasks": [{"task_id": "A", "depends_on": ["X"]}]}
    result = validate_dag(roadmap)
    assert result["ok"] is False
    assert "MISSING_DEP:A->X" in result["errors"]


def test_validate_dag_self_dep() -> None:
    roadmap = {"tasks": [{"task_id": "A", "depends_on": ["A"]}]}
    result = validate_dag(roadmap)
    assert result["ok"] is False
    assert "SELF_DEPENDENCY:A" in result["errors"]


def test_validate_dag_cycle() -> None:
    roadmap = {
        "tasks": [
            {"task_id": "A", "depends_on": ["B"]},
            {"task_id": "B", "depends_on": ["A"]},
        ]
    }
    result = validate_dag(roadmap)
    assert result["ok"] is False
    assert any(item.startswith("CYCLE:") for item in result["errors"])
