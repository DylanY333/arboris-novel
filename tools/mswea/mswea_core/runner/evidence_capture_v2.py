import os
import subprocess
import time

from .runner_models_v1 import ensure_dir, write_bytes, write_json


def run_and_capture(cmd, artifact_dir):
    start = time.monotonic()
    proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    output, _ = proc.communicate()
    duration_ms = int((time.monotonic() - start) * 1000)

    evidence_path = os.path.join(artifact_dir, "evidence.stdout")
    write_bytes(evidence_path, output or b"")

    return {
        "exit_code": proc.returncode,
        "duration_ms": duration_ms,
        "capture_bytes": len(output or b""),
        "evidence_path": evidence_path,
    }


def seed_policy_pack(artifact_dir, summary):
    pack_dir = os.path.join(artifact_dir, "policy_pack")
    ensure_dir(pack_dir)

    json_path = os.path.join(pack_dir, "run_summary.json")
    md_path = os.path.join(pack_dir, "run_summary.md")

    write_json(json_path, summary)

    lines = [
        f"job_id: {summary.get('job_id', '')}",
        f"task_id: {summary.get('task_id', '')}",
        f"state: {summary.get('state', '')}",
        f"exit_code: {summary.get('exit_code', '')}",
    ]
    if summary.get("blockers"):
        lines.append(f"blockers: {', '.join(summary['blockers'])}")

    write_bytes(md_path, ("\n".join(lines) + "\n").encode("utf-8"))
