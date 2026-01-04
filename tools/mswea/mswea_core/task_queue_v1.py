from __future__ import annotations

import json
from pathlib import Path
from typing import List, Optional
from uuid import uuid4

from .task_models_v1 import Job, VALID_STATES, now_iso


class TaskQueue:
    def __init__(self, base_dir: Optional[Path] = None) -> None:
        self.base_dir = Path(base_dir) if base_dir else Path.cwd()
        self.tasks_root = self.base_dir / "artifacts" / "mswea" / "tasks"

    def _job_dir(self, job_id: str) -> Path:
        return self.tasks_root / job_id

    def _status_path(self, job_id: str) -> Path:
        return self._job_dir(job_id) / "status.json"

    def enqueue(self, taskcard_path: str, adapter_id: str, task_id: Optional[str] = None) -> Job:
        job_id = f"job-{uuid4().hex}"
        ts = now_iso()
        job = Job(
            job_id=job_id,
            task_id=task_id,
            state="QUEUED",
            adapter_id=adapter_id,
            taskcard_path=taskcard_path,
            created_at=ts,
            updated_at=ts,
        )
        self._write_status(job)
        return job

    def load(self, job_id: str) -> Job:
        status_path = self._status_path(job_id)
        data = json.loads(status_path.read_text(encoding="utf-8"))
        return Job.from_dict(data)

    def list_jobs(self) -> List[Job]:
        if not self.tasks_root.exists():
            return []
        jobs: List[Job] = []
        for status_path in sorted(self.tasks_root.glob("*/status.json")):
            data = json.loads(status_path.read_text(encoding="utf-8"))
            jobs.append(Job.from_dict(data))
        return jobs

    def update_state(self, job_id: str, new_state: str, last_error: Optional[str] = None) -> Job:
        if new_state not in VALID_STATES:
            raise ValueError(f"invalid state: {new_state}")
        job = self.load(job_id)
        job.state = new_state
        job.last_error = last_error
        job.updated_at = now_iso()
        self._write_status(job)
        return job

    def _write_status(self, job: Job) -> None:
        job_dir = self._job_dir(job.job_id)
        job_dir.mkdir(parents=True, exist_ok=True)
        status_path = job_dir / "status.json"
        status_path.write_text(json.dumps(job.to_dict(), indent=2) + "\n", encoding="utf-8")
