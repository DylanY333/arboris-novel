from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List

from fastapi import APIRouter, HTTPException

from app.services.prompt_engine.snapshot_index_writer_v1 import INDEX_RELATIVE_PATH


router = APIRouter(prefix="/api/writingdesk/snapshots", tags=["WritingDesk Snapshot"])


def _repo_root() -> Path:
    return Path(".").resolve()


def _index_path(root: Path) -> Path:
    return root / INDEX_RELATIVE_PATH


def _load_index(root: Path) -> Dict[str, Any]:
    index_path = _index_path(root)
    if not index_path.exists():
        raise HTTPException(status_code=404, detail="snapshot_index_missing")
    try:
        return json.loads(index_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:  # pragma: no cover - invalid JSON should surface clearly
        raise HTTPException(status_code=500, detail="snapshot_index_invalid") from exc


def _find_entry(index: Dict[str, Any], snapshot_id: str) -> Dict[str, Any] | None:
    snapshots = index.get("snapshots", [])
    if not isinstance(snapshots, list):
        return None
    for entry in snapshots:
        if isinstance(entry, dict) and entry.get("snapshot_id") == snapshot_id:
            return entry
    return None


@router.get("/index")
async def get_snapshot_index() -> Dict[str, Any]:
    root = _repo_root()
    return _load_index(root)


@router.get("/{snapshot_id}")
async def get_snapshot(snapshot_id: str) -> Dict[str, Any]:
    root = _repo_root()
    index = _load_index(root)
    entry = _find_entry(index, snapshot_id)
    if entry is None:
        raise HTTPException(status_code=404, detail="snapshot_not_found")
    relative_path = entry.get("relative_path")
    if not isinstance(relative_path, str) or not relative_path:
        raise HTTPException(status_code=404, detail="snapshot_path_missing")

    snapshot_path = (root / relative_path).resolve()
    try:
        snapshot_path.relative_to(root)
    except ValueError as exc:  # pragma: no cover - defensive path guard
        raise HTTPException(status_code=404, detail="snapshot_path_invalid") from exc

    if not snapshot_path.exists():
        raise HTTPException(status_code=404, detail="snapshot_file_missing")

    try:
        return json.loads(snapshot_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:  # pragma: no cover - invalid JSON should surface clearly
        raise HTTPException(status_code=500, detail="snapshot_invalid") from exc
