from __future__ import annotations

import subprocess
from typing import List, Optional

from .artifact_store_v1 import ArtifactStore
from .task_queue_v1 import TaskQueue


class WorkerPool:
    def __init__(self, queue: TaskQueue, store: ArtifactStore, adapter) -> None:
        self.queue = queue
        self.store = store
        self.adapter = adapter

    def run(self, job_id: str) -> None:
        job = self.queue.load(job_id)
        builder_cmd = self.adapter.evidence_pack_command(job)
        if not builder_cmd:
            self._write_blocked(job, "missing_command")
            return

        builder = subprocess.run(builder_cmd, capture_output=True, text=True)
        builder_out = builder.stdout + builder.stderr

        verify_cmd = self.adapter.verify_command(job)
        if not verify_cmd:
            self._write_blocked(job, "missing_command")
            return

        verifier = subprocess.run(verify_cmd, capture_output=True, text=True)
        verifier_out = verifier.stdout + verifier.stderr

        stdout = builder_out + verifier_out
        if builder.returncode == 0 and verifier.returncode == 0:
            state = "PASS"
            last_error: Optional[str] = None
            blockers: List[str] = []
            next_steps = ["review"]
        else:
            state = "FAIL"
            last_error = "verifier_failed" if verifier.returncode != 0 else "builder_failed"
            blockers = ["verification_failed"]
            next_steps = ["inspect failure"]

        self.queue.update_state(job_id, state, last_error=last_error)
        self.store.write_all(
            job_id=job_id,
            task_id=job.task_id or "",
            state=state,
            stdout=stdout,
            last_cmd=" ".join(builder_cmd),
            blockers=blockers,
            next_steps=next_steps,
            last_error=last_error,
        )

    def _write_blocked(self, job, reason: str) -> None:
        state = "BLOCKED"
        last_error = reason
        blockers = [reason]
        next_steps = ["provide command"]
        self.queue.update_state(job.job_id, state, last_error=last_error)
        self.store.write_all(
            job_id=job.job_id,
            task_id=job.task_id or "",
            state=state,
            stdout="",
            last_cmd="",
            blockers=blockers,
            next_steps=next_steps,
            last_error=last_error,
        )
