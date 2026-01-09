from tools.mswea.mswea_core.roadmap.dag_gate_v1 import gate_task


def test_gate_task_unknown() -> None:
    tasks = [{"task_id": "A", "depends_on": []}]
    result = gate_task("X", tasks, {"A": "DONE"})
    assert result["result"] == "BLOCKED"
    assert result["reason"] == "UNKNOWN_TASK"


def test_gate_task_missing_deps() -> None:
    tasks = [
        {"task_id": "A", "depends_on": []},
        {"task_id": "B", "depends_on": ["A"]},
    ]
    result = gate_task("B", tasks, {"A": "PLANNED", "B": "PLANNED"})
    assert result["result"] == "BLOCKED"
    assert result["reason"] == "MISSING_DEPS"
    assert result["missing_deps"] == ["A"]


def test_gate_task_ready() -> None:
    tasks = [
        {"task_id": "A", "depends_on": []},
        {"task_id": "B", "depends_on": ["A"]},
    ]
    result = gate_task("B", tasks, {"A": "DONE", "B": "PLANNED"})
    assert result["result"] == "ALLOW"
    assert result["reason"] == "READY"
