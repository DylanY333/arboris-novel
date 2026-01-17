#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path
from typing import Any, Dict, Iterable, Optional

from mswea_factory_102_fixture_builder_v1 import (
    DEFAULT_CREATED_AT,
    DEFAULT_FINISHED_AT,
    DEFAULT_REASON_CODE,
    DEFAULT_STARTED_AT,
    DEFAULT_TASK_ID,
    build_dead_letter_record_payload,
    build_fail_result_payload,
    build_result_payload,
    build_retry_record_payload,
    write_fixture,
)

MAX_RETRY = 2


def _atomic_write_json(path: Path, payload: Dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp_path = path.with_name(f".tmp.{path.name}")
    data = json.dumps(payload, indent=2, sort_keys=True, ensure_ascii=True) + "\n"
    tmp_path.write_text(data, encoding="utf-8")
    tmp_path.replace(path)


def _load_json(path: Path) -> Dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def _run_cmd(args: Iterable[str]) -> None:
    result = subprocess.run(list(args), capture_output=True, text=True)
    if result.returncode != 0:
        stdout = result.stdout.strip()
        stderr = result.stderr.strip()
        print("RESULT=FAIL")
        if stdout:
            print(stdout)
        if stderr:
            print(stderr, file=sys.stderr)
        raise SystemExit(result.returncode)


def _touch(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("", encoding="utf-8")


def _update_job_status(job_packet_path: Path, status: str) -> Dict[str, Any]:
    payload = _load_json(job_packet_path)
    payload["status"] = status
    _atomic_write_json(job_packet_path, payload)
    return payload


def parse_args(argv: Optional[Iterable[str]] = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="FACTORY-102 single-task auto loop v1")
    parser.add_argument("--factory-root", required=True, help="Factory root path.")
    return parser.parse_args(argv)


def main(argv: Optional[Iterable[str]] = None) -> int:
    args = parse_args(argv)
    factory_root = Path(args.factory_root).expanduser().resolve()
    factory_root.mkdir(parents=True, exist_ok=True)

    fail_dir = factory_root / "decision_outbox" / "codex_results_fail"
    fix_dir = factory_root / "decision_inbox" / "codex_fix_jobs"
    retry_dir = factory_root / "decision_outbox" / "retry" / "codex_jobs"
    dead_letter_dir = factory_root / "decision_outbox" / "dead_letter" / "codex_jobs"
    result_tmp_dir = factory_root / "artifacts" / "tmp"

    fix_dir.mkdir(parents=True, exist_ok=True)
    fail_dir.mkdir(parents=True, exist_ok=True)
    retry_dir.mkdir(parents=True, exist_ok=True)
    dead_letter_dir.mkdir(parents=True, exist_ok=True)
    result_tmp_dir.mkdir(parents=True, exist_ok=True)

    fail_payload = build_fail_result_payload(created_at=DEFAULT_CREATED_AT)
    fail_path = fail_dir / "factory_102_fail.result.json"
    write_fixture(fail_path, fail_payload)

    _run_cmd(
        [
            sys.executable,
            "scripts/tools/mswea_factory_fix_job_emitter_v1.py",
            "--factory-root",
            str(factory_root),
        ]
    )

    job_packets = sorted(fix_dir.glob("*.json"))
    if len(job_packets) != 1:
        print("RESULT=FAIL")
        print(f"EXPECTED_JOB_PACKETS=1")
        print(f"FOUND_JOB_PACKETS={len(job_packets)}")
        return 1

    job_packet_path = job_packets[0]
    job_packet = _load_json(job_packet_path)
    job_id = str(job_packet.get("job_id"))
    task_id = str(job_packet.get("task_id", DEFAULT_TASK_ID))
    receipt_path = (
        factory_root / "decision_outbox" / "receipts" / f"{task_id}.receipt.json"
    )

    for attempt in range(1, MAX_RETRY + 2):
        _update_job_status(job_packet_path, "RUNNING")
        stdout_path = f"artifacts/codex_jobs/{job_id}/stdout_attempt_{attempt}.txt"
        patch_path = f"artifacts/codex_jobs/{job_id}/patch_attempt_{attempt}.diff"
        _touch(factory_root / stdout_path)
        _touch(factory_root / patch_path)

        retry_payload: Dict[str, Any] = {}
        dead_letter_payload: Dict[str, Any] = {}

        if attempt <= MAX_RETRY:
            retry_record_path = retry_dir / f"{job_id}.attempt_{attempt}.retry.json"
            retry_payload = {
                "attempt": attempt,
                "max_retry": MAX_RETRY,
                "retry_path": str(retry_record_path.relative_to(factory_root)),
                "reason_code": DEFAULT_REASON_CODE,
            }
        else:
            dead_letter_path = dead_letter_dir / f"{job_id}.json"
            dead_letter_payload = {
                "attempt": attempt,
                "max_retry": MAX_RETRY,
                "dead_letter_path": str(dead_letter_path.relative_to(factory_root)),
                "reason_code": DEFAULT_REASON_CODE,
            }

        result_payload = build_result_payload(
            status="FAIL",
            exit_code=1,
            started_at=DEFAULT_STARTED_AT,
            finished_at=DEFAULT_FINISHED_AT,
            stdout_path=stdout_path,
            patch_path=patch_path,
            reason_code=DEFAULT_REASON_CODE,
            retry=retry_payload,
            dead_letter=dead_letter_payload,
        )
        result_path = result_tmp_dir / f"factory_102_result_attempt_{attempt}.json"
        write_fixture(result_path, result_payload)

        _run_cmd(
            [
                sys.executable,
                "scripts/tools/mswea_factory_codex_receipt_writer_v1.py",
                "--factory-root",
                str(factory_root),
                "--job-packet",
                str(job_packet_path),
                "--result-json",
                str(result_path),
            ]
        )

        if attempt <= MAX_RETRY:
            retry_record = build_retry_record_payload(
                job_id=job_id,
                task_id=task_id,
                attempt=attempt,
                max_retry=MAX_RETRY,
                reason_code=DEFAULT_REASON_CODE,
                receipt_path=str(receipt_path.relative_to(factory_root)),
                job_packet_path=str(job_packet_path.relative_to(factory_root)),
                source_result_path=str(fail_path.relative_to(factory_root)),
            )
            _atomic_write_json(retry_dir / f"{job_id}.attempt_{attempt}.retry.json", retry_record)
        else:
            dead_letter_path = dead_letter_dir / f"{job_id}.json"
            dead_letter_record = build_dead_letter_record_payload(
                job_id=job_id,
                task_id=task_id,
                attempts=attempt,
                max_retry=MAX_RETRY,
                reason_code=DEFAULT_REASON_CODE,
                receipt_path=str(receipt_path.relative_to(factory_root)),
                job_packet_path=str(job_packet_path.relative_to(factory_root)),
                source_result_path=str(fail_path.relative_to(factory_root)),
                dead_letter_path=str(dead_letter_path.relative_to(factory_root)),
            )
            _atomic_write_json(dead_letter_path, dead_letter_record)
            _update_job_status(job_packet_path, "DEAD")

    print("RESULT=PASS")
    print(f"JOB_PACKET={job_packet_path}")
    print(f"RECEIPT={receipt_path}")
    print(f"RETRY_DIR={retry_dir}")
    print(f"DEAD_LETTER_DIR={dead_letter_dir}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
