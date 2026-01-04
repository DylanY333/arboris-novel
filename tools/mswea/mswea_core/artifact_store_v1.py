from __future__ import annotations

import json
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import List, Optional


@dataclass
class ArtifactRefs:
    job_id: str
    root_dir: Path

    @property
    def changes_path(self) -> Path:
        return self.root_dir / "changes.cached.patch"

    @property
    def stdout_path(self) -> Path:
        return self.root_dir / "evidence.stdout"

    @property
    def status_path(self) -> Path:
        return self.root_dir / "status.json"

    @property
    def handoff_path(self) -> Path:
        return self.root_dir / "handoff.json"


def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


class ArtifactStore:
    def __init__(self, base_dir: Optional[Path] = None) -> None:
        self.base_dir = Path(base_dir) if base_dir else Path.cwd()
        self.tasks_root = self.base_dir / "artifacts" / "mswea" / "tasks"

    def _job_dir(self, job_id: str) -> Path:
        return self.tasks_root / job_id

    def write_all(
        self,
        job_id: str,
        task_id: str,
        state: str,
        stdout: str,
        last_cmd: str,
        blockers: List[str],
        next_steps: List[str],
        last_error: Optional[str] = None,
    ) -> ArtifactRefs:
        if not next_steps:
            raise ValueError("next_steps must contain at least one item")

        job_dir = self._job_dir(job_id)
        job_dir.mkdir(parents=True, exist_ok=True)

        refs = ArtifactRefs(job_id=job_id, root_dir=job_dir)

        refs.changes_path.write_text("", encoding="utf-8")
        refs.stdout_path.write_text(stdout, encoding="utf-8")

        status = {
            "job_id": job_id,
            "state": state,
            "updated_at": now_iso(),
        }
        if refs.status_path.exists():
            existing = json.loads(refs.status_path.read_text(encoding="utf-8"))
            status = {**existing, **status}
        if last_error:
            status["last_error"] = last_error
        refs.status_path.write_text(json.dumps(status, indent=2) + "\n", encoding="utf-8")

        handoff = {
            "task_id": task_id,
            "job_id": job_id,
            "state": state,
            "last_cmd": last_cmd,
            "stdout_ref": str(Path("artifacts/mswea/tasks") / job_id / "evidence.stdout"),
            "patch_ref": str(Path("artifacts/mswea/tasks") / job_id / "changes.cached.patch"),
            "blockers": blockers,
            "next_steps": next_steps,
        }
        refs.handoff_path.write_text(json.dumps(handoff, indent=2) + "\n", encoding="utf-8")

        return refs
