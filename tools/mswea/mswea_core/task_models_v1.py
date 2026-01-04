from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Optional


VALID_STATES = {
    "QUEUED",
    "RUNNING",
    "PASS",
    "FAIL",
    "BLOCKED",
    "NEEDS_REVIEW",
    "ABORTED",
}


def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


@dataclass
class Job:
    job_id: str
    task_id: Optional[str]
    state: str
    adapter_id: str
    taskcard_path: str
    created_at: str
    updated_at: str
    last_error: Optional[str] = None

    def to_dict(self) -> dict:
        return {
            "job_id": self.job_id,
            "task_id": self.task_id,
            "state": self.state,
            "adapter_id": self.adapter_id,
            "taskcard_path": self.taskcard_path,
            "created_at": self.created_at,
            "updated_at": self.updated_at,
            "last_error": self.last_error,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Job":
        return cls(
            job_id=data["job_id"],
            task_id=data.get("task_id"),
            state=data["state"],
            adapter_id=data["adapter_id"],
            taskcard_path=data["taskcard_path"],
            created_at=data["created_at"],
            updated_at=data["updated_at"],
            last_error=data.get("last_error"),
        )
