from pathlib import Path

from tools.mswea.mswea_core.task_queue_v1 import TaskQueue


def test_enqueue_creates_status(tmp_path: Path) -> None:
    queue = TaskQueue(base_dir=tmp_path)
    job = queue.enqueue(taskcard_path="/tmp/taskcard.md", adapter_id="stub")

    status_path = tmp_path / "artifacts" / "mswea" / "tasks" / job.job_id / "status.json"
    assert status_path.exists()


def test_load_after_restart(tmp_path: Path) -> None:
    queue = TaskQueue(base_dir=tmp_path)
    job = queue.enqueue(taskcard_path="/tmp/taskcard.md", adapter_id="stub")

    queue2 = TaskQueue(base_dir=tmp_path)
    loaded = queue2.load(job.job_id)
    assert loaded.job_id == job.job_id
    assert loaded.state == "QUEUED"


def test_update_state_persists(tmp_path: Path) -> None:
    queue = TaskQueue(base_dir=tmp_path)
    job = queue.enqueue(taskcard_path="/tmp/taskcard.md", adapter_id="stub")

    queue.update_state(job.job_id, "RUNNING")
    updated = queue.load(job.job_id)
    assert updated.state == "RUNNING"


def test_list_jobs_reads_disk(tmp_path: Path) -> None:
    queue = TaskQueue(base_dir=tmp_path)
    job1 = queue.enqueue(taskcard_path="/tmp/task1.md", adapter_id="stub")
    job2 = queue.enqueue(taskcard_path="/tmp/task2.md", adapter_id="stub")

    queue2 = TaskQueue(base_dir=tmp_path)
    jobs = queue2.list_jobs()
    ids = {j.job_id for j in jobs}
    assert job1.job_id in ids
    assert job2.job_id in ids
