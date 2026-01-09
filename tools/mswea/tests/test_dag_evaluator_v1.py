from tools.mswea.mswea_core.roadmap.dag_evaluator_v1 import evaluate_readiness


def test_evaluate_readiness() -> None:
    tasks = [
        {"task_id": "A", "depends_on": []},
        {"task_id": "B", "depends_on": ["A"]},
        {"task_id": "C", "depends_on": ["B"]},
    ]
    status_map = {"A": "DONE", "B": "PLANNED", "C": "PLANNED"}

    result = evaluate_readiness(tasks, status_map)
    assert "A" in result["ready_tasks"]
    assert "B" in result["ready_tasks"]
    assert "C" in result["locked_tasks"]
    assert result["locked_tasks"]["C"] == ["B"]


def test_evaluate_readiness_all_done() -> None:
    tasks = [
        {"task_id": "A", "depends_on": []},
        {"task_id": "B", "depends_on": ["A"]},
    ]
    status_map = {"A": "DONE", "B": "DONE"}

    result = evaluate_readiness(tasks, status_map)
    assert result["locked_tasks"] == {}
    assert result["ready_tasks"] == ["A", "B"]
