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


def _find_entry(entries: List[Dict[str, Any]], snapshot_id: str) -> Optional[Dict[str, Any]]:
    for entry in entries:
        if entry.get("snapshot_id") == snapshot_id:
            return entry
    return None


def _canonical_snapshot_body(snapshot_body: Dict[str, Any], snapshot_id: str) -> Dict[str, Any]:
    canonical = dict(snapshot_body)
    canonical["snapshot_id"] = snapshot_id
    snapshot_sha256 = _sha256_hex(_stable_json(canonical))
    canonical["snapshot_sha256"] = snapshot_sha256
    canonical["sha256"] = snapshot_sha256
    return canonical


def record_snapshot(
    *,
    snapshot_body: Dict[str, Any],
    producer_task_id: str,
    created_at: Optional[str] = None,
    root_dir: Optional[Path] = None,
) -> Dict[str, Any]:
    root = root_dir or Path(".")
    index_path = root / INDEX_RELATIVE_PATH

    payload = _stable_json(snapshot_body)
    snapshot_id = _sha256_hex(payload)
    canonical_body = _canonical_snapshot_body(snapshot_body, snapshot_id)
    canonical_payload = _stable_json(canonical_body)
    relative_path = f"{SNAPSHOT_DIR}/{snapshot_id}.json"
    snapshot_path = root / relative_path
    created_at_value = created_at or _iso_utc_now()

    snapshot_path.parent.mkdir(parents=True, exist_ok=True)
    created = False
    if not snapshot_path.exists():
        snapshot_path.write_text(canonical_payload + "\n", encoding="utf-8")
        created = True

    snapshot_sha256 = canonical_body["snapshot_sha256"]

    entry = {
        "snapshot_id": snapshot_id,
        "snapshot_sha256": snapshot_sha256,
        "created_at": created_at_value,
        "relative_path": relative_path,
        "producer_task_id": producer_task_id,
    }

    index = _load_index(index_path)
    snapshots = index.get("snapshots", [])
    if not isinstance(snapshots, list):
        snapshots = []

    existing = _find_entry(snapshots, snapshot_id)
    if existing is not None:
        return {
            "snapshot_id": existing["snapshot_id"],
            "snapshot_sha256": existing["snapshot_sha256"],
            "created_at": existing.get("created_at", created_at_value),
            "relative_path": existing["relative_path"],
            "created": False,
        }

    snapshots.append(entry)
    snapshots.sort(key=lambda item: item.get("created_at", ""), reverse=True)
    index["version"] = "v1"
    index["snapshots"] = snapshots
    _write_index(index_path, index)
    return {
        "snapshot_id": snapshot_id,
        "snapshot_sha256": snapshot_sha256,
        "created_at": created_at_value,
        "relative_path": relative_path,
        "created": created,
    }
