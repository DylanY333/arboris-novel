#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import os
import shlex
import subprocess
import time
from pathlib import Path
from typing import Iterable, List, Optional, Tuple

import sys

REPO_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO_ROOT))

from scripts.tools.mswea_factory_seal_request_schema_v1 import validate_request


def _now_iso() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def _append_jsonl(path: Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(payload, sort_keys=True) + "\n")


def _ensure_dirs(factory_root: Path) -> dict:
    base = factory_root / "decision_inbox"
    paths = {
        "queue": base / "seal_queue",
        "done": base / "seal_done",
        "rejected": base / "seal_rejected",
        "dashboards": factory_root / "dashboards",
        "audit": factory_root / "artifacts" / "audit",
    }
    for path in paths.values():
        path.mkdir(parents=True, exist_ok=True)
    return paths


def _check_git_writable(git_station_root: Path) -> Tuple[bool, str]:
    git_dir = git_station_root / ".git"
    if not git_dir.exists():
        return False, "missing_git_dir"
    for name in ("index.lock", "ORIG_HEAD.lock"):
        lock_path = git_dir / name
        try:
            lock_path.write_text("lock", encoding="utf-8")
            lock_path.unlink()
        except OSError:
            return False, f"lock_unwritable:{name}"
    return True, "ok"


def _run_command(args: List[str], cwd: Path) -> Tuple[int, str]:
    result = subprocess.run(args, cwd=cwd, capture_output=True, text=True)
    return result.returncode, result.stdout


def _run_guard(command: str, cwd: Path) -> Tuple[int, str]:
    result = subprocess.run(command, cwd=cwd, shell=True, capture_output=True, text=True)
    return result.returncode, result.stdout


def _build_commands(payload: dict) -> List[str]:
    source_branch = payload.get("source_branch")
    merge_chain = payload.get("merge_chain", [])
    commands: List[str] = []
    commands.append(f"git -C {{root}} checkout {source_branch}")
    commands.append(f"git -C {{root}} pull --ff-only origin {source_branch}")
    for target in merge_chain:
        commands.append(f"git -C {{root}} checkout {target}")
        commands.append(f"git -C {{root}} pull --ff-only origin {target}")
        commands.append(f"git -C {{root}} merge --no-ff {source_branch} -m merge:{source_branch}->{target}:{payload.get('request_id')}")
        commands.append(f"git -C {{root}} push origin {target}")
        source_branch = target
    tag = payload.get("tag", {})
    if tag.get("name") and tag.get("message"):
        message = tag["message"].replace("\"", "\\\"")
        commands.append(f"git -C {{root}} tag -a {tag['name']} -m \"{message}\"")
        commands.append(f"git -C {{root}} push origin {tag['name']}")
    return commands


def _process_request(path: Path, paths: dict, apply_mode: bool) -> None:
    payload = json.loads(path.read_text(encoding="utf-8"))
    ok, errors = validate_request(payload)
    request_id = str(payload.get("request_id", ""))
    timestamp = _now_iso()

    done_path = paths["done"] / f"{request_id}.json"
    rejected_path = paths["rejected"] / f"{request_id}.json"
    audit_path = paths["audit"] / "seal_exec_v1.jsonl"
    dashboard_path = paths["dashboards"] / "seal_exec_v1.jsonl"

    def log(status: str, detail: str) -> None:
        entry = {
            "timestamp": timestamp,
            "request_id": request_id,
            "status": status,
            "detail": detail,
        }
        _append_jsonl(audit_path, entry)
        _append_jsonl(dashboard_path, entry)

    if request_id and done_path.exists():
        log("SKIPPED", "IDEMPOTENT")
        return

    if not ok:
        rejected_path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        log("REJECTED", "SCHEMA_INVALID")
        path.unlink(missing_ok=True)
        return

    git_station_root = Path(str(payload.get("git_station_root", ""))).expanduser().resolve()
    writable, reason = _check_git_writable(git_station_root)
    if not writable:
        rejected_path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        log("REJECTED", reason)
        path.unlink(missing_ok=True)
        return

    guards = payload.get("guards", [])
    mode = "APPLY" if apply_mode else "DRY_RUN"
    commands = _build_commands(payload)

    for guard in guards:
        entry = {
            "timestamp": timestamp,
            "request_id": request_id,
            "mode": mode,
            "command": f"guard:{guard}",
        }
        if apply_mode:
            code, _ = _run_guard(str(guard), git_station_root)
            entry["exit_code"] = code
            if code != 0:
                _append_jsonl(audit_path, entry)
                log("REJECTED", "GUARD_FAIL")
                rejected_path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
                path.unlink(missing_ok=True)
                return
        _append_jsonl(audit_path, entry)

    for cmd in commands:
        entry = {
            "timestamp": timestamp,
            "request_id": request_id,
            "mode": mode,
            "command": cmd.replace("{root}", str(git_station_root)),
        }
        if apply_mode:
            code, _ = _run_command(
                shlex.split(cmd.replace("{root}", str(git_station_root))), git_station_root
            )
            entry["exit_code"] = code
            if code != 0:
                _append_jsonl(audit_path, entry)
                log("REJECTED", "GIT_FAIL")
                rejected_path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
                path.unlink(missing_ok=True)
                return
        _append_jsonl(audit_path, entry)

    done_payload = dict(payload)
    done_payload["seal_mode"] = mode
    done_payload["completed_at"] = timestamp
    done_path.write_text(json.dumps(done_payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    log("DONE", mode)
    path.unlink(missing_ok=True)


def parse_args(argv: Optional[Iterable[str]] = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="MSWEA factory seal exec v1")
    parser.add_argument("--factory-root", required=True)
    return parser.parse_args(argv)


def main(argv: Optional[Iterable[str]] = None) -> int:
    args = parse_args(argv)
    factory_root = Path(args.factory_root).expanduser().resolve()
    paths = _ensure_dirs(factory_root)
    apply_mode = os.environ.get("FACTORY_SEAL_APPLY") == "1"

    queue_files = sorted(paths["queue"].glob("*.json"))
    for path in queue_files:
        _process_request(path, paths, apply_mode)

    print("SEAL_EXEC_VERSION=v1")
    print(f"SEAL_QUEUE_FOUND={len(queue_files)}")
    print(f"SEAL_EXEC_MODE={'APPLY' if apply_mode else 'DRY_RUN'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
