from __future__ import annotations

from pathlib import Path
import shutil


def compute_worktree_path(job_id: str, base_dir: Path | None = None) -> Path:
    root = Path(base_dir) if base_dir else Path(".mswea") / "worktrees"
    return root / job_id


def create_temp_workspace(job_id: str, base_dir: Path) -> Path:
    path = compute_worktree_path(job_id, base_dir=base_dir)
    path.mkdir(parents=True, exist_ok=True)
    return path


def cleanup_temp_workspace(path: Path) -> None:
    if path.exists():
        shutil.rmtree(path)
