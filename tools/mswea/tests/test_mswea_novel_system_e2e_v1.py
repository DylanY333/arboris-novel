from pathlib import Path

from tools.mswea.mswea_core.artifact_store_v1 import ArtifactStore
from tools.mswea.mswea_core.scheduler_v1 import compute_runnable
from tools.mswea.mswea_core.task_queue_v1 import TaskQueue
from tools.mswea.mswea_core.worker_pool_v1 import WorkerPool
from tools.mswea.mswea_core.adapters.novel_system.adapter_v1 import NovelSystemAdapter


def test_mswea_novel_system_e2e(tmp_path: Path) -> None:
    # Prepare stub guard under temp repo root
    guards_dir = tmp_path / "scripts" / "guards"
    guards_dir.mkdir(parents=True, exist_ok=True)
    guard_path = guards_dir / "stub_guard.sh"
    guard_path.write_text("#!/usr/bin/env bash\necho ok\n", encoding="utf-8")

    # Taskcard referencing stub guard
    taskcard = tmp_path / "task.md"
    taskcard.write_text("guard_cmd: scripts/guards/stub_guard.sh\n", encoding="utf-8")

    queue = TaskQueue(base_dir=tmp_path)
    store = ArtifactStore(base_dir=tmp_path)
    adapter = NovelSystemAdapter(repo_root=tmp_path)

    job = queue.enqueue(taskcard_path=str(taskcard), adapter_id=adapter.adapter_id)

    coordination = {}
    runnable = compute_runnable(
        jobs=[{"job_id": job.job_id, "state": "QUEUED"}],
        coordination=coordination,
        running_jobs=[],
        worker_slots=1,
    )
    assert runnable == [job.job_id]

    pool = WorkerPool(queue, store, adapter)
    pool.run(job.job_id)

    job_dir = tmp_path / "artifacts" / "mswea" / "tasks" / job.job_id
    assert (job_dir / "status.json").exists()
    assert (job_dir / "handoff.json").exists()
    assert (job_dir / "evidence.stdout").exists()

    handoff = (job_dir / "handoff.json").read_text(encoding="utf-8")
    assert "next_steps" in handoff
