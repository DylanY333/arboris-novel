from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict

from fastapi import APIRouter, HTTPException

from app.services.prompt_engine.snapshot_index_writer_v1 import INDEX_RELATIVE_PATH
from app.validators.p4_author_visible_gate_v1 import (
    GateViolation,
    P4OutputEnvelope,
    apply_p4_author_visible_gates_v1,
)


router = APIRouter(prefix="/api/writingdesk/snapshots", tags=["WritingDesk Snapshot"])


def _repo_root() -> Path:
    return Path(".").resolve()


def _index_path(root: Path) -> Path:
    return root / INDEX_RELATIVE_PATH


def _load_index(root: Path, *, allow_missing: bool = False) -> Dict[str, Any]:
    index_path = _index_path(root)
    if not index_path.exists():
        if allow_missing:
            return {"version": "v1", "availability": "missing", "snapshots": []}
        raise HTTPException(status_code=404, detail="snapshot_index_missing")
    try:
        payload = json.loads(index_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:  # pragma: no cover - invalid JSON should surface clearly
        raise HTTPException(status_code=500, detail="snapshot_index_invalid") from exc

    if not isinstance(payload, dict):
        raise HTTPException(status_code=500, detail="snapshot_index_invalid")

    snapshots = payload.get("snapshots")
    if not isinstance(snapshots, list):
        payload["snapshots"] = []

    payload["availability"] = "present"
    payload.setdefault("version", "v1")
    return payload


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
    return _load_index(root, allow_missing=True)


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
        snapshot = json.loads(snapshot_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:  # pragma: no cover - invalid JSON should surface clearly
        raise HTTPException(status_code=500, detail="snapshot_invalid") from exc

    rendered = snapshot.get("rendered")
    final_prompt = rendered.get("final_prompt") if isinstance(rendered, dict) else None
    if not isinstance(final_prompt, str):
        raise HTTPException(status_code=500, detail="snapshot_rendered_missing")

    try:
        apply_p4_author_visible_gates_v1(
            P4OutputEnvelope(
                channel="writingdesk",
                text=final_prompt,
                is_observation_only=True,
                advice_mode=False,
                author_confirmed=False,
            )
        )
    except GateViolation as exc:
        raise HTTPException(status_code=500, detail="author_visible_gate_fail") from exc

    return snapshot
