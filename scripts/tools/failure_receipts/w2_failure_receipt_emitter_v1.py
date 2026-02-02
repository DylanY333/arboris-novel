#!/usr/bin/env python3
"""Emit Wave2 failure receipt from existing evidence (fail-path only)."""
from __future__ import annotations

import argparse
import hashlib
import json
from datetime import datetime
from pathlib import Path
from typing import Dict


class ReceiptError(Exception):
    """Raised when receipt emission fails."""


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Wave2 failure receipt emitter")
    parser.add_argument("--evidence-dir", required=True, type=Path, help="Evidence directory")
    parser.add_argument("--task-id", required=True, help="Task id")
    parser.add_argument("--failure-code", required=True, help="Failure code (W2-06 taxonomy)")
    parser.add_argument("--gate", required=True, help="Gate (e.g., G0/G1/G2/G3/UNKNOWN)")
    parser.add_argument("--reason", required=True, help="Failure reason")
    return parser.parse_args()


def sha256_file(path: Path) -> str:
    hasher = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(8192), b""):
            hasher.update(chunk)
    return hasher.hexdigest()


def ensure_file(path: Path) -> None:
    if not path.is_file():
        raise ReceiptError(f"missing_evidence:{path.name}")


def emit_receipt(evidence_dir: Path, task_id: str, failure_code: str, gate: str, reason: str) -> Path:
    stdout_path = evidence_dir / "exec.stdout.txt"
    stderr_path = evidence_dir / "exec.stderr.txt"
    job_path = evidence_dir / "job.json"

    ensure_file(stdout_path)
    ensure_file(stderr_path)
    ensure_file(job_path)

    timestamp = datetime.utcnow().replace(microsecond=0).isoformat() + "Z"
    root = evidence_dir
    for parent in evidence_dir.parents:
        if parent.name == "artifacts":
            root = parent
            break
    receipt_dir = (
        root
        / "failures"
        / task_id
        / datetime.utcnow().strftime("%Y%m%d_%H%M%S")
    )
    receipt_dir.mkdir(parents=True, exist_ok=False)

    (receipt_dir / "gate.txt").write_text(gate + "\n", encoding="utf-8")
    (receipt_dir / "reason.txt").write_text(reason + "\n", encoding="utf-8")
    (receipt_dir / "stdout.txt").write_text(stdout_path.read_text(encoding="utf-8"), encoding="utf-8")
    (receipt_dir / "stderr.txt").write_text(stderr_path.read_text(encoding="utf-8"), encoding="utf-8")
    (receipt_dir / "job.json").write_text(job_path.read_text(encoding="utf-8"), encoding="utf-8")

    payload: Dict[str, object] = {
        "task_id": task_id,
        "failure_code": failure_code,
        "gate": gate,
        "timestamp_utc": timestamp,
        "evidence_dir": str(evidence_dir),
        "hashes": {
            "stdout": sha256_file(stdout_path),
            "stderr": sha256_file(stderr_path),
            "job": sha256_file(job_path),
        },
    }
    (receipt_dir / "failure.json").write_text(
        json.dumps(payload, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    return receipt_dir


def main() -> int:
    args = parse_args()
    try:
        receipt_dir = emit_receipt(
            args.evidence_dir,
            args.task_id,
            args.failure_code,
            args.gate,
            args.reason,
        )
    except ReceiptError as exc:
        print(f"RESULT=FAIL reason={exc}")
        return 1
    except FileExistsError:
        print("RESULT=FAIL reason=receipt_exists")
        return 1
    except Exception as exc:  # pragma: no cover
        print(f"RESULT=FAIL reason=unexpected_error:{exc}")
        return 1

    print(f"RECEIPT_DIR={receipt_dir}")
    print("RESULT=PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
