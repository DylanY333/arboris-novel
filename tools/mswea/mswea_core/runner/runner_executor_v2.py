import os

from .evidence_capture_v2 import run_and_capture, seed_policy_pack
from .preflight_v1 import run_preflight
from .runner_models_v1 import (
    build_handoff,
    build_status,
    ensure_dir,
    new_job_id,
    utc_now_iso,
    write_bytes,
    write_json,
)
from tools.mswea.mswea_core.roadmap.dag_gate_v1 import gate_task_from_files


def resolve_guard_path(task_id, guard_path, repo_root):
    if bool(task_id) == bool(guard_path):
        raise ValueError("Provide exactly one of task_id or guard_path")
    if guard_path:
        if not os.path.isabs(guard_path):
            guard_path = os.path.join(repo_root, guard_path)
        return os.path.abspath(guard_path)
    normalized = task_id.lower().replace("-", "_")
    guard_name = f"{normalized}_v1_run_all.sh"
    return os.path.abspath(os.path.join(repo_root, "scripts", "guards", guard_name))


def run_guard(task_id, guard_path, repo_root):
    job_id = new_job_id()
    started_at = utc_now_iso()

    artifact_dir = os.path.join(repo_root, "artifacts", "mswea", "tasks", job_id)
    ensure_dir(artifact_dir)

    evidence_path = os.path.join(artifact_dir, "evidence.stdout")
    status_path = os.path.join(artifact_dir, "status.json")
    handoff_path = os.path.join(artifact_dir, "handoff.json")
    patch_path = os.path.join(artifact_dir, "changes.cached.patch")

    resolved_guard = resolve_guard_path(task_id, guard_path, repo_root)
    if not os.path.isfile(resolved_guard):
        raise FileNotFoundError(resolved_guard)

    preflight_root = repo_root
    if not os.path.isdir(os.path.join(preflight_root, ".git")):
        preflight_root = os.path.abspath(os.getcwd())

    preflight = run_preflight(preflight_root)
    if not preflight["ok"]:
        write_bytes(evidence_path, b"")
        write_bytes(patch_path, b"")
        finished_at = utc_now_iso()
        state = "BLOCKED"
        exit_code = 1
        status_payload = build_status(
            job_id, task_id, state, exit_code, started_at, finished_at, preflight=preflight
        )
        status_payload["command"] = ["preflight"]
        status_payload["duration_ms"] = 0
        status_payload["capture_bytes"] = 0
        write_json(status_path, status_payload)

        handoff_payload = build_handoff(
            job_id=job_id,
            state=state,
            last_cmd=["preflight"],
            stdout_ref=evidence_path,
            patch_ref=patch_path,
            blockers=preflight.get("blockers", []),
            next_steps=preflight.get("next_steps", []),
        )
        write_json(handoff_path, handoff_payload)

        seed_policy_pack(
            artifact_dir,
            {
                "job_id": job_id,
                "task_id": task_id or "",
                "state": state,
                "exit_code": exit_code,
                "blockers": preflight.get("blockers", []),
            },
        )

        return {
            "job_id": job_id,
            "task_id": task_id or "",
            "guard_path": resolved_guard,
            "artifact_dir": artifact_dir,
            "exit_code": exit_code,
            "state": state,
            "blockers": preflight.get("blockers", []),
            "preflight": preflight,
        }

    if task_id:
        gate_result = gate_task_from_files(repo_root, task_id)
        if gate_result["result"] == "BLOCKED":
            ensure_dir(os.path.join(artifact_dir, "closeout"))
            write_bytes(evidence_path, b"")
            write_bytes(patch_path, b"")
            finished_at = utc_now_iso()
            state = "BLOCKED"
            exit_code = 0

            missing = gate_result.get("missing_deps", [])
            closeout_payload = {
                "schema_version": "closeout_v1",
                "job_id": job_id,
                "task_id": task_id,
                "result": state,
                "decision_required": True,
                "blockers": [gate_result.get("reason", "DAG_LOCKED")],
                "assumptions_triggered": [],
                "evidence_refs": {},
                "recommended_actions": [],
            }
            write_json(os.path.join(artifact_dir, "closeout", "closeout.json"), closeout_payload)

            closeout_lines = [
                "# Closeout Report v1",
                "",
                f"JOB_ID={job_id}",
                f"TASK_ID={task_id}",
                "",
                "DAG_STATUS=LOCKED",
                f"MISSING_DEPENDENCIES={missing}",
            ]
            write_bytes(
                os.path.join(artifact_dir, "closeout", "closeout.md"),
                ("\n".join(closeout_lines) + "\n").encode("utf-8"),
            )

            status_payload = build_status(
                job_id, task_id, state, exit_code, started_at, finished_at, preflight=preflight
            )
            status_payload["command"] = ["dag_gate"]
            status_payload["duration_ms"] = 0
            status_payload["capture_bytes"] = 0
            write_json(status_path, status_payload)

            handoff_payload = build_handoff(
                job_id=job_id,
                state=state,
                last_cmd=["dag_gate"],
                stdout_ref=evidence_path,
                patch_ref=patch_path,
                blockers=[gate_result.get("reason", "DAG_LOCKED")],
                next_steps=["Resolve DAG dependencies"],
            )
            write_json(handoff_path, handoff_payload)

            return {
                "job_id": job_id,
                "task_id": task_id,
                "guard_path": resolved_guard,
                "artifact_dir": artifact_dir,
                "exit_code": exit_code,
                "state": state,
                "blockers": [gate_result.get("reason", "DAG_LOCKED")],
                "preflight": preflight,
            }

    cmd = [resolved_guard]
    capture = run_and_capture(cmd, artifact_dir)
    exit_code = capture["exit_code"]
    finished_at = utc_now_iso()

    write_bytes(patch_path, b"")

    state = "PASS" if exit_code == 0 else "FAIL"
    status_payload = build_status(
        job_id, task_id, state, exit_code, started_at, finished_at, preflight=preflight
    )
    status_payload["command"] = cmd
    status_payload["duration_ms"] = capture["duration_ms"]
    status_payload["capture_bytes"] = capture["capture_bytes"]
    write_json(status_path, status_payload)

    handoff_payload = build_handoff(
        job_id=job_id,
        state=state,
        last_cmd=cmd,
        stdout_ref=capture["evidence_path"],
        patch_ref=patch_path,
        blockers=[],
        next_steps=[],
    )
    write_json(handoff_path, handoff_payload)

    seed_policy_pack(
        artifact_dir,
        {
            "job_id": job_id,
            "task_id": task_id or "",
            "state": state,
            "exit_code": exit_code,
            "blockers": [],
        },
    )

    return {
        "job_id": job_id,
        "task_id": task_id or "",
        "guard_path": resolved_guard,
        "artifact_dir": artifact_dir,
        "exit_code": exit_code,
        "state": state,
        "blockers": [],
        "preflight": preflight,
    }
