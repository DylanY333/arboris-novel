#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

REQUIRED_METADATA_KEYS = ("client", "workspace", "session_id", "user_id", "scope")
REQUIRED_DECISION_KEYS = (
    "task_id",
    "decision",
    "evidence_path",
    "accepted_by",
    "rollback_point",
    "metadata",
)


def _load_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def _load_jsonl(path: Path) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    if not path.exists():
        return rows
    for idx, raw in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
        line = raw.strip()
        if not line:
            continue
        try:
            obj = json.loads(line)
        except json.JSONDecodeError as exc:
            raise SystemExit(f"invalid_jsonl_line:{idx}:{exc}") from exc
        if not isinstance(obj, dict):
            raise SystemExit(f"invalid_jsonl_object_line:{idx}")
        rows.append(obj)
    return rows


def _missing_keys(payload: dict[str, Any], required: tuple[str, ...]) -> list[str]:
    return [key for key in required if key not in payload or payload.get(key) in (None, "", [])]


def main() -> int:
    parser = argparse.ArgumentParser(description="Novel System memory drift check v1")
    parser.add_argument(
        "--charter",
        default="docs/runbooks/novelsys_memory_contract/construction_charter_v1.json",
        help="Path to construction_charter_v1 json",
    )
    parser.add_argument(
        "--decision-log",
        default="docs/runbooks/novelsys_memory_contract/decision_log_v1.jsonl",
        help="Path to append-only decision log",
    )
    parser.add_argument(
        "--openmemory-status",
        default="docs/runbooks/novelsys_memory_contract/openmemory_status_v1.json",
        help="Path to openmemory availability marker",
    )
    parser.add_argument("--out-json", default="", help="Optional report output path")
    args = parser.parse_args()

    cwd = Path.cwd()
    charter_path = (cwd / args.charter).resolve() if not Path(args.charter).is_absolute() else Path(args.charter)
    decision_log_path = (cwd / args.decision_log).resolve() if not Path(args.decision_log).is_absolute() else Path(args.decision_log)
    openmemory_status_path = (
        (cwd / args.openmemory_status).resolve()
        if not Path(args.openmemory_status).is_absolute()
        else Path(args.openmemory_status)
    )

    issues: list[str] = []

    if not charter_path.exists():
        issues.append(f"missing_charter:{charter_path}")
        charter: dict[str, Any] = {}
    else:
        charter = _load_json(charter_path)

    if charter:
        meta = charter.get("metadata") if isinstance(charter.get("metadata"), dict) else {}
        missing_meta = _missing_keys(meta, REQUIRED_METADATA_KEYS)
        if missing_meta:
            issues.append(f"charter_missing_metadata:{','.join(missing_meta)}")

        canonical_root = charter.get("canonical_root")
        if not isinstance(canonical_root, str) or not canonical_root.startswith("/"):
            issues.append("charter_invalid_canonical_root")
        elif not Path(canonical_root).exists():
            issues.append(f"canonical_root_not_found:{canonical_root}")

    if not openmemory_status_path.exists():
        issues.append(f"missing_openmemory_status:{openmemory_status_path}")
        openmemory_ok = False
    else:
        status_payload = _load_json(openmemory_status_path)
        openmemory_ok = bool(status_payload.get("available"))
        if not openmemory_ok:
            issues.append("openmemory_unavailable_fail_closed")

    decisions = _load_jsonl(decision_log_path)
    accepted_by_task: dict[str, int] = {}
    repo_root = Path(charter.get("canonical_root", cwd))

    for idx, row in enumerate(decisions, start=1):
        missing = _missing_keys(row, REQUIRED_DECISION_KEYS)
        if missing:
            issues.append(f"decision_{idx}_missing_keys:{','.join(missing)}")
            continue

        decision_meta = row.get("metadata") if isinstance(row.get("metadata"), dict) else {}
        missing_meta = _missing_keys(decision_meta, REQUIRED_METADATA_KEYS)
        if missing_meta:
            issues.append(f"decision_{idx}_missing_metadata:{','.join(missing_meta)}")

        evidence_path = Path(str(row.get("evidence_path")))
        if not evidence_path.is_absolute():
            issues.append(f"decision_{idx}_evidence_not_absolute:{evidence_path}")
        elif not evidence_path.exists():
            issues.append(f"decision_{idx}_evidence_missing:{evidence_path}")

        state = str(row.get("decision_state", "accepted"))
        if state == "accepted":
            task_id = str(row.get("task_id"))
            accepted_by_task[task_id] = accepted_by_task.get(task_id, 0) + 1

    p0_scope = charter.get("p0_scope") if isinstance(charter.get("p0_scope"), list) else []
    for item in p0_scope:
        if not isinstance(item, dict):
            issues.append("charter_invalid_p0_scope_item")
            continue
        task_id = str(item.get("task_id", "")).strip()
        if not task_id:
            issues.append("charter_p0_task_missing_task_id")
            continue
        if accepted_by_task.get(task_id, 0) < 1:
            issues.append(f"missing_accepted_decision:{task_id}")

        expected_files = item.get("expected_files") if isinstance(item.get("expected_files"), list) else []
        for rel in expected_files:
            rel_s = str(rel)
            target = repo_root / rel_s
            if not target.exists():
                issues.append(f"missing_expected_file:{task_id}:{target}")

    status = "PASS" if not issues and openmemory_ok else "BLOCKED"
    report = {
        "schema": "drift_check_v1_report",
        "status": status,
        "issues": issues,
        "charter": str(charter_path),
        "decision_log": str(decision_log_path),
        "openmemory_status": str(openmemory_status_path),
        "accepted_task_count": len(accepted_by_task),
        "decision_count": len(decisions),
    }

    if args.out_json:
        out_path = (cwd / args.out_json).resolve() if not Path(args.out_json).is_absolute() else Path(args.out_json)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    print(json.dumps(report, ensure_ascii=False, indent=2))
    if status != "PASS":
        print("BLOCKED:memory_drift_detected")
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
