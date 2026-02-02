#!/usr/bin/env python3
"""
Codex CLI Execution Adapter v1 (dry-run only).

- Input: job JSON (W2-02 output) path.
- Behavior: validate job contract, respect Wave2 dispatch policy KillSwitch,
  invoke Codex CLI in dry-run mode, and emit an evidence pack compatible with
  Wave 1 close-loop expectations.
- Output: deterministic evidence files under the requested out dir even on
  failure.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shlex
import shutil
import subprocess
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Tuple

REPO_ROOT = Path(__file__).resolve().parents[3]
DISPATCH_POLICY_PATH = (
    REPO_ROOT / "docs" / "mswea" / "contracts" / "wave2_codex_cli_dispatch_policy_ssot_v1.md"
)
EXPECTED_GATE_COMMANDS = {
    "G0": "bash scripts/dev/wave2_gates.sh g0",
    "G1": "bash scripts/dev/wave2_gates.sh g1",
    "G2": "bash scripts/dev/wave2_gates.sh g2",
    "G3": "bash scripts/dev/wave2_gates.sh g3",
}
EXPECTED_GATE_ORDER = ["G0", "G1", "G2", "G3"]


class AdapterError(Exception):
    """Raised when adapter preconditions fail before invoking Codex CLI."""


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Codex CLI dry-run adapter")
    parser.add_argument(
        "--job-path",
        required=True,
        type=Path,
        help="Path to job JSON (e.g. data/codex_jobs/<TASK_ID>.job.json)",
    )
    parser.add_argument(
        "--offline",
        action="store_true",
        help="Force offline dry-run mode (no external CLI calls).",
    )
    parser.add_argument(
        "--out-dir",
        required=False,
        type=Path,
        help="Output directory for evidence pack (default: artifacts/codex_dryrun/<task>/<ts>)",
    )
    parser.add_argument(
        "--timestamp",
        required=False,
        help="Optional UTC timestamp override (YYYYmmdd_HHMMSS).",
    )
    return parser.parse_args()


def read_json(path: Path) -> Dict:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise AdapterError(f"invalid_job_json: {exc}") from exc


def validate_job(job: Dict) -> None:
    gates = job.get("gates_v1")
    if not isinstance(gates, dict):
        raise AdapterError("missing_gates_v1")

    commands = gates.get("commands")
    if not isinstance(commands, dict):
        raise AdapterError("missing_gate_commands")
    mismatched = [g for g, expected in EXPECTED_GATE_COMMANDS.items() if commands.get(g) != expected]
    if mismatched:
        raise AdapterError(f"gates_command_mismatch:{','.join(mismatched)}")

    order = gates.get("order")
    if order != EXPECTED_GATE_ORDER:
        raise AdapterError("gate_order_invalid")

    scope = job.get("scope_lock")
    if not isinstance(scope, dict):
        raise AdapterError("missing_scope_lock")
    for key in ("allowed_paths", "forbidden_paths", "expected_outputs"):
        value = scope.get(key)
        if not isinstance(value, list):
            raise AdapterError(f"scope_lock_missing_{key}")


def load_kill_switch() -> str:
    if not DISPATCH_POLICY_PATH.is_file():
        raise AdapterError("dispatch_policy_missing")
    text = DISPATCH_POLICY_PATH.read_text(encoding="utf-8")
    match = re.search(r"KillSwitch:\s*(ON|OFF)", text, re.IGNORECASE)
    if not match:
        raise AdapterError("dispatch_policy_killswitch_missing")
    return match.group(1).upper()


def render_job_prompt(job: Dict, task_id: str) -> str:
    scope_lock = job.get("scope_lock", {})
    gates_v1 = job.get("gates_v1", {})
    gates_cmds = gates_v1.get("commands", {})
    gates_order = gates_v1.get("order", [])

    lines = [
        f"task_id: {task_id}",
        "role: codex_builder",
        "scope_lock:",
        json.dumps(
            {
                "allowed_paths": scope_lock.get("allowed_paths", []),
                "forbidden_paths": scope_lock.get("forbidden_paths", []),
                "expected_outputs": scope_lock.get("expected_outputs", []),
            },
            sort_keys=True,
        ),
        "gates_v1:",
    ]
    for gate in gates_order:
        cmd = gates_cmds.get(gate)
        if cmd:
            lines.append(f"{gate}: {cmd}")
    lines.append("dry_run: Do not apply changes. Output proposed diff only.")
    return "\n".join(lines) + "\n"


def build_codex_command(prompt_text: str) -> List[str]:
    base = os.environ.get("CODEX_CLI_CMD", "codex exec")
    extra = os.environ.get("CODEX_CLI_ARGS", "--dry-run")

    cmd = shlex.split(base)
    extra_tokens = shlex.split(extra) if extra else []
    if extra_tokens:
        cmd.extend(extra_tokens)
    cmd.append(prompt_text)
    return cmd


def build_planned_actions(
    evidence_dir: Path,
    codex_base: List[str],
    codex_extra: List[str],
    prompt_relpath: Path,
    gates_v1: Dict,
    dryrun_mode: str,
) -> List[str]:
    commands = gates_v1.get("commands", {})
    order = gates_v1.get("order", [])
    planned: List[str] = []

    if dryrun_mode == "offline":
        adapter_path = Path("scripts/tools/codex_cli/codex_cli_exec_adapter_dryrun_v1.py")
        planned.append(f"python3 {adapter_path.as_posix()} --offline")
    else:
        planned.append(shlex.join([*codex_base, *codex_extra, f"@{prompt_relpath.as_posix()}"]))
    for gate in order:
        cmd = commands.get(gate)
        if cmd:
            planned.append(cmd)

    try:
        rel_dir = evidence_dir.relative_to(REPO_ROOT)
    except ValueError:
        rel_dir = evidence_dir

    write_files = [
        "job_prompt.txt",
        "proposed_diff.patch",
        "analysis.txt",
        "confidence.json",
        "planned_actions.txt",
        "preapprove.stdout.txt",
        "preapprove.stderr.txt",
        "preapprove.exitcode.txt",
        "exec.stdout.txt",
        "exec.stderr.txt",
        "exec.exitcode.txt",
        "result.json",
        "job.json",
    ]
    for name in write_files:
        target = rel_dir / name
        planned.append(f"cat > {target.as_posix()}")

    return planned


def write_planned_actions(path: Path, actions: List[str]) -> None:
    path.write_text("\n".join(actions) + "\n", encoding="utf-8")


def run_preapprove(planned_path: Path) -> Tuple[int, str, str]:
    checker = REPO_ROOT / "scripts" / "tools" / "preapprove" / "check_planned_actions_v1.py"
    ssot = REPO_ROOT / "docs" / "mswea" / "contracts" / "preapprove_allowlist_ssot_v1.md"
    proc = subprocess.run(
        ["python3", str(checker), "--ssot", str(ssot), "--planned", str(planned_path)],
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    return proc.returncode, proc.stdout, proc.stderr


def write_preapprove_evidence(out_dir: Path, stdout: str, stderr: str, exit_code: int) -> None:
    (out_dir / "preapprove.stdout.txt").write_text(stdout, encoding="utf-8")
    (out_dir / "preapprove.stderr.txt").write_text(stderr, encoding="utf-8")
    (out_dir / "preapprove.exitcode.txt").write_text(str(exit_code), encoding="utf-8")


def ensure_codex_cli_available(command: List[str]) -> None:
    binary = command[0]
    if shutil.which(binary) is None:
        raise AdapterError("missing_codex_cli")


def run_command(command: List[str]) -> Tuple[int, str, str]:
    proc = subprocess.run(
        command,
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    return proc.returncode, proc.stdout, proc.stderr


def write_evidence(out_dir: Path, stdout: str, stderr: str, exit_code: int, job_path: Path, result: Dict) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "exec.stdout.txt").write_text(stdout, encoding="utf-8")
    (out_dir / "exec.stderr.txt").write_text(stderr, encoding="utf-8")
    (out_dir / "exec.exitcode.txt").write_text(str(exit_code), encoding="utf-8")
    if job_path.is_file():
        shutil.copy(job_path, out_dir / "job.json")
    else:
        stub = {"error": "missing_job_file", "expected_path": str(job_path)}
        (out_dir / "job.json").write_text(json.dumps(stub, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    (out_dir / "result.json").write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def current_timestamp(ts_override: str | None) -> str:
    if ts_override:
        return ts_override
    return datetime.utcnow().strftime("%Y%m%d_%H%M%S")


def write_offline_outputs(out_dir: Path, job: Dict) -> None:
    proposed = "\n".join(
        [
            "--- a/placeholder.txt",
            "+++ b/placeholder.txt",
            "@@",
            "+# PROPOSED CHANGE (DRY-RUN)",
            "",
        ]
    )
    (out_dir / "proposed_diff.patch").write_text(proposed, encoding="utf-8")
    analysis = "\n".join(
        [
            "expected_changes: none (offline proposal)",
            "change_type: proposal_stub",
            "risk: LOW",
        ]
    )
    (out_dir / "analysis.txt").write_text(analysis + "\n", encoding="utf-8")
    confidence = {
        "confidence": 0.42,
        "basis": [
            "job_prompt completeness",
            "scope_lock coverage",
            "no external execution",
        ],
    }
    (out_dir / "confidence.json").write_text(
        json.dumps(confidence, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )


def map_failure_code(reason: str) -> str:
    mapping = {
        "preapprove_denied": "preapprove_denied",
        "scope_lock_missing_allowed_paths": "scope_violation",
        "scope_lock_missing_forbidden_paths": "scope_violation",
        "scope_lock_missing_expected_outputs": "scope_violation",
        "missing_job_file": "empty_output",
        "missing_codex_cli": "codex_cli_error",
        "codex_cli_failed": "codex_cli_error",
        "unsupported_dryrun_mode": "unknown_failure",
    }
    return mapping.get(reason, "unknown_failure")


def emit_failure_receipt(
    evidence_dir: Path,
    task_id: str,
    failure_code: str,
    gate: str,
    reason: str,
) -> None:
    emitter = REPO_ROOT / "scripts" / "tools" / "failure_receipts" / "w2_failure_receipt_emitter_v1.py"
    subprocess.run(
        [
            "python3",
            str(emitter),
            "--evidence-dir",
            str(evidence_dir),
            "--task-id",
            task_id,
            "--failure-code",
            failure_code,
            "--gate",
            gate,
            "--reason",
            reason,
        ],
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
        check=False,
    )


def main() -> int:
    args = parse_args()
    job_missing = not args.job_path.is_file()
    job: Dict = {}
    task_id = args.job_path.stem
    if not job_missing:
        job = read_json(args.job_path)
        task_id = job.get("task_id", task_id)

    timestamp = current_timestamp(args.timestamp)
    default_out = REPO_ROOT / "artifacts" / "codex_dryrun" / task_id / timestamp
    out_dir = args.out_dir or default_out

    status = "FAIL"
    reason = "unknown"
    cli_exit_code = -1
    cli_stdout = ""
    cli_stderr = ""
    command_used: List[str] = []
    preapprove_exit_code = -1
    preapprove_stdout = ""
    preapprove_stderr = ""
    planned_actions_path = out_dir / "planned_actions.txt"
    prompt_path = out_dir / "job_prompt.txt"
    repo_root_resolved = REPO_ROOT.resolve()
    prompt_resolved = prompt_path.resolve()
    try:
        prompt_relpath = prompt_resolved.relative_to(repo_root_resolved)
    except ValueError:
        prompt_relpath = prompt_resolved
    codex_base = shlex.split(os.environ.get("CODEX_CLI_CMD", "codex exec"))
    codex_extra = shlex.split(os.environ.get("CODEX_CLI_ARGS", "--dry-run"))
    prompt_text = ""
    dryrun_mode = "offline" if args.offline else os.environ.get("W2_DRYRUN_MODE", "offline")
    if dryrun_mode != "offline":
        raise AdapterError("unsupported_dryrun_mode")

    try:
        if job_missing:
            raise AdapterError("missing_job_file")

        validate_job(job)
        kill_switch = load_kill_switch()

        out_dir.mkdir(parents=True, exist_ok=True)
        prompt_text = render_job_prompt(job, task_id)
        prompt_path.write_text(prompt_text, encoding="utf-8")
        command_used = build_codex_command(prompt_text)
        planned_actions = build_planned_actions(
            out_dir,
            codex_base,
            codex_extra,
            prompt_relpath,
            job.get("gates_v1", {}),
            dryrun_mode,
        )
        write_planned_actions(planned_actions_path, planned_actions)
        preapprove_exit_code, preapprove_stdout, preapprove_stderr = run_preapprove(planned_actions_path)
        write_preapprove_evidence(out_dir, preapprove_stdout, preapprove_stderr, preapprove_exit_code)
        if preapprove_exit_code != 0 or "RESULT=FAIL" in preapprove_stdout:
            raise AdapterError("preapprove_denied")

        if dryrun_mode == "offline":
            write_offline_outputs(out_dir, job)
            cli_exit_code = 0
            status = "PASS"
            reason = "ok_offline_dryrun" if kill_switch == "OFF" else "ok_offline_killswitch_on"
        else:
            ensure_codex_cli_available(command_used)
            cli_exit_code, cli_stdout, cli_stderr = run_command(command_used)

            if cli_exit_code == 0:
                status = "PASS"
                reason = "ok" if kill_switch == "OFF" else "ok_killswitch_on_dryrun"
            else:
                reason = "codex_cli_failed"
    except AdapterError as exc:
        reason = str(exc)
        if reason == "missing_codex_cli":
            cli_exit_code = 127
        elif reason == "missing_job_file":
            cli_exit_code = 2
        else:
            cli_exit_code = 1
    except Exception as exc:  # pragma: no cover
        reason = f"unexpected_error:{exc}"
    finally:
        result = {
            "task_id": task_id,
            "status": status,
            "reason": reason,
            "kill_switch": locals().get("kill_switch", "UNKNOWN"),
            "job_path": str(args.job_path),
            "codex_prompt_path": str(prompt_path),
            "mode": "offline_dryrun" if dryrun_mode == "offline" else "cli_dryrun",
            "executor": "proposal_generator" if dryrun_mode == "offline" else "codex_cli",
            "writes_repo": False,
            "network_used": False,
            "out_dir": str(out_dir),
            "command": command_used,
            "exec_exit_code": cli_exit_code,
            "timestamp": timestamp,
        }
        try:
            if out_dir.is_dir() and preapprove_exit_code == -1:
                write_preapprove_evidence(out_dir, preapprove_stdout, preapprove_stderr, preapprove_exit_code)
            write_evidence(out_dir, cli_stdout, cli_stderr, cli_exit_code, args.job_path, result)
        except Exception as exc:  # pragma: no cover
            print(f"RESULT=FAIL reason=evidence_write_error:{exc}")
            return 1

        if status != "PASS":
            failure_code = map_failure_code(reason)
            emit_failure_receipt(out_dir, task_id, failure_code, "UNKNOWN", reason)

    print(f"EVIDENCE_DIR={out_dir}")
    if status == "PASS":
        print("RESULT=PASS")
        return 0
    print(f"RESULT=FAIL reason={reason}")
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
