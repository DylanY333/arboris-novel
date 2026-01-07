import json
from pathlib import Path

from tools.mswea.mswea_core.evolution.failure_miner_v1 import mine_failure_patterns


def _write_json(path: Path, payload: dict) -> None:
    path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")


def _write_pack(job_dir: Path, state: str, exit_code: int, blockers, missing_refs):
    pack_dir = job_dir / "policy_pack"
    pack_dir.mkdir(parents=True, exist_ok=True)
    evidence_refs = {
        "status_json": "status.json",
        "handoff_json": "handoff.json",
        "evidence_stdout": "" if "evidence_stdout" in missing_refs else "evidence.stdout",
        "changes_patch": "" if "changes_patch" in missing_refs else "changes.cached.patch",
    }
    _write_json(
        pack_dir / "pack_index.json",
        {
            "state": state,
            "exit_code": exit_code,
            "blockers": blockers,
            "evidence_refs": evidence_refs,
        },
    )


def test_failure_miner_aggregates_patterns(tmp_path):
    root = tmp_path
    tasks_root = root / "artifacts" / "mswea" / "tasks"

    _write_pack(tasks_root / "job-1", "FAIL", 2, ["BLOCKED_BY_ENV_DRIFT"], ["evidence_stdout"])
    _write_pack(tasks_root / "job-2", "BLOCKED", 1, ["BLOCKED_BY_ENV_DRIFT"], ["changes_patch"])
    _write_pack(tasks_root / "job-3", "ASSUMPTION_BREAK", 3, ["ASSUMPTION_X"], [])

    result = mine_failure_patterns(str(root))

    output_dir = root / "artifacts" / "mswea" / "evolution"
    assert (output_dir / "failure_patterns_v1.json").exists()
    assert (output_dir / "failure_patterns_v1.md").exists()

    assert result["totals"]["jobs"] == 3
    assert {item["name"]: item["count"] for item in result["by_result"]} == {
        "ASSUMPTION_BREAK": 1,
        "BLOCKED": 1,
        "FAIL": 1,
    }
    assert {item["name"]: item["count"] for item in result["blockers"]} == {
        "ASSUMPTION_X": 1,
        "BLOCKED_BY_ENV_DRIFT": 2,
    }


def test_failure_miner_deterministic_and_empty(tmp_path):
    root = tmp_path
    first = mine_failure_patterns(str(root))
    second = mine_failure_patterns(str(root))

    assert first == second
    assert first["totals"]["jobs"] == 0
