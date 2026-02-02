#!/usr/bin/env python3
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import subprocess
import sys
import urllib.error
import urllib.request
from pathlib import Path
from typing import Iterable, Optional, Tuple


def _utc_now_iso() -> str:
    return dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat()


def _fsync_dir(path: Path) -> None:
    try:
        fd = os.open(path, os.O_RDONLY)
    except OSError:
        return
    try:
        os.fsync(fd)
    finally:
        os.close(fd)


def _atomic_write_json(path: Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp_path = path.with_name(f".tmp.{path.name}")
    data = json.dumps(payload, indent=2, sort_keys=True) + "\n"
    with open(tmp_path, "w", encoding="utf-8") as handle:
        handle.write(data)
        handle.flush()
        os.fsync(handle.fileno())
    os.replace(tmp_path, path)
    _fsync_dir(path.parent)


def _load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def _read_payload(path: Optional[Path]) -> dict:
    if path:
        return _load_json(path)
    payload_text = sys.stdin.read()
    if not payload_text.strip():
        raise ValueError("payload stdin is empty")
    return json.loads(payload_text)


def _http_json(method: str, url: str, api_key: str, payload: Optional[dict] = None) -> Tuple[int, dict]:
    data = None
    if payload is not None:
        data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(url, data=data, method=method.upper())
    req.add_header("Accept", "application/json")
    req.add_header("Content-Type", "application/json")
    req.add_header("X-API-Key", api_key)
    with urllib.request.urlopen(req, timeout=30) as resp:
        body = resp.read().decode("utf-8", errors="replace").strip()
        obj = json.loads(body) if body else {}
        return resp.status, obj


def _list_all(method: str, url: str, api_key: str) -> list:
    out = []
    next_url = url
    while next_url:
        code, obj = _http_json(method, next_url, api_key, None)
        if code < 200 or code >= 300:
            raise RuntimeError(f"http_{code}")
        out.extend(obj.get("results", []) or [])
        next_url = obj.get("next")
    return out


def _run_checks(payload_path: Path, output_dir: Path, repo_root: Path, registry_path: Optional[Path]) -> int:
    cmd = [
        sys.executable,
        str(Path(__file__).with_name("idempotency_drift_check_v1.py")),
        "--payload-path",
        str(payload_path),
        "--output-dir",
        str(output_dir),
        "--repo-root",
        str(repo_root),
    ]
    if registry_path:
        cmd.extend(["--registry-path", str(registry_path)])
    return subprocess.run(cmd, check=False).returncode


def _write_status(output_dir: Path, task_id: str, commit_sha: str, state: str, reason: str, started_at: str, finished_at: str, exit_code: int) -> None:
    payload = {
        "task_id": task_id,
        "commit_sha": commit_sha,
        "state": state,
        "reason": reason,
        "started_at": started_at,
        "finished_at": finished_at,
        "exit_code": exit_code,
        "evidence_refs": {
            "status_json": "status.json",
            "handoff_json": "handoff.json",
            "idempotency_report": "idempotency_report.json",
            "drift_report": "drift_report.json",
        },
    }
    _atomic_write_json(output_dir / "status.json", payload)


def _write_handoff(output_dir: Path, task_id: str, commit_sha: str, state: str, last_cmd: list[str], blockers: list[str], next_steps: list[str]) -> None:
    payload = {
        "task_id": task_id,
        "commit_sha": commit_sha,
        "state": state,
        "last_cmd": last_cmd,
        "blockers": blockers,
        "next_steps": next_steps,
        "timestamp_utc": _utc_now_iso(),
    }
    _atomic_write_json(output_dir / "handoff.json", payload)


def parse_args(argv: Optional[Iterable[str]] = None) -> argparse.Namespace:
    p = argparse.ArgumentParser(description="Plane writeback orchestrator v1 (close-loop).")
    p.add_argument("--payload-path")
    p.add_argument("--payload-stdin", action="store_true")
    p.add_argument("--output-dir", required=True)
    p.add_argument("--repo-root", required=True)
    p.add_argument("--plane-url", required=True)
    p.add_argument("--api-key", required=True)
    p.add_argument("--workspace", required=True)
    p.add_argument("--project", required=True)
    p.add_argument("--match-token", required=True)
    p.add_argument("--status-initial", required=True)
    p.add_argument("--status-final", required=True)
    p.add_argument("--status-blocked", required=True)
    p.add_argument("--registry-path")
    return p.parse_args(argv)


def main(argv: Optional[Iterable[str]] = None) -> int:
    args = parse_args(argv)

    system_role = os.environ.get("SYSTEM_ROLE")
    if system_role and system_role != "MAC_B_PLANE":
        print("ERROR=SYSTEM_ROLE_MISMATCH expected MAC_B_PLANE", file=sys.stderr)
        return 2

    if args.payload_path and args.payload_stdin:
        print("ERROR=Provide either --payload-path or --payload-stdin", file=sys.stderr)
        return 2
    if not args.payload_path and not args.payload_stdin:
        print("ERROR=Missing payload input", file=sys.stderr)
        return 2

    output_dir = Path(args.output_dir).expanduser()
    repo_root = Path(args.repo_root).expanduser()
    registry_path = Path(args.registry_path).expanduser() if args.registry_path else None
    payload_path = Path(args.payload_path).expanduser() if args.payload_path else None

    started_at = _utc_now_iso()
    print("CLOSE_LOOP_START")

    try:
        payload = _read_payload(payload_path if args.payload_path else None)
    except Exception as exc:
        print(f"ERROR=PAYLOAD_READ_FAILED {exc}", file=sys.stderr)
        return 2

    task_id = str(payload.get("task_id", ""))
    commit_sha = str(payload.get("commit_sha", ""))
    guard_result = str(payload.get("guard_result", ""))
    evidence = payload.get("evidence", {}) if isinstance(payload.get("evidence"), dict) else {}
    stdout_path = str(evidence.get("stdout_path", ""))
    diff_summary = str(evidence.get("diff_summary", ""))

    output_dir.mkdir(parents=True, exist_ok=True)
    sealed_payload_path = output_dir / "sealed_payload.json"
    _atomic_write_json(sealed_payload_path, payload)

    print(f"TS={_utc_now_iso()} ACTION=PAYLOAD_RECEIVED COMMIT={commit_sha}")

    base = args.plane_url.rstrip("/")
    api = base + "/api/v1"
    ws = args.workspace

    try:
        projects = _list_all("GET", f"{api}/workspaces/{ws}/projects/", args.api_key)
        pid = None
        for pr in projects:
            if str(pr.get("name", "")).strip() == args.project:
                pid = str(pr.get("id"))
                break
        if not pid:
            raise RuntimeError("project_not_found")

        items = _list_all("GET", f"{api}/workspaces/{ws}/projects/{pid}/work-items/", args.api_key)
        tokens_to_try = [args.match_token]
        if task_id and task_id not in tokens_to_try:
            tokens_to_try.append(task_id)

        wid = None
        chosen_token = None
        for token in tokens_to_try:
            for it in items:
                wid_candidate = str(it.get("id"))
                nm = str(it.get("name", "") or "")
                if token == wid_candidate or token in nm:
                    wid = wid_candidate
                    chosen_token = token
                    break
            if wid:
                break
        if not wid:
            raise RuntimeError("work_item_not_found")
        if chosen_token:
            print(f"MATCH_TOKEN_USED={chosen_token}")

        patch_url = f"{api}/workspaces/{ws}/projects/{pid}/work-items/{wid}/"
    except Exception as exc:
        _write_status(output_dir, task_id, commit_sha, "BLOCKED", f"PLANE_RESOLVE_FAILED:{exc}", started_at, _utc_now_iso(), 1)
        _write_handoff(output_dir, task_id, commit_sha, "BLOCKED", [sys.argv[0]], ["PLANE_RESOLVE_FAILED"], ["Verify workspace/project/token"],)
        print("WRITEBACK_OK=false")
        print("CLOSE_LOOP_END")
        return 1

    state = "PASS"
    reason = "OK"
    exit_code = 0
    blockers: list[str] = []
    next_steps: list[str] = []

    try:
        code, _obj = _http_json("PATCH", patch_url, args.api_key, {"state": args.status_initial})
        if code < 200 or code >= 300:
            raise RuntimeError(f"plane_writeback_http_{code}")
        print("WRITEBACK_OK=true")
    except (urllib.error.URLError, RuntimeError) as exc:
        state = "BLOCKED"
        reason = f"PLANE_WRITEBACK_FAILED:{exc}"
        exit_code = 1
        blockers.append("PLANE_WRITEBACK_FAILED")
        _write_status(output_dir, task_id, commit_sha, state, reason, started_at, _utc_now_iso(), exit_code)
        _write_handoff(output_dir, task_id, commit_sha, state, [sys.argv[0]], blockers, ["Check plane connectivity / token / endpoint"],)
        print("WRITEBACK_OK=false")
        print("CLOSE_LOOP_END")
        return exit_code

    check_exit = _run_checks(sealed_payload_path, output_dir, repo_root, registry_path)

    idempotency_report_path = output_dir / "idempotency_report.json"
    drift_report_path = output_dir / "drift_report.json"

    idempotency_result = "FAIL"
    drift_found = 1
    if idempotency_report_path.exists():
        idempotency_report = _load_json(idempotency_report_path)
        idempotency_result = str(idempotency_report.get("result", "FAIL"))
    if drift_report_path.exists():
        drift_report = _load_json(drift_report_path)
        drift_found = int(drift_report.get("drift_found", 1))

    print(f"IDEMPOTENCY_RESULT={idempotency_result}")
    print(f"DRIFT_FOUND={drift_found}")

    if check_exit != 0 or idempotency_result != "PASS" or drift_found != 0:
        state = "FAIL"
        reason = "IDEMPOTENCY_OR_DRIFT_FAILED"
        exit_code = 1
        blockers.append("IDEMPOTENCY_OR_DRIFT_FAILED")
        try:
            _http_json("PATCH", patch_url, args.api_key, {"state": args.status_blocked})
        except Exception:
            blockers.append("PLANE_WRITEBACK_BLOCKED_FAILED")
        _write_status(output_dir, task_id, commit_sha, state, reason, started_at, _utc_now_iso(), exit_code)
        _write_handoff(output_dir, task_id, commit_sha, state, [sys.argv[0]], blockers, ["Resolve idempotency/drift and retry"],)
        print("CLOSE_LOOP_END")
        return exit_code

    try:
        code, _obj = _http_json("PATCH", patch_url, args.api_key, {"state": args.status_final})
        if code < 200 or code >= 300:
            raise RuntimeError(f"plane_writeback_http_{code}")
    except (urllib.error.URLError, RuntimeError) as exc:
        state = "BLOCKED"
        reason = f"PLANE_WRITEBACK_FINAL_FAILED:{exc}"
        exit_code = 1
        blockers.append("PLANE_WRITEBACK_FINAL_FAILED")
        _write_status(output_dir, task_id, commit_sha, state, reason, started_at, _utc_now_iso(), exit_code)
        _write_handoff(output_dir, task_id, commit_sha, state, [sys.argv[0]], blockers, ["Retry final writeback"],)
        print("CLOSE_LOOP_END")
        return exit_code

    _write_status(output_dir, task_id, commit_sha, state, reason, started_at, _utc_now_iso(), exit_code)
    _write_handoff(output_dir, task_id, commit_sha, state, [sys.argv[0]], blockers, next_steps)
    print("CLOSE_LOOP_END")
    return exit_code


if __name__ == "__main__":
    sys.exit(main())
