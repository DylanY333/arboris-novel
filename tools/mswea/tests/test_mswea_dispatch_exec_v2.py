import importlib.util
import json
import threading
import time
from pathlib import Path
from typing import List


def _load_module():
    path = Path("scripts/tools/mswea_dispatch_exec_v2.py")
    spec = importlib.util.spec_from_file_location("mswea_dispatch_exec_v2", path)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


def _write_json(path: Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")


def _read_audit(audit_path: Path) -> List[dict]:
    lines = audit_path.read_text(encoding="utf-8").splitlines()
    return [json.loads(line) for line in lines]


def test_dispatch_exec_dry_run_no_subprocess(tmp_path: Path) -> None:
    module = _load_module()
    artifacts_root = tmp_path / "artifacts" / "mswea"
    plan_path = artifacts_root / "schedule" / "dispatch_plan_v1.json"
    plan = {
        "schema_version": "dispatch_plan_v1",
        "global_top": [
            {"task_id": "TASK-READY", "guard_path": "scripts/guards/guard_1.sh"},
            {
                "task_id": "TASK-LOCKED",
                "dag_status": "LOCKED",
                "missing_deps": ["TASK-X"],
            },
        ],
    }
    _write_json(plan_path, plan)

    run_calls: List[List[str]] = []

    def _run_command(args: List[str]) -> int:
        run_calls.append(args)
        return 0

    entries = module.dispatch_exec(
        plan_path,
        artifacts_root,
        mode="DRY_RUN",
        max_parallel=2,
        run_command=_run_command,
    )

    assert run_calls == []
    audit_path = artifacts_root / "schedule" / "dispatch_audit_v1.jsonl"
    assert audit_path.exists()
    audit_entries = _read_audit(audit_path)
    assert [entry["task_id"] for entry in audit_entries] == [
        "TASK-READY",
        "TASK-LOCKED",
    ]
    assert entries[0]["result"] == "PASS"
    assert entries[1]["result"] == "BLOCKED"
    assert entries[1]["reason"] == "MISSING_DEPS"


def test_dispatch_exec_seq_runs_ready_only(tmp_path: Path) -> None:
    module = _load_module()
    artifacts_root = tmp_path / "artifacts" / "mswea"
    plan_path = artifacts_root / "schedule" / "dispatch_plan_v1.json"
    plan = {
        "schema_version": "dispatch_plan_v1",
        "global_top": [
            {"task_id": "TASK-READY", "guard_path": "scripts/guards/guard_1.sh"},
            {"task_id": "TASK-LOCKED", "dag_status": "LOCKED"},
        ],
    }
    _write_json(plan_path, plan)

    run_calls: List[List[str]] = []

    def _run_command(args: List[str]) -> int:
        run_calls.append(args)
        return 0

    entries = module.dispatch_exec(
        plan_path,
        artifacts_root,
        mode="EXEC_SEQ",
        max_parallel=2,
        run_command=_run_command,
    )

    assert run_calls == [
        [
            "python3",
            "scripts/tools/mswea_runner_v2.py",
            "--guard-path",
            "scripts/guards/guard_1.sh",
        ]
    ]
    assert entries[0]["result"] == "PASS"
    assert entries[1]["result"] == "BLOCKED"


def test_dispatch_exec_par_respects_max_parallel(tmp_path: Path) -> None:
    module = _load_module()
    artifacts_root = tmp_path / "artifacts" / "mswea"
    plan_path = artifacts_root / "schedule" / "dispatch_plan_v1.json"
    plan = {
        "schema_version": "dispatch_plan_v1",
        "global_top": [
            {"task_id": "TASK-1"},
            {"task_id": "TASK-2"},
        ],
    }
    _write_json(plan_path, plan)

    lock = threading.Lock()
    active = 0
    max_active = 0

    def _run_command(args: List[str]) -> int:
        nonlocal active, max_active
        with lock:
            active += 1
            max_active = max(max_active, active)
        time.sleep(0.01)
        with lock:
            active -= 1
        return 0

    module.dispatch_exec(
        plan_path,
        artifacts_root,
        mode="EXEC_PAR",
        max_parallel=1,
        run_command=_run_command,
    )

    assert max_active <= 1


def test_dispatch_exec_deterministic(tmp_path: Path) -> None:
    module = _load_module()
    plan = {
        "schema_version": "dispatch_plan_v1",
        "global_top": [
            {"task_id": "TASK-READY"},
            {"task_id": "TASK-LOCKED", "dag_status": "LOCKED"},
        ],
    }

    artifacts_root_a = tmp_path / "a" / "artifacts" / "mswea"
    plan_path_a = artifacts_root_a / "schedule" / "dispatch_plan_v1.json"
    _write_json(plan_path_a, plan)
    entries_a = module.dispatch_exec(
        plan_path_a,
        artifacts_root_a,
        mode="DRY_RUN",
        max_parallel=2,
    )

    artifacts_root_b = tmp_path / "b" / "artifacts" / "mswea"
    plan_path_b = artifacts_root_b / "schedule" / "dispatch_plan_v1.json"
    _write_json(plan_path_b, plan)
    entries_b = module.dispatch_exec(
        plan_path_b,
        artifacts_root_b,
        mode="DRY_RUN",
        max_parallel=2,
    )

    assert entries_a == entries_b
