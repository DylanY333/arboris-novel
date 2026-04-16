from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional


INDEX_RELATIVE_PATH = "data/snapshots/snapshot_index.json"
SNAPSHOT_DIR = "data/snapshots"


def _stable_json(obj: Any) -> str:
    return json.dumps(obj, ensure_ascii=True, sort_keys=True, separators=(",", ":"), default=str)


def _sha256_hex(payload: str) -> str:
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def _sha256_file(path: Path) -> str:
    sha = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(8192), b""):
            sha.update(chunk)
    return sha.hexdigest()


def _iso_utc_now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _load_index(index_path: Path) -> Dict[str, Any]:
    if not index_path.exists():
        return {"version": "v1", "snapshots": []}
    return json.loads(index_path.read_text(encoding="utf-8"))


def _write_index(index_path: Path, data: Dict[str, Any]) -> None:
    index_path.parent.mkdir(parents=True, exist_ok=True)
    index_path.write_text(_stable_json(data) + "\n", encoding="utf-8")


def _entry_exists(entries: List[Dict[str, Any]], snapshot_id: str) -> bool:
    return any(entry.get("snapshot_id") == snapshot_id for entry in entries)


def _as_mapping(value: Any) -> Dict[str, Any]:
    return value if isinstance(value, dict) else {}


def _coerce_str(value: Any) -> Optional[str]:
    if isinstance(value, str):
        stripped = value.strip()
        return stripped or None
    return None


def _coerce_int(value: Any) -> Optional[int]:
    if isinstance(value, bool):
        return None
    if isinstance(value, int):
        return value
    if isinstance(value, float) and value.is_integer():
        return int(value)
    if isinstance(value, str):
        stripped = value.strip()
        if stripped.isdigit() or (stripped.startswith("-") and stripped[1:].isdigit()):
            try:
                return int(stripped)
            except ValueError:
                return None
    return None


def _extract_resume_metadata(snapshot_body: Dict[str, Any]) -> Dict[str, Any]:
    candidates = [
        _as_mapping(snapshot_body.get("payload_v3")).get("orchestrator_context"),
        _as_mapping(snapshot_body.get("snapshot")).get("orchestrator_context"),
        _as_mapping(_as_mapping(snapshot_body.get("rendered")).get("snapshot")).get("orchestrator_context"),
        snapshot_body.get("orchestrator_context"),
    ]

    project_id: Optional[str] = None
    chapter_id: Optional[int] = None
    route_hint: Optional[str] = None

    for candidate in candidates:
        context = _as_mapping(candidate)
        if not context:
            continue
        project_id = project_id or _coerce_str(context.get("project_id") or context.get("projectId"))
        chapter_id = chapter_id if chapter_id is not None else _coerce_int(context.get("chapter_id") or context.get("chapterId"))
        route_hint = route_hint or _coerce_str(context.get("route_hint") or context.get("routeHint") or context.get("resume_path"))

    if route_hint is None and (project_id is not None or chapter_id is not None):
        route_hint = "/writing-desk"

    metadata: Dict[str, Any] = {}
    if project_id is not None:
        metadata["project_id"] = project_id
    if chapter_id is not None:
        metadata["chapter_id"] = chapter_id
    if route_hint is not None:
        metadata["route_hint"] = route_hint
    return metadata


def record_snapshot(
    *,
    snapshot_body: Dict[str, Any],
    producer_task_id: str,
    created_at: Optional[str] = None,
    root_dir: Optional[Path] = None,
) -> bool:
    root = root_dir or Path(".")
    index_path = root / INDEX_RELATIVE_PATH

    payload = _stable_json(snapshot_body)
    snapshot_id = _sha256_hex(payload)
    relative_path = f"{SNAPSHOT_DIR}/{snapshot_id}.json"
    snapshot_path = root / relative_path

    snapshot_path.parent.mkdir(parents=True, exist_ok=True)
    if not snapshot_path.exists():
        snapshot_path.write_text(payload + "\n", encoding="utf-8")

    snapshot_sha256 = _sha256_file(snapshot_path)

    entry = {
        "snapshot_id": snapshot_id,
        "snapshot_sha256": snapshot_sha256,
        "created_at": created_at or _iso_utc_now(),
        "relative_path": relative_path,
        "producer_task_id": producer_task_id,
        **_extract_resume_metadata(snapshot_body),
    }

    index = _load_index(index_path)
    snapshots = index.get("snapshots", [])
    if not isinstance(snapshots, list):
        snapshots = []

    if _entry_exists(snapshots, snapshot_id):
        return False

    snapshots.append(entry)
    snapshots.sort(key=lambda item: item.get("created_at", ""), reverse=True)
    index["version"] = "v1"
    index["snapshots"] = snapshots
    _write_index(index_path, index)
    return True
