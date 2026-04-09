#!/usr/bin/env python3
from __future__ import annotations

import argparse
import html
import json
import hashlib
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path


def _load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def _dump_json(path: Path, payload: dict) -> None:
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _parse_key_lines(text: str) -> dict[str, str]:
    out: dict[str, str] = {}
    for line in text.splitlines():
        if "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip()
        if key.isupper():
            out[key] = value
    return out


def _hash_state(payload: dict) -> str:
    data = json.dumps(payload, sort_keys=True, ensure_ascii=False)
    return hashlib.sha256(data.encode("utf-8")).hexdigest()


def _hash_evidence(proof_text: str, run_payload: dict, command_log_text: str) -> str:
    digest = hashlib.sha256()
    for part in (proof_text, json.dumps(run_payload, sort_keys=True), command_log_text):
        digest.update(part.encode("utf-8"))
        digest.update(b"\0")
    return digest.hexdigest()


def _ensure_orchestrator_gate() -> tuple[bool, str]:
    token = os.environ.get("NS_ORCH_GATE_TOKEN")
    if token != "orchestrator_v2":
        print("BLOCKED_BY_ORCHESTRATOR=1")
        return False, ""
    return True, os.environ.get("NS_ORCH_MODE", "")


def _plane_state_from_local(state: str, task_status: str, current_step: str) -> str:
    if task_status == "BLOCKED" or state == "BLOCKED":
        return "Blocked"
    if state == "PASS" and task_status == "COMPLETE" and current_step == "seal":
        return "Done"
    if state == "NEEDS_REVIEW" or current_step in {"verify", "evidence"}:
        return "In Review"
    return "In Progress"


def _append_proof(proof_path: Path, lines: list[str]) -> None:
    with open(proof_path, "a", encoding="utf-8") as handle:
        if proof_path.read_text(encoding="utf-8") and not proof_path.read_text(encoding="utf-8").endswith("\n"):
            handle.write("\n")
        handle.write("\n".join(lines) + "\n")


def _update_run_json(run_json_path: Path, payload: dict) -> None:
    run_payload = _load_json(run_json_path)
    run_payload["plane_sync"] = payload
    _dump_json(run_json_path, run_payload)


def _record_failure(run_json_path: Path, proof_path: Path, error: str) -> None:
    if run_json_path.exists():
        try:
            _update_run_json(run_json_path, {"attempted": True, "ok": False, "error": error})
        except Exception:
            pass
    if proof_path.exists():
        try:
            _append_proof(
                proof_path,
                ["PLANE_SYNC_ATTEMPTED=true", "PLANE_SYNC_OK=false", f"PLANE_SYNC_ERROR={error}"],
            )
        except Exception:
            pass


def _http_json(method: str, url: str, api_key: str, payload: dict | None = None) -> tuple[int, dict]:
    body = None if payload is None else json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(url, data=body, method=method)
    req.add_header("Accept", "application/json")
    req.add_header("Content-Type", "application/json")
    req.add_header("X-API-Key", api_key)
    with urllib.request.urlopen(req, timeout=30) as response:
        raw = response.read().decode("utf-8", errors="replace").strip()
        return response.status, json.loads(raw) if raw else {}


def _list_all(url: str, api_key: str) -> list[dict]:
    items: list[dict] = []
    next_url = url
    while next_url:
        code, payload = _http_json("GET", next_url, api_key)
        if not (200 <= code < 300):
            raise RuntimeError(f"http_{code}")
        items.extend(payload.get("results", []) or [])
        next_url = payload.get("next")
    return items


def _find_state_id(states: list[dict], label: str) -> str:
    needle = label.lower()
    for state in states:
        name = str(state.get("name", "")).lower()
        if needle in name:
            return str(state.get("id", ""))
    raise RuntimeError(f"missing_plane_state:{label}")


def _resolve_work_item(base: str, workspace: str, project_name: str, api_key: str, task_id: str) -> tuple[str, str]:
    api = base.rstrip("/") + "/api/v1"
    projects = _list_all(f"{api}/workspaces/{workspace}/projects/", api_key)
    project = next((item for item in projects if str(item.get("name", "")) == project_name), None)
    if not project:
        raise RuntimeError("project_not_found")
    project_id = str(project["id"])
    items = _list_all(f"{api}/workspaces/{workspace}/projects/{project_id}/work-items/?page_size=300", api_key)
    work_item = next(
        (
            item
            for item in items
            if str(item.get("id", "")) == task_id
            or str(item.get("name", "")).startswith(f"[{task_id}]")
            or task_id in str(item.get("name", ""))
        ),
        None,
    )
    if not work_item:
        raise RuntimeError("work_item_not_found")
    return project_id, str(work_item["id"])


def _post_comment(base: str, workspace: str, project_id: str, work_item_id: str, api_key: str, lines: list[str]) -> None:
    api = base.rstrip("/") + "/api/v1"
    comment_html = "<p>" + "<br/>".join(html.escape(line) for line in lines) + "</p>"
    code, _ = _http_json(
        "POST",
        f"{api}/workspaces/{workspace}/projects/{project_id}/work-items/{work_item_id}/comments/",
        api_key,
        {"comment_html": comment_html},
    )
    if not (200 <= code < 300):
        raise RuntimeError(f"comment_post_failed:{code}")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Sync rebuilt task state to Plane v1.")
    parser.add_argument("--task-id", required=True)
    parser.add_argument("--state-json", required=True)
    parser.add_argument("--proof", required=True)
    parser.add_argument("--run-json", required=True)
    parser.add_argument("--command-log", required=True)
    return parser.parse_args()


def main() -> int:
    gate_ok, orch_mode = _ensure_orchestrator_gate()
    if not gate_ok:
        return 1

    args = parse_args()
    state_path = Path(args.state_json)
    proof_path = Path(args.proof)
    run_json_path = Path(args.run_json)
    command_log_path = Path(args.command_log)

    for required_path, error in (
        (state_path, "missing_state_json"),
        (proof_path, "missing_proof"),
        (run_json_path, "missing_run_json"),
        (command_log_path, "missing_command_log"),
    ):
        if not required_path.exists():
            print("PLANE_SYNC_OK=false")
            print(f"PLANE_SYNC_ERROR={error}")
            _record_failure(run_json_path, proof_path, error)
            return 1

    try:
        state_payload = _load_json(state_path)
        proof_text = proof_path.read_text(encoding="utf-8")
        run_payload = _load_json(run_json_path)
        command_log_text = command_log_path.read_text(encoding="utf-8")
    except Exception as exc:
        print("PLANE_SYNC_OK=false")
        print("PLANE_SYNC_ERROR=invalid_sync_inputs")
        _record_failure(run_json_path, proof_path, f"invalid_sync_inputs:{exc}")
        return 1

    if state_payload.get("wave_status") not in {"READY", "COMPLETE"}:
        _record_failure(run_json_path, proof_path, "wave_gate_blocked")
        print("WAVE_GATE_BLOCKED=1")
        return 1

    markers = {**_parse_key_lines(command_log_text), **_parse_key_lines(proof_text)}
    task_status = markers.get("TASK_STATUS", "").strip()
    if not task_status:
        print("PLANE_SYNC_OK=false")
        print("PLANE_SYNC_ERROR=missing_task_status")
        _update_run_json(run_json_path, {"attempted": True, "ok": False, "error": "missing_task_status"})
        _append_proof(proof_path, ["PLANE_SYNC_ATTEMPTED=true", "PLANE_SYNC_OK=false", "PLANE_SYNC_ERROR=missing_task_status"])
        return 1

    local_state_hash = _hash_state(state_payload)
    evidence_hash = _hash_evidence(proof_text, run_payload, command_log_text)
    synced_state = _plane_state_from_local(state_payload["state"], task_status, state_payload["current_step"])
    evidence_paths = [str(proof_path), str(run_json_path), str(command_log_path)]
    comment_lines = [
        "[ns-plane-sync:v1]",
        f"TASK_ID={args.task_id}",
        f"JOB_ID={state_payload.get('job_id', '')}",
        f"STATE={state_payload.get('state', '')}",
        f"CURRENT_STEP={state_payload.get('current_step', '')}",
        f"TASK_STATUS={task_status}",
        f"RESUME_REQUIRED={str(bool(state_payload.get('resume_required'))).lower()}",
        f"BLOCKED_REASON={state_payload.get('blocked_reason') or ''}",
        "EVIDENCE_PATHS:",
        *[f"- {item}" for item in evidence_paths],
        f"LOCAL_STATE_HASH={local_state_hash}",
        f"EVIDENCE_HASH={evidence_hash}",
    ]

    test_mode = os.environ.get("NS_PLANE_SYNC_TEST_MODE", "").strip()
    plane_state_before = "In Progress"
    plane_state_after = synced_state
    sync_ok = True
    sync_error = ""

    if test_mode == "reconcile_mismatch":
        plane_state_after = "Blocked" if synced_state != "Blocked" else "Done"
        sync_ok = False
        sync_error = "plane_local_reconcile_failed"
    elif test_mode not in {"", "success"}:
        sync_ok = False
        sync_error = f"unsupported_test_mode:{test_mode}"
    elif test_mode == "":
        plane_base = os.environ.get("NS_PLANE_BASE", "").strip()
        workspace = os.environ.get("NS_PLANE_WORKSPACE", "").strip()
        project = os.environ.get("NS_PLANE_PROJECT", "").strip()
        api_key = os.environ.get("NS_PLANE_API_KEY", "").strip()
        if not (plane_base and workspace and project and api_key):
            sync_ok = False
            sync_error = "missing_plane_config"
        else:
            try:
                api = plane_base.rstrip("/") + "/api/v1"
                project_id, work_item_id = _resolve_work_item(plane_base, workspace, project, api_key, args.task_id)
                item_url = f"{api}/workspaces/{workspace}/projects/{project_id}/work-items/{work_item_id}/"
                status_code, before_obj = _http_json("GET", item_url, api_key)
                if not (200 <= status_code < 300):
                    raise RuntimeError(f"item_fetch_failed:{status_code}")
                plane_state_before = str(before_obj.get("state_detail", {}).get("name") or before_obj.get("state", ""))
                states = _list_all(f"{api}/workspaces/{workspace}/projects/{project_id}/states/", api_key)
                state_id = _find_state_id(states, synced_state)
                patch_code, _ = _http_json("PATCH", item_url, api_key, {"state": state_id})
                if not (200 <= patch_code < 300):
                    raise RuntimeError(f"state_patch_failed:{patch_code}")
                comment_lines.extend([f"PLANE_STATE_BEFORE={plane_state_before}", f"PLANE_STATE_AFTER={synced_state}"])
                _post_comment(plane_base, workspace, project_id, work_item_id, api_key, comment_lines)
                status_code, after_obj = _http_json("GET", item_url, api_key)
                if not (200 <= status_code < 300):
                    raise RuntimeError(f"item_refetch_failed:{status_code}")
                plane_state_after = str(after_obj.get("state_detail", {}).get("name") or after_obj.get("state", ""))
                if synced_state.lower() not in plane_state_after.lower():
                    sync_ok = False
                    sync_error = "plane_local_reconcile_failed"
            except (urllib.error.URLError, RuntimeError) as exc:
                sync_ok = False
                sync_error = str(exc)

    proof_lines = [
        "PLANE_SYNC_ATTEMPTED=true",
        f"PLANE_SYNC_OK={'true' if sync_ok else 'false'}",
        f"PLANE_SYNC_TASK_ID={args.task_id}",
        f"PLANE_SYNC_STATE={synced_state}",
        f"PLANE_SYNC_CURRENT_STEP={state_payload.get('current_step', '')}",
        f"PLANE_SYNC_TASK_STATUS={task_status}",
    ]
    if not sync_ok:
        proof_lines.append(f"PLANE_SYNC_ERROR={sync_error}")
    _append_proof(proof_path, proof_lines)

    plane_sync_payload = {
        "attempted": True,
        "ok": sync_ok,
        "task_id": args.task_id,
        "synced_state": synced_state,
        "synced_current_step": state_payload.get("current_step", ""),
        "synced_task_status": task_status,
    }
    if sync_ok:
        plane_sync_payload.update(
            {
                "local_state_hash": local_state_hash,
                "evidence_hash": evidence_hash,
                "plane_state_before": plane_state_before,
                "plane_state_after": plane_state_after,
                "orchestrator_mode": orch_mode,
            }
        )
    else:
        plane_sync_payload["error"] = sync_error
    _update_run_json(run_json_path, plane_sync_payload)

    print(f"PLANE_SYNC_ATTEMPTED=true")
    print(f"PLANE_SYNC_OK={'true' if sync_ok else 'false'}")
    if not sync_ok:
        print(f"PLANE_SYNC_ERROR={sync_error}")
        return 1
    print(f"PLANE_SYNC_TASK_ID={args.task_id}")
    print(f"PLANE_SYNC_STATE={synced_state}")
    print(f"PLANE_SYNC_CURRENT_STEP={state_payload.get('current_step', '')}")
    print(f"PLANE_SYNC_TASK_STATUS={task_status}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
