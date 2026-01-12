#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Iterable, List, Optional


def _load_json(path: Path) -> Optional[dict]:
    if not path.exists():
        return None
    return json.loads(path.read_text(encoding="utf-8"))


def _load_jsonl(path: Path) -> List[dict]:
    if not path.exists():
        return []
    rows = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        try:
            rows.append(json.loads(line))
        except json.JSONDecodeError:
            rows.append({"raw": line})
    return rows


def _write_json(path: Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _write_md(path: Path, lines: List[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def _count_files(path: Path, suffix: str) -> int:
    if not path.exists():
        return 0
    return len([p for p in path.iterdir() if p.is_file() and p.name.endswith(suffix)])


def parse_args(argv: Optional[Iterable[str]] = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="MSWEA factory seal feedback v1")
    parser.add_argument("--factory-root", required=True)
    parser.add_argument("--limit", type=int, default=20)
    return parser.parse_args(argv)


def main(argv: Optional[Iterable[str]] = None) -> int:
    args = parse_args(argv)
    factory_root = Path(args.factory_root).expanduser().resolve()

    ready_dir = factory_root / "decision_inbox" / "seal_requests"
    done_dir = factory_root / "decision_inbox" / "seal_requests_done"
    failed_dir = factory_root / "decision_inbox" / "seal_requests_failed"
    audit_path = factory_root / "artifacts" / "audit" / "seal_worker_v1.jsonl"

    total_ready = _count_files(ready_dir, ".ready.json")
    total_done = _count_files(done_dir, ".ready.json")
    total_failed = _count_files(failed_dir, ".ready.json")

    events = _load_jsonl(audit_path)
    events = [event for event in events if "request_id" in event]
    events.sort(key=lambda item: (str(item.get("timestamp", "")), str(item.get("request_id", ""))))
    latest_events = list(reversed(events))[: args.limit]

    payload = {
        "schema_version": "factory_seal_status_v1",
        "total_ready": total_ready,
        "total_done": total_done,
        "total_failed": total_failed,
        "latest_events": latest_events,
    }

    dashboards_dir = factory_root / "dashboards"
    _write_json(dashboards_dir / "factory_seal_status_v1.json", payload)

    md_lines = [
        "# Factory Seal Status v1",
        "",
        f"total_ready={total_ready}",
        f"total_done={total_done}",
        f"total_failed={total_failed}",
        "",
        "## Latest 10",
    ]
    for entry in latest_events[:10]:
        request_id = str(entry.get("request_id", ""))
        decision = str(entry.get("decision", ""))
        timestamp = str(entry.get("timestamp", ""))
        reason = str(entry.get("reason_code", ""))
        reason_suffix = f" reason={reason}" if reason and decision != "done" else ""
        md_lines.append(f"- {request_id} status={decision} time={timestamp}{reason_suffix}".strip())
    if not latest_events:
        md_lines.append("- none")
    _write_md(dashboards_dir / "factory_seal_status_v1.md", md_lines)

    request_dir = dashboards_dir / "seal_requests"
    request_dir.mkdir(parents=True, exist_ok=True)
    for entry in latest_events:
        request_id = str(entry.get("request_id", ""))
        if not request_id:
            continue
        lines = [
            f"# Seal Request {request_id}",
            "",
            f"status={entry.get('decision', '')}",
            f"timestamp={entry.get('timestamp', '')}",
            f"reason_code={entry.get('reason_code', '')}",
        ]
        _write_md(request_dir / f"{request_id}.md", lines)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
