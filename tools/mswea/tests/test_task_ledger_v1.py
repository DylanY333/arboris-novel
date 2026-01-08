from pathlib import Path

from tools.mswea.mswea_core.roadmap.task_ledger_v1 import write_event


def test_write_event_appends_jsonl(tmp_path: Path) -> None:
    base_dir = tmp_path
    job_dir = base_dir / "artifacts" / "mswea" / "tasks" / "job-1"
    job_dir.mkdir(parents=True)

    ledger_path = write_event(
        job_dir=job_dir,
        task_id="TASK-1",
        result="PASS",
        event_type="RUN_STARTED",
        refs=["artifacts/mswea/tasks/job-1/closeout/closeout.json"],
        base_dir=base_dir,
        ts_utc="2025-01-01T00:00:00Z",
    )

    first_line = ledger_path.read_text(encoding="utf-8")

    write_event(
        job_dir=job_dir,
        task_id="TASK-1",
        result="PASS",
        event_type="RUN_FINISHED",
        refs=["artifacts/mswea/tasks/job-1/closeout/closeout.json"],
        base_dir=base_dir,
        ts_utc="2025-01-01T00:00:01Z",
    )

    lines = ledger_path.read_text(encoding="utf-8").splitlines()
    assert len(lines) == 2
    assert lines[0] == first_line.strip()

    assert '"schema_version": "ledger_event_v1"' in lines[0]
    assert '"event_type": "RUN_STARTED"' in lines[0]
    assert '"event_type": "RUN_FINISHED"' in lines[1]
