from pathlib import Path

from scripts.tools import mswea_local_exec_enqueue_v1


def test_enqueue_deterministic_id(tmp_path: Path) -> None:
    artifacts_root = tmp_path / "artifacts"
    patch_path = tmp_path / "sample.patch"
    patch_path.write_text("diff --git a/a b/a\n", encoding="utf-8")

    first = mswea_local_exec_enqueue_v1.enqueue_patch(
        patch_path,
        artifacts_root,
        task_id="TASK-1",
        commit_message="msg",
        merge_chain=False,
        tag_name=None,
    )
    second = mswea_local_exec_enqueue_v1.enqueue_patch(
        patch_path,
        artifacts_root,
        task_id="TASK-1",
        commit_message="msg",
        merge_chain=False,
        tag_name=None,
    )

    assert first == second
    inbox = artifacts_root / "mswea" / "local_exec" / "inbox"
    assert (inbox / f"{first}.patch").exists()
    assert (inbox / f"{first}.json").exists()
