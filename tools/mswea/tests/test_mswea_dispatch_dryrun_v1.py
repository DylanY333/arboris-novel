import json
import os
import subprocess
from pathlib import Path


def _write(path: Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")


def test_dispatch_dryrun_outputs_commands(tmp_path: Path) -> None:
    artifacts_root = tmp_path / "artifacts"
    plan = {
        "schema_version": "dispatch_plan_v1",
        "global_top": [
            {"task_id": "TASK-1"},
            {"task_id": "TASK-2"},
        ],
    }
    _write(artifacts_root / "mswea" / "schedule" / "dispatch_plan_v1.json", plan)

    env = os.environ.copy()
    env["MSWEA_ARTIFACTS_ROOT"] = str(artifacts_root)
    result = subprocess.run(
        ["python3", "scripts/tools/mswea_dispatch_dryrun_v1.py"],
        cwd=Path.cwd(),
        capture_output=True,
        text=True,
        env=env,
        check=True,
    )

    output = result.stdout
    assert "mswea_runner_v2.py --task-id TASK-1" in output
    assert "mswea_runner_v2.py --task-id TASK-2" in output

    audit_path = artifacts_root / "mswea" / "schedule" / "dispatch_audit_v1.jsonl"
    assert audit_path.exists()
    audit_lines = audit_path.read_text(encoding="utf-8").splitlines()
    assert audit_lines
    entry = json.loads(audit_lines[-1])
    assert entry["mode"] == "DRY_RUN"
