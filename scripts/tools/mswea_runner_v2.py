#!/usr/bin/env python3
import argparse
import os
import subprocess
import sys
from pathlib import Path

REPO_ROOT = os.path.abspath(os.getcwd())
sys.path.insert(0, REPO_ROOT)

from scripts.tools.task_state_manager_v1 import update_task_state


def parse_args():
    parser = argparse.ArgumentParser(description="MSWEA runner v2")
    parser.add_argument("--task-id", dest="task_id")
    parser.add_argument("--guard-path", dest="guard_path")
    return parser.parse_args()


def _command_string() -> str:
    return "python3 " + " ".join(sys.argv)


def _sync_env() -> dict[str, str]:
    env = os.environ.copy()
    env.setdefault("NS_ORCH_GATE_TOKEN", "orchestrator_v2")
    return env


def _run_resume_guard(task_id: str | None) -> tuple[int, dict[str, str], str]:
    guard_script = Path(REPO_ROOT) / "scripts" / "guards" / "ns_task_resume_guard_v1.sh"
    if not guard_script.exists():
        return 0, {}, ""
    result = subprocess.run(
        [str(guard_script), "--current-task-id", task_id or ""],
        cwd=REPO_ROOT,
        env=_sync_env(),
        text=True,
        capture_output=True,
        check=False,
    )
    markers: dict[str, str] = {}
    for line in result.stdout.splitlines():
        if "=" not in line:
            continue
        key, value = line.split("=", 1)
        markers[key.strip()] = value.strip()
    return result.returncode, markers, result.stdout


def main():
    args = parse_args()
    orch_gate = os.environ.get("NS_ORCH_GATE_TOKEN")
    if orch_gate != "orchestrator_v2":
        print("BLOCKED_BY_ORCHESTRATOR=1")
        print(f"TASK_ID={args.task_id or ''}")
        print(f"GUARD_PATH={args.guard_path or ''}")
        print("ARTIFACT_DIR=")
        print("exit=1")
        return 1

    guard_code, guard_markers, guard_stdout = _run_resume_guard(args.task_id)
    if guard_code == 2:
        resume_task_id = guard_markers.get("RESUME_TASK_ID", "")
        if resume_task_id and resume_task_id != (args.task_id or ""):
            print("BLOCKED_BY_RESUME_REQUIRED=1")
            sys.stdout.write(guard_stdout)
            print(f"TASK_ID={args.task_id or ''}")
            print(f"GUARD_PATH={args.guard_path or ''}")
            print("ARTIFACT_DIR=")
            print("exit=2")
            return 2
    elif guard_code != 0:
        print("RUNNER_RESUME_GUARD=FAIL")
        print(f"TASK_ID={args.task_id or ''}")
        print(f"GUARD_PATH={args.guard_path or ''}")
        print("ARTIFACT_DIR=")
        print("exit=2")
        return 2

    if args.task_id:
        try:
            update_task_state(
                task_id=args.task_id,
                set_step="execute",
                state="RUNNING",
                last_command=_command_string(),
                wave_id=os.environ.get("NS_ORCH_WAVE_ID"),
                wave_status=os.environ.get("NS_ORCH_WAVE_STATUS"),
            )
        except RuntimeError as exc:
            if str(exc).startswith("ACTIVE_TASK_MISMATCH:"):
                print("ACTIVE_TASK_MISMATCH=1")
                print(f"ACTIVE_TASK_ID={str(exc).split(':', 1)[1]}")
                print("exit=1")
                return 1
            raise

    from tools.mswea.mswea_core.runner.runner_executor_v2 import run_guard

    repo_root = REPO_ROOT
    try:
        result = run_guard(args.task_id, args.guard_path, repo_root)
    except ValueError as exc:
        print(f"RUNNER_EXECUTOR=FAIL")
        print(f"TASK_ID={args.task_id or ''}")
        print(f"GUARD_PATH={args.guard_path or ''}")
        print("ARTIFACT_DIR=")
        print("exit=2")
        print(str(exc), file=sys.stderr)
        return 2

    if args.task_id:
        result_state = result["state"]
        next_step = "seal" if result_state == "PASS" else "verify"
        task_status = "COMPLETE" if result_state == "PASS" else "BLOCKED"
        blocked_reason = None
        if result_state == "BLOCKED":
            blockers = result.get("blockers", [])
            blocked_reason = blockers[0] if blockers else "external_dependency"
        update_task_state(
            task_id=args.task_id,
            set_step=next_step,
            state=result_state,
            job_id=result.get("job_id", ""),
            artifact_dir=result.get("artifact_dir", ""),
            last_command=_command_string(),
            blocked_reason=blocked_reason,
            wave_id=os.environ.get("NS_ORCH_WAVE_ID"),
            wave_status="COMPLETE" if result_state == "PASS" else os.environ.get("NS_ORCH_WAVE_STATUS"),
            resume_required=False if result_state == "PASS" else True,
            task_status=task_status,
        )

    if result["state"] == "BLOCKED":
        print("RUNNER_PREFLIGHT=BLOCKED")
        for blocker in result.get("blockers", []):
            print(f"{blocker}=1")
    print(f"RUNNER_EXECUTOR={result['state']}")
    print(f"TASK_ID={result['task_id']}")
    print(f"GUARD_PATH={result['guard_path']}")
    print(f"ARTIFACT_DIR={result['artifact_dir']}")
    print(f"exit={result['exit_code']}")
    return result["exit_code"]


if __name__ == "__main__":
    sys.exit(main())
