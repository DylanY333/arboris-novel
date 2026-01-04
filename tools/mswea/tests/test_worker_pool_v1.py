from pathlib import Path

from tools.mswea.mswea_core.artifact_store_v1 import ArtifactStore
from tools.mswea.mswea_core.task_queue_v1 import TaskQueue
from tools.mswea.mswea_core.worker_pool_v1 import WorkerPool


class OkAdapter:
    adapter_id = "stub"

    def evidence_pack_command(self, job):
        return ["bash", "-lc", "echo builder"]

    def verify_command(self, job):
        return ["bash", "-lc", "echo verifier"]


class FailVerifierAdapter:
    adapter_id = "stub"

    def evidence_pack_command(self, job):
        return ["bash", "-lc", "echo builder"]

    def verify_command(self, job):
        return ["bash", "-lc", "exit 1"]


class MissingCommandAdapter:
    adapter_id = "stub"

    def evidence_pack_command(self, job):
        return []

    def verify_command(self, job):
        return []


def test_worker_pool_success(tmp_path: Path) -> None:
    queue = TaskQueue(base_dir=tmp_path)
    store = ArtifactStore(base_dir=tmp_path)
    job = queue.enqueue(taskcard_path="/tmp/task.md", adapter_id="stub")

    pool = WorkerPool(queue, store, OkAdapter())
    pool.run(job.job_id)

    updated = queue.load(job.job_id)
    assert updated.state == "PASS"

    handoff = (tmp_path / "artifacts" / "mswea" / "tasks" / job.job_id / "handoff.json").read_text()
    assert "next_steps" in handoff


def test_worker_pool_fail(tmp_path: Path) -> None:
    queue = TaskQueue(base_dir=tmp_path)
    store = ArtifactStore(base_dir=tmp_path)
    job = queue.enqueue(taskcard_path="/tmp/task.md", adapter_id="stub")

    pool = WorkerPool(queue, store, FailVerifierAdapter())
    pool.run(job.job_id)

    updated = queue.load(job.job_id)
    assert updated.state == "FAIL"

    handoff = (tmp_path / "artifacts" / "mswea" / "tasks" / job.job_id / "handoff.json").read_text()
    assert "verification_failed" in handoff


def test_worker_pool_blocked(tmp_path: Path) -> None:
    queue = TaskQueue(base_dir=tmp_path)
    store = ArtifactStore(base_dir=tmp_path)
    job = queue.enqueue(taskcard_path="/tmp/task.md", adapter_id="stub")

    pool = WorkerPool(queue, store, MissingCommandAdapter())
    pool.run(job.job_id)

    updated = queue.load(job.job_id)
    assert updated.state == "BLOCKED"

    handoff = (tmp_path / "artifacts" / "mswea" / "tasks" / job.job_id / "handoff.json").read_text()
    assert "missing_command" in handoff
