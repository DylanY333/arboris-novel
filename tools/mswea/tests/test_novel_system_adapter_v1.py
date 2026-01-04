from pathlib import Path

from tools.mswea.mswea_core.adapters.novel_system.adapter_v1 import NovelSystemAdapter


class DummyJob:
    def __init__(self, taskcard_path: str, job_id: str) -> None:
        self.taskcard_path = taskcard_path
        self.job_id = job_id


def test_adapter_id() -> None:
    adapter = NovelSystemAdapter(repo_root=Path.cwd())
    assert adapter.adapter_id == "novel_system"


def test_guard_command_generation(tmp_path: Path) -> None:
    taskcard = tmp_path / "task.md"
    taskcard.write_text("guard_cmd: scripts/guards/ns_auto_002_queue_runner_v1_run_all.sh\n", encoding="utf-8")

    adapter = NovelSystemAdapter(repo_root=Path.cwd())
    job = DummyJob(str(taskcard), "job-1")
    argv = adapter.evidence_pack_command(job)

    assert argv[0] == "bash"
    assert "scripts/guards/ns_auto_002_queue_runner_v1_run_all.sh" in argv[1]


def test_missing_guard_blocks(tmp_path: Path) -> None:
    taskcard = tmp_path / "task.md"
    taskcard.write_text("guard_cmd: scripts/guards/does_not_exist.sh\n", encoding="utf-8")

    adapter = NovelSystemAdapter(repo_root=Path.cwd())
    job = DummyJob(str(taskcard), "job-2")
    argv = adapter.scope_guard_command(job)

    assert argv == []
    assert adapter.missing_guard_blockers() == ["missing_guard"]


def test_exit_code_mapping() -> None:
    adapter = NovelSystemAdapter(repo_root=Path.cwd())
    assert adapter.map_exit_code(0) == "PASS"
    assert adapter.map_exit_code(1) == "FAIL"
