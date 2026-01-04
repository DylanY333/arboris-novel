from pathlib import Path

from tools.mswea.mswea_core.artifact_store_v1 import ArtifactStore


def test_artifact_store_creates_files(tmp_path: Path) -> None:
    store = ArtifactStore(base_dir=tmp_path)
    refs = store.write_all(
        job_id="job-1",
        task_id="task-1",
        state="PASS",
        stdout="ok\n",
        last_cmd="echo ok",
        blockers=[],
        next_steps=["review"],
    )

    assert refs.changes_path.exists()
    assert refs.stdout_path.exists()
    assert refs.status_path.exists()
    assert refs.handoff_path.exists()


def test_handoff_required_fields(tmp_path: Path) -> None:
    store = ArtifactStore(base_dir=tmp_path)
    refs = store.write_all(
        job_id="job-2",
        task_id="",
        state="FAIL",
        stdout="fail\n",
        last_cmd="run",
        blockers=["error"],
        next_steps=["fix"],
    )

    data = refs.handoff_path.read_text(encoding="utf-8")
    for key in [
        "task_id",
        "job_id",
        "state",
        "last_cmd",
        "stdout_ref",
        "patch_ref",
        "blockers",
        "next_steps",
    ]:
        assert f"\"{key}\"" in data

    assert "evidence.stdout" in data
    assert "changes.cached.patch" in data


def test_stdout_written_verbatim(tmp_path: Path) -> None:
    store = ArtifactStore(base_dir=tmp_path)
    refs = store.write_all(
        job_id="job-3",
        task_id="task-3",
        state="PASS",
        stdout="line1\nline2\n",
        last_cmd="cmd",
        blockers=[],
        next_steps=["ok"],
    )

    assert refs.stdout_path.read_text(encoding="utf-8") == "line1\nline2\n"
