#!/usr/bin/env python3
"""W3 MAC_A puller: read Plane Spec Ready tasks and write local spec-only queue."""
from __future__ import annotations

import json
import os
import re
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, Iterable, List, Tuple
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


ROOT = Path(__file__).resolve().parents[2]
PLANE_SSOT = ROOT / "docs" / "mswea" / "contracts" / "plane_pipeline_endpoints_ssot_v1.md"
ROUTER_SSOT = ROOT / "docs" / "mswea" / "contracts" / "w3_router_policy_ssot_v1.md"
OUT_DIR = ROOT / "artifacts" / "w3_queue" / "spec_only"


class PullerError(Exception):
    """Raised when puller preconditions fail."""


def read_json_fence(path: Path) -> Dict[str, Any]:
    text = path.read_text(encoding="utf-8").replace("\r\n", "\n")
    match = re.search(r"```json\\n(.*?)\\n```", text, re.DOTALL)
    if match:
        return json.loads(match.group(1))
    if "```json" in text:
        after = text.split("```json", 1)[1]
        if "```" in after:
            block = after.split("```", 1)[0]
            return json.loads(block.strip())
    raise PullerError(f"missing_json_fence:{path}")


def router_allows_spec_only(text: str) -> bool:
    return "Spec Ready" in text and "Spec-only" in text


def load_router_ssot() -> None:
    text = ROUTER_SSOT.read_text(encoding="utf-8")
    if not router_allows_spec_only(text):
        raise PullerError("router_missing_spec_only_route")


def get_plane_config() -> Dict[str, Any]:
    data = read_json_fence(PLANE_SSOT)
    for key in ("plane_base_mac_b_only", "plane_workspace_slug"):
        if key not in data:
            raise PullerError(f"missing_plane_config:{key}")
    return data


def build_tasks_url(base: str, workspace: str) -> str:
    override = os.environ.get("PLANE_TASKS_ENDPOINT")
    if override:
        return override
    base = base.rstrip("/")
    return f"{base}/api/workspaces/{workspace}/issues/?state=Spec%20Ready"


def fetch_tasks(url: str, token: str) -> Iterable[Dict[str, Any]]:
    req = Request(url, headers={"Authorization": f"Bearer {token}"})
    with urlopen(req, timeout=15) as resp:
        payload = json.loads(resp.read().decode("utf-8"))
    if isinstance(payload, list):
        return payload
    if isinstance(payload, dict):
        if isinstance(payload.get("results"), list):
            return payload["results"]
        if isinstance(payload.get("data"), list):
            return payload["data"]
    return []


def extract_task_fields(item: Dict[str, Any]) -> Tuple[str, str, str]:
    task_id = (
        item.get("name")
        or item.get("identifier")
        or item.get("key")
        or item.get("title")
        or ""
    )
    plane_wid = item.get("id") or item.get("uuid") or item.get("pk") or task_id
    state = item.get("state")
    if isinstance(state, dict):
        state_name = state.get("name") or state.get("title") or "Spec Ready"
    else:
        state_name = state or "Spec Ready"
    if not task_id:
        task_id = str(plane_wid)
    return str(task_id), str(plane_wid), str(state_name)


def write_queue(items: Iterable[Dict[str, Any]]) -> int:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    count = 0
    now = datetime.now(timezone.utc).isoformat()
    for item in items:
        task_id, plane_wid, state = extract_task_fields(item)
        payload = {
            "task_id": task_id,
            "plane_wid": plane_wid,
            "state": state,
            "router_route": "Spec-only",
            "pulled_at": now,
        }
        target = OUT_DIR / f"{task_id}.json"
        target.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        count += 1
    return count


def main() -> int:
    try:
        load_router_ssot()
        plane = get_plane_config()
    except Exception as exc:
        print(f"RESULT=FAIL reason={exc}")
        return 1

    token = os.environ.get("PLANE_TOKEN", "")
    offline = os.environ.get("PLANE_PULLER_OFFLINE", "") == "1"
    url = build_tasks_url(plane["plane_base_mac_b_only"], plane["plane_workspace_slug"])

    tasks: List[Dict[str, Any]] = []
    if offline:
        tasks = []
    elif token:
        try:
            tasks = list(fetch_tasks(url, token))
        except (HTTPError, URLError, TimeoutError, json.JSONDecodeError) as exc:
            print(f"RESULT=FAIL reason=plane_read_failed:{exc}")
            return 1
    else:
        # No token on MAC_A: treat as zero tasks but keep deterministic markers.
        tasks = []

    files_written = write_queue(tasks)

    print("PULLER_RUN=OK")
    print(f"TASKS_FOUND={len(tasks)}")
    print(f"FILES_WRITTEN={files_written}")
    print("NO_STATE_CHANGE=true")
    print("RESULT=PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
