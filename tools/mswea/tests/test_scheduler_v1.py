from tools.mswea.mswea_core.scheduler_v1 import compute_runnable


def test_dependency_gating() -> None:
    jobs = [
        {"job_id": "a", "state": "QUEUED"},
        {"job_id": "b", "state": "PASS"},
    ]
    coordination = {"dependencies": {"a": ["b"]}}
    running = []
    assert compute_runnable(jobs, coordination, running, worker_slots=2) == ["a"]

    jobs[1]["state"] = "FAIL"
    assert compute_runnable(jobs, coordination, running, worker_slots=2) == []


def test_mutex_collision() -> None:
    jobs = [
        {"job_id": "a", "state": "QUEUED"},
        {"job_id": "b", "state": "QUEUED"},
    ]
    coordination = {"mutex_groups": [["a", "b"]]}
    running = ["a"]
    assert compute_runnable(jobs, coordination, running, worker_slots=2) == []


def test_priority_order() -> None:
    jobs = [
        {"job_id": "a", "state": "QUEUED"},
        {"job_id": "b", "state": "QUEUED"},
    ]
    coordination = {"priority": {"a": 1, "b": 5}}
    running = []
    assert compute_runnable(jobs, coordination, running, worker_slots=2) == ["b", "a"]


def test_worker_slots_limit() -> None:
    jobs = [
        {"job_id": "a", "state": "QUEUED"},
        {"job_id": "b", "state": "QUEUED"},
        {"job_id": "c", "state": "QUEUED"},
    ]
    coordination = {"priority": {"a": 1, "b": 2, "c": 3}}
    running = ["x"]
    assert compute_runnable(jobs, coordination, running, worker_slots=2) == ["c"]
