#!/usr/bin/env python3
"""
Wave2 evidence adapter: convert W2-04 evidence dir to Wave1 close-loop dry-run payload.
"""
from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime
from pathlib import Path
from typing import Dict


class AdapterError(Exception):
    """Raised when adapter preconditions fail."""


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Codex evidence to sealed payload (dry-run)")
    parser.add_argument("--evidence-dir", required=True, type=Path, help="Path to W2-04 evidence dir")
    parser.add_argument("--out", required=True, type=Path, help="Output payload JSON path")
    return parser.parse_args()


def read_json(path: Path) -> Dict:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise AdapterError(f"invalid_json:{path.name}") from exc


def ensure_required(evidence_dir: Path, required: list[str]) -> None:
    missing = [name for name in required if not (evidence_dir / name).is_file()]
    if missing:
        raise AdapterError(f"missing_evidence:{','.join(missing)}")


def build_payload(evidence_dir: Path) -> Dict:
    required = [
        "exec.stdout.txt",
        "exec.stderr.txt",
        "exec.exitcode.txt",
        "result.json",
        "job.json",
    ]
    ensure_required(evidence_dir, required)

    job = read_json(evidence_dir / "job.json")
    result = read_json(evidence_dir / "result.json")

    task_id = job.get("task_id") or result.get("task_id")
    if not isinstance(task_id, str) or not task_id:
        raise AdapterError("missing_task_id")

    exit_code_text = (evidence_dir / "exec.exitcode.txt").read_text(encoding="utf-8").strip()
    try:
        exit_code = int(exit_code_text)
    except ValueError as exc:
        raise AdapterError("invalid_exit_code") from exc

    evidence_map: Dict[str, str] = {}
    for path in sorted(p for p in evidence_dir.iterdir() if p.is_file()):
        evidence_map[path.name] = str(path.resolve())

    created_at = datetime.utcnow().replace(microsecond=0).isoformat() + "Z"

    return {
        "task_id": task_id,
        "dry_run": True,
        "guard_result": "PASS" if exit_code == 0 else "FAIL",
        "commit_sha": "DRYRUN_NO_COMMIT",
        "stdout_path": str((evidence_dir / "exec.stdout.txt").resolve()),
        "diff_summary": "",
        "evidence": evidence_map,
        "created_at_utc": created_at,
    }


def main() -> int:
    args = parse_args()
    try:
        payload = build_payload(args.evidence_dir)
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    except AdapterError as exc:
        print(f"RESULT=FAIL reason={exc}")
        return 1
    except Exception as exc:  # pragma: no cover
        print(f"RESULT=FAIL reason=unexpected_error:{exc}")
        return 1

    print("RESULT=PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
