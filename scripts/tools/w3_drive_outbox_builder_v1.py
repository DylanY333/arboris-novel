#!/usr/bin/env python3
"""W3 drive outbox builder: plan Plane state writebacks on MAC_A."""
from __future__ import annotations

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List


ROOT = Path(__file__).resolve().parents[2]
ROUTER_SSOT = ROOT / "docs" / "mswea" / "contracts" / "w3_router_policy_ssot_v1.md"
QUEUE_DIR = ROOT / "artifacts" / "w3_queue" / "spec_only"
L2B_DIR = ROOT / "artifacts" / "w3_l2b"


class BuilderError(Exception):
    """Raised when builder preconditions fail."""


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="W3 drive outbox builder v1")
    parser.add_argument(
        "--outbox-root",
        default=str(ROOT / "artifacts" / "w3_drive" / "outbox"),
        help="Outbox root directory",
    )
    parser.add_argument("--dryrun", action="store_true", help="Dryrun mode")
    return parser.parse_args()


def load_router_ssot() -> None:
    if not ROUTER_SSOT.is_file():
        raise BuilderError("router_ssot_invalid")
    text = ROUTER_SSOT.read_text(encoding="utf-8")
    if "Spec Ready" not in text or "Ready for L2B" not in text:
        raise BuilderError("router_ssot_invalid")


def load_queue_items() -> Tuple[List[Dict[str, Any]], int, int]:
    items: List[Dict[str, Any]] = []
    files_scanned = 0
    if QUEUE_DIR.is_dir():
        for path in sorted(QUEUE_DIR.glob("*.json")):
            files_scanned += 1
            payload = json.loads(path.read_text(encoding="utf-8"))
            if isinstance(payload, dict):
                items.append(payload)
                continue
            if isinstance(payload, list):
                for entry in payload:
                    if not isinstance(entry, dict):
                        raise BuilderError("invalid_queue_item_type")
                    items.append(entry)
                continue
            raise BuilderError("invalid_queue_item_type")
    return items, files_scanned, len(items)


def load_l2b_meta() -> List[Dict[str, Any]]:
    items: List[Dict[str, Any]] = []
    if L2B_DIR.is_dir():
        for path in sorted(L2B_DIR.glob("**/meta.json")):
            items.append(json.loads(path.read_text(encoding="utf-8")))
    return items


def build_writeback(task_id: str, plane_wid: str, comment: str, evidence: Dict[str, Any]) -> Dict[str, Any]:
    return {
        "task_id": task_id,
        "plane_wid": plane_wid,
        "target_state_name": "Ready for L2B",
        "route": "L2B",
        "comment": comment,
        "evidence": evidence or {},
    }


def validate_writebacks(writebacks: List[Dict[str, Any]]) -> None:
    for item in writebacks:
        if not isinstance(item.get("task_id"), str) or not item["task_id"]:
            raise BuilderError("writebacks_json_invalid")
        if not isinstance(item.get("target_state_name"), str) or not item["target_state_name"]:
            raise BuilderError("writebacks_json_invalid")
        if not isinstance(item.get("route"), str) or not item["route"]:
            raise BuilderError("writebacks_json_invalid")
        if not isinstance(item.get("comment"), str) or not item["comment"]:
            raise BuilderError("writebacks_json_invalid")


def main() -> int:
    args = parse_args()
    try:
        load_router_ssot()
    except BuilderError as exc:
        print(f"RESULT=FAIL reason={exc}")
        return 1

    writebacks: List[Dict[str, Any]] = []
    queue_items_skipped = 0

    try:
        queue_items, queue_files_scanned, queue_items_consumed = load_queue_items()
    except BuilderError:
        print("RESULT=FAIL reason=invalid_queue_item_type")
        return 1

    for item in queue_items:
        task_id = str(item.get("task_id") or "")
        plane_wid = str(item.get("plane_wid") or "")
        if not task_id or not plane_wid:
            queue_items_skipped += 1
            continue
        evidence = {}
        writebacks.append(
            build_writeback(
                task_id,
                plane_wid,
                "Spec Ready -> Ready for L2B (router)",
                evidence,
            )
        )

    for meta in load_l2b_meta():
        task_id = str(meta.get("task_id") or "")
        plane_wid = str(meta.get("plane_wid") or "")
        if not task_id or not plane_wid:
            queue_items_skipped += 1
            continue
        evidence = {
            "worktree_path": meta.get("worktree_path", ""),
            "prompt_path": meta.get("prompt_path", ""),
        }
        writebacks.append(
            build_writeback(
                task_id,
                plane_wid,
                "L2B prepared; keep Ready for L2B",
                evidence,
            )
        )

    try:
        validate_writebacks(writebacks)
    except BuilderError as exc:
        print(f"RESULT=FAIL reason={exc}")
        return 1

    outbox_root = Path(args.outbox_root)
    ts = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    out_dir = outbox_root / ts
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / "writebacks.json"
    out_path.write_text(json.dumps(writebacks, indent=2, sort_keys=True) + "\n", encoding="utf-8")

    # Validate output is JSON array.
    try:
        payload = json.loads(out_path.read_text(encoding="utf-8"))
        if not isinstance(payload, list):
            raise BuilderError("writebacks_json_invalid")
    except Exception:
        print("RESULT=FAIL reason=writebacks_json_invalid")
        return 1

    print("OUTBOX_BUILDER_RUN=OK")
    print(f"OUTBOX_DIR={out_dir}")
    print(f"QUEUE_FILES_SCANNED={queue_files_scanned}")
    print(f"QUEUE_ITEMS_CONSUMED={queue_items_consumed}")
    print(f"QUEUE_ITEMS_SKIPPED={queue_items_skipped}")
    print(f"WRITEBACKS_PLANNED={len(writebacks)}")
    print("RESULT=PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
