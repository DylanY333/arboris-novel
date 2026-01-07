#!/usr/bin/env python3
from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List


def _load_json(path: Path) -> Dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def _write_json(path: Path, payload: Dict[str, Any]) -> None:
    path.write_text(
        json.dumps(payload, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )


def _now_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def apply_approvals(root_dir: str, approvals_dir: Path) -> Dict[str, Any]:
    root = Path(root_dir)
    proposals_dir = root / "artifacts" / "mswea" / "evolution" / "proposals"
    index_path = proposals_dir / "proposals_index_v1.json"
    if not index_path.is_file():
        raise ValueError("proposals_index_v1.json missing")

    index = _load_json(index_path)
    proposals = index.get("proposals", [])
    approvals_dir.mkdir(parents=True, exist_ok=True)
    audit_log_path = approvals_dir / "audit_log_v1.json"
    audit_entries: List[Dict[str, Any]] = []

    for proposal in proposals:
        proposal_id = proposal.get("proposal_id", "")
        if not proposal_id:
            continue
        token_path = approvals_dir / f"APPROVE_{proposal_id}.txt"
        if token_path.is_file():
            who = token_path.read_text(encoding="utf-8").strip() or "unknown"
            proposal["status"] = "APPROVED"
            audit_entries.append(
                {
                    "proposal_id": proposal_id,
                    "approved_by": who,
                    "approved_at": _now_iso(),
                }
            )
        else:
            proposal["status"] = proposal.get("status", "PENDING")

    approved_index_path = proposals_dir / "proposals_index_v1.approved.json"
    _write_json(approved_index_path, index)

    _write_json(audit_log_path, {"entries": audit_entries})

    return index


if __name__ == "__main__":
    root = str(Path.cwd())
    approvals_dir = Path(root) / "artifacts" / "mswea" / "evolution" / "approvals"
    apply_approvals(root, approvals_dir)
