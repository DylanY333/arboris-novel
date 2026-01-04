from pathlib import Path

from tools.mswea.mswea_core.workspace_manager_v1 import (
    cleanup_temp_workspace,
    compute_worktree_path,
    create_temp_workspace,
)


def test_compute_path_includes_job_id(tmp_path: Path) -> None:
    path = compute_worktree_path("job-123", base_dir=tmp_path)
    assert "job-123" in str(path)


def test_create_and_cleanup(tmp_path: Path) -> None:
    ws = create_temp_workspace("job-abc", base_dir=tmp_path)
    assert ws.exists()

    cleanup_temp_workspace(ws)
    assert not ws.exists()
